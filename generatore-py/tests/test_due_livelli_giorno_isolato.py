"""BLOCCO R10 PARTE2 punto8 (test permanente): i piani veri (lo stesso
fixture di BLOCCO R8, _piani_veri - piatti esatti dal motore vecchio,
già passati dal verificatore esatto), spezzati in giornate, devono
essere giornate valide secondo PARTE1 (`giorno._verifica_giorno`) - 0
violazioni. Se non lo fossero, la definizione di "giornata valida" di
PARTE1 sarebbe più stretta del vero verificatore esatto (un difetto,
non una scoperta da accettare in silenzio - stesso principio del test
permanente di BLOCCO R9)."""
import hashlib
import json
from pathlib import Path
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.giorno import _verifica_giorno
from quadrio_gen.modello import genera as genera_vecchio
from quadrio_gen.formato import piano as formato_piano
from quadrio_gen import regole as R

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / "banco/catalogo/2026-11-03-2F.json"
PROFILI_PROVA = ["P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08"]


def _catalogo():
    return carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest())


def _piani_veri(cat):
    profili = json.loads((ROOT / "banco/profili.json").read_text())
    for pid in PROFILI_PROVA:
        p = next(x for x in profili if x["id"] == pid)
        giorni, esaurita, motivo, diagnostica = genera_vecchio(cat, p["kcal"], 101, p)
        if giorni is None:
            continue
        try:
            formato_piano(cat, giorni, 101, None, esaurita, motivo, diagnostica, p, p["kcal"])
        except Exception:
            continue
        yield pid, p, giorni


def test_piani_veri_sono_giornate_valide_per_parte1():
    cat = _catalogo()
    piani = list(_piani_veri(cat))
    assert len(piani) >= 1, "nessun piano vero disponibile per il test - vedi _piani_veri"
    violazioni = []
    for pid, profilo, giorni_veri in piani:
        for g in range(1, R.GIORNI + 1):
            righe = giorni_veri[g - 1]
            try:
                _verifica_giorno(cat, profilo, profilo["kcal"], None, g, righe)
            except ValueError as e:
                violazioni.append((pid, g, str(e)))
    assert violazioni == [], f"giornate di un piano vero rifiutate da _verifica_giorno (PARTE1): {violazioni}"
