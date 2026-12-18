import contextlib
from copy import deepcopy
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "costruisci-lancio-italia.py"
SPEC = importlib.util.spec_from_file_location("costruisci_lancio_italia", SCRIPT)
strumento = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(strumento)


def tabella(ordine, righe):
    colonne = sorted(set().union(*(r.keys() for r in righe)))
    return {
        "ordine": ordine, "colonne": colonne, "conteggio": len(righe),
        "chiavi_distinte": len({tuple(r[k] for k in ordine) for r in righe}),
        "righe": righe,
    }


def alimento(id_, calcio=2, **extra):
    return {"id": id_, "name_it": f"È {id_}", "calcium_mg_100g": calcio,
            "kcal_100g": 250, "protein_100g": 20, "sat_fat_100g": 2, "salt_100g": 0.1,
            "fibre_100g": 2, **extra}


def piatto(id_, slot, mercati, **extra):
    return {"id": id_, "meal_slot": slot, "mercati": mercati, "name": id_, "prep_min": 15,
            "paese": "italia", "profilo": "neutro", **extra}


class LancioItaliaTest(unittest.TestCase):
    def setUp(self):
        temporanea = tempfile.TemporaryDirectory()
        self.addCleanup(temporanea.cleanup)
        self.tmp = Path(temporanea.name)
        (self.tmp / "dati").mkdir()
        (self.tmp / "dati/ruoli-colazione.json").write_text(json.dumps({
            "gruppi": {"ruolo_chiave": "frutta_fresca", "scomparso": "latte"},
            "annidato": [{"campo": "ruolo_valore"}],
        }))
        (self.tmp / "quadrio_gen").mkdir()
        (self.tmp / "quadrio_gen/fixture.py").write_text(
            'FOOD = ("nel_codice", "assente_it")\n# "escluso"\n'
        )
        self.base = {
            "tabelle": {
                "dishes": tabella(["id"], [
                    piatto("dolce", "dolce", ["it"]),
                    piatto("multi", "secondo", ["it", "us"], paese="usa"),
                    piatto("secondo", "secondo", ["it"], alt_dish_id="multi"),
                ]),
                "foods": tabella(["id"], [
                    alimento("usato", calcio=None), alimento("componente", componente_colazione=True),
                    alimento("ruolo_chiave"), alimento("ruolo_valore"), alimento("nel_codice"),
                    alimento("dai_extra"), alimento("escluso", componente_colazione=1),
                ]),
                "dish_ingredients": tabella(["dish_id", "food_id"], [
                    {"dish_id": d, "food_id": f, "grams": 10}
                    for d, f in [("dolce", "usato"), ("multi", "escluso"), ("secondo", "usato")]
                ]),
                "categorie_alimenti": tabella(["food_id", "categoria"], [
                    {"food_id": f, "categoria": "latticini"} for f in ("usato", "escluso")
                ]),
                "categorie": tabella(["codice"], [{"codice": "latticini"}]),
                "alias_categoria": tabella(["alias"], [{"alias": "latte", "categoria": "latticini"}]),
                "tag_nutrizionali": tabella(["food_id", "tag"], [{"food_id": "escluso", "tag": "x"}]),
                "quadrio_internal.catalogo_versione": tabella(["id"], [{"id": 1}]),
            },
            "codice": {"genera.js": "hash"},
            "origine_offline": {"copertura_micronutrienti": {"calcio": 0.98}, "base": "origine"},
        }
        self.percorso = self.tmp / "base.json"
        self.percorso.write_bytes(strumento.serializza(self.base))
        _, self.sha = strumento.leggi_fotografia(self.percorso)
        self.extra = {"dai_extra", "extra_assente"}
        self.lancio, self.gruppi = strumento.costruisci(self.base, self.percorso.name, self.sha,
                                                       self.extra, self.tmp)

    def test_selezione_e_provenienza(self):
        tab = self.lancio["tabelle"]
        self.assertEqual(self.gruppi, {
            "A": {"usato"}, "B": {"componente"},
            "C": {"ruolo_chiave", "ruolo_valore", "scomparso"},
            "D": {"nel_codice", "assente_it"}, "E": self.extra,
        })
        self.assertEqual([r["id"] for r in tab["dishes"]["righe"]], ["dolce", "secondo"])
        self.assertEqual(tab["dishes"]["righe"][1]["alt_dish_id"], "multi")
        self.assertEqual([r["id"] for r in tab["foods"]["righe"]],
                         ["usato", "componente", "ruolo_chiave", "ruolo_valore", "nel_codice", "dai_extra"])
        self.assertEqual(tab["categorie_alimenti"]["chiavi_distinte"], 1)
        self.assertEqual(tab["dish_ingredients"]["conteggio"], 2)
        for k in ("categorie", "alias_categoria", "tag_nutrizionali", "quadrio_internal.catalogo_versione"):
            self.assertEqual(strumento.serializza(tab[k]), strumento.serializza(self.base["tabelle"][k]))
        origine = dict(self.lancio["origine_offline"])
        self.assertEqual(origine.pop("lancio_italia"), {
            "base": "base.json", "base_sha256": self.sha, "criterio": strumento.CRITERIO,
            "piatti": 2, "alimenti": 6,
        })
        self.assertEqual(origine, self.base["origine_offline"])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            strumento.statistiche(self.lancio, self.gruppi)
        for testo in ("assente_it", "scomparso", "extra_assente", "alt_dish_id verso piatti esterni: 1",
                      "usato | È usato | 2 piatti"):
            self.assertIn(testo, out.getvalue())

    def test_verifica_conta_chiavi_distinte_e_rifiuta_alterazioni(self):
        riga = {"dish_id": "a", "food_id": "b"}
        self.assertEqual(strumento.filtra({"ordine": ["dish_id", "food_id"]}, [riga, riga]), {
            "ordine": ["dish_id", "food_id"], "conteggio": 2, "chiavi_distinte": 1, "righe": [riga, riga],
        })
        self.assertEqual(strumento.differenze_fotografia(self.lancio, self.lancio), [])
        mutata = deepcopy(self.lancio)
        mutata["codice"]["genera.js"] = "diverso"
        mutata["tabelle"]["foods"]["righe"][0]["kcal_100g"] = 250.0
        mutata["tabelle"]["dish_ingredients"]["righe"][0]["food_id"] = "fantasma"
        mutata["tabelle"]["dishes"]["righe"][1]["alt_dish_id"] = None
        self.assertCountEqual(strumento.differenze_fotografia(self.lancio, mutata), [
            "codice", "foods.righe", "dish_ingredients.righe", "dishes.righe",
            "ingredienti senza alimento: fantasma",
        ])

    def test_cli_extra_e_verifica_con_cataloghi_python(self):
        extra = self.tmp / "extra.json"
        extra.write_text(json.dumps(sorted(self.extra)))
        lancio = self.tmp / "lancio.json"
        profilo = {"id": "T01", "kcal": 1900, "peso_kg": 70, "altezza_cm": 175, "cena_min": 40,
                   "sesso": "M", "eta": 34, "dieta": "onnivoro", "pranzo_fuori": False}
        (self.tmp / "banco").mkdir()
        (self.tmp / "banco/profili.json").write_text(json.dumps([profilo]))
        classificazione = {f["id"]: {"gruppo": None, "gruppo_regex": None}
                           for f in self.base["tabelle"]["foods"]["righe"]}
        (self.tmp / f"dati/classificazione-{self.sha}.json").write_text(json.dumps({
            "fotografia_sha256": self.sha, "alimenti": classificazione,
        }))
        comune = ["--base", str(self.percorso), "--alimenti-extra", str(extra)]
        originale = strumento.costruisci

        def costruzione_giocattolo(base, nome, sha, extra):
            return originale(base, nome, sha, extra, self.tmp)

        with patch.object(strumento, "costruisci", side_effect=costruzione_giocattolo), \
                patch.object(strumento, "ROOT", self.tmp), patch.object(sys, "path", sys.path.copy()), \
                contextlib.redirect_stdout(io.StringIO()) as output, \
                contextlib.redirect_stderr(io.StringIO()) as errori:
            self.assertEqual(strumento.main(["costruisci", "--uscita", str(lancio), *comune]), 0)
            self.assertEqual(lancio.read_bytes(), strumento.serializza(self.lancio))
            self.assertEqual(strumento.main(["costruisci", "--uscita", str(lancio), *comune]), 1)
            self.assertEqual(lancio.read_bytes(), strumento.serializza(self.lancio))
            sys.path.insert(0, str(strumento.GENERATORE))
            from quadrio_gen import catalogo

            with patch.object(catalogo, "__file__", str(self.tmp / "quadrio_gen/catalogo.py")):
                args = ["verifica", "--lancio", str(lancio), *comune]
                self.assertEqual(strumento.main(args), 0, errori.getvalue() + output.getvalue())
                self.assertIn("Verifica riuscita.", output.getvalue())
                profilo["dieta"] = "vegano"
                (self.tmp / "banco/profili.json").write_text(json.dumps([profilo]))
                self.assertEqual(strumento.main(args), 1)
                self.assertIn("Catalogo.ammesse (ID): 1/1 identici", output.getvalue())
                self.assertIn("Catalogo.vietati: 0/1 identici", output.getvalue())
