import time
from types import SimpleNamespace as NS
from ortools.sat.python import cp_model
from quadrio_gen.ripara_punto_ab import cerca


def fixture():
    m = cp_model.CpModel(); x = m.new_bool_var('x'); y = m.new_bool_var('y')
    q = m.new_int_var(0, 100, 'q')
    m.add(x + y == 1); m.add(q >= 90); m.add(q <= 100 * x)
    m.maximize(q)
    return NS(m=m, voci=[NS(scelta=x), NS(scelta=y)], seme=101), x, y, q


def test_ripara_scelte_incompatibili_senza_toglierle_dal_modello():
    w, x, y, q = fixture(); before = str(w.m.proto)
    result, trace = cerca(w, {x.index: 0, y.index: 1}, time.monotonic() + 2)
    assert result is not None and trace['selezioni_libere'] is True
    solver, _ = result
    assert solver.value(x) == 1 and solver.value(y) == 0 and solver.value(q) >= 90
    assert str(w.m.proto) == before


def test_fallimento_non_e_una_prova_di_impossibilita_e_non_muta_originale():
    w, x, y, q = fixture(); w.m.add(q < 90); before = str(w.m.proto)
    result, trace = cerca(w, {x.index: 1}, time.monotonic() + 2)
    assert result is None and trace['status'] == 'INFEASIBLE'
    assert 'minimo_dimostrato' not in trace and str(w.m.proto) == before
