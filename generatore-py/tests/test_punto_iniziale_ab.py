from types import SimpleNamespace
from fractions import Fraction as F
from ortools.sat.python import cp_model
from quadrio_gen.catalogo import Ricetta
from quadrio_gen.modello import Voce
from quadrio_gen.punto_iniziale_ab import vista_compatibile

def test_vista_filtra_solo_il_suggerimento_e_conta_assemblaggio():
 m=cp_model.CpModel();rows=[]
 for rid,tools,tech,sugar,hi in [('buona',[],'semplice',0,2000),('forno',['forno'],'semplice',0,2000),('complessa',[],'complessa',0,2000),('zucchero_ignoto',[],'semplice',None,2000),('porzione_impossibile',[],'semplice',0,400)]:
  d={'id':rid,'attrezzi':tools,'tecnica':tech,'prep_min':5,'_ab_pronto_originale':False};r=Ricetta(d,({'food_id':rid,'grams':100},),F(100),F(1),True,None,None,{},())
  rows.append(Voce(1,'cena',r,m.new_bool_var('s'+rid),m.new_int_var(0,hi,'q'+rid),{},{},[],[]))
 foods={v.ricetta.riga['id']:{'free_sugar_g_100g':0 if v.ricetta.riga['id']!='zucchero_ignoto'else None}for v in rows}
 w=SimpleNamespace(m=m,pasti={(1,'cena'):rows},voci=rows,profilo={'cena_min':15,'attrezzi':[]},cucina=set(range(1,8)),catalogo=SimpleNamespace(foods=foods))
 before=str(m.proto);view=vista_compatibile(w)
 assert [v.ricetta.riga['id']for v in view.voci]==['buona']
 assert view.voci[0].ricetta.pronto is False and rows[0].ricetta.pronto is True
 assert len(w.voci)==5 and w.pasti[1,'cena']is rows and str(m.proto)==before
