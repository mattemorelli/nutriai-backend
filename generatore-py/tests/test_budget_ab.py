from fractions import Fraction as F
from types import SimpleNamespace as NS

import pytest
from ortools.sat.python import cp_model

from quadrio_gen import budget_ab
from quadrio_gen.budget_ab import aggiungi_vincolo, annota, costo_piano, leggi_richiesta


def piano(*ingredienti):
    return {'esito': 'piano', 'giorni': [{'giorno': 1, 'pasti': [{'id': 'pranzo', 'piatti': [
        {'dish_id': 'r', 'ingredienti': [{'food_id': f, 'grammi': g} for f, g in ingredienti]}]}]}]}


def test_budget_spento_se_il_campo_manca():
    assert leggi_richiesta({'kcal': 2000}) is None


@pytest.mark.parametrize('valore', [0, -5, True, '30', None])
def test_budget_non_valido_rifiutato(valore):
    with pytest.raises(ValueError):
        leggi_richiesta({'budget_settimanale_eur': valore})


def test_coefficiente_predefinito_media_italiana():
    assert leggi_richiesta({'budget_settimanale_eur': 40}) == (F(40), F(1))
    assert leggi_richiesta({'budget_settimanale_eur': 40, 'coefficiente_prezzi': 0.865}) == (F(40), F('0.865'))


def test_costo_esatto_e_grammi_senza_prezzo_dichiarati():
    listino = {'a': F('0.002'), 'b': F('0.01')}
    costo, senza = costo_piano(piano(('a', 100), ('b', 50), ('x', 30), ('a', 0)), listino)
    assert costo == F('0.7')  # 100 g * 0,002 + 50 g * 0,01
    assert senza == {'x': 30}  # un alimento senza prezzo non diventa un risparmio nascosto


def test_coefficiente_catena_moltiplica_il_costo():
    costo, _ = costo_piano(piano(('a', 1000)), {'a': F('0.002')}, F('1.1'))
    assert costo == F('2.2')


def test_annota_nel_budget_non_cambia_il_piano():
    p = piano(('a', 1000))
    out = annota(p, {'budget_settimanale_eur': 5}, {'a': F('0.002')})
    assert out is p and out['budget']['esito'] == 'nel_budget' and out['budget']['costo_eur'] == 2.0
    assert 'costo_minimo_eur' not in out['budget']


def test_annota_budget_troppo_basso_dichiara_il_minimo_trovato():
    out = annota(piano(('a', 1000)), {'budget_settimanale_eur': 1}, {'a': F('0.002')})
    assert out['budget']['esito'] == 'budget_troppo_basso'
    assert out['budget']['costo_minimo_eur'] == 2.0 and out['budget']['minimo_dimostrato'] is False


def test_senza_budget_nessuna_annotazione_e_nessun_vincolo():
    p = piano(('a', 1000))
    assert 'budget' not in annota(p, {}, {})
    assert aggiungi_vincolo(NS(profilo={})) is None


def test_vincolo_rigido_ammette_solo_piani_nel_budget():
    # una voce finta: ricetta da 1000 g di 'a' a 0,002 euro/g = 2 euro a fattore pieno
    m = cp_model.CpModel()
    fattore = m.new_int_var(0, 2000, 'f')
    ricetta = NS(riga={'id': 'r'}, ingredienti=({'food_id': 'a', 'grams': 1000},))
    w = NS(profilo={'budget_settimanale_eur': 3}, m=m, voci=[NS(ricetta=ricetta, fattore=fattore, oli={})])
    orig = budget_ab.prezzi
    budget_ab.prezzi = lambda: {'a': F('0.002')}
    try:
        aggiungi_vincolo(w)
    finally:
        budget_ab.prezzi = orig
    m.maximize(fattore)
    s = cp_model.CpSolver()
    assert s.solve(m) == cp_model.OPTIMAL and s.value(fattore) == 1500  # 3 euro esatti


def test_listino_del_generatore_leggibile_e_positivo():
    prezzi = budget_ab.prezzi()
    assert len(prezzi) > 100 and all(p > 0 for p in prezzi.values())
