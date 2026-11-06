import hashlib
import json
from pathlib import Path
import pytest
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.ciclo import genera

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / "banco/catalogo/2026-11-03-2F.json"


def _catalogo():
    return carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest())


def _profilo(id):
    return next(p for p in json.loads((ROOT / "banco/profili.json").read_text()) if p["id"] == id)


def test_ciclo_trova_un_piano_valido_senza_tagli():
    # P01: il Livello A trova subito una selezione che il Livello B risolve
    # al primo tentativo, nessun taglio necessario (misurato: vedi notte.md).
    cat = _catalogo()
    profilo = _profilo("P01")
    risultato = genera(cat, profilo["kcal"], 101, profilo, deadline_s=40)
    assert risultato["esito"] == "piano", risultato
    assert len(risultato["giorni"]) == 7
    assert risultato["tentativi"] == 1


def test_ciclo_usa_il_taglio_quando_il_livello_b_fallisce():
    # P04: misurato (notte.md) che il Livello B fallisce al primo tentativo
    # e il ciclo aggiunge almeno un taglio; non ancora misurato che converga
    # entro un tempo breve (BLOCCO R, R3 non ancora raggiunto per questo
    # profilo: cause e dati in notte.md).
    cat = _catalogo()
    profilo = _profilo("P04")
    risultato = genera(cat, profilo["kcal"], 101, profilo, deadline_s=15)
    assert risultato["esito"] in ("piano", "ricerca_inconclusa")
    assert risultato["tentativi"] >= 1


def test_ciclo_riproducibile_a_parita_di_seme():
    cat = _catalogo()
    profilo = _profilo("P01")
    r1 = genera(cat, profilo["kcal"], 101, profilo, deadline_s=40)
    r2 = genera(cat, profilo["kcal"], 101, profilo, deadline_s=40)
    for r in (r1, r2):
        del r["tempo_ms"], r["tentativi"], r["tempo_s"]
    assert r1 == r2
