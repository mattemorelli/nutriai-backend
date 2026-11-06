"""BLOCCO R3 PARTE3: variante "olio a livelli fissi" (attivabile con un
parametro, non sostituisce la variante a olio libero di default)."""
import hashlib
import json
from pathlib import Path
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.ciclo import genera
from quadrio_gen import regole as R

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / "banco/catalogo/2026-11-03-2F.json"


def _catalogo():
    return carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest())


def _profilo(id):
    return next(p for p in json.loads((ROOT / "banco/profili.json").read_text()) if p["id"] == id)


def test_olio_a_livelli_non_cambia_il_default():
    cat = _catalogo()
    profilo = _profilo("P01")
    r = genera(cat, profilo["kcal"], 101, profilo, deadline_s=30)
    assert r["esito"] == "piano"


def test_olio_a_livelli_rispetta_i_tetti_quando_converge():
    cat = _catalogo()
    trovato = False
    for pid in ("P01", "P02", "P03", "P08", "P23", "P32"):
        profilo = _profilo(pid)
        r = genera(cat, profilo["kcal"], 101, profilo, deadline_s=30, olio_a_livelli=True)
        if r["esito"] != "piano":
            continue
        trovato = True
        for giorno in r["giorni"]:
            olio_giorno = 0.0
            for pasto in giorno["pasti"]:
                olio_pasto = sum(i["grammi"] for d in pasto["piatti"] for i in d["ingredienti"] if i["gruppo"] == "olio")
                assert olio_pasto <= R.OLIO_PASTO + 1e-6
                olio_giorno += olio_pasto
            assert olio_giorno <= R.OLIO_GIORNO + 1e-6
    assert trovato, "nessuno dei profili di prova converge con olio_a_livelli=True entro 30s"
