import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_calcio_fonti import FIXTURE, alimento, calcio


class PercorsiCalcioTest(unittest.TestCase):
    def setUp(self):
        temporanea = tempfile.TemporaryDirectory()
        self.addCleanup(temporanea.cleanup)
        self.root = Path(temporanea.name)
        self.base = self.root / "base.json"
        self.orig = calcio.serializza({"tabelle": {"foods": {"righe": [
            alimento("alice", "Acciuga", "Anchovy"),
        ]}}, "codice": "invariato"})
        self.base.write_bytes(self.orig)
        self.elenco = self.root / "elenco.json"
        self.elenco.write_text('{"alice": 3}')
        self.comuni = ["--cache", str(FIXTURE), "--elenco", str(self.elenco)]
        self.output = self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def esegui(self, *args):
        with patch.object(calcio.sys, "argv", ["calcio-fonti.py", *args, *self.comuni]):
            return calcio.main()

    def test_abbina_su_base_e_fotografia_alternative(self):
        foto = self.root / "altra.json"
        report = self.root / "report"
        with patch.object(calcio, "urlopen", side_effect=AssertionError("rete")):
            self.assertEqual(self.esegui(
                "abbina", "--base", str(self.base), "--uscita", str(report), "--foto-uscita", str(foto),
            ), 0)
        self.assertEqual(self.base.read_bytes(), self.orig)
        dati = json.loads(foto.read_bytes())
        self.assertEqual(dati["tabelle"]["foods"]["righe"][0][calcio.CALCIO], 148)
        self.assertEqual(foto.read_bytes(), calcio.serializza(dati))
        self.assertTrue((report / "calcio-valori.json").is_file())
        self.assertTrue((report / "calcio-valori.md").is_file())
        self.assertIn(str(foto), self.output.getvalue())

    def test_scarica_usa_la_base_alternativa(self):
        with patch.object(calcio, "scarica", return_value=1) as scarica:
            self.assertEqual(self.esegui("scarica", "--base", str(self.base)), 0)
        scarica.assert_called_once_with(FIXTURE, {"alice": alimento("alice", "Acciuga", "Anchovy")}, {})
        self.assertEqual(self.base.read_bytes(), self.orig)

    def test_default_cli(self):
        foto = self.root / "default.json"
        with patch.object(calcio, "FOTOGRAFIA", self.base), patch.object(calcio, "FOTOGRAFIA_CALCIO", foto):
            self.assertEqual(self.esegui("abbina", "--uscita", str(self.root / "report")), 0)
        self.assertTrue(foto.is_file())
        self.assertEqual(self.base.read_bytes(), self.orig)

    def test_abbina_rifiuta_la_base_come_destinazione(self):
        with contextlib.redirect_stderr(io.StringIO()) as avvisi:
            self.assertEqual(self.esegui(
                "abbina", "--base", str(self.base), "--uscita", str(self.root), "--foto-uscita", str(self.base),
            ), 1)
        self.assertIn("diversa dalla base", avvisi.getvalue())
        self.assertEqual(self.base.read_bytes(), self.orig)
