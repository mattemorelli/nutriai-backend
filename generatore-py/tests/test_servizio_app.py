"""Contratto del ponte, con i moduli che usano il solver sostituiti da stub."""
import json
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from quadrio_gen.servizio_jsonl import esegui_linea


class TestServizioApp(unittest.TestCase):
    def test_cambio_e_sgarro(self):
        ricevute = []
        risultato = {'esito': 'piano', 'registrato': {'giorno': 1}, 'differenza_spesa': {'tolti': []}}

        def finta(**campi):
            ricevute.append(campi)
            return risultato

        with patch.dict(sys.modules, {
            'quadrio_gen.cambio_pasto': SimpleNamespace(cambia_pasto=finta),
            'quadrio_gen.sgarro': SimpleNamespace(imposta_sgarro=finta),
        }):
            for operazione, campi in (
                ('cambia_pasto', {'giorno': 1, 'pasto': 'pranzo'}),
                ('imposta_sgarro', {'giorni': [1, 2]}),
            ):
                with self.subTest(operazione=operazione):
                    out = esegui_linea(json.dumps({
                        'operazione': operazione, **campi, 'oggi': 3, 'piano_corrente': {},
                        'profilo': {}, 'kcal': 2100, 'fotografia': 'foto', 'fotografia_sha256': 'hash',
                        'bloccati': [], 'storico_esiti': [],
                    }))
                    self.assertEqual(out['esito'], 'piano')
                    self.assertEqual(out['differenza_spesa'], {'tolti': []})
                    self.assertEqual(ricevute[-1]['fotografia_sha256'], 'hash')
                    self.assertEqual(ricevute[-1]['storico_esiti'], [])
                    self.assertEqual(ricevute[-1]['oggi'], 3)
                    for chiave, valore in campi.items():
                        self.assertEqual(ricevute[-1][chiave], valore)

    def test_limiti_prima_del_cambio(self):
        out = esegui_linea(json.dumps({
            'operazione': 'cambia_pasto', 'profilo': {'attivita_ore_giorno': 2.1},
        }))
        self.assertEqual(out['esito'], 'errore_input')
        self.assertEqual(out['motivo']['campo'], 'attivita_ore_giorno')

    def test_calibrazione_passa_ultima_correzione(self):
        out = esegui_linea(json.dumps({
            'operazione': 'calibra', 'profilo': {'obiettivo': 'mantenere'},
            'pesate': [{'data': '2026-12-19', 'kg': 75}], 'kcal': 2200,
            'ultima_correzione': '2026-12-14',
        }))
        self.assertEqual(out['esito'], 'calibrazione')
        self.assertEqual(out['codice'], 'NESSUNA_CORREZIONE_TROPPO_PRESTO')
