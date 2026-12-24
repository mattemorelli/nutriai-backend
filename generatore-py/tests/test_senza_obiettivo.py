"""Le definizioni che servono solo all'obiettivo non devono rallentare le ricerche che non lo usano."""
import time

from ortools.sat.python import cp_model

from quadrio_gen import ab, obiettivo, servizio_ab
from quadrio_gen.catalogo import carica
from test_due_fasi_calcio import richiesta_profilo


def test_settimana_quasi_tutta_fissa_si_chiude_subito():
    req = richiesta_profilo('P01', 66, True)
    cat, profilo, componenti = servizio_ab.prepara_richiesta(req, carica(req['fotografia'], req['fotografia_sha256']))
    with ab.contesto(profilo, 0, componenti):
        w = ab.ModelloAB(cat, profilo, req['seme'], req['protein_g_min'])
    assert len(w.vincoli_obiettivo) >= 7
    obiettivo.togli(w, w.m)
    assert not w.m.has_objective()
    larghi = [c for c in w.m.proto.constraints if c.has_lin_max() and max(len(e.vars) for e in c.lin_max.exprs) > 1]
    assert not larghi
    for v in w.voci:  # solo il settimo giorno ha dei piatti: impossibile, e si deve sapere subito
        if v.giorno < 7:
            w.m.add(v.scelta == 0)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.cp_model_probing_level = 0
    solver.parameters.max_time_in_seconds = 10
    inizio = time.monotonic()
    assert solver.solve(w.m) == cp_model.INFEASIBLE
    assert time.monotonic() - inizio < 10
