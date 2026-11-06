"""BLOCCO R2 PARTE2 punto 3: test permanente di validità.

Ogni condizione necessaria del Livello A deve essere implicata dalla vera
fattibilità ai grammi, non il contrario: non deve MAI escludere un piano
che il verificatore esatto esistente (formato.piano) accetta davvero.

Il test prende piani VERI dal motore vecchio (modello.py, stesso seme,
stessi profili di prova) per 8 profili campione, li riverifica col
verificatore esatto prima di usarli (un piano che il motore vecchio non sa
produrre, o che non passa la verifica esatta, non entra nel confronto - non
è una controprova di validità), e controlla che nessuna condizione del
Livello A li escluda. Deve dare 0 violazioni. Se non dà 0: FERMARSI e
scrivere il caso in notte.md, come da regola del brief del 6 novembre 2026
- non è questo test che va aggiustato per farlo passare.
"""
import hashlib
import json
from fractions import Fraction as F
from math import ceil, floor
from pathlib import Path
import pytest
from quadrio_gen.catalogo import carica, CAMPI
from quadrio_gen.due_livelli.livello_a import _fattori, _nutrienti_oli, _pane_grammi, olio_minimo_raggiungibile, PASSO_INFORMATO
from quadrio_gen.modello import genera as genera_vecchio, proteine_minime
from quadrio_gen.formato import piano as formato_piano
from quadrio_gen import regole as R

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / "banco/catalogo/2026-11-03-2F.json"
PROFILI_PROVA = ["P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08"]


def _catalogo():
    return carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest())


def _nut_bounds(cat, r):
    lo, hi = _fattori(cat, r)
    oli = _nutrienti_oli(cat, r)
    nut_hi = {k: ceil(r.nutrienti_base[k] * hi) for k in CAMPI}
    nut_lo = {k: floor((r.nutrienti_base[k] - oli[k]) * lo) for k in CAMPI}
    pane_lo = floor(_pane_grammi(cat, r) * lo)
    olio_min = floor(olio_minimo_raggiungibile(cat, r, lo))
    return lo, hi, nut_hi, nut_lo, pane_lo, olio_min


def _piani_veri(cat):
    """(profilo_id, giorni) per ogni profilo dove il motore vecchio produce
    un piano E quel piano passa il verificatore esatto. Un profilo dove il
    motore vecchio dichiara impossibile (es. P07) non entra: non è un piano
    vero, non dimostra niente sulle condizioni del Livello A."""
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


def test_nessuna_condizione_necessaria_esclude_un_piano_vero():
    cat = _catalogo()
    problemi = []
    profili_verificati = 0
    for pid, profilo, giorni in _piani_veri(cat):
        profili_verificati += 1
        target = proteine_minime(profilo)
        kcal_hi_sett = kcal_lo_sett = sale_lo_sett = sat_lo_sett = 0
        for gi, giorno in enumerate(giorni, 1):
            kcal_hi_g = kcal_lo_g = prot_hi_g = sale_lo_g = sat_lo_g = pane_lo_g = 0
            olio_per_pasto = {}
            for pasto, r, fattore, oli, avanzo in giorno:
                lo, hi, nut_hi, nut_lo, pane_lo, olio_min = _nut_bounds(cat, r)
                if fattore > hi:
                    problemi.append((pid, gi, pasto, r.riga["id"], "fattore_sopra_hi", float(fattore), float(hi)))
                if fattore < lo:
                    problemi.append((pid, gi, pasto, r.riga["id"], "fattore_sotto_lo", float(fattore), float(lo)))
                kcal_hi_g += nut_hi["kcal"]; kcal_lo_g += nut_lo["kcal"]; prot_hi_g += nut_hi["proteine_g"]
                sale_lo_g += nut_lo["sale_g"]; sat_lo_g += nut_lo["saturi_g"]; pane_lo_g += pane_lo
                olio_per_pasto[pasto] = olio_per_pasto.get(pasto, 0) + olio_min
            for pasto, tot in olio_per_pasto.items():
                if tot > R.OLIO_PASTO:
                    problemi.append((pid, gi, pasto, None, "olio_pasto_esclude", tot, R.OLIO_PASTO))
            olio_giorno = sum(olio_per_pasto.values())
            if olio_giorno > R.OLIO_GIORNO:
                problemi.append((pid, gi, None, None, "olio_giorno_esclude", olio_giorno, R.OLIO_GIORNO))
            if kcal_hi_g < ceil(float(profilo["kcal"]) * (1 - R.TOLLERANZA_GIORNO)):
                problemi.append((pid, gi, None, None, "kcal_floor_giorno_esclude", kcal_hi_g, None))
            if kcal_lo_g > floor(float(profilo["kcal"]) * (1 + R.TOLLERANZA_GIORNO)):
                problemi.append((pid, gi, None, None, "kcal_ceiling_giorno_esclude", kcal_lo_g, None))
            if prot_hi_g < ceil(float(target)):
                problemi.append((pid, gi, None, None, "proteine_giorno_esclude", prot_hi_g, float(target)))
            if sale_lo_g > floor(R.SALE_GIORNO):
                problemi.append((pid, gi, None, None, "sale_giorno_esclude", sale_lo_g, None))
            # Nessun tetto giornaliero sui saturi (BLOCCO R3): la regola
            # decisa è solo sulla media settimanale, controllata sotto.
            if pane_lo_g > R.PANE_GIORNO:
                problemi.append((pid, gi, None, None, "pane_giorno_esclude", pane_lo_g, None))
            kcal_hi_sett += kcal_hi_g; kcal_lo_sett += kcal_lo_g; sale_lo_sett += sale_lo_g; sat_lo_sett += sat_lo_g
        if kcal_hi_sett < ceil(float(profilo["kcal"]) * (1 - R.TOLLERANZA_MEDIA) * R.GIORNI):
            problemi.append((pid, None, None, None, "kcal_floor_settimana_esclude", kcal_hi_sett, None))
        if kcal_lo_sett > floor(float(profilo["kcal"]) * (1 + R.TOLLERANZA_MEDIA) * R.GIORNI):
            problemi.append((pid, None, None, None, "kcal_ceiling_settimana_esclude", kcal_lo_sett, None))
        if sale_lo_sett > floor(R.SALE_MEDIA * R.GIORNI):
            problemi.append((pid, None, None, None, "sale_settimana_esclude", sale_lo_sett, None))
        if 9 * R.SATURI_MEDIA.denominator * sat_lo_sett > R.SATURI_MEDIA.numerator * kcal_hi_sett:
            problemi.append((pid, None, None, None, "saturi_settimana_esclude", sat_lo_sett, kcal_hi_sett))
    assert profili_verificati >= 5, "troppi pochi piani veri per una prova significativa"
    assert problemi == [], f"{len(problemi)} violazioni su {profili_verificati} piani veri: {problemi[:10]}"


def _discreto(cat, r, fattore_vero):
    """Coefficienti (BLOCCO R3 PARTE4) nei due proxy, al passo intero più
    vicino al fattore VERO del piano (quello che il Livello A, cercando sul
    reticolo, potrebbe scegliere per rappresentare questo stesso piatto)."""
    lo, hi = _fattori(cat, r)
    oli = _nutrienti_oli(cat, r)
    k_max = int((hi - lo) / PASSO_INFORMATO)
    k = min(max(0, round(float((fattore_vero - lo) / PASSO_INFORMATO))), k_max)
    fattore_discreto = lo + k * PASSO_INFORMATO
    out = {}
    for campo in CAMPI:
        base_hi = r.nutrienti_base[campo]
        base_lo = r.nutrienti_base[campo] - oli[campo]
        hi_val = ceil(base_hi * lo) + k * ceil(base_hi * PASSO_INFORMATO) + ceil(base_hi * PASSO_INFORMATO / 2)
        lo_val = floor(base_lo * lo) + k * floor(base_lo * PASSO_INFORMATO) - ceil(base_lo * PASSO_INFORMATO / 2)
        out[campo] = (hi_val, lo_val)
    return out, fattore_discreto


def test_nessuna_condizione_informata_esclude_un_piano_vero():
    """BLOCCO R3 PARTE4 punto 8: stessa verifica di sopra, ma per i vincoli
    "informati" (fattore a passi grossi + errore d'arrotondamento). Deve
    dare 0 violazioni; se non dà 0, fermarsi e scrivere il caso, non
    aggiustare questo test né le formule per farlo passare a forza."""
    cat = _catalogo()
    problemi = []
    profili_verificati = 0
    for pid, profilo, giorni in _piani_veri(cat):
        profili_verificati += 1
        target = proteine_minime(profilo)
        kcal_hi_sett = kcal_lo_sett = sale_lo_sett = sat_lo_sett = 0
        for gi, giorno in enumerate(giorni, 1):
            kcal_hi_g = kcal_lo_g = prot_hi_g = sale_lo_g = sat_lo_g = 0
            for pasto, r, fattore, oli, avanzo in giorno:
                vals, _ = _discreto(cat, r, fattore)
                kcal_hi_g += vals['kcal'][0]; kcal_lo_g += vals['kcal'][1]
                prot_hi_g += vals['proteine_g'][0]
                sale_lo_g += vals['sale_g'][1]
                sat_lo_g += vals['saturi_g'][1]
            if kcal_hi_g < ceil(float(profilo["kcal"]) * (1 - R.TOLLERANZA_GIORNO)):
                problemi.append((pid, gi, "kcal_floor_giorno_informato_esclude", kcal_hi_g))
            if kcal_lo_g > floor(float(profilo["kcal"]) * (1 + R.TOLLERANZA_GIORNO)):
                problemi.append((pid, gi, "kcal_ceiling_giorno_informato_esclude", kcal_lo_g))
            if prot_hi_g < ceil(float(target)):
                problemi.append((pid, gi, "proteine_giorno_informato_esclude", prot_hi_g, float(target)))
            if sale_lo_g > floor(R.SALE_GIORNO):
                problemi.append((pid, gi, "sale_giorno_informato_esclude", sale_lo_g))
            kcal_hi_sett += kcal_hi_g; kcal_lo_sett += kcal_lo_g; sale_lo_sett += sale_lo_g; sat_lo_sett += sat_lo_g
        if kcal_hi_sett < ceil(float(profilo["kcal"]) * (1 - R.TOLLERANZA_MEDIA) * R.GIORNI):
            problemi.append((pid, None, "kcal_floor_settimana_informato_esclude", kcal_hi_sett))
        if kcal_lo_sett > floor(float(profilo["kcal"]) * (1 + R.TOLLERANZA_MEDIA) * R.GIORNI):
            problemi.append((pid, None, "kcal_ceiling_settimana_informato_esclude", kcal_lo_sett))
        if sale_lo_sett > floor(R.SALE_MEDIA * R.GIORNI):
            problemi.append((pid, None, "sale_settimana_informato_esclude", sale_lo_sett))
        if 9 * R.SATURI_MEDIA.denominator * sat_lo_sett > R.SATURI_MEDIA.numerator * kcal_hi_sett:
            problemi.append((pid, None, "saturi_settimana_informato_esclude", sat_lo_sett, kcal_hi_sett))
    assert profili_verificati >= 5
    assert problemi == [], f"{len(problemi)} violazioni (informato) su {profili_verificati} piani veri: {problemi[:10]}"
