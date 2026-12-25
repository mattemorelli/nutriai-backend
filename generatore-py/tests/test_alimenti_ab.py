from types import SimpleNamespace as NS
from fractions import Fraction as F
import pytest
from ortools.sat.python import cp_model
from quadrio_gen.alimenti_ab import aggiungi_tetto_frutta,succo,frutta_verdura
from quadrio_gen.ab import contesto,prepara_catalogo,ModelloAB
from quadrio_gen.catalogo import Catalogo,Ricetta
from quadrio_gen.formato import piano
from quadrio_gen.modello import Voce

def test_succo_non_diventa_frutta_fresca_e_pelati_restano_verdura():
 assert succo({'name_it':'Succo melagrana'})and not frutta_verdura({'name_it':'Succo di mela'},'frutta_fresca')
 assert frutta_verdura({'name_it':'Pomodori pelati','name':'Tomatoes,canned,in tomato juice'},'verdura')
 assert frutta_verdura({'name_it':'Mela'},'frutta_fresca')
 assert not frutta_verdura({'name_it':'Patata'},'patate')

def test_avocado_non_conta_nei_400_grammi_come_nel_giudice():
 # Coda 14: N20261224-014/101 e P25/303 bocciati, un giorno a 346-386 g senza l'avocado.
 assert not frutta_verdura({'id':'171705','name_it':'Avocado'},'verdura')

def test_flag_componenti_prudente_non_muta_fotografia():
 foods={'mela':{'name_it':'Mela','componente_colazione':True},'succo':{'name_it':'Succo di mela','componente_colazione':True}}
 cat=NS(foods=foods,ricette=[],fotografia={'immutabile':True});out=prepara_catalogo(cat)
 assert out.foods['mela']['componente_colazione']is True and out.foods['succo']['componente_colazione']is False
 assert foods['succo']['componente_colazione']is True and out.fotografia is cat.fotografia

def test_coefficiente_fv_da_grammi_di_frutta_intera_non_succo():
 m=cp_model.CpModel();f=m.new_int_var(0,2000,'fattore');food={'id':'x','name_it':'Succo di mela'}
 w=NS(catalogo=NS(foods={'x':food},classificazione={'x':{'gruppo':'frutta_fresca'}}),_ab_coefficients={})
 r=Ricetta({'id':'r'},({'food_id':'x','grams':150},),F(150),F(1),True,None,None,{},())
 v=Voce(1,'colazione',r,m.new_bool_var('s'),f,{},{},[],[])
 assert ModelloAB.quantita(w,v,'frutta_verdura_g')==[]
 w.catalogo.foods['x']['name_it']='Mela';w._ab_coefficients={}
 tt=ModelloAB.quantita(w,v,'frutta_verdura_g');assert len(tt)==1 and tt[0][0].index==f.index and tt[0][1]>0


@pytest.mark.parametrize(('grammi_pera','esito'), [(149.95, cp_model.OPTIMAL), (149.96, cp_model.INFEASIBLE)])
def test_tetto_frutta_somma_le_portate_con_grammi_esatti(grammi_pera, esito):
 m=cp_model.CpModel()
 foods={'mela':{'name_it':'Mela'}, 'pera':{'name_it':'Pera'}, 'succo':{'name_it':'Succo di mela'}}
 classi={fid:{'gruppo':'frutta_fresca'} for fid in foods}
 def voce(fid,grammi):
  return NS(ricetta=NS(riga={'id':fid},ingredienti=[{'food_id':fid,'grams':grammi}]),
            fattore=m.new_int_var(1000,1000,fid))
 pasti={(1,'colazione'):[voce('mela',75.05),voce('pera',grammi_pera),voce('succo',160)],
        (1,'spuntino_1'):[voce('mela',75.05)]}
 w=NS(pasti=pasti,catalogo=NS(foods=foods,classificazione=classi),regola=lambda _,expr:m.add(expr))
 with contesto({'kcal':3401,'eta':30},0):
  aggiungi_tetto_frutta(w)
 assert cp_model.CpSolver().solve(m)==esito


def test_ricontrollo_esatto_rifiuta_due_portate_di_frutta_oltre_la_porzione():
 foods=[{'id':fid,'name_it':fid,'name':fid,'stato':'crudo','kcal_100g':50,
         'protein_100g':1,'sat_fat_100g':0,'salt_100g':0,'fibre_100g':2} for fid in ('mela','pera')]
 dishes=[{'id':f['id'],'name':f['name'],'meal_slot':'colazione','prep_min':0,
          'paese':'italia','profilo':'neutro','mercati':['it']} for f in foods]
 ingredients=[{'dish_id':f['id'],'food_id':f['id'],'grams':113} for f in foods]
 foto={'tabelle':{k:{'righe':righe} for k,righe in {
  'foods':foods,'dishes':dishes,'dish_ingredients':ingredients,'categorie_alimenti':[],
 }.items()}}
 cat=Catalogo(foto,{f['id']:{'gruppo':'frutta_fresca','gruppo_regex':None} for f in foods})
 profilo={'kcal':3401,'eta':30,'dieta':'onnivoro','giorni_cucina':[1]}
 scelte=[[('colazione',r,F(1),{},False) for r in cat.ricette]]
 with contesto(profilo,0),pytest.raises(ValueError,match='frutta fresca pasto'):
  piano(cat,scelte,101,90,False,None,[],profilo,3401)

def test_categoria_legumi_della_farina_di_ceci_protegge_vincoli_assoluti():
 from pathlib import Path
 import json,hashlib,copy
 from quadrio_gen.catalogo import carica
 root=Path(__file__).resolve().parents[2];file=root/'banco/catalogo/2026-11-05-2G-revisione-sale.json';cat=carica(file,hashlib.sha256(file.read_bytes()).hexdigest());cat.categorie={k:list(v)for k,v in cat.categorie.items()};cat.categorie['farina_ceci_it']=[x for x in cat.categorie.get('farina_ceci_it',[])if x!='legumi'];before=copy.deepcopy(cat.fotografia);out=prepara_catalogo(cat)
 for tipo in ['allergia','intolleranza','non_gradito']:
  p={'dieta':'onnivoro','vincoli':[{'tipo':tipo,'categoria':'legumi','severita':'assoluto'}]}
  assert 'farina_ceci_it'in out.vietati(p)
 assert 'farina_ceci_it'not in out.vietati({'dieta':'onnivoro','vincoli':[{'tipo':'non_gradito','categoria':'legumi','severita':'preferibile'}]})
 assert cat.categorie['farina_ceci_it']==[]and cat.fotografia==before
