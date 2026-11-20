"""Decisione D1 (20/11/2026): le finestre lunghe della fase 1 durano 6 s.

Con più di 5 s residui all'inizio della fase 1, risolvi_ab apre il ramo della
proiezione (ab.py, suggerisci_proiezione); con le finestre brevi da 1,5 s no.
"""
import time

import pytest

from quadrio_gen import ab, due_fasi_calcio as df, punto_iniziale_ab, rilassamento_conflitti, servizio_ab
from quadrio_gen.catalogo import carica

from test_due_fasi_calcio import richiesta_profilo


class Proiezione(Exception):
    pass


class PuntoIniziale(Exception):
    pass


def test_finestre_lunghe_della_fase_1_durano_6_s():
    assert df.FASE1_S == (6.0, 1.5)
    # Residuo che risolvi_ab vede all'inizio di una finestra lunga, lontano dalla fine della ricerca.
    assert df.FASE1_S[0] - df.RISERVA_FASE_S > 5


@pytest.fixture(scope='module')
def modello_p07():
    richiesta = richiesta_profilo('P07', 152)
    cat0 = carica(richiesta['fotografia'], richiesta['fotografia_sha256'])
    cat, profilo, componenti = servizio_ab.prepara_richiesta(richiesta, cat0)
    with ab.contesto(profilo, 0, componenti):
        w = ab.ModelloAB(cat, profilo, richiesta['seme'], richiesta['protein_g_min'], False, 0)
        w.num_workers_ricerca = 3
        yield w


@pytest.mark.parametrize(('finestra', 'atteso'), [(0, Proiezione), (1, PuntoIniziale)])
def test_il_ramo_della_proiezione_si_apre_solo_nelle_finestre_lunghe(monkeypatch, modello_p07, finestra, atteso):
    def proiezione(*a, **k):
        raise Proiezione

    def punto_iniziale(*a, **k):
        raise PuntoIniziale

    monkeypatch.setattr(rilassamento_conflitti, 'modello', proiezione)
    monkeypatch.setattr(punto_iniziale_ab, 'prepara', punto_iniziale)
    scadenza = time.monotonic() + df.FASE1_S[finestra] - df.RISERVA_FASE_S
    with pytest.raises(atteso):
        modello_p07.risolvi_ab(scadenza)
