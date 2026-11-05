from ortools.sat.python import cp_model
from quadrio_gen.varieta_colazioni import limita

def solve(values,cap):
 m=cp_model.CpModel();codes={i+1:m.new_int_var(v,v,'c'+str(i))for i,v in enumerate(values)}
 limita(m,codes,cap,lambda _,expr:m.add(expr));s=cp_model.CpSolver();s.parameters.num_search_workers=1
 return s.solve(m)

def test_due_colazioni_uguali_ammesse_tre_vietate_anche_con_quantita_diverse():
 assert solve([123,123,456,-4,-5,-6,-7],2)==cp_model.OPTIMAL
 assert solve([123,123,123,-4,-5,-6,-7],2)==cp_model.INFEASIBLE

def test_allentamento_a_tre_e_colazioni_da_catalogo_indipendenti():
 assert solve([123,123,123,-4,-5,-6,-7],3)==cp_model.OPTIMAL
 assert solve([123,123,123,123,-5,-6,-7],3)==cp_model.INFEASIBLE
 assert solve([-1,-2,-3,-4,-5,-6,-7],2)==cp_model.OPTIMAL
