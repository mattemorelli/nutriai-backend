from types import SimpleNamespace as NS
from fractions import Fraction as F
from ortools.sat.python import cp_model
from quadrio_gen.alimenti_ab import succo,frutta_verdura
from quadrio_gen.ab import prepara_catalogo,ModelloAB
from quadrio_gen.catalogo import Ricetta
from quadrio_gen.modello import Voce

def test_succo_non_diventa_frutta_fresca_e_pelati_restano_verdura():
 assert succo({'name_it':'Succo melagrana'})and not frutta_verdura({'name_it':'Succo di mela'},'frutta_fresca')
 assert frutta_verdura({'name_it':'Pomodori pelati','name':'Tomatoes,canned,in tomato juice'},'verdura')
 assert frutta_verdura({'name_it':'Mela'},'frutta_fresca')
 assert not frutta_verdura({'name_it':'Patata'},'patate')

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
