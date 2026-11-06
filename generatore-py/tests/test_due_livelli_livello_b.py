import hashlib
import json
from pathlib import Path
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.livello_a import LivelloA
from quadrio_gen.due_livelli.livello_b import LivelloB
from quadrio_gen.formato import piano
from quadrio_gen import regole as R

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / "banco/catalogo/2026-11-03-2F.json"


def _profilo(id="P01"):
    return next(p for p in json.loads((ROOT / "banco/profili.json").read_text()) if p["id"] == id)


def _catalogo():
    return carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest())


def _unico_per_pasto(modello, solver):
    out = {}
    for (g, p), mm in modello.modelli.items():
        out[g, p] = bool(solver.boolean_value(mm["unico"]))
    return out


def test_livello_b_produce_un_piano_valido_per_il_verificatore_esatto():
    cat = _catalogo()
    profilo = _profilo()
    kcal = 1500
    a = LivelloA(cat, kcal, profilo, 101)
    scelti, status, solver = a.risolvi(deadline_s=30)
    assert status in (cp_model.FEASIBLE, cp_model.OPTIMAL)
    unico = _unico_per_pasto(a, solver)
    b = LivelloB(cat, profilo, kcal, None, scelti, unico)
    out, bstatus = b.risolvi()
    assert bstatus in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE)
    assert out is not None
    risultato = piano(cat, out, 101, None, False, None, None, profilo, kcal)
    assert risultato["esito"] == "piano"
    assert len(risultato["giorni"]) == 7
    for g in risultato["giorni"]:
        assert 1350 <= g["totali"]["kcal"] <= 1650


def test_livello_b_rispetta_i_tetti_olio_minimo_su_tutte_le_ricette_con_olio():
    cat = _catalogo()
    profilo = _profilo()
    kcal = 1500
    a = LivelloA(cat, kcal, profilo, 101)
    scelti, status, solver = a.risolvi(deadline_s=30)
    unico = _unico_per_pasto(a, solver)
    b = LivelloB(cat, profilo, kcal, None, scelti, unico)
    out, bstatus = b.risolvi()
    assert bstatus in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE)
    for giorno in out:
        for pasto, r, fattore, oli, avanzo in giorno:
            if not r.oli:
                continue
            servito = sum(oli.values())
            proporzionale = sum((__import__("fractions").Fraction(str(i["grams"])) for i in r.oli), __import__("fractions").Fraction(0)) * fattore
            minimo = min(R.OLIO_MINIMO_G, float(proporzionale))
            assert float(servito) + 1e-6 >= minimo, (r.riga["id"], servito, minimo)
