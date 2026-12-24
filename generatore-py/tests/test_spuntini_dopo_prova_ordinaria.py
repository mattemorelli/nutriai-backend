"""Se con la quota centrale non arriva un piano, si prova la quota minima prima di dire di no."""
from types import SimpleNamespace

import pytest

from quadrio_gen import due_fasi_calcio as df
from test_spuntini_pasti_scelti import QUOTA as FLAG, catalogo, richiesta  # noqa: F401

SCELTE = ['solo_colazione', 'solo_pranzo', 'solo_cena', 'pranzo_e_cena']


def prepara(monkeypatch, con_minima, *, dimostrato=True):
    """La quota centrale è INFEASIBLE. `con_minima` è l'esito della seconda ricerca."""
    giri = []
    monkeypatch.setattr(df, '_precontrollo_quota', lambda *a, **k: {
        'quota_minima': False,
        'limite_quota_centrale': {'impossibile': False, 'limite_media_kcal': 3000, 'minimo_media_kcal': 1000},
        'limite_quota_minima': None})

    def attendi(dati, gradini, *args):
        minima = bool(dati['richiesta']['profilo'].get(FLAG))
        giri.append(minima)
        stato = con_minima if minima else 'INFEASIBLE'
        if stato == 'piano':
            return {0: ({'esito': 'piano', 'tempo_ms': 1, 'diagnostica': {}, 'avvisi': []}, None)}, False
        out = df._senza_piano(dati['richiesta'], dati['inizio'], stato)
        if stato == 'INFEASIBLE' and dimostrato:
            out['diagnostica']['due_fasi_tempi'] = {'integrale_iniziale': {'esito': 'INFEASIBLE', 'tempo_ms': 1}}
        largo = max(s for s, _ in gradini)
        altri = {s: (df._senza_piano(dati['richiesta'], dati['inizio'], 'UNKNOWN'), None) for s, _ in gradini}
        return {**altri, largo: (out, None)}, False

    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    return giri


@pytest.mark.parametrize('scelta', SCELTE)
def test_centrale_impossibile_prova_la_minima_e_trova_il_piano(monkeypatch, catalogo, scelta):
    giri = prepara(monkeypatch, 'piano')
    out = df.genera_due_fasi(richiesta('P21', scelta), catalogo)
    assert giri == [False, True]
    assert out['esito'] == 'piano'
    assert out['diagnostica']['quota_centrale_impossibile_dimostrata'] is True


@pytest.mark.parametrize('scelta', SCELTE)
def test_due_calendari_impossibili_sono_una_risposta_definitiva(monkeypatch, catalogo, scelta):
    giri = prepara(monkeypatch, 'INFEASIBLE')
    out = df.genera_due_fasi(richiesta('P21', scelta), catalogo)
    assert giri == [False, True]
    assert out['stato_ricerca'] == 'impossibilita_dimostrata'
    assert out['ricerca_esaurita'] is True
    assert out['motivo']['codice'] == 'VINCOLI_INCOMPATIBILI'
    assert 'riducendo' in out['motivo']['frase'] and 'smaller share' in out['motivo']['frase_en']
    assert 'riprova' not in out['motivo']['frase']


@pytest.mark.parametrize('scelta', SCELTE)
def test_minima_non_conclusa_invitano_a_riprovare(monkeypatch, catalogo, scelta):
    prepara(monkeypatch, 'UNKNOWN')
    out = df.genera_due_fasi(richiesta('P21', scelta), catalogo)
    assert out['motivo']['status'] == 'UNKNOWN'
    assert out['ricerca_esaurita'] is False
    assert 'riprova' in out['motivo']['frase']


@pytest.mark.parametrize('scelta', SCELTE)
def test_senza_prova_del_gradino_largo_non_si_dichiara_impossibile(monkeypatch, catalogo, scelta):
    giri = prepara(monkeypatch, 'INFEASIBLE', dimostrato=False)
    out = df.genera_due_fasi(richiesta('P21', scelta), catalogo)
    assert giri == [False, True]
    assert out['motivo']['status'] == 'UNKNOWN'


@pytest.mark.parametrize('scelta,minima,step,attesa', [
    ('solo_cena', True, 6, 29.65),      # la prova con la quota minima sul gradino largo usa tutto il tempo rimasto
    ('solo_pranzo', True, 6, 29.65),
    ('solo_cena', True, 0, 14.825),     # gli altri gradini cercano il piano come prima
    ('solo_cena', False, 6, 14.825),
    ('pranzo_e_cena', True, 6, 14.825),
])
def test_finestra_della_prova_con_minima(monkeypatch, catalogo, scelta, minima, step, attesa):
    istante, finestre = 100., []

    def esegui(request, w, inizio, scadenza, prove, **opzioni):
        nonlocal istante
        finestre.append(scadenza - istante)
        istante = scadenza
        return None

    monkeypatch.setattr(df, 'time', SimpleNamespace(monotonic=lambda: istante))
    monkeypatch.setattr(df.ab, 'ModelloAB', lambda *args: SimpleNamespace())
    monkeypatch.setattr(df.servizio_ab, 'esegui_modello', esegui)
    monkeypatch.setattr(df, 'RICERCA_A_CAMPIONE', False)  # prova della vecchia ricerca in due fasi
    r = richiesta('P06', scelta)
    r['profilo'][FLAG] = minima
    df._cerca_gradino(r, catalogo, 100., 130., step, 3)
    assert finestre == [pytest.approx(attesa)]
