import hashlib
import json
from collections import Counter
from pathlib import Path
from ortools.sat.python import cp_model
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.livello_a import LivelloA
from quadrio_gen import regole as R

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / "banco/catalogo/2026-11-03-2F.json"


def _profilo(id="P01"):
    return next(p for p in json.loads((ROOT / "banco/profili.json").read_text()) if p["id"] == id)


def _catalogo():
    return carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest())


def test_livello_a_trova_una_scelta_ammissibile():
    cat = _catalogo()
    profilo = _profilo()
    modello = LivelloA(cat, 1500, profilo, 101)
    scelti, status, solver = modello.risolvi(deadline_s=30)
    assert status in (cp_model.FEASIBLE, cp_model.OPTIMAL), solver.status_name(status)
    giorni = {g: [v for v in scelti if v.giorno == g] for g in range(1, 8)}
    for g, vv in giorni.items():
        colazioni = [v for v in vv if v.ricetta.riga["meal_slot"] == "colazione"]
        assert len(colazioni) == 1, f"giorno {g}: {len(colazioni)} colazioni"
        spuntini = [v for v in vv if v.pasto.startswith("spuntino")]
        assert len(spuntini) <= R.SPUNTINI_MAX
    conteggio_settimana = Counter(v.ricetta.riga["id"] for v in scelti if v.giorno in modello.cucina or v.ricetta.pronto)
    assert all(n <= R.VARIETA_SETTIMANALE for n in conteggio_settimana.values())
    completi = sum(1 for (g, p), m in modello.modelli.items() if solver.boolean_value(m["completo"]))
    assert completi <= R.COMPLETI_MAX


def test_livello_a_riproducibile_a_parita_di_seme():
    cat = _catalogo()
    profilo = _profilo()
    a1, s1, _ = LivelloA(cat, 1500, profilo, 101).risolvi(deadline_s=30)
    a2, s2, _ = LivelloA(cat, 1500, profilo, 101).risolvi(deadline_s=30)
    assert [(v.giorno, v.pasto, v.ricetta.riga["id"]) for v in a1] == [(v.giorno, v.pasto, v.ricetta.riga["id"]) for v in a2]


def test_livello_a_rifiuta_combinazione_con_taglio():
    cat = _catalogo()
    profilo = _profilo()
    modello = LivelloA(cat, 1500, profilo, 101)
    scelti, status, solver = modello.risolvi(deadline_s=30)
    assert status in (cp_model.FEASIBLE, cp_model.OPTIMAL)
    modello.aggiungi_taglio([v.scelta for v in scelti])
    scelti2, status2, solver2 = modello.risolvi(deadline_s=30)
    assert status2 in (cp_model.FEASIBLE, cp_model.OPTIMAL)
    assert {(v.giorno, v.pasto, v.ricetta.riga["id"]) for v in scelti2} != {(v.giorno, v.pasto, v.ricetta.riga["id"]) for v in scelti}
