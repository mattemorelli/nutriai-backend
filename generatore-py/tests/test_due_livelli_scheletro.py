"""BLOCCO R5 PARTE2 punto 7: test permanente di validità per lo schema
scheletro+giornate.

Per ognuno dei 7 piani veri (stessi di test_due_livelli_condizioni_necessarie.py):
si fissa lo scheletro che corrisponde esattamente al piano vero (le
restrizioni che il coordinatore avrebbe passato a ogni giorno, ricavate
dai giorni PRECEDENTI dello stesso piano vero, non da un Livello A-giorno
risolto a parte) e si verifica che il Livello A-giorno di OGNI giorno
ammetta ancora le scelte reali di quel giorno (fissandole come vincoli e
controllando che il modello resti FEASIBLE). Deve dare 0 violazioni. Se
non dà 0: FERMARSI e scrivere il caso in notte.md, non correggere da solo.
"""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import pytest
from ortools.sat.python import cp_model
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.livello_a import LivelloA
from quadrio_gen.quote import gruppo as gruppo_quota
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


def _meta_giorno_reale(cat, giorno_num, cucina, pasti_del_giorno):
    """Stessa forma di LivelloA.metadati_candidato(), ricavata dalle scelte
    VERE di un giorno (pasto,ricetta,fattore,oli,avanzo), non da un solve."""
    principale_usato = set()
    spuntino_usato = Counter()
    varieta_usato = Counter()
    quote_usate = Counter()
    esclusi_varieta = set(R.PANE_SEMPLICE_ESCLUSO)
    per_pasto = defaultdict(list)
    for pasto, r, fattore, oli, avanzo in pasti_del_giorno:
        per_pasto[pasto].append((r, avanzo))
        rid = r.riga["id"]
        if rid not in esclusi_varieta and (giorno_num in cucina or r.pronto):
            varieta_usato[rid] += 1
        if pasto.startswith("spuntino") and not avanzo:
            spuntino_usato[rid] += 1
    completo = False
    for pasto in ("pranzo", "cena"):
        righe = per_pasto.get(pasto, [])
        primi = [(r, av) for r, av in righe if r.riga["meal_slot"] == "primo"]
        secondi = [(r, av) for r, av in righe if r.riga["meal_slot"] == "secondo"]
        contorni = [(r, av) for r, av in righe if r.riga["meal_slot"] == "contorno"]
        primi_prot = [(r, av) for r, av in primi if "proteina_principale" in (r.riga.get("ruoli_coperti") or [])]
        primi_non = [(r, av) for r, av in primi if "proteina_principale" not in (r.riga.get("ruoli_coperti") or [])]
        is_unico = bool(primi_prot) and not secondi
        is_completo = bool(secondi) and bool(primi_non)
        if is_completo:
            completo = True
        for r, av in primi_prot + secondi:
            if not av:
                principale_usato.add(r.riga["id"])
            gr = gruppo_quota(r, cat)
            if gr:
                quote_usate[gr] += 1
        if is_unico:
            for r, av in contorni:
                if not av:
                    principale_usato.add(r.riga["id"])
    avanzo_preparato = set(principale_usato) if giorno_num in cucina else set()
    return {
        "principale_usato": principale_usato, "spuntino_usato": dict(spuntino_usato),
        "varieta_usato": dict(varieta_usato), "quote_usate": dict(quote_usate),
        "completo": completo, "avanzo_preparato": avanzo_preparato,
    }


def _restrizioni_fino_a(metadati_giorni, g, cucina):
    usi_principale, usi_spuntino, usi_varieta, quote_usate = Counter(), Counter(), Counter(), Counter()
    completi_usati = 0
    avanzo_disponibile = set()
    for g2 in range(1, g):
        meta = metadati_giorni[g2]
        for fid in meta["principale_usato"]:
            usi_principale[fid] += 1
        for fid, n in meta["spuntino_usato"].items():
            usi_spuntino[fid] += n
        for rid, n in meta["varieta_usato"].items():
            usi_varieta[rid] += n
        for gr, n in meta["quote_usate"].items():
            quote_usate[gr] += n
        completi_usati += 1 if meta["completo"] else 0
        if g2 >= g - R.AVANZO_GIORNI:
            avanzo_disponibile |= meta["avanzo_preparato"]
    return {
        "usi_principale": dict(usi_principale), "usi_spuntino": dict(usi_spuntino),
        "usi_varieta": dict(usi_varieta), "quote_usate": dict(quote_usate),
        "completi_usati": completi_usati, "avanzo_disponibile": avanzo_disponibile,
    }


def test_ogni_giornata_ammette_il_piano_vero_corrispondente():
    cat = _catalogo()
    problemi = []
    profili_verificati = 0
    for pid, profilo, giorni_veri in _piani_veri(cat):
        profili_verificati += 1
        cucina = set(profilo["giorni_cucina"])
        metadati_giorni = {g: _meta_giorno_reale(cat, g, cucina, giorni_veri[g - 1]) for g in range(1, R.GIORNI + 1)}
        for g in range(1, R.GIORNI + 1):
            restrizioni = _restrizioni_fino_a(metadati_giorni, g, cucina)
            a = LivelloA(cat, profilo["kcal"], profilo, 101, giorni=[g], restrizioni=restrizioni)
            indice = {(v.pasto, v.ricetta.riga["id"]): v.scelta for v in a.voci}
            scelti_reali = {(pasto, r.riga["id"]) for pasto, r, fattore, oli, avanzo in giorni_veri[g - 1]}
            mancanti = [k for k in scelti_reali if k not in indice]
            if mancanti:
                problemi.append((pid, g, "piatto_non_ammissibile", mancanti))
                continue
            for k, var in indice.items():
                a.m.add(var == (1 if k in scelti_reali else 0))
            solver = cp_model.CpSolver()
            solver.parameters.num_search_workers = 1
            status = solver.solve(a.m)
            if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
                problemi.append((pid, g, "giorno_esclude_il_piano_vero", solver.status_name(status)))
    assert profili_verificati >= 5
    assert problemi == [], f"{len(problemi)} violazioni su {profili_verificati} piani veri: {problemi[:10]}"
