import hashlib
import json
from dataclasses import replace
from pathlib import Path

from quadrio_gen.ab import ModelloAB, contesto
from quadrio_gen.catalogo import carica
from quadrio_gen.servizio_ab import prepara_richiesta


ROOT = Path(__file__).resolve().parents[2]


def test_colazione_ammette_pane_solo_con_uova_strapazzate():
    foto = ROOT / 'banco/catalogo/2026-12-10-dopo.json'
    catalogo = carica(foto, hashlib.sha256(foto.read_bytes()).hexdigest())
    ricetta = next(r for r in catalogo.ricette if r.riga['name'] == 'Uova strapazzate con pane')
    altra_preparazione = replace(ricetta, riga={**ricetta.riga, 'id': 'test-pane-frittata',
                                                'name': 'Frittata con pane'})
    nome_senza_uova = replace(
        ricetta,
        riga={**ricetta.riga, 'id': 'test-pane-senza-uova'},
        ingredienti=tuple(i for i in ricetta.ingredienti if i['food_id'] != 'uovo_grande_it'),
    )
    catalogo.ricette.extend([altra_preparazione, nome_senza_uova])
    profilo = next(p for p in json.loads((ROOT / 'banco/profili-realistici-non-graditi.json').read_bytes())
                   if p['id'] == 'BR-N06')
    cat, p, componenti = prepara_richiesta({'profilo': profilo, 'kcal': profilo['kcal']}, catalogo)
    with contesto(p, 0, componenti):
        modello = ModelloAB(cat, p, 101, step=0)
    candidati = {v.ricetta.riga['id'] for v in modello.voci}
    assert ricetta.riga['id'] in candidati
    assert altra_preparazione.riga['id'] not in candidati
    assert nome_senza_uova.riga['id'] not in candidati
