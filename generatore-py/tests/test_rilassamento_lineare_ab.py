from time import monotonic
from types import SimpleNamespace

from ortools.sat.python import cp_model

from quadrio_gen.rilassamento_lineare_ab import Rilassamento, prepara


def _prepara(m, *voci):
    return prepara(SimpleNamespace(m=m, voci=voci), monotonic() + 5)


def test_il_rilassamento_ammette_un_punto_frazionario():
    m = cp_model.CpModel()
    x = m.new_int_var(0, 10, 'x')
    m.add(2 * x == 1)
    assert cp_model.CpSolver().solve(m) == cp_model.INFEASIBLE
    _, esito = _prepara(m)
    assert esito['stato'] == 'OPTIMAL'
    assert esito['certificato'] is None


def test_il_certificato_dimostra_una_contraddizione_tra_righe():
    m = cp_model.CpModel()
    x = m.new_int_var(-10, 10, 'x')
    y = m.new_int_var(-10, 10, 'y')
    m.add(x - y >= 2)
    m.add(x - y <= 1)
    hint, esito = _prepara(m)
    assert hint is None
    assert esito['stato'] == 'INFEASIBLE_CERTIFICATO'
    assert esito['certificato']['righe_usate'] == 2
    assert int(esito['certificato']['margine_intero']) > 0


def test_guardie_disgiunzioni_massimi_e_assunzioni_ammettono_il_punto_intero():
    m = cp_model.CpModel()
    a, b, c = [m.new_bool_var(n) for n in ('a', 'b', 'c')]
    x = m.new_int_var(-5, 5, 'x')
    y = m.new_int_var(0, 8, 'y')
    m.add_assumption(a)
    m.add_bool_and([a, ~c]).only_enforce_if(b)
    m.add_bool_or([b, c])
    m.add(x != 3)
    m.add(x == 3).only_enforce_if(a, ~b)
    m.add(x == -4).only_enforce_if(~c)
    m.add_max_equality(y, [2 * x + 1, -x, 0])
    s = cp_model.CpSolver()
    assert s.solve(m) == cp_model.OPTIMAL
    r = Rilassamento(m.proto, monotonic() + 5)
    assert r.compila(m.proto) is None
    for i, v in enumerate((a, b, c, x, y)):
        lo, hi = r.domini[i]
        posizione = (s.value(v) - lo) / (hi - lo)
        r.var[i].SetBounds(posizione, posizione)
    assert r.solver.Solve() == r.solver.OPTIMAL
    assert r.scarto.solution_value() < 1e-8


def test_il_suggerimento_contiene_scelte_e_quantita_arrotondate():
    m = cp_model.CpModel()
    scelta = m.new_bool_var('scelta')
    fattore = m.new_int_var(0, 10, 'fattore')
    m.add(5 * scelta == 3)
    m.add(2 * fattore == 5)
    voce = SimpleNamespace(scelta=scelta, fattore=fattore, oli={})
    hint, esito = _prepara(m, voce)
    assert hint == {scelta.index: 1, fattore.index: 4}
    assert esito['hint_variabili'] == 2


def test_il_vincolo_non_supportato_non_produce_certificati():
    m = cp_model.CpModel()
    a, b = m.new_bool_var('a'), m.new_bool_var('b')
    m.add_bool_xor([a, b])
    hint, esito = _prepara(m)
    assert hint is None
    assert esito['stato'] == 'VINCOLO_NON_SUPPORTATO'
    assert esito['certificato'] is None
