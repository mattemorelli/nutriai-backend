from time import monotonic
from types import SimpleNamespace

import pytest

from quadrio_gen import due_fasi_calcio as df
from quadrio_gen.calendario import FLAG_SPUNTINI_PASTI_SCELTI


@pytest.mark.parametrize('stati,atteso', [
    (['INFEASIBLE', 'INFEASIBLE'], 'INFEASIBLE'),
    (['UNKNOWN', 'INFEASIBLE'], 'UNKNOWN'),
    (['UNKNOWN', 'PIANO'], 'PIANO'),
])
def test_integrale_pranzo_cena_richiede_entrambi_i_calendari(monkeypatch, stati, atteso):
    richiesta = {'profilo': {}, 'seme': 303, 'protein_g_min': 96, 'kcal': 2900}
    chiamate = []

    def solve(req, cat, inizio, fine, passo, spuntini, seme):
        chiamate.append((spuntini, passo))
        stato = stati[len(chiamate) - 1]
        piano = {'esito': 'piano', 'diagnostica': {}} if stato == 'PIANO' else None
        return piano, {'stato': stato}

    monkeypatch.setattr(df, '_risolvi_pranzo_cena', solve, raising=False)
    inizio = monotonic()
    out, tentativi = df._integrale_pranzo_cena(richiesta, None, inizio, inizio + 57, 6)
    assert chiamate == [(False, 6), (True, 6)]
    assert [dato['stato'] for dato in tentativi] == stati
    assert FLAG_SPUNTINI_PASTI_SCELTI not in richiesta['profilo']
    if atteso == 'UNKNOWN':
        assert out is None
    elif atteso == 'PIANO':
        assert out['esito'] == 'piano'
    else:
        assert out['ricerca_esaurita']
        assert out['motivo']['status'] == 'INFEASIBLE'
        assert out['motivo']['codice'] == 'VINCOLI_INCOMPATIBILI'


def test_nessun_pasto_attivo_non_avvia_integrale(monkeypatch):
    from quadrio_gen.calendario import da_profilo_banco

    profilo = {'giorni_cucina': [1, 2, 3, 4, 5, 6, 7], 'pranzo_fuori': False}
    calendario = da_profilo_banco(profilo, scelta='pranzo_e_cena').come_dict()
    for pasti in calendario['stati'].values():
        pasti.update(pranzo='fuori', cena='fuori')
    richiesta = {'profilo': {**profilo, 'calendario': calendario},
                 'seme': 101, 'kcal': 2400, 'protein_g_min': 90}
    monkeypatch.setattr(df, '_precontrollo_spuntini', lambda *args: {
        'spuntini_aggiunti': False, 'limite_con_spuntini': None,
        'limite_senza_spuntini': {'impossibile': False, 'minimo_media_kcal': 0},
    })

    def attendi(dati, gradini, *args):
        return {passo: (df._senza_piano(richiesta, dati['inizio'], 'UNKNOWN'), None)
                for passo, _ in gradini}, False

    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    catalogo = SimpleNamespace(fotografia={}, classificazione={})
    assert df._genera_due_fasi(richiesta, catalogo)['motivo']['status'] == 'UNKNOWN'
