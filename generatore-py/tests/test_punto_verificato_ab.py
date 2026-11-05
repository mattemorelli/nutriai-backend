import time
from types import SimpleNamespace as NS
from ortools.sat.python import cp_model
from quadrio_gen.punto_verificato_ab import verifica

def test_punto_non_valido_non_dimostra_impossibilita_del_modello():
    m=cp_model.CpModel();x=m.new_bool_var('x');y=m.new_bool_var('y');m.add(x+y==1)
    before=str(m.proto)
    out,trace=verifica(NS(m=m,seme=101),{x.index:1,y.index:1},time.monotonic()+2)
    assert out is None and trace['status']=='INFEASIBLE'and str(m.proto)==before
    s=cp_model.CpSolver();assert s.solve(m)==cp_model.OPTIMAL

def test_punto_verificato_e_parte_non_suggerita_restano_soggetti_a_tutti_i_vincoli():
    m=cp_model.CpModel();x=m.new_bool_var('x');y=m.new_int_var(0,10,'y');m.add(y==3*x+2)
    out,trace=verifica(NS(m=m,seme=202),{x.index:1},time.monotonic()+2)
    assert out is not None and trace['punto_fissato_soltanto']
    solver,status=out;assert solver.value(x)==1 and solver.value(y)==5
