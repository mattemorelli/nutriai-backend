"""BLOCCO R6 PARTE3 punto8: test permanente di validità per la variante
"obiettivi elastici" (livello_a.py, elastica=True).

Con lo scarto fissato a 0 (ogni variabile in a.scarti forzata a ==0), il
modello elastico deve degenerare esattamente nel modello rigido di sempre:
i 7 piani veri (stessi di test_due_livelli_condizioni_necessarie.py) devono
restare ammessi. Deve dare 0 violazioni. Se non dà 0: FERMARSI e scrivere
il caso in notte.md, non correggere da solo.
"""
import hashlib
import json
from pathlib import Path
from ortools.sat.python import cp_model
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.livello_a import LivelloA
from quadrio_gen.modello import genera as genera_vecchio
from quadrio_gen.formato import piano as formato_piano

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


def test_scarto_zero_ammette_i_piani_veri():
    cat = _catalogo()
    problemi = []
    profili_verificati = 0
    for pid, profilo, giorni in _piani_veri(cat):
        profili_verificati += 1
        a = LivelloA(cat, profilo["kcal"], profilo, 101, elastica=True)
        for v in a.scarti.values():
            a.m.add(v == 0)
        indice = {(v.giorno, v.pasto, v.ricetta.riga["id"]): v.scelta for v in a.voci}
        scelti_reali = set()
        mancanti = []
        for gi, giorno in enumerate(giorni, 1):
            for pasto, r, fattore, oli, avanzo in giorno:
                chiave = (gi, pasto, r.riga["id"])
                if chiave not in indice:
                    mancanti.append(chiave)
                else:
                    scelti_reali.add(chiave)
        if mancanti:
            problemi.append((pid, "piatto_non_ammissibile", mancanti))
            continue
        for chiave, var in indice.items():
            a.m.add(var == (1 if chiave in scelti_reali else 0))
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        status = solver.solve(a.m)
        if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            problemi.append((pid, "scarto_zero_esclude_il_piano_vero", solver.status_name(status)))
    assert profili_verificati >= 5, "troppi pochi piani veri per una prova significativa"
    assert problemi == [], f"{len(problemi)} violazioni su {profili_verificati} piani veri: {problemi[:10]}"
