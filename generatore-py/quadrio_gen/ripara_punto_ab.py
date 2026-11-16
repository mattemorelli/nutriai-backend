"""Cerca un piano integrale vicino al suggerimento senza repair_hint nativo.

La distanza è soltanto un obiettivo temporaneo di ricerca. Tutti i candidati,
le quantità e i vincoli originali rimangono nella copia; nessuna scelta viene
fissata o esclusa. Solo SAT può restituire un piano. Il modello originale e il
suo obiettivo restano intatti per l'eventuale ricerca successiva.
"""
import time
from ortools.sat.python import cp_model
from .solve_scadenza import nuovo_solver


def cerca(w, hint, deadline, budget=4):
    if not hint or deadline - time.monotonic() < .1:
        return None, {'status': 'NON_TENTATO'}
    selected = {v.scelta.index for v in w.voci}
    values = {i: value for i, value in hint.items() if i in selected}
    if not values or deadline - time.monotonic() < .1:
        return None, {'status': 'NON_TENTATO'}
    if any(isinstance(value, bool) or value not in (0, 1) for value in values.values()):
        return None, {'status': 'SUGGERIMENTO_NON_VALIDO'}
    clone = w.m.clone()
    distanza = cp_model.LinearExpr.weighted_sum(
        [clone.get_bool_var_from_proto_index(i) for i in values],
        [1 if value == 0 else -1 for value in values.values()])
    storico = sum(c * clone.get_bool_var_from_proto_index(x.index) for x,c in getattr(w,'storico_termini',[]))
    clone.minimize(distanza + storico)
    remaining = deadline - time.monotonic()
    if remaining < .05:
        return None, {'status': 'NON_TENTATO'}
    solver = nuovo_solver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = w.seme % 2147483648
    solver.parameters.max_time_in_seconds = min(budget, remaining)
    solver.parameters.cp_model_probing_level = 0
    solver.parameters.symmetry_level = 0
    solver.parameters.repair_hint = False
    solver.parameters.hint_conflict_limit = 10000
    solver.parameters.stop_after_first_solution = True
    status = solver.solve(clone)
    trace = {'status': solver.status_name(status), 'selezioni_libere': True,
             'metodo': 'distanza_dal_suggerimento_su_modello_integrale'}
    if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return (solver, status), trace
    return None, trace
