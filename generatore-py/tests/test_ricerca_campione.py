"""La ricerca con meno piatti accesi: stesso modello, stesso seme stesso piano, prova solo a modello intero."""
import random
import time
from types import SimpleNamespace as NS

import pytest
from ortools.sat.python import cp_model

from quadrio_gen import ricerca_campione as rc


def finto(piatti=6, *, obbligo=None, cucina=(1, 2, 3, 4, 5, 6, 7), sgraditi=()):
    m, voci = cp_model.CpModel(), []
    for g in range(1, 8):
        giorno = []
        for p in range(piatti):
            s, f = m.new_bool_var(f's{g}{p}'), m.new_int_var(0, 1000, f'f{g}{p}')
            m.add(f == 0).only_enforce_if(s.Not())
            m.add(f >= 500).only_enforce_if(s)
            ricetta = NS(riga={'id': str(p), 'meal_slot': 'primo'}, pronto=False,
                         ingredienti=[{'food_id': f'a{p}', 'grams': 1}])
            voci.append(NS(giorno=g, pasto='pranzo', scelta=s, fattore=f, oli={}, ricetta=ricetta))
            giorno.append(s)
        m.add_exactly_one(giorno)
    if obbligo is not None:
        m.add(sum(v.scelta for v in voci if v.ricetta.riga['id'] == str(obbligo)) >= 1)
    return NS(m=m, vincoli_obiettivo=[], voci=voci, cucina=set(cucina), profilo={}, storico_pesi={}, hint_blocchi={}, sgraditi=set(sgraditi), sgraditi_esclusi=set(),
              gruppi_quote={str(p): None for p in range(piatti)}, gruppi_non_graditi=set())


def menu(w, seme=101, accetta=None, **opzioni):
    leggi = lambda punto: [v.ricetta.riga['id'] for v in w.voci if punto[0].boolean_value(v.scelta)]
    return rc.cerca(w, seme, time.monotonic() + 10, 2, accetta or leggi, **opzioni)


@pytest.fixture(autouse=True)
def grande(monkeypatch):
    monkeypatch.setattr(rc, 'MODELLO_PICCOLO', 0)


def test_stesso_seme_stesso_menu_e_il_modello_non_cambia():
    w = finto()
    prima = str(w.m.proto)
    assert menu(w)[0] == menu(w)[0] and len(menu(w)[0]) == 7
    assert len({tuple(menu(w, seme)[0]) for seme in range(5)}) > 1
    assert str(w.m.proto) == prima


def test_un_campione_impossibile_non_e_una_prova():
    w = finto(sgraditi={'a3'}, obbligo=3)  # nei primi tentativi il piatto non gradito è spento
    out, stato, traccia = menu(w)
    assert stato == 'piano' and '3' in out
    assert traccia[0]['stato'] == 'INFEASIBLE'


def test_impossibile_solo_a_modello_intero():
    w = finto()
    w.m.add_bool_or([])
    assert menu(w)[1] == 'INFEASIBLE'
    assert menu(w, massimo_tentativi=3)[1] == 'UNKNOWN'


def test_un_punto_scartato_dal_ricontrollo_non_ferma_la_ricerca():
    visti = []

    def accetta(punto):
        visti.append(punto)
        return 'buono' if len(visti) == 3 else None

    out, stato, traccia = menu(finto(), accetta=accetta)
    assert (out, stato, len(visti)) == ('buono', 'piano', 3)
    assert [r['tentativo'] for r in traccia] == list(range(len(traccia)))  # sempre in ordine


def test_gli_avanzi_seguono_i_giorni_di_cucina():
    w = finto(cucina=(1, 4))
    for k in range(20):
        for giorni in rc.giorni_accesi(w, (1, 1, 1), random.Random(k)).values():
            assert giorni in ({1, 2, 3}, {4, 5, 6})


def test_modello_medio_cerca_una_volta_su_tutto(monkeypatch):
    # Solo il modello intero contiene il piatto obbligato in ogni giorno: i campioni piccoli non bastano.
    monkeypatch.setattr(rc, 'MODELLO_PICCOLO', 0)
    monkeypatch.setattr(rc, 'DENSITA', ((1, 1, 1),))
    w = finto(3)
    for g in range(1, 8):
        w.m.add(sum(v.scelta for v in w.voci if v.giorno == g and v.ricetta.riga['id'] == '0') == 1)
    out, stato, traccia = rc.cerca(w, 101, time.monotonic() + 20, 2, lambda p: 'ok')
    assert (out, stato, traccia[-1]['tentativo']) == ('ok', 'piano', rc.TENTATIVO_INTERO)


@pytest.mark.parametrize('seme', range(4))
def test_se_i_non_graditi_servono_prima_si_prova_con_pochi(seme):
    # Prima, appena un piatto non gradito serviva, si smetteva di contarli (N20261224-046: 12 pasti su 14).
    w = finto(sgraditi={f'a{p}' for p in range(5)}, obbligo=0)
    out, stato, _ = menu(w, seme)
    assert stato == 'piano' and sum(p != '5' for p in out) <= rc.POCHI_NON_GRADITI
