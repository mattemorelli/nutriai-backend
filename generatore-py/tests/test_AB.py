import copy
from fractions import Fraction as F
from ortools.sat.python import cp_model
from quadrio_gen import regole as R
from quadrio_gen.ab import contesto,target_micro,ModelloAB,prepara_catalogo
from quadrio_gen.catalogo import Catalogo

P={'id':'test','peso_kg':70,'altezza_cm':175,'sesso':'M','eta':30,'kcal':2400,'dieta':'onnivoro','vincoli':[],'giorni_cucina':[1,2,3,4,5,6,7],'cena_min':40,'pranzo_fuori':False,'attrezzi':[]}

def test_contesto_allenta_solo_le_sette_scelte_interne_e_ripristina_stato():
 old=(R.SALE_GIORNO,R.SATURI_GIORNO,R.PANE_GIORNO,R.SPUNTINI_MAX,R.FOOD_DIETA)
 with contesto(P,7):
  assert R.SALE_GIORNO==5 and R.SATURI_GIORNO==F(1,10)
  assert R.TOLLERANZA_GIORNO==F(1,10) and R.AVANZO_GIORNI==2
  assert R.SPUNTINI_MAX==2 #2400kcal non autorizza il terzo.
  assert R.VARIETA_SETTIMANALE==3 and R.COMPLETI_MAX==3 and R.OLIO_MINIMO_G==3
  assert R.TOLLERANZA_MEDIA==F(5,100) and R.OLIO_PASTO==15 and R.OLIO_GIORNO==37
 assert (R.SALE_GIORNO,R.SATURI_GIORNO,R.PANE_GIORNO,R.SPUNTINI_MAX,R.FOOD_DIETA)==old
 with contesto({**P,'kcal':2801,'eta':65},3):assert R.SPUNTINI_MAX==3 and R.PROTEINE_KG==F(11,10)

def test_AR_e_PRI_per_sesso_eta_e_dieta():
 assert target_micro({**P,'sesso':'F','eta':24,'dieta':'vegano'})=={'calcium_mg_100g':860,'iron_mg_100g':7,'zinc_mg_100g':8.9,'folate_ug_dfe_100g':250}
 assert target_micro({**P,'sesso':'F','eta':50},True)['iron_mg_100g']==11
 assert target_micro({**P,'dieta':'vegano'},True)['zinc_mg_100g']==14

def piccolo():
 foods=[{'id':'x','name':'x','name_it':'x','stato':'cotto','kcal_100g':200,'protein_100g':10,'sat_fat_100g':0,'salt_100g':0,'fibre_100g':5,'free_sugar_g_100g':0,'componente_colazione':False}]
 ds=[];ii=[]
 for slot in ['colazione','secondo','contorno','spuntino']:
  rid='r_'+slot;ds.append({'id':rid,'name':rid,'meal_slot':slot,'prep_min':5,'paese':'italia','profilo':'neutro','mercati':['it'],'health_score':5,'occasione':'quotidiano','tecnica':'semplice','attrezzi':[],'freddo':True,'trasportabile':True,'ruoli_coperti':['proteina_principale','base_amidacea','verdura']if slot=='secondo'else['verdura']if slot=='contorno'else[]});ii.append({'dish_id':rid,'food_id':'x','grams':100})
 foto={'tabelle':{k:{'righe':v}for k,v in {'foods':foods,'dishes':ds,'dish_ingredients':ii,'categorie_alimenti':[]}.items()}}
 return prepara_catalogo(Catalogo(foto,{'x':{'gruppo':'legumi','gruppo_regex':'legumi'}}))

def test_voto_salute_assumption_reale_non_filtro_euristico():
 cat=piccolo()
 with contesto(P,7):
  w=ModelloAB(cat,P,101,80,True,7)
  def solve(active):
   w.m.clear_assumptions();w.m.add_assumptions([v if k in active else v.Not()for k,v in w.assunzioni.items()]);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=3;return s.solve(w.m)
  assert solve({'voto_salute'})==cp_model.INFEASIBLE
  assert solve(set())in (cp_model.FEASIBLE,cp_model.OPTIMAL)

def test_catalogo_freddo_non_muta_la_fotografia_o_la_lista_originale():
 cat=piccolo();count=len(cat.ricette);before=copy.deepcopy(cat.fotografia)
 with contesto(P,0):ModelloAB(cat,P,202,80,True,0)
 assert len(cat.ricette)==count and cat.fotografia==before


def test_ricerca_inconclusa_non_si_presenta_come_impossibile():
 from quadrio_gen.servizio_ab import vuoto
 request={'seme':101,'protein_g_min':80}
 out=vuoto(request,'UNKNOWN',[],0,20000,'Ricerca inconclusa.')
 assert out['stato_ricerca']=='ricerca_inconclusa' and out['ricerca_esaurita'] is False
 assert out['motivo']['minimo_dimostrato'] is False
 assert out['concessioni']==[]
 proofs=[{'passo':i,'status':'INFEASIBLE','minimo_dimostrato':True,'nucleo':['test'],'spiegazione':['test']}for i in range(8)]
 assert vuoto(request,'INFEASIBLE',proofs,7,24000,'')['esito']=='impossibile'
 assert vuoto(request,'INFEASIBLE',proofs[-1:],7,24000,'')['stato_ricerca']=='ricerca_inconclusa'
 proofs[0]['minimo_dimostrato']=False
 assert vuoto(request,'INFEASIBLE',proofs,7,24000,'')['stato_ricerca']=='ricerca_inconclusa'


def test_nuova_ricerca_non_duplica_gli_indici_dei_suggerimenti():
 from types import SimpleNamespace
 import time
 m=cp_model.CpModel();x=m.new_bool_var('x');m.add(x==1);m.add_hint(x,0);m.add_hint(x,0)
 w=SimpleNamespace(m=m,seme=101,diagnostica=True,voci=[])
 days,status,solver=ModelloAB.risolvi_ab(w,time.monotonic()+2)
 assert status==cp_model.OPTIMAL and days==[[]for _ in range(7)]
 assert solver.value(x)==1
