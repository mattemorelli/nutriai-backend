#!/usr/bin/env python3
"""Integra il calcio della fotografia locale da CREA e USDA SR Legacy."""

import argparse
import csv
import json
import re
import shutil
import sys
import tempfile
import time
import unicodedata
import zipfile
from collections import Counter
from dataclasses import dataclass, replace
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
FOTOGRAFIA = ROOT / "banco/catalogo/2026-12-13-allineato.json"
FOTOGRAFIA_CALCIO = ROOT / "banco/catalogo/2026-12-18-calcio.json"
ELENCO = Path(
    "/private/tmp/claude-501/-Users-matte/5f0cf5ce-596a-4e04-ba07-43828c3b7313/"
    "scratchpad/nulli-usati.json"
)
CREA = "https://www.alimentinutrizione.it/tabelle-nutrizionali/"
INDICE = CREA + "ricerca-per-alimento"
USDA = "USDA SR Legacy"
USDA_DIR = "FoodData_Central_sr_legacy_food_csv_2018-04"
USDA_ZIP = "https://fdc.nal.usda.gov/fdc-datasets/" + USDA_DIR + ".zip"
CALCIO = "calcium_mg_100g"
STIMATO = CALCIO + "_stimato"


@lru_cache(maxsize=32768)
def normalizza(nome):
    senza_accenti = "".join(
        c for c in unicodedata.normalize("NFKD", (nome or "").casefold())
        if not unicodedata.combining(c)
    )
    return " ".join(re.findall(r"[^\W_]+", senza_accenti))


def numero(testo):
    testo = testo.strip().replace(",", ".")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", testo):
        return None
    intera, _, decimale = testo.partition(".")
    return float(testo) if decimale.strip("0") else int(intera)


@dataclass(frozen=True)
class Voce:
    fonte: str
    codice: str
    nome: str
    inglese: str = ""
    valore: int | float | None = None
    parte_edibile: int | float | None = None
    origine_dato: str = ""
    problema: str = ""

    @property
    def url(self):
        if self.fonte == "CREA":
            return CREA + self.codice
        return f"https://fdc.nal.usda.gov/food-details/{self.codice}/nutrients"


class IndiceCREA(HTMLParser):
    def __init__(self):
        super().__init__()
        self.voci = {}
        self.codice = None
        self.nome = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td":
            codice = attrs.get("dataid", "")
            self.codice = codice if re.fullmatch(r"[0-9]+", codice) else None
        if tag == "a" and self.codice:
            if attrs.get("href") == "/tabelle-nutrizionali/" + self.codice:
                self.nome = []

    def handle_data(self, data):
        if self.nome is not None:
            self.nome.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.nome is not None:
            nome = " ".join("".join(self.nome).split())
            if nome:
                self.voci[self.codice] = Voce("CREA", self.codice, nome)
            self.nome = None
        if tag == "td":
            self.codice = None


class TabellaCREA(HTMLParser):
    def __init__(self):
        super().__init__()
        self.righe = {}
        self.riga = []
        self.cella = None
        self.titolo = None
        self.nome = ""

    def handle_starttag(self, tag, attrs):
        if tag == "h1" and dict(attrs).get("itemprop") == "name":
            self.titolo = []
        if tag == "tr":
            self.riga = []
        if tag == "td":
            self.cella = []

    def handle_data(self, data):
        if self.titolo is not None:
            self.titolo.append(data)
        if self.cella is not None:
            self.cella.append(data)

    def handle_endtag(self, tag):
        if tag == "h1" and self.titolo is not None:
            self.nome = " ".join("".join(self.titolo).split())
            self.titolo = None
        if tag == "td" and self.cella is not None:
            self.riga.append(" ".join("".join(self.cella).split()))
            self.cella = None
        if tag == "tr" and self.riga:
            self.righe[normalizza(self.riga[0])] = self.riga[1:]


def leggi_indice(html):
    parser = IndiceCREA()
    parser.feed(html)
    if not parser.voci:
        raise ValueError("Indice CREA senza voci riconoscibili")
    return parser.voci


def leggi_scheda(html, voce):
    parser = TabellaCREA()
    parser.feed(html)
    righe = parser.righe
    if righe.get("codice alimento") != [voce.codice]:
        raise ValueError(f"Scheda CREA {voce.codice}: codice assente o diverso")
    calcio = righe.get("calcio mg", [])
    valore = numero(calcio[1]) if len(calcio) >= 2 and calcio[0] == "mg" else None
    origine = calcio[5] if len(calcio) >= 6 else ""
    metodo = normalizza(calcio[6]) if len(calcio) >= 7 else ""
    problema = "" if valore is not None else "Calcio per 100 g non riportato"
    if (origine, valore) != ("ZL", 0) and (origine == "S" or re.search(r"imput|estimat|stimat", metodo)):
        valore, problema = None, "Calcio indicato da CREA come stimato o imputato"
    return replace(
        voce, nome=voce.nome or parser.nome, valore=valore, origine_dato=origine, problema=problema,
        inglese=righe.get("english name", [""])[0],
        parte_edibile=numero(righe.get("parte edibile", [""])[0].removesuffix("%")),
    )


# Le qualificazioni alimentari restano nell'identità (es. light, integrale,
# con buccia, al naturale, fortificato). Gli stati sono confrontati a parte.
STATI = {
    "crudo": "crudo cruda crudi crude raw uncooked unheated",
    "cotto": "cotto cotta cotti cotte cooked",
    "lessato": "lessato lessata lessati lessate bollito bollita bolliti bollite boiled",
    "vapore": "al vapore|steamed",
    "forno": "al forno|baked",
    "arrosto": "arrosto roasted",
    "tostato": "tostato tostata tostati tostate toasted",
    "fritto": "fritto fritta fritti fritte fried",
    "scatola": "in scatola|in lattina|canned",
    "secco": "secco secca secchi secche dry dried dehydrated essiccato essiccata essiccati",
    "surgelato": "surgelato surgelata surgelati frozen",
    "affumicato": "affumicato affumicata affumicati smoked",
    "salamoia": "in salamoia|in brine",
    "sottolio": "sott olio|sottolio|in oil",
    "sotto_sale": "sotto sale|salt cured",
    "fermentato": "fermentato fermentata fermented",
    "germogliato": "germogliato germogliata germogliati sprouted",
    "polvere": "in polvere|powder|powdered",
    "scolato": "scolato scolata scolati drained",
}
# Le voci a più parole usano |; le altre elencano singoli token.
STATI = {
    stato: parole.split("|") if "|" in parole else parole.split()
    for stato, parole in STATI.items()
}
COTTURE = {"lessato", "vapore", "forno", "arrosto", "tostato", "fritto"}
CONNETTIVI = set("di del della dei delle da d a alla al ai alle the of".split())
DESCRITTORI_NEUTRI = {"generico", "generica", "generic"}
YOGURT_GRECO_INTERO = r"yogurt greco da latte intero"
# Flessioni ed equivalenze lessicali specifiche, senza stemming o sinonimi
# suggeriti per la ricerca in ricetta (possono indicare ingredienti diversi).
FLESSIONI = {
    "acciuga o alice": "acciuga", "alice": "acciuga", "acciughe": "acciuga",
    "bietole": "bietola", "barbabietole": "barbabietola", "cavolini": "cavoletto",
    "cavoletti": "cavoletto", "fichi": "fico", "funghi": "fungo",
    "carciofi": "carciofo", "pinoli": "pinolo", "arachidi": "arachide",
    "semi": "seme", "seeds": "seed", "catsup": "ketchup",
    "emmenthal": "emmental", "cetrioli": "cetriolo", "lattughe": "lattuga",
    "cavoli di bruxelles": "cavoletto bruxelles", "cavoli": "cavolo",
    "pumpkins": "pumpkin", "peanuts": "peanut", "pears": "pear",
    "beetroot": "beet", "beets": "beet", "figs": "fig",
    "ravanelli": "ravanello", "tortillas": "tortilla",
}
# Prefissi descrittivi neutri: si possono ignorare soltanto in posizione
# iniziale prima di una virgola. Non si eliminano varietà o ingredienti.
INVOLUCRI = {"fish", "spices", "beverages", "vegetables", "cheese"}
# Una voce senza stato esplicito è verificabile per pochi alimenti base
# venduti tal quali e per prodotti il cui nome identifica la preparazione.
CRUDI_DI_BASE = {
    "avocado", "mango", "papaya", "guava", "lime", "lattuga", "lettuce",
    "cetriolo", "cucumber", "barbabietola", "beet", "carciofo", "artichoke",
    "mela", "apple", "pera", "pear", "fico", "fig", "ravanello", "radish",
    "zenzero", "ginger", "cavoletto bruxelles", "brussels sprouts", "lima bean",
    "cavolo cappuccio", "cavolo rosso", "red cabbage", "bietola", "chard",
}
PRODOTTI_TAL_QUALI = {
    "acqua", "water", "ketchup", "kefir", "latticello", "buttermilk", "tempeh",
    "miso", "tahini", "hummus", "gochujang", "kimchi", "gouda", "feta", "tofu",
    "emmental", "bresaola", "speck", "noce moscata", "nutmeg", "paprika",
    "alloro", "bay leaf", "chili powder", "yogurt greco",
}
TIPI_PRODOTTO = {"olio", "oil", "aceto", "vinegar", "vino", "wine", "sciroppo", "syrup"}
PASTA_SECCA = {"pasta semola", "durum wheat pasta", "semolina pasta"}
# Indicatori nelle due lingue che impediscono a una traduzione abbreviata
# (es. Soy milk per Latte di soia zuccherato) di perdere la specificazione.
QUALIFICHE = {
    "dolcificato": r"zuccherat\w*|sweetened",
    "leggero": r"legger\w*|light|low fat|reduced fat",
    "integrale": r"integral\w*|whole wheat|whole grain",
    "magro": r"magr\w*|lean",
    "jasmine": r"jasmine",
    "pelato": r"pelat\w*|peeled|without peel",
    "buccia": r"con buccia|with peel",
    "intero": r"inter[oaie]|whole(?! wheat| grain)",
    "giallo": r"giall\w*|yellow",
    "bianco": r"bianc\w*|white",
    "rosso": r"ross\w*|red",
    "verde": r"verd[ei]|green",
    "lische": r"(?:con|with) (?:le )?(?:lische|bones)",
    "senza_sale": r"without salt|unsalted|senza sale",
    "salato": r"salted|salat\w*",
    "fortificato": r"fortificat\w*|fortified|enriched",
    "compatto": r"firm|compatto|duro",
    "morbido": r"soft|morbido",
    "setoso": r"silken|setoso",
    "con_calcio": r"con calcio|calcium sulfate|solfato di calcio",
    "maturo": r"matur[oaie]|mature|ripe",
    "immaturo": r"immatur[oaie]|immature|unripe",
    "naturale": r"plain|al naturale",
}
QUALIFICHE = {chiave: re.compile(r"\b(?:" + pattern + r")\b") for chiave, pattern in QUALIFICHE.items()}


@lru_cache(maxsize=32768)
def profilo(nome):
    prefisso, separatore, resto = nome.partition(",")
    involucro = bool(separatore and normalizza(prefisso) in INVOLUCRI)
    testo = normalizza(resto if involucro else nome)
    if testo == YOGURT_GRECO_INTERO:
        # La specificazione resta obbligatoria in qualifiche(). Questa
        # riduzione vale solo per la voce CREA semplice, senza aggiunte.
        testo = "yogurt greco"
    stati = set()
    for stato, parole in STATI.items():
        for parola in parole:
            testo, occorrenze = re.subn(r"\b" + parola + r"\b", " ", testo)
            if occorrenze:
                stati.add(stato)
    if not re.search(r"\b(?:formaggio|cheese|panna|cream|latte|milk|pasta)\b", testo):
        testo, occorrenze = re.subn(r"\b(?:fresc[oa]|fresch[ie]|fresh)\b", " ", testo)
        if occorrenze:
            stati.add("crudo")
    if stati & COTTURE:
        stati.discard("cotto")
    for variante, forma in FLESSIONI.items():
        testo = re.sub(r"\b" + variante + r"\b", forma, testo)
    parole = tuple(p for p in testo.split() if p not in CONNETTIVI)
    return parole, frozenset(stati), involucro


def qualifiche(nomi):
    normalizzati = [normalizza(nome) for nome in nomi if nome]
    attributi = {
        chiave for chiave, pattern in QUALIFICHE.items()
        if any(pattern.search(nome) for nome in normalizzati)
    }
    if YOGURT_GRECO_INTERO in normalizzati:
        attributi.add("naturale")
    return attributi


def nomi_alimento(riga):
    # name_it e name_en sono etichette del catalogo. Non usare alias culinari
    # (per esempio 'olio girasole' per 'olio di semi vari').
    return tuple(nome for nome in (riga.get("name_it"), riga.get("name_en")) if nome)


def descrizioni_alimento(riga):
    nomi = nomi_alimento(riga)
    # Per gli ID SR Legacy, name contiene la descrizione completa della
    # voce. Le etichette abbreviate in italiano e inglese possono ometterne
    # lo stato o altre caratteristiche (es. yogurt greco a latte intero).
    if str(riga["id"]).isdigit() and riga.get("name"):
        return nomi + (riga["name"],)
    return nomi


def stato_dai_nomi(nomi):
    stati = set().union(*(profilo(nome)[1] for nome in nomi))
    if stati & COTTURE:
        stati.discard("cotto")
    if stati - {"crudo", "surgelato"}:
        # "Uncooked/raw" può accompagnare uno stato più informativo (es.
        # prugne secche, uncooked). Non confondere crudo con il fresco.
        stati.discard("crudo")
    return stati


def stato_compatibile(riga, voce):
    nomi_voce = (voce.nome, voce.inglese)
    atteso = stato_dai_nomi(descrizioni_alimento(riga))
    trovato = stato_dai_nomi(nomi_voce)
    if riga.get("stato") == "cotto" and atteso and atteso <= {"secco", "polvere", "surgelato"}:
        atteso.add("cotto")
    base = " ".join(profilo(voce.nome)[0])
    tal_quale = (
        base in PRODOTTI_TAL_QUALI or bool(set(base.split()) & TIPI_PRODOTTO)
        or profilo(voce.nome)[2] and normalizza(voce.nome.split(",")[0]) == "spices"
    )
    if tal_quale and not trovato and atteso <= {"crudo"}:
        return True
    if not atteso and " ".join(profilo(riga["name_it"])[0]) in PASTA_SECCA and riga.get("stato") == "crudo":
        atteso = {"secco"}
    if trovato <= {"crudo"} and base in PASTA_SECCA:
        trovato = {"secco"}
    # Il catalogo chiama "crudo" anche i prodotti pronti all'uso. Se lo
    # stato è esplicito nel nome prevale sull'etichetta binaria del catalogo.
    if not atteso:
        atteso = {riga["stato"]} if riga.get("stato") in {"crudo", "cotto"} else set()
    if not trovato and base in CRUDI_DI_BASE:
        trovato = {"crudo"}
    if not trovato or not atteso:
        return None
    if atteso == trovato:
        return True
    if "cotto" in atteso and trovato & COTTURE:
        return None  # il metodo specifico non è verificato nel catalogo
    if "cotto" in trovato and atteso & COTTURE:
        return None
    if atteso < trovato or trovato < atteso:
        return None
    return False


def fdc_dichiarato(riga):
    codice = str(riga["id"])
    if re.fullmatch(r"[0-9]+", codice):
        return codice
    trovato = re.search(r"\bUSDA\s+FDC\s+([0-9]+)\b", riga.get("source") or "", re.I)
    return trovato[1] if trovato else None


def identita(nomi, voce):
    """Restituisce A, B, C o None per la sola identità lessicale."""
    livello = None
    for nome in nomi:
        atteso, _, _ = profilo(nome)
        for etichetta in (voce.nome, voce.inglese):
            trovato, _, involucro = profilo(etichetta)
            if not atteso or not trovato:
                continue
            if normalizza(nome) == normalizza(etichetta):
                return "A"
            if atteso == trovato and not involucro:
                return "A"
            tokens_attesi, tokens_trovati = Counter(atteso), Counter(trovato)
            if tokens_attesi == tokens_trovati or (
                tokens_attesi < tokens_trovati
                and (tokens_trovati - tokens_attesi).keys() <= DESCRITTORI_NEUTRI
            ):
                livello = "B"
            elif livello is None and (tokens_attesi < tokens_trovati or tokens_trovati < tokens_attesi):
                livello = "C"
    return livello


@dataclass
class Esito:
    voce: Voce | None = None
    livello: str | None = None
    nota: str = ""
    candidati: tuple = ()


def abbina_nome(riga, voci):
    nomi = nomi_alimento(riga)
    qs = qualifiche(descrizioni_alimento(riga))
    ordinati = []
    concorrenti_incerti = set()
    for voce in voci:
        livello = identita(nomi, voce)
        if livello is None:
            continue
        compatibile = stato_compatibile(riga, voce)
        if compatibile is False:
            continue
        qualifica_voce = qualifiche((voce.nome, voce.inglese))
        if compatibile is None or qs != qualifica_voce:
            if livello in {"A", "B"} and qs == qualifica_voce:
                concorrenti_incerti.add(voce.codice)
            livello = "C"
        ordinati.append((livello, voce))

    ordinati.sort(key=lambda coppia: (coppia[0], normalizza(coppia[1].nome), coppia[1].codice))
    if not ordinati:
        return Esito(nota="Nessuna voce con identità e stato compatibili")
    livello, voce = ordinati[0]
    pari = [v for grado, v in ordinati if grado == livello]
    if livello == "C" or len(pari) > 1 or (livello == "B" and concorrenti_incerti):
        return Esito(
            livello="C", nota="Più candidati equivalenti" if len(pari) > 1 and livello != "C"
            else "Identità, variante o stato non verificabili",
            candidati=tuple(v for _, v in ordinati[:3]),
        )
    nota = "Nome normalizzato o voce base corrispondente" if livello == "A" else (
        "Token significativi corrispondenti e candidato unico"
    )
    return Esito(voce, livello, nota)


def voci_crea_candidate(riga, indice):
    # Anche uno stato assente o un'identità parziale possono essere precisati
    # dalla scheda. Non scaricare i candidati con uno stato già incompatibile.
    nomi = nomi_alimento(riga)
    return [
        v for v in indice.values()
        if identita(nomi, v) and stato_compatibile(riga, v) is not False
    ]


USDA_DERIVAZIONI_ESCLUSE = {
    *range(5, 37), *range(38, 42), 43, 47, 49, 50, 52, 53,
    *range(55, 68), 71, 73, 74, 78, 79,
}


def leggi_usda(cartella):
    voci = {}
    with (cartella / "food.csv").open(encoding="utf-8-sig", newline="") as file:
        for riga in csv.DictReader(file):
            codice = riga["fdc_id"]
            voci[codice] = Voce(USDA, codice, riga["description"], problema="Calcio per 100 g non riportato")
    visti = set()
    with (cartella / "food_nutrient.csv").open(encoding="utf-8-sig", newline="") as file:
        for riga in csv.DictReader(file):
            codice = riga["fdc_id"]
            if riga["nutrient_id"] != "1087" or codice not in voci:
                continue
            if codice in visti:
                raise ValueError(f"USDA: più righe di calcio per FDC {codice}")
            visti.add(codice)
            valore = numero(riga["amount"])
            derivazione = riga.get("derivation_id", "")
            problema = "" if valore is not None else "Calcio per 100 g non riportato"
            # Derivazioni SR Legacy che indicano imputazione, ricetta,
            # stima, aggregato misto o sostituzione con altri alimenti.
            # Lo zero pubblicato (codice 68) è ammesso esplicitamente.
            if derivazione.isdigit() and int(derivazione) in USDA_DERIVAZIONI_ESCLUSE:
                valore, problema = None, "Calcio USDA stimato, imputato o calcolato"
            voci[codice] = replace(
                voci[codice], valore=valore, problema=problema, origine_dato=derivazione,
            )
    return voci


def abbina_usda(riga, voci):
    codice = fdc_dichiarato(riga)
    if codice == str(riga["id"]):
        if codice in voci:
            return Esito(voci[codice], "A", "food_id numerico corrisponde alla scheda SR Legacy")
        return Esito(nota=f"FDC {codice} assente dal rilascio SR Legacy")
    if not codice:
        return abbina_nome(riga, voci.values())

    # I riferimenti testuali del catalogo possono essere errati. Verificarli
    # contro entrambe le etichette e l'eventuale descrizione USDA in name.
    # La descrizione completa ha la precedenza su una traduzione abbreviata.
    descrizione = riga.get("name")
    if descrizione:
        uguali = [v for v in voci.values() if normalizza(v.nome) == normalizza(descrizione)]
        if len(uguali) == 1:
            voce = uguali[0]
            nota = (
                "Codice USDA FDC in source e descrizione SR Legacy corrispondenti"
                if voce.codice == codice else
                f"Descrizione SR Legacy esatta; il codice FDC {codice} in source non corrisponde"
            )
            return Esito(voce, "A", nota)
    esito = abbina_nome(riga, voci.values())
    if esito.voce is None or esito.voce.codice != codice:
        esito.nota += f". Riferimento FDC {codice} in source non confermato"
    return esito


# Priorità di lettura basata sui nomi: categoria_impatto usa "cereali"
# anche per ketchup e frutta secca dolce, quindi non identifica questi gruppi.
NOMI_RILEVANTI = re.compile(
    r"\b(?:formaggi?o|latte|yogurt|latticello|kefir|panna fresca|burro|"
    r"gouda|emmental|feta|cheddar|tofu|tempeh|tahini|"
    r"semi|arachidi|mandorle|noc[ie]|pinoli|anacardi|castagne|"
    r"lattuga|bietol[ae]|spinaci|rucola|cavolo (?:riccio|verde riccio|cinese)|bok choy|"
    r"fagiol\w*|ceci|piselli|lenticchi\w*|edamame|"
    r"pane|panino|crackers|sfoglia|cereali|pasta di semola|riso|avena|segale|"
    r"mais|orzo|quinoa|farro|bulgur|granola|noodle|soba|popcorn|paximadia|"
    r"salsa (?:di soia|di pesce|hoisin|teriyaki)|miso|hummus)\b"
)


def categoria(riga):
    nome = normalizza(riga.get("name_it"))
    if re.search(r"\b(?:spezie|olio|aceto|acqua|sale|vino|sidro|semi di (?:cumino|finocchio))\b", nome):
        return "altro"
    if NOMI_RILEVANTI.search(nome) or "lische" in qualifiche(nomi_alimento(riga)):
        return "rilevante"
    return "altro"


def dettaglio(voce):
    return {
        "fonte": voce.fonte, "codice_voce": voce.codice, "nome_voce": voce.nome,
        "url": voce.url, "valore": voce.valore, "origine_dato": voce.origine_dato or None,
        "parte_edibile_percento": voce.parte_edibile,
    }


def risolvi(riga, n_piatti, crea, usda):
    esiti = {"CREA": crea, USDA: usda}
    record = {
        "food_id": riga["id"], "name_it": riga["name_it"], "n_piatti": n_piatti,
        "categoria": categoria(riga), "valore": None, "fonte": None,
        "codice_voce": None, "nome_voce": None, "url": None, "livello": None,
        "altra_fonte": None, "nota": "", "stato": "non trovato",
        "candidati": [],
    }
    validi = [e for e in esiti.values() if e.voce and e.voce.valore is not None]
    candidati = [dettaglio(v) for e in esiti.values() for v in e.candidati]
    if validi:
        scelto = validi[0]
        record.update(dettaglio(scelto.voce), livello=scelto.livello, stato="risolto", nota=scelto.nota)
        altra = usda if scelto is crea else crea
        if altra.voce:
            record["altra_fonte"] = dict(dettaglio(altra.voce), livello=altra.livello, nota=altra.voce.problema)
        if len(validi) == 2:
            differenza = round(abs(crea.voce.valore - usda.voce.valore), 10)
            # Percentuale riferita a USDA. Con base zero non è definita.
            record["differenza_assoluta"] = differenza
            record["differenza_percentuale_su_usda"] = (
                round(differenza / usda.voce.valore * 100, 4)
                if usda.voce.valore != 0 else None
            )
        elif scelto is usda:
            motivo_crea = crea.voce.problema if crea.voce else crea.nota
            record["nota"] += f". CREA: {motivo_crea}"
    else:
        record["nota"] = " | ".join(
            f"{fonte}: {esito.voce.problema if esito.voce else esito.nota}"
            for fonte, esito in esiti.items()
        )
        if candidati:
            record.update(stato="ambiguo", livello="C")
    record["candidati"] = candidati[:3]
    record["verifica_fonti"] = {
        fonte: dict(dettaglio(esito.voce), livello=esito.livello, nota=esito.voce.problema or esito.nota)
        if esito.voce else {"livello": esito.livello, "nota": esito.nota}
        for fonte, esito in esiti.items()
    }
    return record


def leggi_manuali(percorso):
    if percorso is None:
        return {}
    dati = json.loads(percorso.read_bytes())
    if not isinstance(dati, dict):
        raise ValueError(f"{percorso}: atteso un oggetto JSON indicizzato per food_id")
    manuali = {}
    for id_, scelta in dati.items():
        fonte = scelta.get("fonte") if isinstance(scelta, dict) else None
        codice = str(scelta.get("codice")) if isinstance(scelta, dict) else ""
        if fonte not in ("CREA", USDA) or not re.fullmatch(r"[0-9]+", codice):
            raise ValueError(f"{percorso}: fonte o codice non validi per {id_}")
        forza = scelta.get("forza", False)
        if not isinstance(forza, bool):
            raise ValueError(f"{percorso}: forza deve essere un booleano per {id_}")
        manuali[id_] = (fonte, codice, forza)
    return manuali


def abbina_manuale(record, scelta, crea, indice, schede, usda):
    fonte, codice = scelta[:2]
    sostituisce = record["stato"] == "risolto"
    if sostituisce and scelta[2:] != (True,):
        return
    if fonte == "CREA":
        percorso = crea / f"{codice}.html"
        voce = schede.get(codice)
        if voce is None and percorso.is_file():
            voce = leggi_scheda(
                percorso.read_text(encoding="utf-8-sig"), indice.get(codice, Voce(fonte, codice, "")),
            )
            schede[codice] = voce
        motivo = "scheda assente dalla cache"
    else:
        voce = usda.get(codice)
        motivo = "voce assente dal rilascio SR Legacy in cache"

    if voce and voce.valore is not None and voce.nome:
        nota = f"abbinamento scelto a mano: {voce.nome}"
        if sostituisce:
            automatico = record["verifica_fonti"][record["fonte"]]
            record["altra_fonte"] = dict(automatico, nota=record["nota"])
            record.pop("differenza_assoluta", None)
            record.pop("differenza_percentuale_su_usda", None)
            nota = f"abbinamento scelto a mano (forzato su {fonte}): {voce.nome}"
        record.update(dettaglio(voce), livello="M", stato="risolto", nota=nota)
        record["verifica_fonti"][fonte] = dict(dettaglio(voce), livello="M", nota=nota)
    else:
        if voce:
            motivo = voce.problema or "nome della voce assente dalla scheda"
        nota = f"Abbinamento manuale {fonte} {codice}: {motivo}"
        if sostituisce:
            record["nota"] += f" | {nota}"
            return
        record.update(stato="non trovato", livello=None, nota=nota)
        verifica = dettaglio(voce) if voce else {"codice_voce": codice}
        record["verifica_fonti"][fonte] = dict(verifica, livello=None, nota=nota)


def serializza(dati):
    return (json.dumps(dati, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def leggi_input(fotografia=FOTOGRAFIA, elenco=ELENCO):
    originale = fotografia.read_bytes()
    dati = json.loads(originale)
    if serializza(dati) != originale:
        raise ValueError("La serializzazione della fotografia non coincide con quella originale")
    ids = json.loads(elenco.read_bytes())
    righe = dati["tabelle"]["foods"]["righe"]
    target = {str(r["id"]): r for r in righe if str(r["id"]) in ids}
    if ids.keys() != target.keys():
        raise ValueError(f"ID assenti dalla fotografia: {', '.join(sorted(ids.keys() - target.keys()))}")
    if any(r[CALCIO] is not None for r in target.values()):
        raise ValueError("L'elenco contiene alimenti con calcio già valorizzato")
    return dati, ids, target


def nuova_fotografia(dati, risultati):
    risolti = {str(r["food_id"]): r for r in risultati if r["stato"] == "risolto"}
    for riga in dati["tabelle"]["foods"]["righe"]:
        record = risolti.get(str(riga["id"]))
        if record is None:
            continue
        codice = record["codice_voce"]
        fonte = (
            f"CREA Tabelle2019,alimento {codice},nutriente 210"
            if record["fonte"] == "CREA" else f"USDA SR Legacy,FDC {codice},nutrient 1087;release2018-04"
        )
        riga[CALCIO] = record["valore"]
        riga[STIMATO] = False
        provenienza = {
            "fonte": fonte, "codice_origine": codice, "url": record["url"],
            "stimato": False, "motivazione": record["nota"], "unita": "mg",
        }
        fonti = riga["micronutrienti_fonti"]
        if CALCIO in fonti:
            fonti[CALCIO] = provenienza
        else:
            riga["micronutrienti_fonti"] = {CALCIO: provenienza, **fonti}
    return serializza(dati)


def markdown(risultati):
    def cella(valore):
        return "—" if valore is None else str(valore).replace("|", r"\|").replace("\n", " ")

    def tabella(titoli, righe):
        return [
            "| " + " | ".join(titoli) + " |",
            "| " + " | ".join("---" for _ in titoli) + " |",
            *("| " + " | ".join(cella(v) for v in riga) + " |" for riga in righe),
        ]

    def base(r):
        return r["name_it"], r["food_id"], r["n_piatti"], r["categoria"]

    def candidati(r):
        return " / ".join(
            f'{c["fonte"]} {c["codice_voce"]} – {c["nome_voce"]}' for c in r["candidati"]
        )

    intestazione = ("Alimento", "ID", "Piatti", "Categoria")
    risolti = [r for r in risultati if r["stato"] == "risolto"]
    return "\n".join([
        "# Calcio per 100 g di parte edibile", "",
        f"{len(risolti)} alimenti risolti su {len(risultati)}.", "",
        *tabella(
            intestazione + ("mg", "Fonte", "Codice", "Nome voce", "Livello"),
            (base(r) + tuple(r[k] for k in ("valore", "fonte", "codice_voce", "nome_voce", "livello"))
             for r in risolti if r["livello"] != "M"),
        ),
        "", "## Abbinamenti manuali (M)", "",
        *tabella(
            ("Alimento", "Nome voce", "ID", "Piatti", "Categoria", "mg", "Fonte", "Codice"),
            ((r["name_it"], r["nome_voce"], r["food_id"], r["n_piatti"], r["categoria"],
              r["valore"], r["fonte"], r["codice_voce"])
             for r in risolti if r["livello"] == "M" and r["altra_fonte"] is None),
        ),
        "", "## Forzati", "",
        *tabella(
            intestazione + ("Valore nuovo (mg)", "Valore automatico scartato (mg)", "Fonte automatica",
                            "Nota"),
            (base(r) + (r["valore"], r["altra_fonte"]["valore"], r["altra_fonte"]["fonte"], r["nota"])
             for r in risolti if r["livello"] == "M" and r["altra_fonte"] is not None),
        ),
        "", "## Non trovati", "",
        *tabella(intestazione + ("Motivo",),
                 (base(r) + (r["nota"],) for r in risultati if r["stato"] == "non trovato")),
        "", "## Ambigui", "",
        *tabella(intestazione + ("Motivo", "Primi tre candidati"),
                 (base(r) + (r["nota"], candidati(r)) for r in risultati if r["stato"] == "ambiguo")),
        "", "## Differenze CREA–USDA", "",
        "Differenza percentuale calcolata sul valore USDA, indefinita se USDA vale zero.", "",
        *tabella(
            intestazione + ("CREA (mg)", "USDA (mg)", "Differenza assoluta (mg)", "Differenza (%)"),
            (base(r) + (r["valore"], r["altra_fonte"]["valore"], r["differenza_assoluta"],
                        r["differenza_percentuale_su_usda"])
             for r in risolti if "differenza_assoluta" in r),
        ),
        "",
    ])


def scrivi_atomico(percorso, scrivi):
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=percorso.parent, delete=False) as file:
        temporaneo = Path(file.name)
        try:
            scrivi(file)
            file.close()
            temporaneo.replace(percorso)
        finally:
            temporaneo.unlink(missing_ok=True)


class Scaricatore:
    def __init__(self):
        self.ultima_richiesta = None

    def scarica(self, url, percorso):
        if percorso.is_file():
            return
        if self.ultima_richiesta is not None:
            time.sleep(max(0, 0.5 - (time.monotonic() - self.ultima_richiesta)))
        richiesta = Request(url, headers={"User-Agent": "calcio-fonti"})
        with urlopen(richiesta, timeout=60) as risposta:
            scrivi_atomico(percorso, lambda file: shutil.copyfileobj(risposta, file))
        self.ultima_richiesta = time.monotonic()


def scarica(cache, target, manuali=None):
    rete = Scaricatore()
    crea = cache / "crea"
    rete.scarica(INDICE, crea / "indice.html")
    indice = leggi_indice((crea / "indice.html").read_text(encoding="utf-8-sig"))
    candidati = {v.codice: v for r in target.values() for v in voci_crea_candidate(r, indice)}
    for scelta in (manuali or {}).values():
        fonte, codice = scelta[:2]
        if fonte == "CREA":
            candidati[codice] = indice.get(codice, Voce(fonte, codice, ""))
    for codice, voce in sorted(candidati.items()):
        percorso = crea / f"{codice}.html"
        rete.scarica(voce.url, percorso)
        leggi_scheda(percorso.read_text(encoding="utf-8-sig"), voce)

    usda = cache / "usda"
    necessari = ("food.csv", "food_nutrient.csv")
    mancanti = [nome for nome in necessari if not (usda / USDA_DIR / nome).is_file()]
    if mancanti:
        archivio = usda / "sr_legacy.zip"
        rete.scarica(USDA_ZIP, archivio)
        with zipfile.ZipFile(archivio) as zip_usda:
            for nome in mancanti:
                with zip_usda.open(f"{USDA_DIR}/{nome}") as contenuto:
                    scrivi_atomico(usda / USDA_DIR / nome, lambda file: shutil.copyfileobj(contenuto, file))
    return len(candidati)


def abbina(cache, uscita, dati, ids, target, destinazione, manuali=None):
    crea = cache / "crea"
    indice = leggi_indice((crea / "indice.html").read_text(encoding="utf-8-sig"))
    usda = leggi_usda(cache / "usda" / USDA_DIR)
    candidati = {id_: voci_crea_candidate(riga, indice) for id_, riga in target.items()}
    manuali = manuali or {}
    codici_manuali_crea = {scelta[1] for scelta in manuali.values() if scelta[0] == "CREA"}
    schede = {}
    mancanti = set()
    for voce in {v.codice: v for voci in candidati.values() for v in voci}.values():
        percorso = crea / f"{voce.codice}.html"
        if not percorso.is_file():
            if voce.codice in codici_manuali_crea:
                mancanti.add(voce.codice)
                continue
            raise ValueError(f"Cache incompleta: manca {percorso}. Eseguire prima scarica con la stessa cache")
        schede[voce.codice] = leggi_scheda(percorso.read_text(encoding="utf-8-sig"), voce)
    risultati = []
    for id_, riga in target.items():
        assenti = [v for v in candidati[id_] if v.codice in mancanti]
        if assenti:
            codici = ", ".join(v.codice for v in assenti)
            esito_crea = Esito(nota=f"Schede candidate assenti dalla cache: {codici}", candidati=tuple(assenti))
        else:
            esito_crea = abbina_nome(riga, [schede[v.codice] for v in candidati[id_]])
        record = risolvi(riga, ids[id_], esito_crea, abbina_usda(riga, usda))
        if id_ in manuali:
            abbina_manuale(record, manuali[id_], crea, indice, schede, usda)
        risultati.append(record)
    risultati.sort(key=lambda r: (r["categoria"] != "rilevante", -r["n_piatti"], normalizza(r["name_it"]), str(r["food_id"])))
    fotografia = nuova_fotografia(dati, risultati)
    scrivi_atomico(uscita / "calcio-valori.json", lambda file: file.write(serializza(risultati)))
    scrivi_atomico(uscita / "calcio-valori.md", lambda file: file.write(markdown(risultati).encode("utf-8")))
    scrivi_atomico(destinazione, lambda file: file.write(fotografia))
    return risultati


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comandi = parser.add_subparsers(dest="comando", required=True)
    download = comandi.add_parser("scarica", help="Popola la cache delle fonti (richiede rete)")
    offline = comandi.add_parser("abbina", help="Usa solo la cache e scrive i report e la nuova fotografia")
    for comando in (download, offline):
        comando.add_argument("--cache", type=Path, required=True)
        comando.add_argument("--base", type=Path, default=FOTOGRAFIA, help="Fotografia di partenza")
        comando.add_argument("--elenco", type=Path, default=ELENCO, help="Percorso alternativo dell'elenco ID")
        comando.add_argument("--manuali", type=Path,
                             help='File JSON per food_id. "forza": true sostituisce anche gli esiti automatici')
    offline.add_argument("--uscita", type=Path, required=True)
    offline.add_argument("--foto-uscita", type=Path, default=FOTOGRAFIA_CALCIO,
                         help="Destinazione della fotografia con il calcio aggiornato")
    args = parser.parse_args()
    try:
        if args.comando == "abbina" and args.base.resolve() == args.foto_uscita.resolve():
            raise ValueError("La fotografia di uscita deve essere diversa dalla base")
        dati, ids, target = leggi_input(args.base, args.elenco)
        manuali = leggi_manuali(args.manuali)
        if args.comando == "scarica":
            print(f"Cache pronta: {scarica(args.cache, target, manuali)} schede CREA e CSV USDA SR Legacy.")
        else:
            risultati = abbina(args.cache, args.uscita, dati, ids, target, args.foto_uscita, manuali)
            print(f"Risolti {sum(r['stato'] == 'risolto' for r in risultati)}/{len(risultati)} alimenti. "
                  f"Report in {args.uscita}, fotografia in {args.foto_uscita}.")
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as errore:
        print(f"Errore: {errore}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
