from types import SimpleNamespace
from ortools.sat.python import cp_model
from quadrio_gen.ab import ModelloAB

def test_cache_rilega_le_variabili_del_giorno_e_non_cambia_i_grammi_noti():
 m=cp_model.CpModel();q1=m.new_int_var(0,2000,'q1');q2=m.new_int_var(0,2000,'q2');o1=m.new_int_var(0,15000,'o1');o2=m.new_int_var(0,15000,'o2')
 foods={'base':{'id':'base','calcium_mg_100g':100},'oil':{'id':'oil','calcium_mg_100g':4}}
 w=SimpleNamespace(_ab_coefficients={},catalogo=SimpleNamespace(foods=foods,classificazione={'base':{'gruppo':'verdura'},'oil':{'gruppo':'olio'}}))
 r=SimpleNamespace(riga={'id':'r'},ingredienti=[{'food_id':'base','grams':100},{'food_id':'oil','grams':10}]);a=SimpleNamespace(ricetta=r,fattore=q1,oli={'oil':o1});b=SimpleNamespace(ricetta=r,fattore=q2,oli={'oil':o2})
 first=ModelloAB.quantita(w,a,'calcium_mg_100g');second=ModelloAB.quantita(w,b,'calcium_mg_100g')
 evaluate=lambda terms,values:sum(c*values[v.index]for v,c in terms)/100_000_000
 assert evaluate(first,{q1.index:1000,o1.index:10000})==100.4
 assert evaluate(second,{q2.index:500,o2.index:5000})==50.2
 assert len(w._ab_coefficients)==1
 assert {v.index for v,c in first}.isdisjoint({v.index for v,c in second})
 assert evaluate(ModelloAB.quantita(w,b,'frutta_verdura_g'),{q2.index:500,o2.index:5000})==50

def test_nutriente_mancante_resta_escluso_dalla_somma_nota():
 m=cp_model.CpModel();q=m.new_int_var(0,2000,'q');w=SimpleNamespace(_ab_coefficients={},catalogo=SimpleNamespace(foods={'x':{'id':'x','iron_mg_100g':None}},classificazione={}))
 v=SimpleNamespace(ricetta=SimpleNamespace(riga={'id':'r'},ingredienti=[{'food_id':'x','grams':100}]),fattore=q,oli={})
 assert ModelloAB.quantita(w,v,'iron_mg_100g')==[]
