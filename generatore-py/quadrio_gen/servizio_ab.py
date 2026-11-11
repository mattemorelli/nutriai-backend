"""Orchestrazione A-B offline:generazione,allentamenti,prove e metadati."""
import copy,datetime,hashlib,json,time
from collections import Counter,defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo
from ortools.sat.python import cp_model
from .ab import ModelloAB,RELAX,contesto,metadati_nutrizionali,minimo,prepara_catalogo,verifica_profilo
from . import regole as R

def vuoto(request,status,proofs,step,ms,reason):
 proven=status=='INFEASIBLE'and step==7 and len(proofs)==8 and all(pr.get('passo')==i and pr.get('status')=='INFEASIBLE'and pr.get('minimo_dimostrato')for i,pr in enumerate(proofs))
 return {'versione_formato':1,'esito':'impossibile','stato_ricerca':'impossibilita_dimostrata'if proven else'ricerca_inconclusa','ricerca_esaurita':bool(proven),'motivo':{'codice':'vincoli_in_conflitto'if proven else'ricerca_non_conclusa','status':status,'minimo_dimostrato':bool(proven),'gruppi':proofs[-1].get('nucleo',[])if proven else[],'spiegazione':proofs[-1].get('spiegazione',[])if proven else[reason+' Non è una prova di impossibilità.']},'gradino':None,'concessioni':[{'regola':k,'frase':s}for k,s in RELAX[:step]],'tempo_ms':ms,'seme':request['seme'],'protein_g_min':request['protein_g_min'],'giorni':[],'diagnostica':{'risolutore':'OR-Tools CP-SAT','prove_allentamenti':proofs},'avvisi':[],'micronutrienti':[]}

def duplicati_colazioni(w,scelte,*,aggiungi_tagli=True):
 used=defaultdict(list)
 for g,rows in enumerate(scelte,1):
  ids=tuple(sorted(r.riga['id']for meal,r,q,o,a in rows if r.riga.get('_ab_componente')))
  if ids:used[ids].append(g)
 violations=[(ids,days)for ids,days in used.items()if len(days)>R.VARIETA_SETTIMANALE]
 if not aggiungi_tagli:return bool(violations)
 for ids,days in violations:
  zs=[]
  for g in days:
   ss=[v.scelta for v in w.componenti if v.giorno==g and v.ricetta.riga['id']in ids]
   z=w.m.new_bool_var('combo_'+str(g)+'_'+hashlib.sha256('|'.join(ids).encode()).hexdigest()[:10]);w.m.add_min_equality(z,ss);zs.append(z)
  w.regola('varieta_settimanale',sum(zs)<=R.VARIETA_SETTIMANALE)
 return bool(violations)

def prepara_richiesta(request,cat):
 if 'prepara_sostituzioni'in request and not isinstance(request['prepara_sostituzioni'],bool):raise ValueError('prepara_sostituzioni deve essere un booleano')
 if 'riuso_ingredienti'in request and not isinstance(request['riuso_ingredienti'],bool):raise ValueError('riuso_ingredienti deve essere un booleano')
 p=copy.deepcopy(request['profilo']);p['kcal']=request['kcal'];verifica_profilo(p)
 if 'bloccati'in request:p['bloccati']=copy.deepcopy(request['bloccati'])
 from .blocchi_ab import normalizza as normalizza_blocchi
 normalizza_blocchi(p.get('bloccati',[]))
 if 'storico_esiti'in request:p['storico_esiti']=copy.deepcopy(request['storico_esiti'])
 from .storico_ab import pesi as pesi_storico
 pesi_storico(p.get('storico_esiti',[]))
 if 'inizio_settimana'not in p:
  today=datetime.datetime.now(ZoneInfo('Europe/Rome')).date();p['inizio_settimana']=(today-datetime.timedelta(days=today.weekday())).isoformat()
 cat=prepara_catalogo(cat)
 component_ids=['componente:'+fid for fid,f in cat.foods.items()if f.get('componente_colazione')]
 return cat,p,component_ids

def esegui(request,cat,inizio=None):
 start=time.monotonic()if inizio is None else inizio;deadline=start+24.5
 cat,p,component_ids=prepara_richiesta(request,cat)
 proofs=[];seed=request['seme'];target=request['protein_g_min']
 scadenza_solve=min(deadline-2,start+19.75)
 for step in range(8):
  if time.monotonic()>=deadline:return vuoto(request,'UNKNOWN',proofs,step,(time.monotonic()-start)*1000,'Tempo di ricerca esaurito.')
  with contesto(p,step,component_ids):
   w=ModelloAB(cat,p,seed,target,False,step)
   out=esegui_modello(request,w,start,scadenza_solve,proofs)
   if out is not None:return out
   proof=minimo(cat,p,seed,target,step,deadline);proofs.append(proof)
   if proof['status']!='INFEASIBLE'or not proof['minimo_dimostrato']:return vuoto(request,'UNKNOWN',proofs,step,(time.monotonic()-start)*1000,'L’impossibilità non ha un nucleo minimo dimostrato entro il budget.')
   if step==0 and proof.get('persistente_fino_al_passo')==7:
    proofs=[{**proof,'passo':i}for i in range(8)]
    return vuoto(request,'INFEASIBLE',proofs,7,(time.monotonic()-start)*1000,'')
   if step==7:return vuoto(request,'INFEASIBLE',proofs,step,(time.monotonic()-start)*1000,'')
 raise AssertionError('Percorso non raggiungibile')

def esegui_modello(request,w,start,scadenza,proofs,*,seme_solver=None,hint_integrale=None):
 """Risolve e formatta un gradino nel suo contesto A-B. None indica INFEASIBLE."""
 cat,p,step=w.catalogo,w.profilo,w.step
 seed=request['seme'];target=request['protein_g_min']
 while True:
  if hint_integrale is None:
   days,status,solver=w.risolvi_ab(scadenza)
  else:
   days,status,solver=w.risolvi_ab(scadenza,seme_solver=seme_solver,hint_integrale=hint_integrale)
  if days is not None and duplicati_colazioni(w,days,aggiungi_tagli=hint_integrale is None):
   if hint_integrale is not None:
    return vuoto(request,'UNKNOWN',proofs,step,(time.monotonic()-start)*1000,'Varietà della colazione da verificare in una nuova ricerca.')
   w.hint_correzione_colazioni={var.index:solver.value(var)for v in w.voci for var in[v.scelta,v.fattore,*v.oli.values()]}
   if time.monotonic()>=scadenza:return vuoto(request,'UNKNOWN',proofs,step,(time.monotonic()-start)*1000,'Varietà della colazione non conclusa nel budget.')
   continue
  break
 if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
  from .formato import piano
  out=piano(cat,days,seed,target,False,None,[{'status':solver.status_name(status),'modello':'AB_settimanale','passo':step,'variabili':len(w.m.proto.variables),'tempo_deterministico':round(solver.deterministic_time,3),'varieta_colazioni':w.varieta_colazioni_metodo,'proiezione_punto_iniziale':getattr(w,'proiezione_ab',None),'riparazione_esplicita':getattr(w,'riparazione_ab',None)}],p,p['kcal'])
  out=metadati_nutrizionali(out,cat,p)
  from .blocchi_ab import riordina,verifica_piano as verifica_blocchi
  out=riordina(out,w.blocchi_applicati);verifica_blocchi(out,p.get('bloccati',[]))
  out['diagnostica']['blocchi']=[{'giorno':r['giorno'],'pasto':r['pasto'],'posizione':r['posizione'],'dish_id':r['piatto']['dish_id']}for r in w.blocchi_applicati]
  from .storico_ab import riepilogo as riepilogo_storico
  out['diagnostica']['storico_esiti']=riepilogo_storico(out,w.storico_pesi);out['diagnostica']['storico_non_riconosciuti']=w.storico_non_riconosciuti
  out['concessioni']=[{'regola':k,'frase':s}for k,s in RELAX[:step]];out['gradino']={'id':'AB_'+str(step),'soglia_salute':6};out['diagnostica']['prove_allentamenti']=proofs;out['inizio_settimana']=p['inizio_settimana'];out['tempo_ms']=(time.monotonic()-start)*1000
  if request.get('riuso_ingredienti',False):
   from .riuso_ab import ottimizza as riuso_ingredienti
   out,solver=riuso_ingredienti(w,solver,out,scadenza)
   out['tempo_ms']=(time.monotonic()-start)*1000
  if request.get('prepara_sostituzioni',False):
   from .sostituzioni_ab import registra as prepara_sessione
   out['sessione_sostituzioni']=prepara_sessione(w,solver,out)
   out['tempo_ms']=(time.monotonic()-start)*1000
  return out
 if status!=cp_model.INFEASIBLE:return vuoto(request,solver.status_name(status)if solver else'UNKNOWN',proofs,step,(time.monotonic()-start)*1000,'Il risolutore non ha concluso la ricerca.')
 return None

def verifica_prove(piano,profilo,foto):
 """Replay:conferma nucleo e necessità di ogni suo gruppo,non il testo."""
 from .catalogo import Catalogo
 classificazione=json.loads((Path(__file__).parents[1]/'dati/classificazione.json').read_text())['alimenti'];cat=prepara_catalogo(Catalogo(foto,classificazione));component_ids=['componente:'+fid for fid,f in cat.foods.items()if f.get('componente_colazione')]
 target=piano['protein_g_min'];proofs=piano['diagnostica']['prove_allentamenti'];p=copy.deepcopy(profilo);verifica_profilo(p)
 from .prove_boolean_ab import verifica_persistente
 persistent=verifica_persistente(cat,p,piano['seme'],target,proofs,ModelloAB,contesto,component_ids)
 if persistent is not None:return persistent
 for expected,pr in enumerate(proofs):
  step=pr.get('passo');core=set(pr.get('nucleo',[]))
  if step!=expected or not pr.get('minimo_dimostrato'):return {'ok':False,'motivo':'Passo o minimo non valido'}
  with contesto(p,step,component_ids):
   w=ModelloAB(cat,p,piano['seme'],target,True,step)
   if not core<=set(w.assunzioni):return {'ok':False,'motivo':'Gruppo di nucleo sconosciuto'}
   for removed in [None,*sorted(core)]:
    active=core-({removed}if removed else set());w.m.clear_assumptions();w.m.add_assumptions([v if k in active else v.Not()for k,v in w.assunzioni.items()]);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=piano['seme']%2147483648;s.parameters.max_time_in_seconds=3
    status=s.solve(w.m)
    if removed is None and status!=cp_model.INFEASIBLE or removed is not None and status not in (cp_model.FEASIBLE,cp_model.OPTIMAL):return {'ok':False,'motivo':'Nucleo o necessità non confermati nel replay'}
 return {'ok':True,'prove_ricontrollate':len(proofs)}
