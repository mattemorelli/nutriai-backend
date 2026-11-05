from types import SimpleNamespace
from ortools.sat.python import cp_model
from quadrio_gen.ab import contesto
from quadrio_gen.olio_minimo import aggiungi

P={'kcal':2400,'eta':30}
def esito(step,olio_g,raw=10,q=1000):
 with contesto(P,step):
  m=cp_model.CpModel();s=m.new_bool_var('s');f=m.new_int_var(0,2000,'q');o=m.new_int_var(0,15000,'olio');m.add(s==1);m.add(f==q);m.add(o==round(olio_g*1000))
  v=SimpleNamespace(ricetta=SimpleNamespace(oli=[{'grams':raw}]),scelta=s,fattore=f,oli={'olio':o});w=SimpleNamespace(m=m,diagnostica=False,regola=lambda _,expr:m.add(expr));aggiungi(w,v,1,'cena','test')
  return cp_model.CpSolver().solve(m)

def test_allentamento_olio_a_tre_grammi_non_conserva_un_secondo_minimo_a_cinque():
 assert esito(0,3)==cp_model.INFEASIBLE
 assert esito(5,3)==cp_model.OPTIMAL
 assert esito(5,2.9)==cp_model.INFEASIBLE

def test_minimo_non_supera_l_olio_proporzionale_della_ricetta():
 assert esito(0,1,raw=2,q=500)==cp_model.OPTIMAL
 assert esito(5,1,raw=2,q=500)==cp_model.OPTIMAL
 assert esito(5,.9,raw=2,q=500)==cp_model.INFEASIBLE
