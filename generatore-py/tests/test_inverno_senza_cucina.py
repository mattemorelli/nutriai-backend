"""Pranzo e cena d'inverno senza uova e pesce, senza cucinare lunedì e martedì (decisione di Matteo, 26/12/2026, 01:53).

Senza avanzi servono quattro secondi o piatti unici freddi diversi: prima erano tre e il piano non poteva esistere.
"""
import json

import pytest

from _catalogo import ROOT
from quadrio_gen import due_fasi_calcio as df
from quadrio_gen.calendario import da_profilo_banco
from test_spuntini_pasti_scelti import catalogo  # noqa: F401

PERSONE = {p['id']: p for p in json.loads((ROOT / 'banco/persone-decisione-26-12.json').read_text())}


@pytest.mark.parametrize('chi', ['B26-0', 'B26-5', 'B26-9'])
def test_il_piano_esiste(catalogo, chi):  # noqa: F811
    p = {k: v for k, v in PERSONE[chi].items() if k not in ('scelta', 'seme')}
    p['calendario'] = da_profilo_banco(p, scelta='pranzo_e_cena').come_dict()
    out = df.genera_due_fasi({'profilo': p, 'kcal': p['kcal'], 'seme': PERSONE[chi]['seme'], 'protein_g_min': None}, catalogo)
    assert out['esito'] == 'piano', out.get('motivo')
    cucinati = [d['nome'] for g in out['giorni'][:2] for m in g['pasti'] for d in m['piatti'] if d['minuti'] and not d['avanzo']]
    freddi = {r.riga['name'] for r in catalogo.ricette if r.pronto or r.riga.get('freddo')}
    assert set(cucinati) <= freddi
    assert out['tempo_ms'] < 60000
