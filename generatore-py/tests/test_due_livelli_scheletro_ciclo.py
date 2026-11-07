"""BLOCCO R5 PARTE2: il ciclo scheletro+giornate (scheletro.genera), non
solo le condizioni - variante attivabile a parte, non sostituisce ciclo.py."""
import hashlib
import json
from pathlib import Path
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli import scheletro
from quadrio_gen import regole as R

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / "banco/catalogo/2026-11-03-2F.json"


def _catalogo():
    return carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest())


def _profilo(id):
    return next(p for p in json.loads((ROOT / "banco/profili.json").read_text()) if p["id"] == id)


def test_scheletro_trova_un_piano_valido():
    cat = _catalogo()
    profilo = _profilo("P01")
    r = scheletro.genera(cat, profilo["kcal"], 101, profilo, deadline_s=25)
    assert r["esito"] == "piano", r
    assert len(r["giorni"]) == 7


def test_scheletro_riproducibile_a_parita_di_seme():
    cat = _catalogo()
    profilo = _profilo("P01")
    r1 = scheletro.genera(cat, profilo["kcal"], 101, profilo, deadline_s=25)
    r2 = scheletro.genera(cat, profilo["kcal"], 101, profilo, deadline_s=25)
    for r in (r1, r2):
        del r["tempo_ms"], r["giri"], r["tagli"], r["tempo_s"], r["log"]
    assert r1 == r2


def test_scheletro_usa_meno_variabili_per_giorno_del_livello_a_unico():
    from quadrio_gen.due_livelli.livello_a import LivelloA
    cat = _catalogo()
    profilo = _profilo("P01")
    intera = LivelloA(cat, profilo["kcal"], profilo, 101)
    giorno = LivelloA(cat, profilo["kcal"], profilo, 101, giorni=[1])
    assert giorno.variabili < intera.variabili / 3
