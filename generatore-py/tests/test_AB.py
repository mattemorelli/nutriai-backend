import copy
import pytest
from fractions import Fraction as F
from ortools.sat.python import cp_model
from quadrio_gen import regole as R
from quadrio_gen.ab import PASSO_C,ULTIMO_PASSO,spuntini_da_correggere,concessioni_attive,contesto,target_micro,ModelloAB,prepara_catalogo
from quadrio_gen.catalogo import Catalogo

P={'id':'test','peso_kg':70,'altezza_cm':175,'sesso':'M','eta':30,'kcal':2400,'dieta':'onnivoro','vincoli':[],'giorni_cucina':[1,2,3,4,5,6,7],'cena_min':40,'pranzo_fuori':False,'attrezzi':[]}

def test_contesto_applica_le_concessioni_e_ripristina_lo_stato():
 old=(R.SALE_GIORNO,R.SATURI_GIORNO,R.PANE_GIORNO,R.SPUNTINI_MAX,R.FOOD_DIETA)
 with contesto(P,ULTIMO_PASSO):
  assert R.SALE_GIORNO==5 and R.SATURI_GIORNO==F(1,10)
  assert R.TOLLERANZA_GIORNO==F(1,10) and R.AVANZO_GIORNI==2 and R.AMIDO_PORTATE_MAX==1
  assert R.SPUNTINI_MAX==2 #2400kcal non autorizza il terzo.
  assert R.VARIETA_SETTIMANALE==3 and R.COMPLETI_MAX==3 and R.OLIO_MINIMO_G==3
  assert R.TOLLERANZA_MEDIA==F(5,100) and R.OLIO_PASTO==15 and R.OLIO_GIORNO==37
 assert (R.SALE_GIORNO,R.SATURI_GIORNO,R.PANE_GIORNO,R.SPUNTINI_MAX,R.FOOD_DIETA)==old
 with contesto({**P,'eta':65},0):assert R.PROTEINE_KG==F(11,10)

@pytest.mark.parametrize('kcal,scelti,massimo',[(3199,None,2),(3200,None,3),(3200,2,2),(3200,3,3),(5000,0,2)])
def test_terzo_spuntino_soglia_e_scelta_utente(kcal,scelti,massimo):
 p={**P,'kcal':kcal,'numero_spuntini':scelti}
 with contesto(p,ULTIMO_PASSO):
  assert R.SPUNTINI_MAX==massimo
 concesse=concessioni_attive(p,PASSO_C) & {'spuntini'}
 assert concesse==({'spuntini'} if massimo==3 else set())
 with contesto(p,0,concesse=concesse):
  assert R.SPUNTINI_MAX==massimo and R.TOLLERANZA_MEDIA==F(3,100) and R.OLIO_MINIMO_G==5

@pytest.mark.parametrize('kcal,scelti,massimo', [(3200,3,3), (3199,3,2), (3200,None,2)])
def test_terzo_spuntino_nei_gradini_a_e_b(kcal,scelti,massimo):
 p={**P,'kcal':kcal,'numero_spuntini':scelti}
 for step in (0,2):
  assert 'spuntini' not in concessioni_attive(p,step)
  with contesto(p,step):
   assert R.SPUNTINI_MAX==massimo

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


@pytest.mark.parametrize('step', (0, 2))
@pytest.mark.parametrize('kcal, scelti, terzo', [(3200, 3, True), (3199, 3, False), (3200, None, False)])
def test_modello_ab_costruisce_il_terzo_spuntino_solo_se_ammesso(step, kcal, scelti, terzo):
 p = {**P, 'kcal': kcal, 'numero_spuntini': scelti}
 with contesto(p, step):
  modello = ModelloAB(piccolo(), p, 101, 80, False, step)
 assert {g for g, pasto in modello.pasti if pasto == 'spuntino_3'} == (set(range(1, 8)) if terzo else set())

def test_voto_salute_assumption_reale_non_filtro_euristico():
 cat=piccolo()
 with contesto(P,ULTIMO_PASSO):
  w=ModelloAB(cat,P,101,80,True,ULTIMO_PASSO)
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
 proofs=[{'passo':i,'status':'INFEASIBLE','minimo_dimostrato':True,'nucleo':['test'],'spiegazione':['test']}for i in range(PASSO_C+1)]
 assert vuoto(request,'INFEASIBLE',proofs,PASSO_C,24000,'')['esito']=='impossibile'
 assert vuoto(request,'INFEASIBLE',proofs[-1:],PASSO_C,24000,'')['stato_ricerca']=='ricerca_inconclusa'
 proofs[0]['minimo_dimostrato']=False
 assert vuoto(request,'INFEASIBLE',proofs,PASSO_C,24000,'')['stato_ricerca']=='ricerca_inconclusa'


def test_nuova_ricerca_non_duplica_gli_indici_dei_suggerimenti():
 from types import SimpleNamespace
 import time
 m=cp_model.CpModel();x=m.new_bool_var('x');m.add(x==1);m.add_hint(x,0);m.add_hint(x,0)
 w=SimpleNamespace(m=m,seme=101,diagnostica=True,voci=[])
 days,status,solver=ModelloAB.risolvi_ab(w,time.monotonic()+2)
 assert status==cp_model.OPTIMAL and days==[[]for _ in range(7)]
 assert solver.value(x)==1


def test_limite_energetico_conta_solo_due_spuntini():
 from types import SimpleNamespace
 from quadrio_gen.energia_disponibile import limite_due_spuntini,serve_terzo_spuntino
 m=cp_model.CpModel();q=m.new_int_var(0,1,'q')
 def voce(kcal):
  return SimpleNamespace(fattore=q,nutrienti={'kcal':[(q,kcal*R.SCALA_NUTRIENTI)]},
                         ricetta=SimpleNamespace(riga={}))
 pasti={(g,p):[voce(kcal)] for g in range(1,8) for p,kcal in
        [('colazione',1950),('spuntino_1',450),('spuntino_2',450),('spuntino_3',450)]}
 w=SimpleNamespace(kcal=3200,pasti=pasti)
 giorni,settimana=limite_due_spuntini(w)
 assert set(giorni.values())=={2850*R.SCALA_NUTRIENTI}
 assert settimana==7*2850*R.SCALA_NUTRIENTI
 assert serve_terzo_spuntino(w)
 w.kcal=2800
 assert not serve_terzo_spuntino(w)


@pytest.mark.parametrize('kcal,pasta,riso_unico,pane,patate,pesce,spuntini',[
 (3299,100,110,60,250,180,0),(3300,130,145,80,330,225,2),
 (3999,130,145,80,330,225,2),(4000,150,160,90,375,225,2),
])
def test_porzione_e_spuntini_ai_confini(kcal,pasta,riso_unico,pane,patate,pesce,spuntini):
 p={**P,'kcal':kcal,'numero_spuntini':1}
 with contesto(p,ULTIMO_PASSO):
  assert R.tetto_porzione('pasta_riso',{'name_it':'Pasta integrale'})==pasta
  assert R.tetto_porzione('pasta_riso',{'name_it':'Riso bianco'},True)==riso_unico
  assert R.tetto_porzione('pasta_riso',{'name_it':'Polenta'},True)==110
  assert R.tetto_porzione('farine_cereali',{'name_it':'Polenta taragna'})==80
  assert R.TETTI['pane']==pane and R.TETTI['patate']==patate and R.TETTI['pesce_fresco']==pesce
  assert R.OLIO_PASTO==15 and R.OLIO_GIORNO==37 and R.TETTI['verdura']==300
  assert R.SPUNTINI_MIN==spuntini and R.SPUNTINI_MAX==2
  assert R.PANE_ACCANTO==(kcal>=3300)
  assert spuntini_da_correggere(p)==(kcal>=3300)
