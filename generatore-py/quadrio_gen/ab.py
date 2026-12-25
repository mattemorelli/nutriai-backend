"""Regole A-B del risolutore, indipendenti dal codice del banco.

La fotografia e la classificazione offline sono gli unici dati esterni.
Una ricerca inconclusa non dimostra un'impossibilità.
"""
import copy,datetime,hashlib,json,random,re,time
from collections import Counter,defaultdict
from contextlib import contextmanager,nullcontext
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from zoneinfo import ZoneInfo
from ortools.sat.python import cp_model
from . import piatto_normale, regole as R, regole_pasti, solve_scadenza
from .catalogo import Catalogo,Ricetta,CAMPI
from .modello import Settimana,lin
from .quote import assetto
from .calendario import da_profilo, normalizza, spuntini_pasti_scelti
from .cibo_vero import TETTI_ALIMENTO
from .alimenti_ab import aggiungi_tetto_frutta,frutta_verdura,succo
from .metadati import minuti_pasto, pane_ammesso_a_colazione

MICRO={'calcium_mg_100g':'calcio','iron_mg_100g':'ferro','zinc_mg_100g':'zinco','folate_ug_dfe_100g':'folati'}
AI={'vitamin_b12_ug_100g':4,'iodine_ug_100g':150,'vitamin_d_ug_100g':15,'epa_dha_mg_100g':250}
RELAX={
 'calorie_media':'La media calorica può discostarsi fino al 5%.',
 'varieta_settimanale':'Un piatto può essere preparato fino a tre volte.',
 'olio_minimo':'Il minimo di olio per ricetta scende a 3 g.',
 'modelli':'Sono ammessi fino a tre pasti completi.',
 'ingrediente_giornaliero':'Un ingrediente può comparire fino a tre portate al giorno.',
 'spuntini':'Da 3200 kcal sono ammessi fino a tre spuntini.',
 'amido_unico':'Da 3300 kcal il pane può accompagnare la pasta o un piatto unico.',
}
ULTIMO_PASSO=len(RELAX)
PASSO_C=ULTIMO_PASSO-1
SOGLIA_ALTA=3300
AMIDI_ALTI=(
 {'pane':80,'patate':330,'cereali_colazione':60,'fette_biscottate':40,'biscotti_secchi':50,'farine_cereali':105},
 {'pane':90,'patate':375,'cereali_colazione':70,'fette_biscottate':45,'biscotti_secchi':55,'farine_cereali':120},
)
FRUTTO_SINGOLO={'frutta_fresca':150}  # come il giudice; la somma del pasto è FRUTTA_FRESCA_PASTO
PROTEINE_ALTE={'carne_rossa':125,'carne_bianca':185,'pesce_fresco':225,'pesce_conservato':100,'uova':125,
 'legumi':250,'crostacei_molluschi':225,'formaggio_leggero':125,'formaggio_grasso':60}
AVVISO_SPUNTINI={'campo':'spuntini_minimi','frase':'Da 3300 kcal il piano prevede almeno due spuntini al giorno. Abbiamo portato a due il numero che avevi scelto.'}
AVVISO_SPUNTINO_AGGIUNTO={
 'codice':'SPUNTINO_AGGIUNTO',
 'frase':'Abbiamo aggiunto degli spuntini per raggiungere le calorie previste per i pasti scelti.',
 'frase_en':'We added snacks to reach the calorie target for your selected meals.',
}
SOGLIA_TERZO_SPUNTINO=3200
EXTRA=['sicurezza_lino','attrezzi','voto_salute','piatti_occasionali','tecnica_feriali','fibra','frutta_verdura','frutta_pasto','zuccheri_liberi','carni_trasformate']+['micronutriente_'+k for k in MICRO]

def target_micro(p,pri=False):
 female=p['sesso']=='F';young=p['eta']<25;veg=p['dieta']in ('vegano','vegetariano')
 if pri:return dict(zip(MICRO,[1000 if young else 950,16 if female and p['eta']<50 else 11,(11 if veg else 9.3)if female else(14 if veg else 11.7),330]))
 return dict(zip(MICRO,[860 if young else 750,7 if female and p['eta']<50 else 6,(8.9 if veg else 7.6)if female else(11 if veg else 9.3),250]))

def ultimo_passo(p):
 return ULTIMO_PASSO if p.get('kcal',0)>=SOGLIA_ALTA else PASSO_C

def senza_spuntini(p):
 return 'calendario' in p and da_profilo(p).scelta != 'tutti'

def spuntini_da_correggere(p):
 if senza_spuntini(p):return False
 return p['kcal']>=SOGLIA_ALTA and p.get('numero_spuntini') in (0,1)

def puo_aggiungere_spuntino(p):
 if senza_spuntini(p):return False
 return p['kcal']>=SOGLIA_TERZO_SPUNTINO and p.get('numero_spuntini') in (None,3)

def spuntini_scelti_tre(p):
 return p.get('numero_spuntini')==3 and puo_aggiungere_spuntino(p)

def concessioni_attive(p,step):
 attive=set(list(RELAX)[:step])
 if 'calendario' in p and da_profilo(p).parziale:attive.discard('calorie_media')
 if not puo_aggiungere_spuntino(p):attive.discard('spuntini')
 if p['kcal']<SOGLIA_ALTA:attive.discard('amido_unico')
 return frozenset(attive)

def scarto_quota_minima(step):
 return int(step in (2,PASSO_C,ULTIMO_PASSO))

def quote_perse(concessioni):
 # Minimi persi perché la persona ha tolto un pasto e non ne restano altri in cui recuperarli (cambio_pasto).
 return {c['gruppo']:c['porzioni_mancanti'] for c in concessioni if c.get('regola')=='quota_minima' and c.get('causa')=='cambio_pasto'}

def dichiarazioni(concesse,step,piano,catalogo=None,sgraditi=None,perse=None):
 # La chiamata storica passa direttamente le quote minime.
 quote_minimi=piano.get('quote_minimi',piano) if catalogo is None and sgraditi is None else piano['quote_minimi']
 out=[{'regola':k,'frase':frase} for k,frase in RELAX.items() if k in concesse]
 for gruppo,quota in quote_minimi.items():
  mancanti=quota['atteso']-quota['nel_piano']
  if mancanti<=0:continue
  persa=(perse or {}).get(gruppo,0)
  if mancanti>max(persa,scarto_quota_minima(step)):raise ValueError('Ricontrollo esatto: quota minima '+gruppo)
  nome=gruppo.replace('_',' ')
  if persa:
   out.append({'regola':'quota_minima','gruppo':gruppo,'porzioni_mancanti':mancanti,'causa':'cambio_pasto',
               'frase':f'Con i pasti che hai tolto, questa settimana ci sono meno {nome} del consigliato.'})
   continue
  out.append({'regola':'quota_minima','gruppo':gruppo,'porzioni_mancanti':mancanti,
              'frase':f'Nella settimana manca una porzione di {nome} rispetto alla quota minima.'})
 if not sgraditi:
  return out
 frequenze=Counter()
 for giorno in piano['giorni']:
  for pasto in giorno['pasti']:
   presenti={i['food_id'] for piatto in pasto['piatti'] for i in piatto['ingredienti']
             if i['grammi']>0 and i['food_id'] in sgraditi}
   frequenze.update(presenti)
 if step==0 and frequenze:
  raise ValueError('Ricontrollo esatto: alimento non gradito nel gradino A')
 for fid,volte in sorted(frequenze.items()):
  food=catalogo.foods[fid]
  nome=food.get('name_it') or food['name']
  frequenza='1 pasto' if volte==1 else f'{volte} pasti'
  out.append({'regola':'non_gradito','food_id':fid,'alimento':nome,'volte':volte,
              'frase':f'{nome}, indicato come non gradito, compare in {frequenza} della settimana.'})
 return out

@contextmanager
def contesto(p,step,component_ids=(),*,concesse=None):
 if concesse is None:concesse=concessioni_attive(p,step)
 if 'calendario' in p and da_profilo(p).parziale:
  concesse=concesse-{'calorie_media'}
 changes={
  'SALE_GIORNO':5,'SALE_MEDIA':5,'SATURI_GIORNO':F(1,10),'SATURI_MEDIA':F(1,10),
  # Frutta: 150 g dello stesso frutto (CREA 2018, tabella 9.1, una porzione), 225 g in tutto il pasto.
  'FRUTTA_FRESCA_PASTO':225,  # REGOLE-PASTI.md, punto 2 (Matteo, 24/12): tutto il pasto
  'TETTI':{**R.TETTI,**FRUTTO_SINGOLO},'TETTI_ALIMENTO':TETTI_ALIMENTO,
  'PANE_GIORNO':125 if p['kcal']<1750 else 175 if p['kcal']<=2250 else 225,
  'TOLLERANZA_MEDIA':F(5 if 'calorie_media' in concesse else 3,100),
  'VARIETA_SETTIMANALE':3 if 'varieta_settimanale' in concesse else 2,
  'SPUNTINI_MAX':3 if spuntini_scelti_tre(p) or 'spuntini' in concesse and puo_aggiungere_spuntino(p) else 2,
  'AMIDO_PORTATE_MAX':1,'PANE_ACCANTO':'amido_unico' in concesse and p['kcal']>=SOGLIA_ALTA,'OLIO_MINIMO_G':3 if 'olio_minimo' in concesse else 5,
  'COMPLETI_MAX':3 if 'modelli' in concesse else 2,
  'INGREDIENTE_PORTATE_MAX':3 if 'ingrediente_giornaliero' in concesse else 2,
  'PROTEINE_KG':F(11 if p['eta']>=65 else 9,10),'FOOD_DIETA':{},
  'PANE_SEMPLICE_ESCLUSO':list(R.PANE_SEMPLICE_ESCLUSO)+list(component_ids),
  'GRUPPI_CONFLITTO':list(dict.fromkeys(R.GRUPPI_CONFLITTO+EXTRA)),
 }
 if p['kcal']>=SOGLIA_ALTA:
  fascia=int(p['kcal']>=4000)
  changes.update(
   TETTI={**R.TETTI,**FRUTTO_SINGOLO,**AMIDI_ALTI[fascia],**PROTEINE_ALTE},
   PASTA_RISO_ALTA={'primo_con_secondo':150 if fascia else 130,'piatto_unico':160 if fascia else 145},
   PANE_PASTO=AMIDI_ALTI[fascia]['pane'],PANE_GIORNO=340 if fascia else 300,SPUNTINI_MIN=2,
  )
 if senza_spuntini(p):
  if spuntini_pasti_scelti(p,da_profilo(p)):
   changes.update(SPUNTINI_MIN=2 if p['kcal']>=SOGLIA_ALTA else 0,
                  SPUNTINI_MAX=3 if p['kcal']>=SOGLIA_TERZO_SPUNTINO else 2)
  else:changes.update(SPUNTINI_MIN=0,SPUNTINI_MAX=0)
 old={k:getattr(R,k)for k in changes}
 for k,v in changes.items():setattr(R,k,v)
 try:yield
 finally:
  for k,v in old.items():setattr(R,k,v)

@contextmanager
def sola_fattibilita(m):
 """Mantiene tutti i vincoli e ripristina l'obiettivo dopo la ricerca."""
 proto=m.proto
 if proto.has_floating_point_objective():campo='floating_point_objective'
 elif proto.has_objective():campo='objective'
 else:
  yield
  return
 obiettivo=getattr(proto,campo)
 originale=type(obiettivo)()
 originale.copy_from(obiettivo)
 m.clear_objective()
 try:yield
 finally:getattr(proto,campo).copy_from(originale)

def verifica_profilo(p):
 for k in ['peso_kg','altezza_cm','kcal','cena_min','eta']:
  if isinstance(p.get(k),bool)or not isinstance(p.get(k),(int,float))or p[k]<=0:raise ValueError('Profilo non valido:'+k)
 if p.get('sesso')not in ('M','F')or p.get('dieta')not in ('onnivoro','pescetariano','vegetariano','vegano'):raise ValueError('Sesso o dieta non validi')
 if not 18<=p['eta']<=100 or not 40<=p['peso_kg']<=220 or not 140<=p['altezza_cm']<=210 or not 1200<=p['kcal']<=5000:raise ValueError('Profilo fuori dal perimetro A-B autorizzato')
 if not isinstance(p.get('giorni_cucina'),list)or any(g not in range(1,8)for g in p['giorni_cucina']):raise ValueError('Giorni cucina non validi')
 if not 10<=p['cena_min']<=180:raise ValueError('Tempo cena non valido')

def prepara_catalogo(cat):
 out=copy.copy(cat);out.ricette=[];out.foods={fid:dict(f,componente_colazione=False)if f.get('componente_colazione')and succo(f)else f for fid,f in cat.foods.items()}
 for r in cat.ricette:
  d=dict(r.riga);d['_ab_pronto_originale']=r.pronto
  out.ricette.append(replace(r,riga=d,pronto=r.pronto or d.get('freddo')is True))
 out.categorie={fid:list(cc)for fid,cc in getattr(cat,'categorie',{}).items()}
 if 'farina_ceci_it'in out.foods and 'ceci'in(out.foods['farina_ceci_it'].get('name_it')or'').casefold():
  out.categorie['farina_ceci_it']=list(dict.fromkeys(out.categorie.get('farina_ceci_it',[])+['legumi'])) # Identità dell'alimento,R10;non derivata dal ruolo.
 out.vietati=lambda p:Catalogo.vietati(out,p)|regole_pasti.alimenti_esclusi(out.foods,out.classificazione,p)
 out.ammesse=lambda p:[r for r in Catalogo.ammesse(out,p)if isinstance(r.riga.get('health_score'),(int,float))and r.riga['health_score']>=6 and r.riga.get('occasione')!='occasionale']
 return out

def ricette_colazione_componenti(cat):
 for fid,f in cat.foods.items():
  if not f.get('componente_colazione'):continue
  gr=R.RUOLI_COLAZIONE['gruppi'].get(fid);kind='latte'if gr in ('latte','yogurt')else'base'if gr in ('cereali_colazione','fette_biscottate','biscotti_secchi')else'frutta'if gr=='frutta_fresca'else None
  if kind is None or not all(isinstance(f.get(c),(int,float))for c in CAMPI.values()):continue
  mass=F(125 if kind=='latte'else 30 if kind=='base'else 150);ns={k:mass*F(str(f[c]))/100 for k,c in CAMPI.items()}
  d={'id':'componente:'+fid,'name':f.get('name_it')or f['name'],'meal_slot':'colazione','prep_min':0,'paese':'italia','profilo':'neutro','mercati':['it'],'attrezzi':[],'freddo':True,'tecnica':'semplice','occasione':'quotidiano','health_score':8.5,'trasportabile':True,'ruoli_coperti':['latticino'if kind=='latte'else'base_amidacea'if kind=='base'else'frutta'],'_ab_componente':fid,'_ab_gruppo_colazione':gr,'_ab_pronto_originale':True}
  yield fid,kind,Ricetta(d,({'food_id':fid,'grams':float(mass)},),mass,ns['kcal']/mass,True,None,None,ns,())

class ModelloAB(Settimana):
 fasce_di_tabella=True # Limiti di ogni pasto da regole_pasti, anche nelle settimane complete.
 def __init__(self,cat,p,seme,target=None,diagnostica=False,step=0,*,concesse=None,preferenze=True):
  p=normalizza(p)
  self.concesse=concessioni_attive(p,step) if concesse is None else concesse
  if 'calendario' in p and da_profilo(p).parziale:
   self.concesse=self.concesse.intersection(concessioni_attive(p,step))
  self.step=step;self.componenti=[];self.colazione_catalogo={};self.limite_colazioni=R.VARIETA_SETTIMANALE;self.originali_pronti={r.riga['id']:r.pronto for r in cat.ricette};self.copertura=cat.fotografia.get('origine_offline',{}).get('copertura_micronutrienti',{})
  self._porzioni_pasto={};self._stagione_frutta={}
  self.ricette_componenti={};self.termini_ab={};self._ab_coefficients={};self.mese=int(p.get('inizio_settimana',datetime.date.today().isoformat())[5:7]);self.preferenze_ab=[]
  scarto=scarto_quota_minima(step);self.quote_perse=p.get('_quote_perse') or {}
  quote_limiti=None
  if scarto or self.quote_perse:
   limiti,_,_,_=assetto(p)
   quote_limiti={gr:(max(0,lo-max(scarto,self.quote_perse.get(gr,0))),hi)for gr,(lo,hi)in limiti.items()}
  super().__init__(cat,p['kcal'],p,seme,target,diagnostica=diagnostica,quote_limiti=quote_limiti,escludi_non_graditi=step==0,preferenze=preferenze)
  self.aggiungi_ab()
  if preferenze or diagnostica:
   from .abbinamenti import aggiungi as aggiungi_abbinamenti
   aggiungi_abbinamenti(self)
  if not diagnostica and preferenze:
   self.m.minimize(sum(self.objective)+sum(self.preferenze_ab))

 def piatto_in_stagione(self,ricetta,giorno):
  chiave=ricetta.riga['id'],self.mesi_pasti[giorno-1]
  if chiave not in self._stagione_frutta:self._stagione_frutta[chiave]=regole_pasti.in_stagione(self.catalogo,ricetta,chiave[1])
  return self._stagione_frutta[chiave] and super().piatto_in_stagione(ricetta,giorno)

 def adatta_al_pasto(self,ricetta,tipo):
  return self.diagnostica or regole_pasti.limiti_fattore(self,ricetta,tipo) is not None

 def aggiungi(self,g,pasto,r,unico):
  v=super().aggiungi(g,pasto,r,unico)
  if not self.diagnostica:
   minimo,massimo=regole_pasti.limiti_fattore(self,r,regole_pasti.tipo_pasto(pasto))
   self.regola('porzioni',v.fattore>=minimo*v.scelta);self.regola('porzioni',v.fattore<=massimo*v.scelta)
  return v

 def fascia_calorica_pasto(self,pasto):
  minimo,massimo=regole_pasti.limiti_larghi(regole_pasti.tipo_pasto(pasto),self.calendario,self.profilo)
  return minimo+R.MARGINE_KCAL,massimo-R.MARGINE_KCAL

 def pasti_con_fascia_calorica(self,g):
  return () # Ci pensa regole_pasti.aggiungi, che conosce anche il numero di spuntini.

 def pasto(self,g,pasto):
  if pasto!='colazione':
   super().pasto(g,pasto)
   if pasto=='spuntino_2'and R.SPUNTINI_MAX==3:super().pasto(g,'spuntino_3')
   return
  if not self.colazione_catalogo:
   self.ammessi=list(self.ammessi)
   self._componenti_disponibili=list(ricette_colazione_componenti(self.catalogo))
   self.solo_ricette=piatto_normale.componenti_riservati(self.profilo)
  m=self.m;vv=[];normal=m.new_bool_var(f'colazione_catalogo_{g}');self.colazione_catalogo[g]=normal;vietati=self.vietati
  for r in self.ammessi:
   if r.riga['meal_slot']!='colazione'or r.riga.get('_ab_componente'):continue
   if not self.piatto_in_stagione(r, g) or not self.adatta_al_pasto(r,'colazione'):continue
   gruppi={self.catalogo.classificazione[i['food_id']]['gruppo'] for i in r.ingredienti}
   if 'pane' in gruppi and not pane_ammesso_a_colazione(r.riga['id']):continue
   v=self.aggiungi(g,pasto,r,None);vv.append(v)
   if self.diagnostica:
    if any(i['food_id']in vietati for i in r.ingredienti):self.regola('scelte_utente',v.scelta==0)
    if not ('it'in(r.riga.get('mercati')or[])and(r.riga['paese']=='italia'or r.riga['paese']in R.GENERICI and r.riga['profilo']=='neutro')):self.regola('solo_italia',v.scelta==0)
  m.add(sum(v.scelta for v in vv)==normal)
  choices={'latte':[],'base':[],'frutta':[]}
  for fid,kind,ricetta in self._componenti_disponibili:
   if not self.diagnostica and (fid in vietati or fid in self.sgraditi_esclusi):continue
   if fid in self.solo_ricette or not self.piatto_in_stagione(ricetta,g) or not self.adatta_al_pasto(ricetta,'colazione'):continue
   rid=ricetta.riga['id']
   if rid not in self.ricette_componenti:
    self.ricette_componenti[rid]=ricetta
    self.ammessi.append(self.ricette_componenti[rid])
   self.gruppi_quote[rid]=None
   v=self.aggiungi(g,pasto,self.ricette_componenti[rid],None);vv.append(v);choices[kind].append(v.scelta);self.componenti.append(v)
   if self.diagnostica and (fid in vietati or fid in self.sgraditi_esclusi):self.regola('scelte_utente',v.scelta==0)
  for xs in choices.values():m.add(sum(xs)==1-normal)
  self.pasti[g,pasto]=vv
  self.regola('tempo',sum(v.ricetta.riga['prep_min']*v.scelta for v in vv)<=15)
  self.regola('olio',lin([t for v in vv for t in v.olio])<=R.OLIO_PASTO*R.SCALA_OLIO)

 def quantita(self,v,field):
  key=(v.ricetta.riga['id'],field)
  if key not in self._ab_coefficients:
   S=R.SCALA_NUTRIENTI;base=0;oil=Counter()
   for i in v.ricetta.ingredienti:
    f=self.catalogo.foods[i['food_id']]
    value=(100 if frutta_verdura(f,self.catalogo.classificazione[f['id']]['gruppo'])else 0)if field=='frutta_verdura_g'else f.get(field)
    if value is None:continue # Minimo noto,mai un valore inventato perNULL.
    if i['food_id']in v.oli:oil[i['food_id']]+=round(F(str(value))*S/(100*R.SCALA_OLIO))
    else:base+=round(F(str(i['grams']))*F(str(value))*S/(100*R.FATTORE_SCALA))
   self._ab_coefficients[key]=(base,dict(oil))
  base,oil=self._ab_coefficients[key]
  # Si sommano gli stessi coefficienti già arrotondati per ingrediente.
  # Solo i numeri sono riusati:le variabili restano quelle del giorno/pasto.
  return ([(v.fattore,base)]if base else[])+[(v.oli[fid],c)for fid,c in oil.items()if c]

 def aggiungi_ab(self):
  from .sicurezza_alimenti_ab import aggiungi as sicurezza_alimenti
  sicurezza_alimenti(self)
  if R.FRUTTA_FRESCA_PASTO is not None:
   aggiungi_tetto_frutta(self)
  from .cibo_vero import aggiungi as cibo_vero
  cibo_vero(self)
  regole_pasti.aggiungi(self)
  from .disponibilita_ab import aggiungi as disponibilita
  self.capacita_pronti_ab=disponibilita(self)
  from .varieta_colazioni import aggiungi as varieta_colazioni
  # Due rappresentazioni equivalenti:codici nei modelli piccoli,tagli validi
  # dopo la soluzione nei modelli grandi. Nessun candidato è escluso.
  self.varieta_colazioni_metodo='codice'if self.diagnostica or len(self.m.proto.variables)<=20000 or self.profilo['kcal']>=2500 else'tagli_validi'
  if self.varieta_colazioni_metodo=='codice':varieta_colazioni(self)
  from .blocchi_ab import aggiungi as blocchi_utente
  blocchi_utente(self)
  from .storico_ab import aggiungi as preferenze_storico
  preferenze_storico(self)
  S=R.SCALA_NUTRIENTI;p=self.profilo;opts=set(p.get('attrezzi',[]));ar=target_micro(p);pri=target_micro(p,True);week={k:[]for k in MICRO};processati=[]
  for (g,pasto),vv in self.pasti.items():
   minutes=[];processed=[];main=pasto in ('pranzo','cena')
   for v in vv:
    d=v.ricetta.riga
    if not isinstance(d.get('health_score'),(int,float))or d['health_score']<6:self.regola('voto_salute',v.scelta==0)
    if d.get('occasione')=='occasionale':self.regola('piatti_occasionali',v.scelta==0)
    if g<=5 and d.get('tecnica','semplice')!='semplice':self.regola('tecnica_feriali',v.scelta==0)
    if not isinstance(d.get('attrezzi'),list)or not set(d['attrezzi'])<=opts:self.regola('attrezzi',v.scelta==0)
    if any(self.catalogo.foods[i['food_id']].get('free_sugar_g_100g')is None for i in v.ricetta.ingredienti):self.regola('zuccheri_liberi',v.scelta==0)
    mins=0 if d.get('_ab_pronto_originale')or g not in self.cucina and not v.ricetta.pronto else d['prep_min'];minutes.append(mins*v.scelta)
    if main:
     if any('carne_processata'in self.catalogo.categorie.get(i['food_id'],[])for i in v.ricetta.ingredienti):processed.append(v.scelta)
    recent=set(p.get('principali_recenti',[]))
    if d['id']in recent and d['meal_slot']in ('primo','secondo'):self.preferenze_ab.append(1e10*v.scelta)
   kind='spuntino'if pasto.startswith('spuntino')else pasto
   budget=p.get('tempi_pasti',{}).get(str(g),{}).get(kind,minuti_pasto(kind,g,p))
   self.regola('tempo',sum(minutes)<=budget)
   if processed:
    used=self.m.new_bool_var(f'carni_trasformate_{g}_{pasto}');self.m.add_max_equality(used,processed);processati.append(used)
  self.regola('carni_trasformate',sum(processati)<=1)
  for g in self.giorni_attivi:
   vs=[v for v in self.voci if v.giorno==g];kcal=lin([t for v in vs for t in v.nutrienti['kcal']]);fibra=lin([t for v in vs for t in v.nutrienti['fibra_g']])
   if self.giorno_intero(g):
    quota=self.quote_giorni[g]
    self.regola('fibra',fibra>=round((25*quota+float(R.MARGINE_G))*S))
    self.regola('frutta_verdura',lin([t for v in vs for t in self.quantita(v,'frutta_verdura_g')])>=round((400*quota+float(R.MARGINE_G))*S))
   self.regola('zuccheri_liberi',40*lin([t for v in vs for t in self.quantita(v,'free_sugar_g_100g')])<=kcal-round(.05*S))
   for field in MICRO:week[field]+=[t for v in vs for t in self.quantita(v,field)]
   tutti=self.calendario.scelta=='tutti'
   if not tutti and not spuntini_pasti_scelti(p,self.calendario):continue
   spuntini=sum(v.scelta for v in vs if v.pasto.startswith('spuntino_'))
   if R.SPUNTINI_MIN:self.regola('spuntini',spuntini>=R.SPUNTINI_MIN)
   if tutti:
    richiesti=2 if spuntini_da_correggere(p) else p.get('numero_spuntini')
    if richiesti is not None:self.regola('scelte_utente',spuntini==richiesti)
  self.vincolo_ar_calcio = None
  if not self.D:return
  D = self.D if self.parziale else 7
  if self.parziale:
   fibra = lin([t for v in self.voci for t in v.nutrienti['fibra_g']])
   vegetali = lin([t for v in self.voci for t in self.quantita(v,'frutta_verdura_g')])
   self.regola('fibra', fibra >= round((25*D+R.MARGINE_G)*S))
   self.regola('frutta_verdura', vegetali >= round((400*D+R.MARGINE_G)*S))
  for field,tt in week.items():
   if self.copertura.get(field,{}).get('stato')=='obbligatorio':
    vincolo = self.regola('micronutriente_'+field,lin(tt)>=round((ar[field]*D+.01)*S))
    if field == 'calcium_mg_100g':
     self.vincolo_ar_calcio = vincolo.index
   if not self.diagnostica:
    bound=max(round(pri[field]*D*S),sum(abs(c)*list(v.proto.domain)[-1]for v,c in tt))
    deficit=self.m.new_int_var(0,bound,'deficit_'+field);self.m.add(deficit>=round(pri[field]*D*S)-lin(tt));self.preferenze_ab.append((1e7/S)*deficit)
  if not self.diagnostica:
   for field,goal in AI.items():
    tt=[t for v in self.voci for t in self.quantita(v,field)];d=self.m.new_int_var(0,round(goal*D*S),'AI_'+field)
    self.m.add(d>=round(goal*D*S)-lin(tt));self.preferenze_ab.append((2e6/S)*d)
   for g in self.giorni_attivi:
    vs=[v for v in self.voci if v.giorno==g];sugar=lin([t for v in vs for t in self.quantita(v,'free_sugar_g_100g')]);energy=lin([t for v in vs for t in v.nutrienti['kcal']])
    bound=max(1,sum(abs(c)*list(q.proto.domain)[-1]for v in vs for q,c in self.quantita(v,'free_sugar_g_100g'))*80)
    d=self.m.new_int_var(0,bound,'zuccheri5_'+str(g));self.m.add(d>=80*sugar-energy);self.preferenze_ab.append((1e5/S)*d)
   stagione_path=Path(__file__).parents[1]/'dati/stagionalita-AB.json';season=json.loads(stagione_path.read_text())if stagione_path.exists()else{}
   for v in self.voci:
    grams=0;integral=0
    for i in v.ricetta.ingredienti:
     f=self.catalogo.foods[i['food_id']];gr=self.catalogo.classificazione[f['id']]['gruppo'];name=f.get('name_it')or f['name']
     if gr in ('pasta_riso','pane','farine_cereali','cereali_colazione','fette_biscottate','biscotti_secchi'):
      portion=50 if gr=='pane'else 30 if gr in ('cereali_colazione','fette_biscottate','biscotti_secchi')else 240 if f.get('stato')=='cotto'else 80
      g=F(str(i['grams']))/portion;grams+=g
      if re.search(r'integral|avena|whole|farro|orzo|saraceno',name,re.I)and not re.search(r'perlat',name,re.I):integral+=g
     if f['id']in season and self.mese not in season[f['id']]:self.preferenze_ab.append((100*float(i['grams'])/1000)*v.fattore)
    # Penalità sulla quota non integrale:non impone eliminazioni di cereali.
    if grams:self.preferenze_ab.append(float((grams-2*integral)*F(300,1000))*v.fattore)

 def risolvi_ab(self,deadline,*,seme_solver=None,hint_integrale=None,salta_ricerche=False):
  self.m.clear_hints() # Un nuovo taglio non deve duplicare gli indici del punto precedente.
  remaining=deadline-time.monotonic()
  if remaining<=.05:return None,cp_model.UNKNOWN,None
  checked=None
  solver=solve_scadenza.nuovo_solver();solver.parameters.num_workers=getattr(self,'num_workers_ricerca',R.WORKERS_RICERCA_PRINCIPALE)
  solver.parameters.random_seed=(self.seme if seme_solver is None else seme_solver)%2147483648
  solver.parameters.interleave_search=True;solver.parameters.share_binary_clauses=False  # deterministico indipendentemente da num_workers, sat_parameters.proto; disattiva la condivisione clausole non necessaria con la ricerca interallacciata e non garantita deterministica dallo stesso commento.
  solver.parameters.log_to_stdout=False;solver.parameters.cp_model_probing_level=0;solver.parameters.symmetry_level=0
  if hint_integrale is not None:
   # Sul proto integrale suggerisci le decisioni senza fissarle.
   try:
    for index,value in hint_integrale.items():
     self.m.add_hint(self.m.get_int_var_from_proto_index(index),value)
    solver.parameters.repair_hint=False
    solver.parameters.hint_conflict_limit=0 if len(hint_integrale)==len(self.m.proto.variables) else 10000
    remaining=deadline-time.monotonic()
    if remaining<=.05:return None,cp_model.UNKNOWN,None
    solver.parameters.max_time_in_seconds=remaining
    # Con interleave_search, stop_after_first_solution può interrompere
    # il postsolve di un hint completo in OR-Tools 9.15. Senza obiettivo,
    # CP-SAT termina alla prima soluzione sincronizzata.
    with nullcontext() if hasattr(self,'budget') else sola_fattibilita(self.m):
     checked=solver,solver.solve(self.m)
   finally:
    self.m.clear_hints()
  elif not self.diagnostica and not(self.capacita_pronti_ab or{}).get('contraddizione'):
   # Il punto iniziale è solo un suggerimento,mai una prova di impossibilità.
   hint=getattr(self,'hint_correzione_colazioni',None);origine='riparazione'if hint is not None else'aritmetico'
   if not hasattr(self,'proiezione_ab'):self.proiezione_ab=None
   def suggerisci_proiezione():
    if deadline-time.monotonic()<3:return None
    from .rilassamento_conflitti import modello as proiezione
    pm,idx=proiezione(self)
    from .colazioni_proiezione_ab import aggiungi as colazioni_proiezione
    colazioni_proiezione(self,pm,idx)
    from .preferenze_hint_ab import applica as preferenze_hint
    # Gli esiti passati non bastano ad accenderle nei modelli grandi: la ricerca restava inconclusa (P06 con un «cucinato»).
    # Lì contano nella riparazione del punto e nell'obiettivo; il divieto dopo due rifiuti è un vincolo.
    if (len(self.m.proto.variables)<=20000 and self.profilo['kcal']<=2800)or self.profilo.get('principali_recenti'):preferenze_hint(self,pm,idx)
    remaining=deadline-time.monotonic()
    if remaining<=0:return None
    ps=solve_scadenza.nuovo_solver();ps.parameters.num_search_workers=1;ps.parameters.random_seed=self.seme%2147483648
    ps.parameters.max_time_in_seconds=min(3,max(.01,remaining-2));ps.parameters.max_deterministic_time=2;ps.parameters.cp_model_probing_level=0;ps.parameters.symmetry_level=0
    pst=ps.solve(pm);self.proiezione_ab={'status':ps.status_name(pst),'tempo_deterministico':round(ps.deterministic_time,3),'variabili':len(pm.proto.variables)}
    if pst in (cp_model.FEASIBLE,cp_model.OPTIMAL):return {v.scelta.index:ps.value(idx[v.scelta.index])for v in self.voci}
    return None # Non autorizza concessioni o impossibilità.
   if hint is None and (self.parziale or len(self.m.proto.variables)<=20000 or self.profilo['kcal']>=2500) and deadline-time.monotonic()>5:
    hint=suggerisci_proiezione()
    if hint is not None:origine='proiezione'
   try:
    if hint is None and not self.parziale:
     from .punto_iniziale_ab import prepara
     hint=prepara(self)
     if hint is None:
      hint=suggerisci_proiezione()
      if hint is not None:origine='proiezione'
    if hint:
     hint.update(self.hint_blocchi)
     # Gli ausiliari nuovi restano liberi. Il vecchio suggerimento tratta
     # la colazione come una scelta sola;la proiezione conosce i componenti.
     keep={var.index for v in self.voci if origine!='aritmetico'or v.pasto!='colazione'for var in ([v.scelta]if origine=='proiezione'else[v.scelta,v.fattore,*v.oli.values()])}
     keep.update(self.hint_blocchi)
     for i,value in hint.items():
      if i in keep:self.m.add_hint(self.m.get_int_var_from_proto_index(i),value)
     solver.parameters.repair_hint=False;solver.parameters.hint_conflict_limit=10000
     if origine=='proiezione':
      from .punto_verificato_ab import verifica as verifica_punto
      checked,trace=verifica_punto(self,{i:value for i,value in hint.items()if i in keep},deadline)
      self.proiezione_ab['verifica_punto']=trace
     if checked is None and not salta_ricerche:
      from .ripara_punto_ab import cerca as ripara_punto
      checked,self.riparazione_ab=ripara_punto(self,{i:value for i,value in hint.items()if i in keep},deadline)
   except (KeyError,ValueError,IndexError):self.m.clear_hints()
   solver.parameters.stop_after_first_solution=True
  if checked is None and salta_ricerche:return None,cp_model.UNKNOWN,None # Interruttore: nessuna ricerca lunga, resta solo il suggerimento.
  if checked is None:
   remaining=deadline-time.monotonic()
   if remaining<=0:return None,cp_model.UNKNOWN,None
   solver.parameters.max_time_in_seconds=max(.01,remaining)
   status=solver.solve(self.m)
  else:solver,status=checked
  if status==cp_model.MODEL_INVALID:raise ValueError('ModelloA-B non valido:'+solver.solution_info())
  if status not in (cp_model.FEASIBLE,cp_model.OPTIMAL):return None,status,solver
  return scelte_risolte(self,solver),status,solver

def scelte_risolte(w,solver):
 days=[[]for _ in range(7)]
 for v in w.voci:
  if solver.boolean_value(v.scelta):days[v.giorno-1].append((v.pasto,v.ricetta,F(solver.value(v.fattore),R.FATTORE_SCALA),{fid:F(solver.value(o),R.SCALA_OLIO)for fid,o in v.oli.items()},v.giorno not in w.cucina and not v.ricetta.pronto))
 return days

def metadati_nutrizionali(out,cat,p):
 total=Counter();unknown=Counter();mass=0;fields=[*MICRO,*AI]
 for day in out['giorni']:
  for meal in day['pasti']:
   components=[d for d in meal['piatti']if d['dish_id'].startswith('componente:')]
   if components:
    ingredients=[i for d in components for i in d['ingredienti']];rid='colazione_composta:'+hashlib.sha256('|'.join(sorted(i['food_id']for i in ingredients)).encode()).hexdigest()[:20]
    merged={'dish_id':rid,'nome':'Colazione componibile','slot':'colazione','porzione_g':sum(i['grammi']for i in ingredients),'minuti':0,'componente_pronto':True,'avanzo':False,'paese':'italia','profilo':'neutro','generico':False,'ruoli_coperti':['latticino','base_amidacea','frutta'],'gruppo_proteico':None,'componenti_colazione':[i['food_id']for i in ingredients],'ingredienti':ingredients,'totali':{k:sum(d['totali'][k]for d in components)for k in CAMPI}}
    meal['piatti']=[merged]
   allcold=True;minutes=0
   for dish in meal['piatti']:
    src=next((r.riga for r in cat.ricette if r.riga['id']==dish['dish_id']),None)
    if src:
     dish['minuti']=0 if dish['avanzo']or src.get('_ab_pronto_originale')else src['prep_min'];allcold=allcold and bool(src.get('freddo'));minutes+=dish['minuti']
    for i in dish['ingredienti']:
     mass+=i['grammi'];f=cat.foods[i['food_id']]
     for field in fields:
      if f.get(field)is None:unknown[field]+=i['grammi']
      else:total[field]+=i['grammi']*f[field]/100
   has_starch=any('base_amidacea'in d.get('ruoli_coperti',[])for d in meal['piatti'])
   if meal['tipo']in ('pranzo','cena')and allcold and minutes<=10 and has_starch:meal['modello']='freddo_veloce'
 if not mass:
  out['micronutrienti']=[];out['avvisi']=[]
  return out
 D = out.get('copertura', {}).get('D', 7)
 out['micronutrienti']=[{'campo':f,'media_minima_nota':total[f]/7,'percentuale_grammi_non_verificabili':100*unknown[f]/mass}for f in fields]
 out['avvisi']=[dict(AVVISO_SPUNTINI)] if spuntini_da_correggere(p) else []
 if senza_spuntini(p) and spuntini_pasti_scelti(p,da_profilo(p)) and any(
  pasto['tipo']=='spuntino' for giorno in out['giorni'] for pasto in giorno['pasti']
 ):
  out['avvisi'].append(dict(AVVISO_SPUNTINO_AGGIUNTO))
 coverage=cat.fotografia.get('origine_offline',{}).get('copertura_micronutrienti',{})
 for f in fields:
  if unknown[f]>0 or f in MICRO and coverage.get(f,{}).get('stato')!='obbligatorio'or f in AI and total[f]/D<AI[f]:
   out['avvisi'].append({'campo':f,'frase':('Dato non verificabile per una parte degli ingredienti;il totale noto è un minimo prudente.'if unknown[f]else'Obiettivo nutrizionale non raggiunto o solo misurato.')+(' La vitaminaD dipende anche dalla sintesi cutanea.'if f=='vitamin_d_ug_100g'else' Lo iodio dipende anche dal sale iodato.'if f=='iodine_ug_100g'else'')})
 if p['dieta']=='vegano':out['avvisi']+=['scegli bevande arricchite in calcio','Per la vitaminaB12 serve un percorso di integrazione B12 appropriato.']
 return out
