"""Contratto del replay offline del Blocco 3b."""
import importlib.util
from pathlib import Path
import time

import pytest
from ortools.sat.python import cp_model


@pytest.fixture
def diagnosi():
    file = Path(__file__).resolve().parents[2] / 'banco/diagnosi-3b.py'
    spec = importlib.util.spec_from_file_location('diagnosi_3b', file)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_bersagli_corrispondono_alle_41_richieste(diagnosi):
    casi = diagnosi.bersagli()
    assert len(casi) == len(set(casi)) == 41
    assert sum(tipo == 'pranzo_e_cena' for _, _, tipo in casi) == 27
    assert casi[:3] == [('P05', seme, 'pranzo_e_cena') for seme in (101, 202, 303)]
    assert {profilo for profilo, _, tipo in casi if tipo == 'media'} == set(diagnosi.banco.PROFILI_BUDGET)


def test_il_rilascio_non_tocca_il_modello_originale(diagnosi):
    m = cp_model.CpModel()
    x = m.new_bool_var('x')
    indice = m.add(x == 1).index
    m.add(x == 0)
    originale = str(m.proto)
    _, intero = diagnosi.risolvi(m, 101, time.monotonic() + 2, workers=1)
    copia = diagnosi.senza_regola(m, [indice])
    _, diagnosi_sola = diagnosi.risolvi(copia, 101, time.monotonic() + 2, workers=1)
    assert intero['stato'] == 'INFEASIBLE'
    assert diagnosi_sola['stato'] in ('OPTIMAL', 'FEASIBLE')
    assert str(m.proto) == originale


def test_nucleo_sufficiente_con_tutte_le_regole_attive(diagnosi):
    m = cp_model.CpModel()
    x = m.new_int_var(0, 3, 'x')
    a = m.add(x >= 2).index
    b = m.add(x <= 1).index
    c = m.add(x >= 0).index
    risultato = diagnosi.nucleo(m, {'minimo': [a], 'tetto': [b], 'dominio': [c]},
                                101, time.monotonic() + 2)
    assert risultato['stato'] == 'INFEASIBLE'
    assert set(risultato['regole']) == {'minimo', 'tetto'}
    assert not m.proto.assumptions


@pytest.mark.parametrize('stati,piano,atteso', [
    (['INFEASIBLE', 'UNKNOWN'], None, 'UNKNOWN'),
    (['INFEASIBLE', 'INFEASIBLE'], None, 'INFEASIBLE'),
    (['OPTIMAL', 'UNKNOWN'], None, 'UNKNOWN'),
    (['OPTIMAL'], {'esito': 'PASSA'}, 'PIANO'),
])
def test_esito_richiede_tutti_i_calendari_o_un_piano_validato(diagnosi, stati, piano, atteso):
    assert diagnosi.esito_corsa([{'stato': s} for s in stati], piano) == atteso


def test_suggerimento_storico_usa_indici_del_modello_senza_fissarli(diagnosi, monkeypatch):
    from types import SimpleNamespace
    m = cp_model.CpModel()
    v = m.new_bool_var('scelta')
    w = SimpleNamespace(m=m, profilo={}, hint_blocchi={})

    def blocchi(vista):
        assert vista.profilo['bloccati'] == [{'giorno': 1, 'pasti': []}]
        vista.regola('scelte_utente', v == 1)
        vista.hint_blocchi = {v.index: 1}

    monkeypatch.setattr(diagnosi.blocchi_ab, 'aggiungi', blocchi)
    originale = str(m.proto)
    assert diagnosi.suggerimento(w, {'giorni': [{'giorno': 1, 'pasti': [], 'kcal': 1800}]}) == {v.index: 1}
    assert str(m.proto) == originale


def test_risposta_nessun_piano_collega_le_due_prove_integrali(diagnosi):
    req = {'seme': 202, 'kcal': 2900, 'protein_g_min': 100, 'profilo': {'id': 'P09'}}
    integrali = [
        {'modalita': modo, 'stato': 'INFEASIBLE', 'gradino': 6, 'solver_s': tempo}
        for modo, tempo in (('senza_spuntini', 8.897), ('con_spuntini', 20.595))
    ]
    risposta = diagnosi.risposta_integrale(req, time.monotonic(), diagnosi.PASTI, integrali)
    assert risposta['esito'] == 'impossibile'
    assert risposta['ricerca_esaurita']
    assert risposta['motivo']['status'] == 'INFEASIBLE'
    assert risposta['motivo']['codice_app'] == 'VINCOLI_INCOMPATIBILI'
    assert not risposta['motivo']['minimo_dimostrato']
    assert risposta['motivo']['kcal_profilo'] == 2900
    assert risposta['diagnostica']['prove_modello_integrale'] == integrali


@pytest.mark.parametrize('modo,stato,passo', [
    ('senza_spuntini', 'INFEASIBLE', 6),
    ('con_spuntini', 'UNKNOWN', 6),
    ('con_spuntini', 'INFEASIBLE', 0),
])
def test_risposta_nessun_piano_richiede_entrambi_i_modelli_completi(diagnosi, modo, stato, passo):
    req = {'seme': 202, 'kcal': 2900, 'protein_g_min': 100, 'profilo': {'id': 'P09'}}
    integrali = [
        {'modalita': 'senza_spuntini', 'stato': 'INFEASIBLE', 'gradino': 6},
        {'modalita': modo, 'stato': stato, 'gradino': passo},
    ]
    assert diagnosi.risposta_integrale(req, time.monotonic(), diagnosi.PASTI, integrali) is None


def test_risposta_budget_dal_modello_con_tetto_senza_inventare_un_minimo(diagnosi):
    req = {'seme': 101, 'kcal': 3200, 'protein_g_min': 100, 'profilo': {'id': 'P06'}}
    integrali = [{'modalita': 'con_tetto', 'stato': 'INFEASIBLE', 'gradino': 6}]
    assert diagnosi.risposta_integrale(req, time.monotonic(), 'bassa', integrali, tetto=91.168) is None
    risposta = diagnosi.risposta_integrale(req, time.monotonic(), 'bassa', integrali,
                                          tetto=91.168, costo_testimone=99.99)
    motivo = risposta['motivo']
    assert risposta['ricerca_esaurita']
    assert motivo['codice'] == 'BUDGET_TROPPO_BASSO'
    assert motivo['limite_eur'] == 91.168
    assert motivo['costo_minimo_eur'] == 99.99
    assert not motivo['minimo_dimostrato']
    integrali[0]['modalita'] = 'senza_tetto'
    assert diagnosi.risposta_integrale(req, time.monotonic(), 'bassa', integrali,
                                      tetto=91.168, costo_testimone=99.99) is None


def test_impronta_copre_i_vincoli_indipendentemente_da_hint_e_obiettivo(diagnosi):
    m = cp_model.CpModel()
    x = m.new_bool_var('x')
    m.add(x == 1)
    impronta = diagnosi.impronta_integrale(m)
    m.add_hint(x, 0)
    m.minimize(x)
    originale = str(m.proto)
    assert diagnosi.impronta_integrale(m) == impronta
    assert str(m.proto) == originale
    m.add(x == 0)
    assert diagnosi.impronta_integrale(m) != impronta
