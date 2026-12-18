import difflib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "calcio-fonti.py"
SPEC = importlib.util.spec_from_file_location("calcio_fonti", SCRIPT)
calcio = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = calcio
SPEC.loader.exec_module(calcio)
FIXTURE = Path(__file__).resolve().parent / "fixture-calcio"


def alimento(id_, nome, inglese=None, stato="crudo", **extra):
    return {
        "id": id_,
        "name_it": nome,
        "name_en": inglese,
        "stato": stato,
        "source": "",
        "calcium_mg_100g": None,
        "calcium_mg_100g_stimato": False,
        "micronutrienti_fonti": {},
        **extra,
    }


class ParserTest(unittest.TestCase):
    def setUp(self):
        self.crea = FIXTURE / "crea"
        self.indice = calcio.leggi_indice((self.crea / "indice.html").read_text())

    def test_indice(self):
        self.assertEqual(list(self.indice), ["202020", "120010"])
        self.assertEqual(self.indice["120010"].nome, "Acciuga o alice")
        self.assertEqual(self.indice["202020"].nome, '"|Caramelle tipo ""mou""|"')
        self.assertEqual(self.indice["120010"].url, calcio.CREA + "120010")

    def test_scheda_acciuga(self):
        testo = (self.crea / "120010.html").read_text()
        voce = calcio.leggi_scheda(testo, self.indice["120010"])
        self.assertEqual(voce.valore, 148)
        self.assertEqual(voce.parte_edibile, 75)
        self.assertEqual(voce.inglese, "Anchovy, fresh, raw")
        self.assertEqual(voce.origine_dato, "A")

    def test_tracce_e_zero(self):
        testo = (self.crea / "120010.html").read_text()
        for valore in ("tr", "", "n.d.", "-", "0", "12,5"):
            with self.subTest(valore=valore):
                scheda = testo.replace("<td>148</td>", f"<td>{valore}</td>")
                voce = calcio.leggi_scheda(scheda, self.indice["120010"])
                self.assertEqual(voce.valore, {"0": 0, "12,5": 12.5}.get(valore))

    def test_imputazione_crea(self):
        testo = (self.crea / "120010.html").read_text().replace(">A</span>", ">S</span>")
        voce = calcio.leggi_scheda(testo, self.indice["120010"])
        self.assertIsNone(voce.valore)
        self.assertIn("imputato", voce.problema)

    def test_normalizzazione(self):
        self.assertEqual(calcio.normalizza("  ÈrBa—Cipollìna, L’Àglio\u00a0 "), "erba cipollina l aglio")

    def test_usda_nutriente_zero_e_riferimento_errato(self):
        voci = calcio.leggi_usda(FIXTURE / "usda" / calcio.USDA_DIR)
        riga = alimento("167942", "Crackers integrali")
        esito = calcio.abbina_usda(riga, voci)
        self.assertEqual((esito.livello, esito.voce.valore), ("A", 0))
        mung = alimento("mung", "Fagioli mung cotti", stato="cotto", source="USDA FDC 174267",
                        name="Mung beans, mature seeds, cooked, boiled, without salt")
        esito = calcio.abbina_usda(mung, voci)
        self.assertEqual(esito.voce.codice, "174257")
        self.assertIn("174267", esito.nota)


class AbbinamentoTest(unittest.TestCase):
    def test_a_ed_esclusione_stato_contrario(self):
        righe = [
            calcio.Voce("CREA", "1", "Melanzana, cruda", valore=9),
            calcio.Voce("CREA", "2", "Melanzana, sott’olio", valore=20),
        ]
        esito = calcio.abbina_nome(alimento("mel", "Melanzana"), righe)
        self.assertEqual((esito.livello, esito.voce.codice), ("A", "1"))
        self.assertIsNone(calcio.abbina_nome(alimento("mel", "Melanzana"), righe[1:]).voce)

    def test_b_token_e_stato(self):
        riga = alimento("cav", "Cavolo rosso lessato", stato="cotto")
        voce = calcio.Voce("CREA", "1", "Rosso, cavolo bollito", valore=42)
        esito = calcio.abbina_nome(riga, [voce])
        self.assertEqual((esito.livello, esito.voce.codice), ("B", "1"))

    def test_c_ambigui_al_massimo_tre_e_stato_assente(self):
        riga = alimento("cav", "Cavolo rosso lessato", stato="cotto")
        voci = [calcio.Voce("CREA", str(i), "Rosso, cavolo bollito", valore=i) for i in range(1, 6)]
        esito = calcio.abbina_nome(riga, voci)
        self.assertEqual(esito.livello, "C")
        self.assertEqual([v.codice for v in esito.candidati], ["1", "2", "3"])
        self.assertIsNone(esito.voce)
        melanzana = alimento("mel", "Melanzana lessata", stato="cotto")
        incerto = calcio.abbina_nome(melanzana, [calcio.Voce("CREA", "6", "Melanzana")])
        self.assertEqual(incerto.livello, "C")
        self.assertIsNone(incerto.voce)

    def test_traduzione_abbreviata_e_variante(self):
        riga = alimento("soia", "Latte di soia zuccherato", "Soy milk")
        esito = calcio.abbina_nome(riga, [calcio.Voce(calcio.USDA, "7", "Soy milk", valore=2)])
        self.assertEqual(esito.livello, "C")
        self.assertIsNone(esito.voce)
        riga = alimento("tofu", "Tofu")
        esito = calcio.abbina_nome(riga, [calcio.Voce("CREA", "8", "Tofu duro", "Tofu", valore=50)])
        self.assertEqual(esito.livello, "C")
        self.assertIsNone(esito.voce)

    def test_crea_yogurt_greco_intero_rispetta_descrizione_id(self):
        riga = alimento("171304", "Yogurt greco", "Greek yogurt", name="Yogurt, Greek, plain, whole milk")
        intero = calcio.Voce("CREA", "3", "Yogurt greco, da latte intero", valore=100)
        magro = calcio.Voce("CREA", "4", "Yogurt greco, 0% lipidi", valore=50)
        esito = calcio.abbina_nome(riga, [intero, magro])
        self.assertEqual((esito.livello, esito.voce.codice), ("A", "3"))

    def test_secco_non_sostituisce_secco_cotto(self):
        riga = alimento("fag", "Ceci secchi", stato="cotto")
        voce = calcio.Voce("CREA", "1", "Ceci, secchi", valore=19)
        self.assertIsNone(calcio.abbina_nome(riga, [voce]).voce)

    def test_priorita_basata_sui_nomi(self):
        self.assertEqual(calcio.categoria(alimento("k", "Ketchup", categoria_impatto="cereali")), "altro")
        self.assertEqual(calcio.categoria(alimento("f", "Feta")), "rilevante")
        self.assertEqual(calcio.categoria(alimento("s", "Sardine con lische")), "rilevante")
        self.assertEqual(calcio.categoria(alimento("o", "Olio di semi di sesamo")), "altro")

    def test_crea_prima_e_confronto_su_usda(self):
        riga = alimento("1", "Acqua")
        crea = calcio.Esito(calcio.Voce("CREA", "2", "Acqua", valore=15), "B", "CREA")
        usda = calcio.Esito(calcio.Voce(calcio.USDA, "1", "Water", valore=10), "A", "USDA")
        record = calcio.risolvi(riga, 3, crea, usda)
        self.assertEqual((record["valore"], record["fonte"], record["livello"]), (15, "CREA", "B"))
        self.assertEqual(record["altra_fonte"]["valore"], 10)
        self.assertEqual(record["differenza_assoluta"], 5)
        self.assertEqual(record["differenza_percentuale_su_usda"], 50)
        usda.voce = calcio.replace(usda.voce, valore=0)
        self.assertIsNone(calcio.risolvi(riga, 3, crea, usda)["differenza_percentuale_su_usda"])


class FlussoTest(unittest.TestCase):
    def test_abbina_offline_e_diff_solo_calcio(self):
        acciuga = alimento(
            "alice", "Acciuga", "Anchovy", calcium_mg_100g_stimato=True,
            micronutrienti_fonti={"iron_mg_100g": {"fonte": "altra fonte"}},
        )
        inconcluso = alimento("mou", "Caramelle tipo mou")
        intatto = alimento("non_elencato", "Caffè", calcium_mg_100g=9)
        dati = {
            "tabelle": {"foods": {"righe": [acciuga, inconcluso, intatto]}},
            "codice": "abc",
            "origine_offline": {"copertura_micronutrienti": 0.1},
        }
        with tempfile.TemporaryDirectory() as nome, patch.object(calcio, "urlopen") as rete:
            temporanea = Path(nome)
            origine = temporanea / "origine.json"
            destinazione = temporanea / "nuova.json"
            elenco = temporanea / "ids.json"
            originale = calcio.serializza(dati)
            origine.write_bytes(originale)
            elenco.write_text('{"alice": 3, "mou": 4}')
            risultati = calcio.abbina(FIXTURE, temporanea, *calcio.leggi_input(origine, elenco), destinazione)
            rete.assert_not_called()
            self.assertEqual(origine.read_bytes(), originale)
            nuova = destinazione.read_text()
            record = next(r for r in risultati if r["food_id"] == "alice")
            self.assertEqual((record["valore"], record["stato"]), (148, "risolto"))
            self.assertEqual(next(r for r in risultati if r["food_id"] == "mou")["stato"], "ambiguo")
            self.assertEqual(json.loads((temporanea / "calcio-valori.json").read_text()), risultati)
            self.assertIn("## Differenze CREA–USDA", (temporanea / "calcio-valori.md").read_text())
        diff = [
            linea for linea in difflib.ndiff(originale.decode().splitlines(), nuova.splitlines())
            if linea.startswith(("+ ", "- "))
        ]
        self.assertEqual(diff, [
            '-           "calcium_mg_100g": null,',
            '+           "calcium_mg_100g": 148,',
            '-           "calcium_mg_100g_stimato": true,',
            '+           "calcium_mg_100g_stimato": false,',
            '+             "calcium_mg_100g": {',
            '+               "fonte": "CREA Tabelle2019,alimento 120010,nutriente 210",',
            '+               "codice_origine": "120010",',
            '+               "url": "https://www.alimentinutrizione.it/tabelle-nutrizionali/120010",',
            '+               "stimato": false,',
            '+               "motivazione": "Nome normalizzato o voce base corrispondente",',
            '+               "unita": "mg"',
            '+             },',
        ])

    def test_abbina_manuali_offline(self):
        target = {
            "alice": alimento("alice", "Acciuga", "Anchovy"),
            "manuale_crea": alimento("manuale_crea", "Acciuga, preparazione incerta"),
            "manuale_usda": alimento("manuale_usda", "Acciuga, preparazione incerta"),
            "mou": alimento("mou", "Caramelle tipo mou"),
            "tracce": alimento("tracce", "Dolce"),
            "senza_usda": alimento("senza_usda", "Dolce"),
        }
        dati = {"tabelle": {"foods": {"righe": list(target.values())}}}
        with tempfile.TemporaryDirectory() as nome, patch.object(calcio, "urlopen") as rete:
            temporanea = Path(nome)
            cache = temporanea / "cache"
            shutil.copytree(FIXTURE, cache)
            (cache / "crea/202020.html").unlink()
            # Scheda fuori indice, con il nome esatto nell'intestazione.
            scheda = (cache / "crea/120010.html").read_text().replace("120010", "000042")
            (cache / "crea/000042.html").write_text(
                '<h1 itemprop="name">Dolce, tipo mou</h1>' + scheda.replace("<td>148</td>", "<td>tr</td>")
            )
            percorso = temporanea / "manuali.json"
            percorso.write_text(json.dumps({
                "alice": {"fonte": calcio.USDA, "codice": "167942"},
                "manuale_crea": {"fonte": "CREA", "codice": "120010"},
                "manuale_usda": {"fonte": calcio.USDA, "codice": 167942},
                "mou": {"fonte": "CREA", "codice": "202020"},
                "tracce": {"fonte": "CREA", "codice": "000042"},
                "senza_usda": {"fonte": calcio.USDA, "codice": "999999"},
            }))
            originale = temporanea / "origine.json"
            originale.write_bytes(calcio.serializza(dati))
            elenco = temporanea / "elenco.json"
            elenco.write_text(json.dumps(dict.fromkeys(target, 1)))
            destinazione = temporanea / "nuova.json"
            with patch.object(
                sys, "argv", ["calcio-fonti.py", "abbina", "--cache", str(cache), "--uscita",
                              str(temporanea), "--elenco", str(elenco), "--manuali", str(percorso),
                              "--base", str(originale), "--foto-uscita", str(destinazione)]
            ), patch("sys.stdout"):
                self.assertEqual(calcio.main(), 0)

            rete.assert_not_called()
            risultati = json.loads((temporanea / "calcio-valori.json").read_text())
            record = {r["food_id"]: r for r in risultati}
            for id_, fonte, valore, livello in (
                ("alice", "CREA", 148, "A"),
                ("manuale_crea", "CREA", 148, "M"),
                ("manuale_usda", calcio.USDA, 0, "M"),
            ):
                riga = record[id_]
                self.assertEqual((riga["fonte"], riga["valore"], riga["livello"]), (fonte, valore, livello))
                if livello == "M":
                    self.assertEqual(riga["nota"], f'abbinamento scelto a mano: {riga["nome_voce"]}')
            for id_, motivo in (
                ("mou", "scheda assente dalla cache"), ("tracce", "Calcio per 100 g non riportato"),
                ("senza_usda", "voce assente dal rilascio SR Legacy"),
            ):
                self.assertEqual(record[id_]["stato"], "non trovato")
                self.assertIsNone(record[id_]["valore"])
                self.assertIn(motivo, record[id_]["nota"])

            fotografia = json.loads(destinazione.read_text())
            for riga in fotografia["tabelle"]["foods"]["righe"]:
                self.assertEqual(riga[calcio.CALCIO], record[riga["id"]]["valore"])
            report = (temporanea / "calcio-valori.md").read_text()
            automatici, manuali = report.split("## Abbinamenti manuali (M)")
            manuali, non_trovati = manuali.split("## Non trovati")
            self.assertNotIn("manuale_crea", automatici)
            self.assertIn("| Acciuga, preparazione incerta | Acciuga o alice | manuale_crea |", manuali)
            self.assertIn("| Caramelle tipo mou | mou |", non_trovati.split("## Ambigui")[0])

    def test_manuale_forzato_sostituisce_usda_offline(self):
        id_ = "167942"
        riga = alimento(id_, "Acciuga, preparazione incerta")
        with tempfile.TemporaryDirectory() as nome, patch.object(calcio, "urlopen") as rete:
            temporanea = Path(nome)
            cache = temporanea / "cache"
            shutil.copytree(FIXTURE, cache)
            food_csv = cache / "usda" / calcio.USDA_DIR / "food.csv"
            food_csv.write_text(food_csv.read_text().replace(
                "Crackers, saltines, whole wheat (includes multi-grain)", "Fish, anchovy, raw",
            ))
            percorso = temporanea / "manuali.json"
            destinazione = temporanea / "nuova.json"
            for forza, codice, fonte, valore, livello in (
                (False, "120010", calcio.USDA, 0, "A"),
                (True, "999999", calcio.USDA, 0, "A"),
                (True, "120010", "CREA", 148, "M"),
            ):
                with self.subTest(forza=forza, codice=codice):
                    percorso.write_text(json.dumps({
                        id_: {"fonte": "CREA", "codice": codice, "forza": forza},
                    }))
                    dati = {"tabelle": {"foods": {"righe": [dict(riga, micronutrienti_fonti={})]}}}
                    calcio.abbina(
                        cache, temporanea, dati, {id_: 1}, {id_: riga}, destinazione,
                        calcio.leggi_manuali(percorso),
                    )
                    record, = json.loads((temporanea / "calcio-valori.json").read_text())
                    self.assertEqual(
                        (record["stato"], record["fonte"], record["valore"], record["livello"]),
                        ("risolto", fonte, valore, livello),
                    )
                    fotografia = json.loads(destinazione.read_text())
                    pubblicato, = fotografia["tabelle"]["foods"]["righe"]
                    self.assertEqual(pubblicato[calcio.CALCIO], valore)
                    if livello == "M":
                        nota = "abbinamento scelto a mano (forzato su CREA): Acciuga o alice"
                        self.assertEqual(record["nota"], nota)
                        self.assertEqual(pubblicato["micronutrienti_fonti"][calcio.CALCIO]["motivazione"], nota)
                        scartato = record["altra_fonte"]
                        self.assertEqual(
                            (scartato["fonte"], scartato["codice_voce"], scartato["valore"], scartato["livello"]),
                            (calcio.USDA, id_, 0, "A"),
                        )
                        report = (temporanea / "calcio-valori.md").read_text()
                        forzati = report.split("## Forzati")[1].split("##")[0]
                        self.assertIn(f"| 148 | 0 | {calcio.USDA} |", forzati)
            rete.assert_not_called()

    def test_scarica_mock_idempotente_solo_candidati(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archivio:
            for nome in ("food.csv", "food_nutrient.csv"):
                interno = f"{calcio.USDA_DIR}/{nome}"
                archivio.write(FIXTURE / "usda" / interno, interno)
        pagine = {
            calcio.INDICE: (FIXTURE / "crea/indice.html").read_bytes(),
            calcio.CREA + "120010": (FIXTURE / "crea/120010.html").read_bytes(),
            calcio.USDA_ZIP: buffer.getvalue(),
            calcio.CREA + "202020": (FIXTURE / "crea/202020.html").read_bytes(),
        }

        def risposta(richiesta, timeout):
            self.assertEqual(richiesta.get_header("User-agent"), "calcio-fonti")
            return io.BytesIO(pagine[richiesta.full_url])

        with tempfile.TemporaryDirectory() as nome, patch.object(
            calcio, "urlopen", side_effect=risposta
        ) as rete, patch.object(calcio.time, "sleep") as pausa:
            cache = Path(nome)
            target = {"alice": alimento("alice", "Acciuga", "Anchovy")}
            self.assertEqual(calcio.scarica(cache, target), 1)
            self.assertEqual(rete.call_count, 3)
            self.assertEqual(pausa.call_count, 2)
            self.assertFalse((cache / "crea/202020.html").exists())
            self.assertEqual(calcio.scarica(cache, target), 1)
            self.assertEqual(rete.call_count, 3)
            manuali = {
                "alice": ("CREA", "120010"), "mou": ("CREA", "202020"),
                "altro": (calcio.USDA, "167942"),
            }
            self.assertEqual(calcio.scarica(cache, target, manuali), 2)
            self.assertTrue((cache / "crea/202020.html").exists())
            self.assertEqual(rete.call_count, 4)
            self.assertEqual(calcio.scarica(cache, target, manuali), 2)
            self.assertEqual(rete.call_count, 4)


if __name__ == "__main__":
    unittest.main()
