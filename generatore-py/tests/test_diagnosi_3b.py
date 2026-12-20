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
        assert vista.profilo['bloccati'] == ['giorno']
        vista.regola('scelte_utente', v == 1)
        vista.hint_blocchi = {v.index: 1}

    monkeypatch.setattr(diagnosi.blocchi_ab, 'aggiungi', blocchi)
    originale = str(m.proto)
    assert diagnosi.suggerimento(w, {'giorni': ['giorno']}) == {v.index: 1}
    assert str(m.proto) == originale
