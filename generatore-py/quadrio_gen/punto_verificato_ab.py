"""Un suggerimento diventa piano solo se soddisfa il modello integrale.

L'eventualeINFEASIBLE riguarda soltanto il punto fissato:non autorizza
concessioni,impossibilità o esclusioni di altre scelte dal modello originale.
"""
import time
from ortools.sat.python import cp_model
from .solve_scadenza import nuovo_solver


def verifica(w,hint,deadline,budget=.8):
    if not hint or deadline-time.monotonic()<.1:
        return None,{'status':'NON_TENTATO'}
    clone=w.m.clone()
    clone.clear_hints()
    for index,value in hint.items():
        if not isinstance(index,int)or isinstance(index,bool)or not 0<=index<len(clone.proto.variables):
            return None,{'status':'SUGGERIMENTO_NON_VALIDO'}
        if not isinstance(value,int)or isinstance(value,bool):
            return None,{'status':'SUGGERIMENTO_NON_VALIDO'}
        clone.add(clone.get_int_var_from_proto_index(index)==value)
    remaining=deadline-time.monotonic()
    if remaining<.05:
        return None,{'status':'NON_TENTATO'}
    solver=nuovo_solver()
    solver.parameters.num_search_workers=1
    solver.parameters.random_seed=w.seme%2147483648
    solver.parameters.max_time_in_seconds=min(budget,remaining)
    solver.parameters.cp_model_probing_level=0
    solver.parameters.symmetry_level=0
    solver.parameters.repair_hint=False
    solver.parameters.stop_after_first_solution=True
    status=solver.solve(clone)
    trace={'status':solver.status_name(status),'punto_fissato_soltanto':True}
    if status in(cp_model.FEASIBLE,cp_model.OPTIMAL):
        return(solver,status),trace
    return None,trace
