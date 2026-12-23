"""Un esito registrato non deve togliere la settimana a chi ha un fabbisogno alto.

Caso vero: P06 (3200 kcal), seme 303. Senza esiti il piano esce in circa 11 s; con un solo «cucinato»
la ricerca restava inconclusa a 57 s, perché la proiezione del suggerimento diventava un problema di ottimo.
"""
import hashlib
import json
import time
from pathlib import Path

import pytest

from quadrio_gen import ab, due_fasi_calcio, preferenze_hint_ab, rilassamento_conflitti, servizio_ab
from quadrio_gen.catalogo import carica

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / 'banco/catalogo/2026-12-18-lancio-italia.json'
PROFILI = {p['id']: p for p in json.loads((ROOT / 'banco/profili.json').read_text())}


@pytest.mark.parametrize('esiti', [['cucinato'], ['non_piaciuto', 'non_piaciuto']])
def test_gli_esiti_non_rallentano_la_proiezione_dei_modelli_grandi(monkeypatch, esiti):
    sha = hashlib.sha256(FOTO.read_bytes()).hexdigest()
    cat0 = carica(str(FOTO), sha)
    piatto = next(d['id'] for d in cat0.fotografia['tabelle']['dishes']['righe'] if d['meal_slot'] == 'secondo')
    richiesta = {'profilo': dict(PROFILI['P06']), 'seme': 303, 'kcal': 3200, 'protein_g_min': 141,
                 'fotografia': str(FOTO), 'fotografia_sha256': sha,
                 'storico_esiti': [{'dish_id': piatto, 'esito': e} for e in esiti]}
    chiamate, proiezioni, originale = [], [], rilassamento_conflitti.modello
    monkeypatch.setattr(rilassamento_conflitti, 'modello', lambda w: proiezioni.append(1) or originale(w))
    monkeypatch.setattr(preferenze_hint_ab, 'applica', lambda *a, **k: chiamate.append(1))
    cat, profilo, componenti = servizio_ab.prepara_richiesta(richiesta, cat0)
    with ab.contesto(profilo, 0, componenti):
        w = ab.ModelloAB(cat, profilo, 303, 141, False, 0)
        w.num_workers_ricerca = 1
        due_fasi_calcio._fase1(w, 303, time.monotonic() + 8, salta=True)
    assert w.storico_termini and proiezioni and chiamate == []
