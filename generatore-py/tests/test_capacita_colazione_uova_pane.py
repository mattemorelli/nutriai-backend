import hashlib
import time
from dataclasses import replace
from pathlib import Path

import pytest

from quadrio_gen import due_fasi_calcio
from quadrio_gen.calendario import Calendario
from quadrio_gen.catalogo import carica
from quadrio_gen.metadati import UOVA_STRAPAZZATE_CON_PANE


@pytest.fixture
def colazione_con_pane():
    foto = Path(__file__).resolve().parents[2] / 'banco/catalogo/2026-12-10-dopo.json'
    catalogo = carica(foto, hashlib.sha256(foto.read_bytes()).hexdigest())
    ricetta = next(r for r in catalogo.ricette if r.riga['id'] == UOVA_STRAPAZZATE_CON_PANE)
    catalogo.ricette = [ricetta]
    catalogo.foods = {i['food_id']: catalogo.foods[i['food_id']] for i in ricetta.ingredienti}
    calendario = Calendario({
        g: {'colazione': 'a_casa' if g == 1 else 'non_richiesto',
            'pranzo': 'non_richiesto', 'cena': 'non_richiesto'}
        for g in range(1, 8)
    }, giorni_cucina=(1,), scelta='solo_colazione')
    profilo = {'eta': 30, 'sesso': 'M', 'peso_kg': 70, 'altezza_cm': 175,
               'dieta': 'onnivoro', 'attrezzi': ricetta.riga['attrezzi'],
               'cena_min': 40, 'calendario': calendario.come_dict(),
               'inizio_settimana': '2026-12-14'}
    return catalogo, {'profilo': profilo, 'kcal': 1200, 'protein_g_min': 63, 'seme': 101}


def _controlla_gradino(catalogo, richiesta):
    # La scadenza immediata lascia eseguire il controllo aritmetico senza avviare il solver.
    inizio = time.monotonic()
    return due_fasi_calcio._cerca_gradino(richiesta, catalogo, inizio, inizio, 0, 1)


def test_capacita_conta_uova_strapazzate_con_pane(colazione_con_pane):
    out = _controlla_gradino(*colazione_con_pane)
    prova = out['diagnostica']['due_fasi_tempi']['capacita']
    assert out['motivo']['status'] != 'IMPOSSIBILE_CAPACITA', prova
    assert prova['limite_kcal'] >= prova['minimo_kcal']
    assert prova['limite_media_kcal'] >= prova['minimo_media_kcal']


def test_capacita_esclude_colazione_con_pane_senza_id_approvato(colazione_con_pane):
    catalogo, richiesta = colazione_con_pane
    ricetta, = catalogo.ricette
    catalogo.ricette = [replace(ricetta, riga={**ricetta.riga, 'id': 'test-colazione-omonima'})]
    out = _controlla_gradino(catalogo, richiesta)
    assert out['motivo']['status'] == 'IMPOSSIBILE_CAPACITA'
    assert out['motivo']['capacita']['limite_kcal'] == 0
