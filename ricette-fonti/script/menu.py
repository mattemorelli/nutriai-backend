# -*- coding: utf-8 -*-
"""Estrae i menu dell'Artusi ("Note di pranzi") e li collega alle ricette numerate.
Uso: python3 -I menu.py <ricette-fonti> <foods.json>
Scrive: dati/artusi-menu.json, dati/menu-sequenze-portate.csv, dati/menu-coppie-categorie.csv,
        dati/menu-coppie-ingredienti.csv, dati/menu-secondo-contorno.csv
"""
import csv, itertools, json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessico as L

BASE, FOODS = sys.argv[1], sys.argv[2]
foods = {x["id"]: x["n"] for x in json.load(open(FOODS, encoding="utf-8"))}
ric = {r["numero"]: r for r in json.load(open(os.path.join(BASE, "dati/ricette.json"), encoding="utf-8")) if r["fonte"] == "artusi"}
lines = open(os.path.join(BASE, "grezzi/gut-59047/artusi.txt"), encoding="utf-8").read().split("\n")
a = next(i for i, l in enumerate(lines) if l.strip() == "NOTE DI PRANZI")
b = next(i for i, l in enumerate(lines) if l.strip() == "COLAZIONI ALLA FORCHETTA" and i > a)
MESI = ["GENNAIO", "FEBBRAIO", "MARZO", "APRILE", "MAGGIO", "GIUGNO", "LUGLIO", "AGOSTO", "SETTEMBRE", "OTTOBRE", "NOVEMBRE", "DICEMBRE"]
FESTE = ["FESTA DELLA BEFANA", "BERLINGACCIO", "PRANZO DI QUARESIMA", "PASQUA DI ROSE", "FESTA DELLO STATUTO",
         "QUINDICI AGOSTO", "OTTO SETTEMBRE", "FESTA DI NATALE"]
ROMANI = {"I": 1, "II": 2}
menus, cur, gruppo = [], None, None
blocco = None
def chiudi_blocco():
    global blocco
    if blocco and cur is not None:
        cur["portate"].append(blocco)
    blocco = None
for l in lines[a + 1:b]:
    s = l.strip()
    if not s:
        chiudi_blocco() if False else None
        continue
    if s in MESI or s in FESTE:
        chiudi_blocco()
        gruppo = s
        cur = None
        if s in FESTE:
            cur = {"gruppo": s, "numero": 1, "titolo": None, "portate": []}
            menus.append(cur)
        continue
    if s.rstrip(".") in ROMANI and gruppo in MESI:
        chiudi_blocco()
        cur = {"gruppo": gruppo, "numero": ROMANI[s.rstrip(".")], "titolo": None, "portate": []}
        menus.append(cur)
        continue
    if cur is None:
        continue
    if re.match(r"^PRANZO DI (MAGRO|QUARESIMA)$", s):
        chiudi_blocco()
        cur["titolo"] = s
        continue
    m = re.match(r"^=([^=]+?)\.?=\s*(.*)$", s)
    if m:
        chiudi_blocco()
        blocco = {"portata": m[1].strip(), "testo": m[2].strip()}
    elif blocco:
        blocco["testo"] += " " + s
chiudi_blocco()

CANON_PORTATA = {
    "minestra in brodo": "minestra in brodo", "minestra": "minestra", "minestra asciutta": "minestra asciutta",
    "principii": "antipasto", "lesso": "lesso", "umido": "umido", "umidi": "umido", "fritto": "fritto",
    "tramesso": "tramesso", "rifreddo": "rifreddo", "erbaggi": "contorno (erbaggi)", "arrosto": "arrosto",
    "dolci": "dolce", "frutta e formaggio": "frutta e formaggio", "frutta": "frutta e formaggio",
    "dolce": "dolce", "pesce": "pesce",
}
NUM = re.compile(r"\bN\.\s*(\d+)((?:\s*(?:o|e|ed|,)\s*\d+)*)")
def numeri(t):
    out = []
    for m in NUM.finditer(t):
        out.append(int(m[1]))
        out += [int(x) for x in re.findall(r"\d+", m[2])]
    return out
def fids_ricetta(n):
    r = ric.get(n)
    if not r:
        return set()
    return {L.CANON[c][0] for c in r["ingredienti"] if L.CANON.get(c, (None, "X"))[0] and L.CANON[c][1] == "P"}
def fids_testo(t):
    return {L.CANON[c][0] for c in L.estrai_ingredienti(NUM.sub(" ", t)) if L.CANON[c][0] and L.CANON[c][1] == "P"}

for i, m in enumerate(menus):
    m["id"] = "menu-%02d" % (i + 1)
    for p in m["portate"]:
        p["canonica"] = CANON_PORTATA.get(L.normalizza(p["portata"]), L.normalizza(p["portata"]))
        p["ricette"] = numeri(p["testo"])
        p["ricette_titoli"] = [ric[n]["titolo"] for n in p["ricette"] if n in ric]
        p["ricette_categorie"] = [ric[n]["categoria"] for n in p["ricette"] if n in ric]
        p["ricette_non_trovate"] = [n for n in p["ricette"] if n not in ric]
json.dump(menus, open(os.path.join(BASE, "dati/artusi-menu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

# statistiche
n_menu = len(menus)
n_portate = sum(len(m["portate"]) for m in menus)
n_link = sum(len(p["ricette"]) for m in menus for p in m["portate"])
n_nonlink = sum(len(p["ricette_non_trovate"]) for m in menus for p in m["portate"])
senza_num = sum(1 for m in menus for p in m["portate"] if not p["ricette"])
print("menu:", n_menu, "portate:", n_portate, "ricette collegate:", n_link, "numeri non trovati:", n_nonlink, "portate senza numero:", senza_num)
print("portate canoniche:", Counter(p["canonica"] for m in menus for p in m["portate"]).most_common())

# sequenze: coppie di portate (presenza nello stesso menu) e di adiacenza
pres, adj = Counter(), Counter()
posiz = defaultdict(list)
for m in menus:
    ps = [p["canonica"] for p in m["portate"]]
    for k, p in enumerate(ps):
        posiz[p].append((k + 1) / len(ps))
    for x, y in itertools.combinations(sorted(set(ps)), 2):
        pres[(x, y)] += 1
    for x, y in zip(ps, ps[1:]):
        adj[(x, y)] += 1
rows = [{"portata_prima": x, "portata_dopo": y, "n_menu_adiacenti": n, "n_menu_insieme": pres.get(tuple(sorted((x, y))), 0)} for (x, y), n in adj.most_common()]
with open(os.path.join(BASE, "dati/menu-sequenze-portate.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("SEQUENZE adiacenti top:")
for r in rows[:12]:
    print(" ", r["portata_prima"], "->", r["portata_dopo"], r["n_menu_adiacenti"])

# coppie di categorie di ricetta (sezione dell'Artusi) fra portate diverse dello stesso menu
cc = Counter()
for m in menus:
    cats = [set(p["ricette_categorie"]) for p in m["portate"]]
    visti = set()
    for i, j in itertools.combinations(range(len(cats)), 2):
        for x in cats[i]:
            for y in cats[j]:
                if x and y and x != y:
                    visti.add(tuple(sorted((x, y))))
    for k in visti:
        cc[k] += 1
rows = [{"categoria_a": x, "categoria_b": y, "n_menu": n} for (x, y), n in cc.most_common()]
with open(os.path.join(BASE, "dati/menu-coppie-categorie.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

# coppie di ingredienti fra piatti diversi dello stesso menu
ci = Counter()
sc = Counter()
for m in menus:
    per_portata = []
    for p in m["portate"]:
        s = set()
        if p["ricette"]:
            for n in p["ricette"]:
                s |= fids_ricetta(n)
        else:
            s |= fids_testo(p["testo"])
        per_portata.append((p["canonica"], s))
    visti = set()
    for (pa, sa), (pb, sb) in itertools.combinations(per_portata, 2):
        for x in sa:
            for y in sb:
                if x != y:
                    visti.add(tuple(sorted((x, y))))
        # secondo (lesso/arrosto/umido/fritto/rifreddo/tramesso) + contorno (erbaggi)
    for (pa, sa), (pb, sb) in itertools.permutations(per_portata, 2):
        if pb == "contorno (erbaggi)" and pa in ("lesso", "arrosto", "umido", "fritto", "rifreddo", "tramesso"):
            for x in sa:
                for y in sb:
                    if x != y:
                        sc[(pa, x, y)] += 1
    for k in visti:
        ci[k] += 1
rows = [{"food_a": x, "food_b": y, "nome_a": foods.get(x, ""), "nome_b": foods.get(y, ""), "n_menu": n} for (x, y), n in ci.most_common()]
with open(os.path.join(BASE, "dati/menu-coppie-ingredienti.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
rows2 = [{"portata_secondo": p, "food_secondo": x, "food_contorno": y, "nome_secondo": foods.get(x, ""), "nome_contorno": foods.get(y, ""), "n_menu": n}
         for (p, x, y), n in sc.most_common()]
with open(os.path.join(BASE, "dati/menu-secondo-contorno.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows2[0].keys())); w.writeheader(); w.writerows(rows2)
print("coppie ingredienti fra piatti dello stesso menu:", len(ci), "secondo-contorno:", len(sc))
for r in rows[:8]:
    print(" ", r["nome_a"], "+", r["nome_b"], r["n_menu"])
