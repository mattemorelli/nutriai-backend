"""Nuclei puramente discreti: proiezione necessaria e testimoni nel modello completo.

Il percorso persistente è limitato a regole che non cambiano nelle
concessioni. Non usa una soluzione della proiezione come piano o testimone:
le sue selezioni vengono fissate e confermate dal CP-SAT integrale.
"""
import time
from ortools.sat.python import cp_model
from .ab import ultimo_passo
from .rilassamento_conflitti import modello as costruisci_proiezione

# Nessun gruppo allentabile, nessun vincolo nutrizionale e nessuna
# richiesta sul numero di spuntini. Le eventuali nuove caselle di spuntino
# sono facoltative: metterle a zero conserva tutte queste regole.
INVARIANTI=frozenset(['solo_italia','avanzi_giorni_senza_cucina','ripetizioni','varieta_giornaliera','attrezzi','voto_salute','piatti_occasionali','tecnica_feriali','tempo','trasportabili','carni_trasformate'])

def solver(seme,budget):
 s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=seme%2147483648;s.parameters.max_time_in_seconds=max(.01,budget);s.parameters.cp_model_probing_level=0;s.parameters.symmetry_level=0
 return s

def certifica(d,seme,step,deadline,nucleo_richiesto=None):
 if step!=0 or deadline-time.monotonic()<3:return None
 d.traccia_prova_discreta=[]
 pm,idx=costruisci_proiezione(d);pm.clear_objective();names={idx[v.index].index:k for k,v in d.assunzioni.items()};allgroups=set(d.assunzioni)
 def projected(active,budget=1.5):
  left=deadline-time.monotonic()
  if left<.05:return cp_model.UNKNOWN,None
  pm.clear_assumptions();pm.add_assumptions([idx[v.index]if k in active else idx[v.index].Not()for k,v in d.assunzioni.items()]);s=solver(seme,min(budget,left));s.parameters.cp_model_presolve=False;s.parameters.linearization_level=0;s.parameters.core_minimization_level=0;st=s.solve(pm);d.traccia_prova_discreta.append({'attivi':sorted(active),'status':s.status_name(st),'wall':s.wall_time});return st,s
 st,s=projected(allgroups if nucleo_richiesto is None else set(nucleo_richiesto),3 if nucleo_richiesto is None else 10)
 if st!=cp_model.INFEASIBLE:return None
 # Il nucleo sufficiente è già una prova di UNSAT;non occorre risolverlo
 # una seconda volta. Per dichiararlo minimo servono tutte le controprove SAT.
 core=list(nucleo_richiesto)if nucleo_richiesto is not None else[names[i]for i in s.sufficient_assumptions_for_infeasibility()if i in names]
 if not set(core)<=INVARIANTI:return None
 checks=[]
 def conferma(active,selected):
  if selected is None or deadline-time.monotonic()<.05:return None
  counter=d.m.clone();counter.clear_hints();counter.clear_assumptions()
  counter.add_assumptions([counter.get_bool_var_from_proto_index(v.index)if k in active else counter.get_bool_var_from_proto_index(v.index).Not()for k,v in d.assunzioni.items()])
  for v in d.voci:
   value=int(v.scelta.index in selected);counter.add(v.scelta==value);counter.add(v.fattore==value)
   for oil in v.oli.values():counter.add(oil==0)
  fs=solver(seme,min(2,deadline-time.monotonic()));fs.parameters.linearization_level=0;status=fs.solve(counter)
  d.traccia_prova_discreta.append({'testimone_attivi':sorted(active),'status':fs.status_name(status),'wall':fs.wall_time})
  return status
 # Prima si tenta un testimone semplice. Un suo fallimento non prova nulla:
 # soltanto UNSAT della proiezione necessaria può togliere una regola dal nucleo.
 for group in sorted(list(core),key=lambda g:(g!='varieta_giornaliera',g)):
  active=set(core)-{group};status=conferma(active,bozza(d,active))
  if status not in(cp_model.FEASIBLE,cp_model.OPTIMAL):
   pst,ps=projected(active,3)
   if pst==cp_model.INFEASIBLE:core.remove(group);continue
   if pst not in(cp_model.FEASIBLE,cp_model.OPTIMAL):return None
   selected={v.scelta.index for v in d.voci if ps.value(idx[v.scelta.index])};status=conferma(active,selected)
  checks.append({'tolto':group,'status':cp_model.CpSolver().status_name(status)if status is not None else'UNKNOWN','metodo':'testimone_confermato_modello_integrale'})
  if status not in(cp_model.FEASIBLE,cp_model.OPTIMAL):return None
 return {'status':'INFEASIBLE','minimo_dimostrato':True,'nucleo':core,'passo':0,'controprove':checks,'metodo':'nucleo_discreto_invariante','persistente_fino_al_passo':ultimo_passo(d.profilo),'spiegazione':spiegazione(core,d.profilo)}

def spiegazione(core,p):
 labels={'solo_italia':'Servono piatti italiani o generici neutri ammessi in Italia.','avanzi_giorni_senza_cucina':'Nei giorni senza cucina servono piatti pronti oppure avanzi preparati nei due giorni precedenti.','ripetizioni':'Le portate principali nuove non possono essere ripetute oltre il limite approvato;gli avanzi richiedono una preparazione precedente.','varieta_giornaliera':'Lo stesso piatto non può occupare due pasti dello stesso giorno.','tempo':'Ogni pasto deve rispettare il tempo disponibile della persona.','attrezzi':'Ogni piatto deve richiedere soltanto attrezzi posseduti.','voto_salute':'Ogni piatto deve avere voto salute almeno6.','piatti_occasionali':'I piatti occasionali restano fuori dalla rotazione.','tecnica_feriali':'Nei feriali sono ammesse tecniche semplici.','trasportabili':'I pranzi fuori devono essere trasportabili.','carni_trasformate':'Le carni trasformate restano entro il limite settimanale.'}
 return [labels[g]for g in core]or['Il catalogo non contiene le portate necessarie per comporre i pasti.']

def verifica_persistente(cat,p,seme,target,prove,crea_modello,contesto,component_ids):
 ultimo=ultimo_passo(p)
 if len(prove)!=ultimo+1 or any(pr.get('passo')!=i or pr.get('metodo')!='nucleo_discreto_invariante'or pr.get('persistente_fino_al_passo')!=ultimo for i,pr in enumerate(prove)):return None
 core=set(prove[0].get('nucleo',[]))
 if not core<=INVARIANTI or any(set(pr.get('nucleo',[]))!=core for pr in prove):return {'ok':False,'motivo':'Nucleo persistente non valido'}
 # Ricostruzione indipendente:la struttura del passo0 e questi gruppi sono
 # invarianti. Le concessioni riguardano solo gruppi esterni al nucleo;
 # una casella aggiunta di spuntino può sempre restare vuota.
 with contesto(p,0,component_ids):
  w=crea_modello(cat,p,seme,target,True,0);proof=certifica(w,seme,0,time.monotonic()+45,nucleo_richiesto=sorted(core))
 if proof is None or set(proof['nucleo'])!=core:return {'ok':False,'motivo':'Nucleo discreto o testimoni non riconfermati'}
 return {'ok':True,'prove_ricontrollate':len(prove),'metodo':'proiezione_necessaria_e_testimoni_integrali','invarianza':'nessun gruppo allentato appartiene al nucleo'}

def bozza(d,active):
 """Selezioni euristiche per la sola controprova;il modello integrale decide SAT."""
 if not getattr(d,'pasti',None):return None
 from . import regole as R
 from .metadati import minuti_pasto,pranzo_fuori_il
 from collections import Counter,defaultdict
 selected=set();prepared=Counter();daily=set();before=defaultdict(list)
 def ok(v):
  r=v.ricetta;x=r.riga;g=v.giorno;p=v.pasto
  if 'solo_italia'in active and not('it'in(x.get('mercati')or[])and(x['paese']=='italia'or x['paese']in R.GENERICI and x['profilo']=='neutro')):return False
  if 'voto_salute'in active and(not isinstance(x.get('health_score'),(int,float))or x['health_score']<6):return False
  if 'piatti_occasionali'in active and x.get('occasione')=='occasionale':return False
  if 'tecnica_feriali'in active and g<=5 and x.get('tecnica','semplice')!='semplice':return False
  if 'attrezzi'in active and(not isinstance(x.get('attrezzi'),list)or not set(x['attrezzi'])<=set(d.profilo.get('attrezzi',[]))):return False
  if 'trasportabili'in active and p=='pranzo'and pranzo_fuori_il(d.profilo,g)and x.get('trasportabile')is not True:return False
  if 'carni_trasformate'in active and any('carne_processata'in d.catalogo.categorie.get(i['food_id'],[])for i in r.ingredienti):return False
  if 'tempo'in active:
   kind='spuntino'if p.startswith('spuntino')else p;limit=d.profilo.get('tempi_pasti',{}).get(str(g),{}).get(kind,minuti_pasto(kind,g,d.profilo));mins=0 if x.get('_ab_pronto_originale')or g not in d.cucina and not r.pronto else x['prep_min']
   if mins>limit:return False
  rid=x['id'];leftover=g not in d.cucina and not r.pronto
  if 'avanzi_giorni_senza_cucina'in active and leftover and not any(0<g-a<=2 for a in before[rid]):return False
  if 'varieta_giornaliera'in active and(g,rid)in daily:return False
  if 'ripetizioni'in active and p in('pranzo','cena'):
   if not leftover and prepared[rid]>=R.RIPETIZIONI_PRINCIPALI:return False
   if leftover and not before[rid]:return False
  return True
 for g in range(1,8):
  breakfast=[v for v in d.pasti[g,'colazione']if not v.ricetta.riga.get('_ab_componente')and ok(v)]
  if not breakfast:return None
  chosen=min(breakfast,key=lambda v:(not v.ricetta.pronto,v.ricetta.riga['id']));selected.add(chosen.scelta.index);daily.add((g,chosen.ricetta.riga['id']))
  for p in('pranzo','cena'):
   candidates=[v for v in d.pasti[g,p]if v.ricetta.riga['meal_slot']=='secondo'and'proteina_principale'in(v.ricetta.riga.get('ruoli_coperti')or[])and ok(v)]
   if not candidates:return None
   chosen=min(candidates,key=lambda v:(v.ricetta.pronto if'ripetizioni'in active else not v.ricetta.pronto,v.ricetta.riga['id']));rid=chosen.ricetta.riga['id'];selected.add(chosen.scelta.index);daily.add((g,rid))
   if g in d.cucina or chosen.ricetta.pronto:prepared[rid]+=1
   if g in d.cucina:before[rid].append(g)
 return selected
