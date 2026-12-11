import hashlib
import json
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from quadrio_gen.ab import ModelloAB, contesto
from quadrio_gen.catalogo import carica
from quadrio_gen.formato import piano
from quadrio_gen.servizio_ab import prepara_richiesta


ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def catalogo():
    foto = ROOT / 'banco/catalogo/2026-12-10-dopo.json'
    return carica(foto, hashlib.sha256(foto.read_bytes()).hexdigest())


def test_colazione_ammette_pane_solo_con_il_piatto_approvato(catalogo):
    ricetta = next(r for r in catalogo.ricette if r.riga['name'] == 'Uova strapazzate con pane')
    altra_preparazione = replace(ricetta, riga={**ricetta.riga, 'id': 'test-pane-frittata',
                                                'name': 'Frittata con pane'})
    nome_senza_uova = replace(
        ricetta,
        riga={**ricetta.riga, 'id': 'test-pane-senza-uova'},
        ingredienti=tuple(i for i in ricetta.ingredienti if i['food_id'] != 'uovo_grande_it'),
    )
    omonima = replace(ricetta, riga={**ricetta.riga, 'id': 'test-omonima'})
    catalogo.ricette.extend([altra_preparazione, nome_senza_uova, omonima])
    profilo = next(p for p in json.loads((ROOT / 'banco/profili-realistici-non-graditi.json').read_bytes())
                   if p['id'] == 'BR-N06')
    cat, p, componenti = prepara_richiesta({'profilo': profilo, 'kcal': profilo['kcal']}, catalogo)
    with contesto(p, 0, componenti):
        modello = ModelloAB(cat, p, 101, step=0)
    candidati = {v.ricetta.riga['id'] for v in modello.voci}
    assert ricetta.riga['id'] in candidati
    assert altra_preparazione.riga['id'] not in candidati
    assert nome_senza_uova.riga['id'] not in candidati

    assert omonima.riga['id'] not in candidati
    uova = next(v for v in modello.voci if v.ricetta.riga['id'] == ricetta.riga['id'])
    assert any(grammi == 50 for _, grammi in uova.pane)


@pytest.mark.parametrize(('id_finto', 'pane_extra', 'errore'), [
    (False, 37, 'calorie giorno'),
    (False, 38, 'olio/pane giorno'),
    (True, 37, 'pane colazione'),
])
def test_ricontrollo_colazione_e_tetto_ab_giornaliero(catalogo, id_finto, pane_extra, errore):
    uova = next(r for r in catalogo.ricette if r.riga['name'] == 'Uova strapazzate con pane')
    pane = next(r for r in catalogo.ricette if r.riga['id'] == '40cc7014-35fb-4703-8e72-dd0a67d7488e')
    if id_finto:
        uova = replace(uova, riga={**uova.riga, 'id': 'test-omonima'})
    profilo = {'kcal': 1500, 'eta': 30, 'dieta': 'onnivoro', 'giorni_cucina': [1]}
    scelte = [[
        ('colazione', uova, Fraction(1), {'171413': 5}, False),
        ('spuntino_1', pane, Fraction(38, 60), {}, False),
        ('spuntino_2', pane, Fraction(pane_extra, 60), {}, False),
    ]]
    with contesto(profilo, 0), pytest.raises(ValueError, match=errore):
        piano(catalogo, scelte, 101, 66, False, None, [], profilo, profilo['kcal'])
