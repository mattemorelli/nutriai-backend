# -*- coding: utf-8 -*-
"""Punteggio degli abbinamenti di un piatto con le ricette italiane vere (fase 3, catalogo Italia).

COSA FA
  Un piatto e' una lista di (food_id, grammi). Gli ingredienti vengono raggruppati in FAMIGLIE
  (dati/famiglie-ingredienti.csv: pollo e tacchino -> pollame, pasta secca/integrale -> pasta, ...).
  Condimenti e aromi (olio, sale, pepe, aglio, burro, spezie, erbe, aceto, vino, zucchero/miele, limone)
  non contano come ingredienti principali. Ogni altro ingrediente conta se pesa almeno
  min(15 g, 10% del piatto). Per ogni coppia di famiglie del piatto si confronta:
     osservato = n. ricette (fra le N ricette con almeno 2 famiglie principali) in cui le due famiglie stanno insieme
     atteso    = fa * fb / N   (quante ne ci aspetteremmo se le due famiglie fossero indipendenti)
  Classe della COPPIA:
     SUPPORTATA   osservato >= 2, oppure >= 1 nelle ricette moderne (GRANITA)
     RARA         atteso >= 2 e osservato = 0: la base avrebbe dovuto vederla e non la vede
                  (la variante "lift < 0.2 con atteso >= 3" e' stata provata e scartata: vedi nota nel vault)
     NON VALUTABILE  tutto il resto (dati insufficienti: ingrediente raro nella base)
  Classe del PIATTO:
     A POSTO         tutte le coppie SUPPORTATE (o un solo ingrediente principale, o nessuno)
     SOSPETTO        almeno una coppia RARA
     NON VALUTABILE  nessuna coppia rara, ma almeno una non valutabile

USO
  Un piatto nuovo (food_id:grammi, separati da spazio):
     python3 -I ricette-fonti/script/punteggio.py piatto 170457:150 pasta_it:80 171077:120
  oppure con JSON ('[["food_id", grammi], ...]' o '[{"food_id":..,"grams":..}]'):
     python3 -I ricette-fonti/script/punteggio.py piatto --json '[["170457",150],["pasta_it",80]]'
  Tutto il catalogo italiano (legge il DB con SELECT via node db.js + i lotti offline) -> dati/punteggio-piatti.csv:
     python3 -I ricette-fonti/script/punteggio.py catalogo
  Tabelle di appoggio (frequenze e coppie per famiglia) -> dati/frequenze-famiglie.csv, dati/coppie-famiglie.csv:
     python3 -I ricette-fonti/script/punteggio.py tabelle
  Da Python:  from punteggio import Base; Base().valuta([("170457",150),("pasta_it",80)])
"""
import csv, itertools, json, os, subprocess, sys
from collections import Counter, defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
DATI = os.path.join(RADICE, "ricette-fonti", "dati")

# soglie (dichiarate; modificabili)
SOGLIA_G = 15.0            # un ingrediente e' principale se pesa >= min(SOGLIA_G, 10% del piatto)
OSS_SUPPORTATA = 2         # osservato minimo (tutte le fonti)
OSS_SUPPORTATA_GRANITA = 1 # basta 1 nelle ricette moderne
ATTESO_RARA = 2.0          # atteso minimo per dire "doveva comparire" se osservato = 0
ATTESO_RARA_LIFT = None    # variante scartata: (atteso >= 3 e lift < 0.2) segnalava anche polenta+funghi (oss 1, atteso 7)
LIFT_RARA = 0.2


class Base:
    def __init__(self, dati=DATI):
        self.fam = {}      # food_id -> (famiglia, ruolo)
        with open(os.path.join(dati, "famiglie-ingredienti.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                self.fam[r["food_id"]] = (r["famiglia"], r["ruolo"])
        nome2id = {}
        with open(os.path.join(dati, "collegamento-ingredienti.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["food_id"]:
                    nome2id[r["ingrediente"]] = r["food_id"]
        ric = json.load(open(os.path.join(dati, "ricette.json"), encoding="utf-8"))
        self.N = 0
        self.f = Counter()                   # famiglia -> n ricette (fra le N)
        self.coppia = Counter()              # (a,b) -> n ricette
        self.coppia_gr = Counter()           # (a,b) -> n ricette GRANITA
        self.per_fonte = Counter()
        for r in ric:
            s = set()
            for ing in r["ingredienti"]:
                fid = nome2id.get(ing)
                if fid:
                    fam, ruolo = self.famiglia(fid)
                    if ruolo == "principale":
                        s.add(fam)
            if len(s) < 2:
                continue
            self.N += 1
            self.per_fonte[r["fonte"]] += 1
            for a in s:
                self.f[a] += 1
            for a, b in itertools.combinations(sorted(s), 2):
                self.coppia[(a, b)] += 1
                if r["fonte"] == "granita":
                    self.coppia_gr[(a, b)] += 1

    def famiglia(self, food_id):
        return self.fam.get(str(food_id), (str(food_id), "principale"))

    def famiglie_piatto(self, ingredienti):
        """-> {famiglia: grammi} dei soli ingredienti principali del piatto."""
        ing = [(str(a), float(g)) for a, g in ingredienti]
        tot = sum(g for _, g in ing) or 1.0
        soglia = min(SOGLIA_G, 0.10 * tot)
        out = defaultdict(float)
        for fid, g in ing:
            fam, ruolo = self.famiglia(fid)
            if ruolo == "principale" and g >= soglia:
                out[fam] += g
        return dict(out)

    def valuta_coppia(self, a, b):
        a, b = sorted((a, b))
        oss = self.coppia.get((a, b), 0)
        oss_gr = self.coppia_gr.get((a, b), 0)
        atteso = self.f.get(a, 0) * self.f.get(b, 0) / self.N if self.N else 0.0
        lift = oss / atteso if atteso > 0 else None
        if oss >= OSS_SUPPORTATA or oss_gr >= OSS_SUPPORTATA_GRANITA:
            cl = "supportata"
        elif (atteso >= ATTESO_RARA and oss == 0) or (ATTESO_RARA_LIFT is not None and atteso >= ATTESO_RARA_LIFT
                                                      and lift is not None and lift < LIFT_RARA):
            cl = "rara"
        else:
            cl = "non valutabile"
        return {"a": a, "b": b, "osservato": oss, "osservato_granita": oss_gr,
                "atteso": round(atteso, 2), "lift": None if lift is None else round(lift, 3), "classe": cl}

    def valuta(self, ingredienti):
        fam = self.famiglie_piatto(ingredienti)
        nomi = sorted(fam)
        coppie = [self.valuta_coppia(a, b) for a, b in itertools.combinations(nomi, 2)]
        if any(c["classe"] == "rara" for c in coppie):
            cl = "SOSPETTO"
        elif any(c["classe"] == "non valutabile" for c in coppie):
            cl = "NON VALUTABILE"
        else:
            cl = "A POSTO"
        return {"classe": cl, "famiglie": fam, "coppie": coppie}


def _fmt(c):
    return "%s+%s (oss %d, atteso %.1f)" % (c["a"], c["b"], c["osservato"], c["atteso"])


def righe_csv(base, piatto_id, nome, slot, ingredienti, gruppo=""):
    v = base.valuta(ingredienti)
    rare = [_fmt(c) for c in v["coppie"] if c["classe"] == "rara"]
    nv = [_fmt(c) for c in v["coppie"] if c["classe"] == "non valutabile"]
    return v, {"id": piatto_id, "nome": nome, "meal_slot": slot, "gruppo_proteico": gruppo,
               "classe": v["classe"], "famiglie_principali": "|".join(sorted(v["famiglie"])),
               "coppie_rare": "; ".join(rare), "coppie_non_valutabili": "; ".join(nv)}


# ---------- catalogo ----------
def _db(sql):
    r = subprocess.run(["node", "db.js", sql], cwd=RADICE, capture_output=True, text=True, check=True)
    t = r.stdout.strip()
    return json.loads(t) if t.startswith("[") else []


PRECEDENZA = [("pesce", ("pesce", "crostacei", "molluschi")), ("carne_rossa", ("carne_rossa", "maiale")),
              ("carne_bianca", ("carne_bianca",)), ("uova", ("uova",)), ("legumi", ("legumi", "soia")),
              ("formaggio", ("latticini",))]


def gruppo_proteico(ingredienti, prot100, cat):
    """Approssimazione della regola 10 di CLAUDE.md: ancora = ingredienti con >=10 g o >=25% della proteina
    del piatto; il gruppo viene dalle categorie dell'ancora (precedenza pesce > carne rossa > bianca > uova > legumi > formaggio)."""
    prot = {}
    for fid, g in ingredienti:
        prot[fid] = prot.get(fid, 0) + (prot100.get(fid) or 0) * g / 100.0
    tot = sum(prot.values()) or 1.0
    ancora = [f for f, p in prot.items() if p >= 10 or p >= 0.25 * tot]
    cats = set()
    for f in ancora:
        cats |= cat.get(f, set())
    for nome, chi in PRECEDENZA:
        if cats & set(chi):
            return nome
    return "nessuno"


def carica_catalogo():
    foods = {r["id"]: r for r in _db("select id, name_it, protein_100g from foods")}
    cat = defaultdict(set)
    for r in _db("select food_id, categoria from categorie_alimenti"):
        cat[r["food_id"]].add(r["categoria"])
    prot100 = {k: (float(v["protein_100g"]) if v["protein_100g"] is not None else 0.0) for k, v in foods.items()}
    piatti = []
    sql = ("select d.id, d.name, d.meal_slot, (select json_agg(json_build_object('food_id',di.food_id,'grams',di.grams)) "
           "from dish_ingredients di where di.dish_id=d.id) ing from dishes d where d.paese='italia' and 'it'=any(d.mercati) order by d.id")
    for r in _db(sql):
        piatti.append((r["id"], r["name"], r["meal_slot"], [(i["food_id"], i["grams"]) for i in r["ing"] or []], "db"))
    ids_db = {p[0] for p in piatti}
    cn = os.path.join(RADICE, "generatore-py", "catalogo-nuovo")
    for fn in sorted(os.listdir(cn)):
        if fn.startswith("lotto-") and fn.endswith(".json") and "validazione" not in fn:
            for p in json.load(open(os.path.join(cn, fn), encoding="utf-8")):
                if p.get("paese") == "italia" and p["id"] not in ids_db:
                    piatti.append((p["id"], p["name"], p["meal_slot"],
                                   [(i["food_id"], i["grams"]) for i in p["ingredienti"]], "offline"))
    return piatti, prot100, cat


def cmd_catalogo():
    base = Base()
    piatti, prot100, cat = carica_catalogo()
    righe = []
    for pid, nome, slot, ing, orig in piatti:
        _, riga = righe_csv(base, pid, nome, slot, ing, gruppo_proteico(ing, prot100, cat))
        riga["origine"] = orig
        righe.append(riga)
    righe.sort(key=lambda r: ({"SOSPETTO": 0, "NON VALUTABILE": 1, "A POSTO": 2}[r["classe"]], r["meal_slot"], r["nome"]))
    out = os.path.join(DATI, "punteggio-piatti.csv")
    campi = ["id", "nome", "meal_slot", "gruppo_proteico", "classe", "famiglie_principali", "coppie_rare", "coppie_non_valutabili", "origine"]
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campi); w.writeheader(); w.writerows(righe)
    print("piatti:", len(righe), "->", out)
    print("classi:", dict(Counter(r["classe"] for r in righe)))
    for chiave in ("meal_slot", "gruppo_proteico"):
        t = defaultdict(Counter)
        for r in righe:
            t[r[chiave]][r["classe"]] += 1
        print("per", chiave)
        for k, c in sorted(t.items()):
            print("  %-16s tot %3d  A POSTO %3d  SOSPETTO %3d  NON VALUTABILE %3d" % (k, sum(c.values()), c["A POSTO"], c["SOSPETTO"], c["NON VALUTABILE"]))


def cmd_tabelle():
    base = Base()
    with open(os.path.join(DATI, "frequenze-famiglie.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["famiglia", "n_ricette", "su_N"])
        for k, n in base.f.most_common():
            w.writerow([k, n, base.N])
    with open(os.path.join(DATI, "coppie-famiglie.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["famiglia_a", "famiglia_b", "osservato", "osservato_granita", "atteso", "lift"])
        for (a, b), n in sorted(base.coppia.items(), key=lambda x: -x[1]):
            at = base.f[a] * base.f[b] / base.N
            w.writerow([a, b, n, base.coppia_gr.get((a, b), 0), round(at, 2), round(n / at, 3)])
    print("N ricette con >=2 famiglie principali:", base.N, dict(base.per_fonte))


def main(argv):
    if not argv or argv[0] not in ("piatto", "catalogo", "tabelle"):
        print(__doc__); return 1
    if argv[0] == "catalogo":
        cmd_catalogo(); return 0
    if argv[0] == "tabelle":
        cmd_tabelle(); return 0
    args = argv[1:]
    if args and args[0] == "--json":
        raw = json.loads(args[1])
        ing = [(x["food_id"], x["grams"]) if isinstance(x, dict) else (x[0], x[1]) for x in raw]
    else:
        ing = []
        for a in args:
            fid, g = a.rsplit(":", 1)
            ing.append((fid, float(g)))
    v = Base().valuta(ing)
    print("CLASSE:", v["classe"])
    print("Famiglie principali:", ", ".join("%s (%d g)" % (k, g) for k, g in sorted(v["famiglie"].items())) or "nessuna")
    for c in v["coppie"]:
        print("  %-15s %s + %s: osservato %d (granita %d), atteso %.1f, lift %s" % (
            c["classe"].upper(), c["a"], c["b"], c["osservato"], c["osservato_granita"], c["atteso"], c["lift"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
