from contextlib import nullcontext
from types import SimpleNamespace

import pytest

from quadrio_gen import ab, due_fasi_calcio as df, servizio_ab


@pytest.mark.parametrize('altro_esito', ['IMPOSSIBILE_CAPACITA', 'UNKNOWN', 'INTERROTTO', 'piano'])
def test_coordinatore_conserva_la_prova_infeasible_dell_integrale_iniziale(monkeypatch, altro_esito):
    richiesta = {'kcal': 1600, 'seme': 101, 'protein_g_min': 66}
    istante = 100.
    solve, proiezioni = [], []

    def integrale(request, modello, inizio, scadenza, prove, *, seme_solver, hint_integrale):
        nonlocal istante
        solve.append(modello.step)
        istante += .25
        return None  # servizio_ab.esegui_modello restituisce None per INFEASIBLE.

    def proiezione(modello, seme, scadenza, **kwargs):
        nonlocal istante
        proiezioni.append(modello.step)
        istante = scadenza + df.TOT_S
        return {}

    def attendi(dati, gradini, scadenza):
        risultati = {}
        for step, workers in gradini:
            if step == ab.PASSO_C:
                out = df._cerca_gradino(richiesta, None, dati['inizio'], dati['deadline'], step, workers)
            elif altro_esito == 'piano' and step == 2:
                out = {'esito': 'piano', 'gradino': {'id': 'AB_2'}, 'tempo_ms': 100, 'diagnostica': {}}
            else:
                stato = altro_esito if step == 2 and altro_esito != 'piano' else 'IMPOSSIBILE_CAPACITA'
                out = df._senza_piano(richiesta, dati['inizio'], stato)
            risultati[step] = out, None
        return risultati, altro_esito == 'INTERROTTO'

    monkeypatch.setattr(df, 'time', SimpleNamespace(monotonic=lambda: istante))
    monkeypatch.setattr(servizio_ab, 'prepara_richiesta', lambda request, cat: (cat, request, []))
    monkeypatch.setattr(df.capacita_ab, 'limite', lambda *args: {'impossibile': False})
    monkeypatch.setattr(ab, 'contesto', lambda *args: nullcontext())
    monkeypatch.setattr(ab, 'ModelloAB', lambda *args: SimpleNamespace(step=args[-1]))
    monkeypatch.setattr(servizio_ab, 'esegui_modello', integrale)
    monkeypatch.setattr(df, '_fase1', proiezione)
    monkeypatch.setattr(df, '_prepara_hint_integrale', lambda *args, **kwargs: ({}, df.NON_FATTIBILE))
    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    monkeypatch.setattr(df, 'RICERCA_A_CAMPIONE', False)  # prova della vecchia ricerca in due fasi

    out = df.genera_due_fasi(richiesta, None, schema_gradini='tutti_insieme')

    if altro_esito == 'piano':
        assert out['esito'] == 'piano'
        assert out['gradino']['id'] == 'AB_2'
    else:
        assert out['motivo']['status'] == 'INFEASIBLE'
        assert out['motivo']['chiusura'] == 'impossibilita_dimostrata'
    assert solve == [ab.PASSO_C]
    assert proiezioni == []
    gradini = out['diagnostica']['gradini_paralleli']
    assert gradini[1]['status'] == ('PIANO' if altro_esito == 'piano' else altro_esito)
    prova = gradini[2]
    assert prova['id'] == f'AB_{ab.PASSO_C}'
    assert prova['status'] == 'INFEASIBLE'
    assert prova['tempo_ms'] == 250
    assert prova['integrale_iniziale'] == {'esito': 'INFEASIBLE', 'tempo_ms': 250}


def test_prova_del_solo_gradino_stretto_non_vale_come_impossibilita(monkeypatch):
    """INFEASIBLE sul gradino 0 (senza allentamenti) non esclude i gradini piu' larghi non conclusi."""
    richiesta = {'kcal': 1600, 'seme': 101, 'protein_g_min': 66}
    istante = 100.

    def integrale(request, modello, inizio, scadenza, prove, *, seme_solver, hint_integrale):
        nonlocal istante
        istante += .25
        return None

    def attendi(dati, gradini, scadenza):
        risultati = {}
        for step, workers in gradini:
            if step == 0:
                out = df._cerca_gradino(richiesta, None, dati['inizio'], dati['deadline'], step, workers)
            else:
                out = df._senza_piano(richiesta, dati['inizio'], 'UNKNOWN')
            risultati[step] = out, None
        return risultati, False

    monkeypatch.setattr(df, 'time', SimpleNamespace(monotonic=lambda: istante))
    monkeypatch.setattr(servizio_ab, 'prepara_richiesta', lambda request, cat: (cat, request, []))
    monkeypatch.setattr(df.capacita_ab, 'limite', lambda *args: {'impossibile': False})
    monkeypatch.setattr(ab, 'contesto', lambda *args: nullcontext())
    monkeypatch.setattr(ab, 'ModelloAB', lambda *args: SimpleNamespace(step=args[-1]))
    monkeypatch.setattr(servizio_ab, 'esegui_modello', integrale)
    monkeypatch.setattr(df, '_prepara_hint_integrale', lambda *args, **kwargs: ({}, df.NON_FATTIBILE))
    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    monkeypatch.setattr(df, 'RICERCA_A_CAMPIONE', False)  # prova della vecchia ricerca in due fasi

    out = df.genera_due_fasi(richiesta, None, schema_gradini='tutti_insieme')

    assert out['motivo']['status'] == 'UNKNOWN'
