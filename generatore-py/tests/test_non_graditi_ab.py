import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from quadrio_gen.ab import ModelloAB, contesto, dichiarazioni
from quadrio_gen.catalogo import carica
from quadrio_gen.servizio_ab import prepara_richiesta


ROOT = Path(__file__).resolve().parents[2]


def test_gradino_a_esclude_preferenze_anche_nelle_colazioni_componibili():
    profili = json.loads((ROOT / 'banco/profili-realistici-non-graditi.json').read_bytes())
    profilo = next(p for p in profili if p['id'] == 'BR-N06')
    profilo['vincoli'] += [
        {'tipo': 'non_gradito', 'severita': 'preferibile', 'categoria': 'pesce'},
        {'tipo': 'allergia', 'severita': 'assoluto', 'categoria': 'glutine'},
    ]
    foto = ROOT / 'banco/catalogo/2026-11-06-2H.json'
    catalogo = carica(foto, hashlib.sha256(foto.read_bytes()).hexdigest())
    cat, p, componenti = prepara_richiesta({'profilo': profilo, 'kcal': profilo['kcal']}, catalogo)
    for step in (0, 2):
        with contesto(p, step, componenti):
            modello = ModelloAB(cat, p, 101, step=step)
        presenti = {i['food_id'] for v in modello.voci for i in v.ricetta.ingredienti if i['grams']>0}
        assert modello.vietati.isdisjoint(presenti)
        assert ('banana_it' in presenti) == (step>0)
        assert any(v.ricetta.riga.get('_ab_componente')=='banana_it' for v in modello.componenti) == (step>0)
        assert any('pesce' in cat.categorie.get(fid, []) for fid in presenti) == (step>0)


def test_dichiarazione_del_non_gradito_conta_i_pasti_con_grammi_positivi():
    catalogo = SimpleNamespace(foods={'banana_it': {'name_it': 'Banana'}})
    def piatto(grammi):
        return {'ingredienti': [{'food_id': 'banana_it', 'grammi': grammi}]}
    piano = {'quote_minimi': {}, 'giorni': [{'pasti': [
        {'piatti': [piatto(70), piatto(30)]},
        {'piatti': [piatto(100)]},
        {'piatti': [piatto(0)]},
    ]}]}
    with pytest.raises(ValueError, match='gradino A'):
        dichiarazioni(frozenset(), 0, piano, catalogo, {'banana_it'})
    [concessione] = dichiarazioni(frozenset(), 2, piano, catalogo, {'banana_it'})
    assert concessione['regola'] == 'non_gradito'
    assert concessione['alimento'] == 'Banana'
    assert concessione['food_id'] == 'banana_it'
    assert concessione['volte'] == 2
