"""BLOCCO R8: controllo di validità su Livello B e sui tagli, usando i
7 piani veri. Nessuna variante nuova - solo verifica di quello che c'è.

Punto2/3: il piano vero (piatti esatti, con olio a livelli il livello
più vicino all'olio reale) fissato nel Livello A, poi SOLO il Livello B
- deve trovare i grammi, sulla settimana intera e su ogni giornata
separatamente. Se "impossibile" su una giornata che il verificatore
esatto accetta, è un difetto (il verificatore ha già accettato questo
stesso piano prima di essere usato qui - vedi _piani_veri).
"""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import pytest
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.livello_a import LivelloA
from quadrio_gen.due_livelli.livello_b import LivelloB, nucleo_minimo, vincoli_del_nucleo
from quadrio_gen.due_livelli.ciclo import _olio_fisso_risolto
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


def fissa_piano_vero(a, giorni_veri, olio_a_livelli):
    """Fissa le scelte del Livello A al piano vero esatto; con olio a
    livelli, fissa anche il livello (ridotto/normale) più vicino
    all'olio reale usato in quel pasto. Ritorna le chiavi (giorno,pasto,
    ricetta_id) del piano vero non ammissibili nel Livello A - vuota se
    tutto torna (atteso, già provato dal test permanente di BLOCCO
    R2/R5 su queste stesse condizioni necessarie)."""
    scelti_reali = {}
    for gi, giorno in enumerate(giorni_veri, 1):
        for pasto, r, fattore, oli, avanzo in giorno:
            scelti_reali[(gi, pasto, r.riga["id"])] = sum(oli.values()) if oli else F(0)
    indice = {(v.giorno, v.pasto, v.ricetta.riga["id"]): v for v in a.voci}
    mancanti = [k for k in scelti_reali if k not in indice]
    if mancanti:
        return mancanti
    for k, v in indice.items():
        scelto = k in scelti_reali
        a.m.add(v.scelta == (1 if scelto else 0))
        if scelto and olio_a_livelli and v.olio_livelli is not None and v.olio_livelli[2] is not None:
            ridotto, normale, extra = v.olio_livelli
            reale = float(scelti_reali[k])
            vicino_normale = abs(reale - normale) < abs(reale - ridotto)
            a.m.add(extra == (1 if vicino_normale else 0))
    return []


def costruisci_e_fissa(cat, profilo, giorni_veri, olio_a_livelli, informato=True):
    """LivelloA con il piano vero fissato, già risolto (banale: tutto è
    fissato, resta solo verificare SAT) - ritorna (scelti, unico_per_
    pasto, olio_fisso) pronti per il Livello B, o None se il piano vero
    non è ammissibile (mancanti non vuoto, o il fissaggio stesso risulta
    INFEASIBLE - entrambi difetti da riportare, non da correggere qui)."""
    a = LivelloA(cat, profilo["kcal"], profilo, 101, olio_a_livelli=olio_a_livelli, informato=informato)
    mancanti = fissa_piano_vero(a, giorni_veri, olio_a_livelli)
    if mancanti:
        return None, f"piatti del piano vero non ammissibili nel Livello A: {mancanti}"
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    status = solver.solve(a.m)
    if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return None, f"il fissaggio del piano vero rende il Livello A {solver.status_name(status)}"
    scelti = [v for v in a.voci if solver.boolean_value(v.scelta)]
    unico_per_pasto = {(g, p): bool(solver.boolean_value(m["unico"])) for (g, p), m in a.modelli.items()}
    olio_fisso = _olio_fisso_risolto(scelti, solver) if olio_a_livelli else None
    return (scelti, unico_per_pasto, olio_fisso), None


def _controlla_livello_b(cat, profilo, scelti, unico_per_pasto, olio_fisso):
    """(esito_settimana, {giorno: esito_giorno}) - True/False FEASIBLE o no."""
    kcal = profilo["kcal"]
    b = LivelloB(cat, profilo, kcal, None, scelti, unico_per_pasto, olio_fisso=olio_fisso)
    _, status_sett = b.risolvi(deadline_s=30)
    esito_sett = status_sett in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE)
    per_giorno = {}
    for g in range(1, R.GIORNI + 1):
        voci_g = [v for v in scelti if v.giorno == g]
        if not voci_g:
            per_giorno[g] = None
            continue
        bg = LivelloB(cat, profilo, kcal, None, voci_g, unico_per_pasto, giorni=[g], olio_fisso=olio_fisso)
        _, status_g = bg.risolvi(deadline_s=30)
        per_giorno[g] = status_g in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE)
    return esito_sett, per_giorno


@pytest.mark.parametrize("olio_a_livelli", [True, False], ids=["olio_a_livelli", "olio_continuo"])
def test_livello_b_accetta_i_piani_veri_fissati(olio_a_livelli):
    """BLOCCO R8 punto2/3: deve risultare FEASIBLE (settimana e ogni
    giornata) per tutti i piani veri. Se non lo è: FERMARSI, non
    correggere - è un difetto di Livello B o della variante olio a
    livelli, da descrivere e proporre, non da aggiustare qui."""
    cat = _catalogo()
    problemi = []
    profili_verificati = 0
    for pid, profilo, giorni_veri in _piani_veri(cat):
        profili_verificati += 1
        estratto, errore = costruisci_e_fissa(cat, profilo, giorni_veri, olio_a_livelli)
        if errore:
            problemi.append((pid, "fissaggio_livello_a", errore))
            continue
        scelti, unico_per_pasto, olio_fisso = estratto
        esito_sett, per_giorno = _controlla_livello_b(cat, profilo, scelti, unico_per_pasto, olio_fisso)
        if not esito_sett:
            problemi.append((pid, "settimana_infeasible", per_giorno))
        for g, ok in per_giorno.items():
            if ok is False:
                problemi.append((pid, f"giorno_{g}_infeasible", None))
    assert profili_verificati >= 5
    assert problemi == [], f"{len(problemi)} violazioni ({'olio_a_livelli' if olio_a_livelli else 'olio_continuo'}): {problemi}"
