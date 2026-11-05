from types import SimpleNamespace as NS
from ortools.sat.python import cp_model
from quadrio_gen.preferenze_hint_ab import applica,peso

def test_preferenza_recente_non_elimina_alternative_ne_cambia_vincoli():
 m=cp_model.CpModel();xs=[m.new_bool_var('s'+str(i))for i in range(3)];m.add(sum(xs)==1)
 voci=[NS(pasto='pranzo',ricetta=NS(riga={'id':str(i),'meal_slot':'secondo','ruoli_coperti':['proteina_principale']},ingredienti=({'food_id':'f','grams':100},)),scelta=x)for i,x in enumerate(xs)]
 w=NS(voci=voci,seme=101,profilo={'principali_recenti':['0']},sgraditi=set(),gruppi_quote={str(i):'legumi'for i in range(3)},gruppi_non_graditi=set())
 before=tuple(str(c)for c in m.proto.constraints);applica(w,m,{x.index:x for x in xs});assert tuple(str(c)for c in m.proto.constraints)==before
 s=cp_model.CpSolver();assert s.solve(m)==cp_model.OPTIMAL;assert s.value(xs[0])==0
 for i in range(3):
  c=m.clone();c.add(c.get_bool_var_from_proto_index(xs[i].index)==1);assert s.solve(c)in(cp_model.OPTIMAL,cp_model.FEASIBLE)
 assert peso(101,'x')==peso(101,'x')and peso(101,'x')!=peso(202,'x')
