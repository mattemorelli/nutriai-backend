from fractions import Fraction
from math import ceil

import pytest
from ortools.sat.python import cp_model

from quadrio_gen import regole as R
from quadrio_gen.calendario import da_profilo_banco, percentuali_pasti
from quadrio_gen.energia_disponibile import aggiungi
from quadrio_gen.modello import Settimana, proteine_minime
from test_conflitti import PROFILI, catalogo, leggi


# Quote centrali misurate per la fascia di P11 (dati/quote-pasti.json), al posto delle vecchie 20/40/40.
QUOTE_P11 = {pasto: Fraction(n, 100) for pasto, n in percentuali_pasti(PROFILI["P11"]["kcal"]).items()}


@pytest.fixture(scope="module", params=[
    ("tutti", (), Fraction(1)),
    ("pranzo_e_cena", (7,), QUOTE_P11["pranzo"] + QUOTE_P11["cena"]),
    ("solo_pranzo", tuple(range(1, 8)), Fraction(0)),
], ids=["tutti", "pranzo-e-cena-con-giorno-vuoto", "nessun-pasto"])
def proiezione(request, catalogo):
    scelta, giorni_vuoti, quota = request.param
    profilo = PROFILI["P11"]
    calendario = da_profilo_banco(profilo, scelta=scelta).come_dict()
    for g in giorni_vuoti:
        calendario["stati"][str(g)] = dict.fromkeys(("colazione", "pranzo", "cena"), "fuori")
    w = Settimana(catalogo, profilo["kcal"], {**profilo, "calendario": calendario},
                  101, diagnostica=True)
    m = cp_model.CpModel()
    idx = {a.index: m.new_bool_var(a.name) for a in w.assunzioni.values()}
    idx.update({v.scelta.index: m.new_bool_var(v.scelta.name) for v in w.voci})
    energie = aggiungi(w, m, idx)
    quote = [0 if g in giorni_vuoti else quota for g in range(1, 8)]
    return w, m, idx, energie, quote


def vincoli_lineari(m, guardie):
    return [c.linear for c in m.proto.constraints
            if c.has_linear() and set(leggi(c.enforcement_literal)) == guardie]


def test_fasce_caloriche_giornaliere_e_settimanali(proiezione):
    w, m, idx, energie, quote = proiezione
    kcal = PROFILI["P11"]["kcal"]
    massimi = [ceil((kcal*q*(1+R.TOLLERANZA_GIORNO)-R.MARGINE_KCAL)*1000)
               if q else 0 for q in quote]
    assert [leggi(e.proto.domain) for e in energie] == [[0, hi] for hi in massimi]

    guardia = idx[w.assunzioni["calorie"].index].index
    vincoli = vincoli_lineari(m, {guardia})
    limiti = [(leggi(c.vars), leggi(c.domain)) for c in vincoli
              if all(i in {e.index for e in energie} for i in leggi(c.vars))]
    for e, quota in zip(energie, quote):
        giornalieri = [dom[0] for vv, dom in limiti if vv == [e.index]]
        assert giornalieri == ([ceil((kcal*quota*(1-R.TOLLERANZA_GIORNO)+R.MARGINE_KCAL)*1000)]
                               if quota else [])

    settimanali = [dom for vv, dom in limiti if len(vv) > 1]
    D = sum(quote)
    tolleranza = R.TOLLERANZA_MEDIA if D == 7 else Fraction(3, 100)
    if D:
        assert [settimanali[0][0], settimanali[1][-1]] == [
            ceil((kcal*(1-tolleranza)+R.MARGINE_KCAL)*D*1000),
            ceil((kcal*(1+tolleranza)-R.MARGINE_KCAL)*D*1000) + sum(q > 0 for q in quote),
        ]
    else:
        assert settimanali == []


def test_minimo_proteico_giornaliero(proiezione):
    w, m, idx, _, quote = proiezione
    guardie = {idx[w.assunzioni[k].index].index for k in ("porzioni", "proteine_minime")}
    minimi = [leggi(c.domain)[0] for c in vincoli_lineari(m, guardie)]
    pmin = proteine_minime(PROFILI["P11"])
    assert minimi == [ceil((pmin*q+R.MARGINE_G)*1_000_000) for q in quote if q]


def test_fasce_caloriche_per_pasto(proiezione):
    w, m, idx, _, quote = proiezione
    pasti = {i: v for i, v in enumerate(m.proto.variables)
             if v.name.startswith("energia_pasto_disponibile_")}
    if all(q == 1 for q in quote) or not any(quote):
        assert pasti == {}
        return
    assert {v.name for v in pasti.values()} == {
        f"energia_pasto_disponibile_{g}_{pasto}"
        for g, q in enumerate(quote, 1) if q for pasto in ("pranzo", "cena")
    }
    guardia = idx[w.assunzioni["calorie"].index].index
    minimi = {leggi(c.vars)[0]: leggi(c.domain)[0] for c in vincoli_lineari(m, {guardia})
              if len(c.vars) == 1 and c.vars[0] in pasti}
    for pasto in ("pranzo", "cena"):
        obiettivo = PROFILI["P11"]["kcal"] * QUOTE_P11[pasto]
        indici = {i for i, v in pasti.items() if v.name.endswith(pasto)}
        assert indici <= set(minimi)
        assert {minimi[i] for i in indici} == {ceil((obiettivo*Fraction(4, 5)+R.MARGINE_KCAL)*1000)}
        assert {leggi(pasti[i].domain)[-1] for i in indici} == {
            ceil((obiettivo*Fraction(6, 5)-R.MARGINE_KCAL)*1000)
        }
