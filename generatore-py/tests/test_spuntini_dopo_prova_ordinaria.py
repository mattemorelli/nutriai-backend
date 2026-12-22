"""Se il calendario ordinario è impossibile, gli spuntini vanno provati prima di dire di no."""
import pytest

from quadrio_gen import due_fasi_calcio as df
from test_spuntini_pasti_scelti import FLAG, catalogo, richiesta  # noqa: F401

SCELTE = ['solo_colazione', 'solo_pranzo', 'solo_cena', 'pranzo_e_cena']


def prepara(monkeypatch, con_spuntini, *, dimostrato=True):
    """Il calendario ordinario è INFEASIBLE. `con_spuntini` è l'esito della seconda ricerca."""
    giri = []
    monkeypatch.setattr(df, '_precontrollo_spuntini', lambda *a, **k: {
        'spuntini_aggiunti': False,
        'limite_senza_spuntini': {'impossibile': False, 'limite_media_kcal': 3000, 'minimo_media_kcal': 1000},
        'limite_con_spuntini': None})

    def attendi(dati, gradini, *args):
        spuntini = bool(dati['richiesta']['profilo'].get(FLAG))
        giri.append(spuntini)
        stato = con_spuntini if spuntini else 'INFEASIBLE'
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
def test_ordinario_impossibile_prova_gli_spuntini_e_trova_il_piano(monkeypatch, catalogo, scelta):
    giri = prepara(monkeypatch, 'piano')
    out = df.genera_due_fasi(richiesta('P21', scelta), catalogo)
    assert giri == [False, True]
    assert out['esito'] == 'piano'
    assert out['diagnostica']['ordinario_impossibile_dimostrato'] is True


@pytest.mark.parametrize('scelta', SCELTE)
def test_due_calendari_impossibili_sono_una_risposta_definitiva(monkeypatch, catalogo, scelta):
    giri = prepara(monkeypatch, 'INFEASIBLE')
    out = df.genera_due_fasi(richiesta('P21', scelta), catalogo)
    assert giri == [False, True]
    assert out['stato_ricerca'] == 'impossibilita_dimostrata'
    assert out['ricerca_esaurita'] is True
    assert out['motivo']['codice'] == 'VINCOLI_INCOMPATIBILI'
    assert 'spuntini' in out['motivo']['frase'] and 'snacks' in out['motivo']['frase_en']
    assert 'riprova' not in out['motivo']['frase']


@pytest.mark.parametrize('scelta', SCELTE)
def test_spuntini_non_conclusi_invitano_a_riprovare(monkeypatch, catalogo, scelta):
    prepara(monkeypatch, 'UNKNOWN')
    out = df.genera_due_fasi(richiesta('P21', scelta), catalogo)
    assert out['motivo']['status'] == 'UNKNOWN'
    assert out['ricerca_esaurita'] is False
    assert 'riprova' in out['motivo']['frase']


@pytest.mark.parametrize('scelta', SCELTE)
def test_senza_prova_del_gradino_largo_non_si_dichiara_impossibile(monkeypatch, catalogo, scelta):
    giri = prepara(monkeypatch, 'piano', dimostrato=False)
    out = df.genera_due_fasi(richiesta('P21', scelta), catalogo)
    assert giri == [False]
    assert out['motivo']['status'] == 'UNKNOWN'
