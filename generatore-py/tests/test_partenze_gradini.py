import json
import time

import pytest

from quadrio_gen import due_fasi_calcio as df, sessioni_remote


def test_schema_di_default_e_tutti_insieme():
    assert df.SCHEMA_GRADINI_DEFAULT == 'tutti_insieme'
    assert df.gradini_e_partenze(3342) == (df.GRADINI_CON_D, ((0.0, df.GRADINI_CON_D, ()),))
    assert df.gradini_e_partenze(1414) == (df.GRADINI_PARALLELI, ((0.0, df.GRADINI_PARALLELI, ()),))


def test_schema_ab_prima_resta_selezionabile():
    assert df.gradini_e_partenze(3342, 'AB_prima')[1] == (
        (0.0, ((0, 3), (2, 2)), ()), (df.PARTENZA_AB_PRIMA_S, ((6, 3), (7, 2)), (0, 2)))


@pytest.mark.parametrize('kcal', [1414, 3342])
@pytest.mark.parametrize('schema', ['AB_prima', 'A_solo'])
def test_schemi_restano_entro_i_worker_totali(kcal, schema):
    gradini, gruppi = df.gradini_e_partenze(kcal, schema)
    assert sum(w for _, w in gradini) <= df.WORKER_TOTALI
    assert sorted(s for _, membri, _ in gruppi for s, _ in membri) == sorted(s for s, _ in gradini)
    a = dict(gradini)[0]
    if schema == 'A_solo':
        assert a == df.WORKER_A_SOLO and all(w < a for s, w in gradini if s)
    else:
        assert a > dict(gradini)[2]


@pytest.fixture
def finti(monkeypatch):
    """Gradini finti: ogni passo risponde dopo un ritardo con piano o senza."""
    lanciati = []
    risposte = {}

    class Figlio:
        pid = 0
        returncode = 0

    def popen(*args, **kw):
        return Figlio()

    def leggi(figlio, ingresso, conserva):
        dati = json.loads(ingresso)
        lanciati.append((dati['passo'], dati['worker'], time.monotonic() - dati['inizio']))
        ritardo, piano = risposte[dati['passo']]
        time.sleep(ritardo)
        return time.monotonic(), {'esito': 'piano' if piano else 'impossibile'}, None

    monkeypatch.setattr(df.subprocess, 'Popen', popen)
    monkeypatch.setattr(df, '_leggi_gradino', leggi)
    monkeypatch.setattr(sessioni_remote, 'interrompi', lambda *a, **k: None)
    monkeypatch.setattr(sessioni_remote, 'chiudi', lambda *a, **k: None)
    return lanciati, risposte


def _attendi(gruppi, durata=0.6):
    inizio = time.monotonic()
    partenze = {'gruppi': gruppi, 'non_avviati': set()}
    gradini = tuple(g for _, membri, _ in gruppi for g in membri)
    ricevuti, _ = df._attendi_gradini({'richiesta': {}, 'inizio': inizio}, gradini, inizio + durata, partenze)
    return ricevuti, partenze['non_avviati']


def test_ab_prima_non_avvia_c_e_d_se_b_ha_gia_un_piano(finti):
    lanciati, risposte = finti
    risposte.update({0: (0.5, False), 2: (0.02, True), 6: (0.01, True), 7: (0.01, True)})
    ricevuti, non_avviati = _attendi(((0.0, ((0, 3), (2, 2)), ()), (0.1, ((6, 3), (7, 2)), (0, 2))))
    assert sorted(s for s, _, _ in lanciati) == [0, 2]
    assert non_avviati == {6, 7}
    assert ricevuti[2][0]['esito'] == 'piano'


def test_ab_prima_avvia_c_e_d_al_loro_orario_se_manca_un_piano(finti):
    lanciati, risposte = finti
    risposte.update({0: (0.5, False), 2: (0.5, False), 6: (0.05, True), 7: (0.05, False)})
    ricevuti, non_avviati = _attendi(((0.0, ((0, 3), (2, 2)), ()), (0.1, ((6, 3), (7, 2)), (0, 2))))
    partenze = {s: t for s, _, t in lanciati}
    assert set(partenze) == {0, 2, 6, 7} and not non_avviati
    assert partenze[6] >= 0.1 and partenze[7] >= 0.1 and partenze[0] < 0.1
    assert ricevuti[6][0]['esito'] == 'piano'


def test_piano_di_a_chiude_tutto_e_non_avvia_i_gruppi_successivi(finti):
    lanciati, risposte = finti
    risposte.update({0: (0.02, True), 2: (0.02, False), 6: (0.01, True)})
    ricevuti, non_avviati = _attendi(((0.0, ((0, 4),), ()), (0.2, ((2, 3), (6, 3)), (0,))))
    assert [s for s, _, _ in lanciati] == [0]
    assert non_avviati == {2, 6}
    assert ricevuti[0][0]['esito'] == 'piano'


def test_schema_b_prima_anticipa_l_ultimo_gradino_solo_per_le_calorie_alte():
    gradini, gruppi = df.gradini_e_partenze(3500, 'B_prima')
    assert [step for step, _ in gradini] == [0, 2, 6, 7]
    assert gruppi == ((0.0, ((2, 2), (7, 2)), ()), (df.PARTENZA_B_PRIMA_S, ((0, 3), (6, 3)), ()))
    gradini, gruppi = df.gradini_e_partenze(2900, 'B_prima')
    assert [step for step, _ in gradini] == [0, 2, 6]
    assert gruppi == ((0.0, ((2, 3),), ()), (df.PARTENZA_B_PRIMA_S, ((0, 4), (6, 3)), ()))


def test_thread_per_solve_resta_entro_i_core():
    from quadrio_gen import solve_scadenza
    assert df.thread_per_solve(len(df.gradini_e_partenze(2900)[0])) == 3
    assert df.thread_per_solve(len(df.gradini_e_partenze(3500)[0])) == solve_scadenza.THREAD_CP_SAT == 2
    assert 3 * len(df.gradini_e_partenze(2900)[0]) <= 10 and 2 * len(df.gradini_e_partenze(3500)[0]) <= 10


def test_se_nessuno_lavora_il_gruppo_dopo_parte_subito(finti):
    # Il primo gradino si arrende in pochi secondi: aspettare l'orario del secondo gruppo era tempo perso.
    lanciati, risposte = finti
    risposte.update({0: (0.02, False), 2: (0.02, False), 6: (0.02, True)})
    ricevuti, non_avviati = _attendi(((0.0, ((0, 4),), ()), (0.5, ((2, 3), (6, 3)), (0,))))
    partenze = {s: t for s, _, t in lanciati}
    assert set(partenze) == {0, 2, 6} and not non_avviati
    assert partenze[2] < 0.3 and partenze[6] < 0.3
    assert ricevuti[6][0]['esito'] == 'piano'
