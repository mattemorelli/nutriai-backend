# -*- coding: utf-8 -*-
"""Conta le co-occorrenze di ingredienti principali (food_id) nelle ricette.
Uso: python3 -I conta.py <ricette-fonti> <foods.json>
Esclusi (classe "X:..."): olio, burro, strutto/lardo, sale, pepe, aglio, spezie, erbe, acqua, brodo, aceto,
vino/liquori, lievito/bicarbonato, zucchero/sciroppo, gelatina, vaniglia, salse commerciali (vedi lessico.py).
Scrive: dati/frequenze-ingredienti.csv, dati/coppie-cooccorrenze.csv, dati/ricette-per-fonte.json
"""
import csv, itertools, json, math, os, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessico as L

BASE, FOODS = sys.argv[1], sys.argv[2]
foods = {x["id"]: x["n"] for x in json.load(open(FOODS, encoding="utf-8"))}
ric = json.load(open(os.path.join(BASE, "dati/ricette.json"), encoding="utf-8"))
FONTI = ["granita", "artusi", "focolare", "genovese"]


def insieme(r):
    s = set()
    for c in r["ingredienti"]:
        fid, cls = L.CANON.get(c, (None, "P"))
        if fid and cls == "P":
            s.add(fid)
    return s


n_ric = Counter(r["fonte"] for r in ric)
n_ric_utili = Counter()          # ricette con >= 2 principali collegati (hanno almeno una coppia)
sing = defaultdict(Counter)
pair = defaultdict(Counter)
for r in ric:
    s = insieme(r)
    if len(s) >= 2:
        n_ric_utili[r["fonte"]] += 1
    for a in s:
        sing[a][r["fonte"]] += 1
    for a, b in itertools.combinations(sorted(s), 2):
        pair[(a, b)][r["fonte"]] += 1
N = sum(n_ric_utili.values())
json.dump({"ricette": dict(n_ric), "ricette_con_almeno_2_principali": dict(n_ric_utili), "N_totale_per_pmi": N},
          open(os.path.join(BASE, "dati/ricette-per-fonte.json"), "w"), indent=1)

# frequenze singole (anche per i food_id esclusi, con la classe, ma le coppie usano solo i principali)
freq_all = defaultdict(Counter)
cls_di = {}
for r in ric:
    for c in r["ingredienti"]:
        fid, cls = L.CANON.get(c, (None, "P"))
        if fid:
            cls_di.setdefault(fid, cls)
for r in ric:
    for fid in {L.CANON[c][0] for c in r["ingredienti"] if L.CANON.get(c, (None,))[0]}:
        freq_all[fid][r["fonte"]] += 1
rows = []
for fid, per in freq_all.items():
    rows.append({"food_id": fid, "food_nome": foods.get(fid, ""),
                 "usato_nelle_coppie": "si" if cls_di[fid] == "P" else "no (" + cls_di[fid][2:] + ")",
                 "n_totale": sum(per.values()), **{"n_" + f: per.get(f, 0) for f in FONTI}})
rows.sort(key=lambda x: -x["n_totale"])
with open(os.path.join(BASE, "dati/frequenze-ingredienti.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

# coppie
out = []
tot = {a: sum(sing[a].values()) for a in sing}
for (a, b), per in pair.items():
    n = sum(per.values())
    pmi = math.log((n / N) / ((tot[a] / N) * (tot[b] / N)))
    out.append({"food_a": a, "food_b": b, "n_totale": n, **{"n_" + f: per.get(f, 0) for f in FONTI},
                "pmi": round(pmi, 3), "lift": round(math.exp(pmi), 3)})
out.sort(key=lambda x: -x["n_totale"])
with open(os.path.join(BASE, "dati/coppie-cooccorrenze.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader(); w.writerows(out)
print("coppie:", len(out), "con n>=2:", sum(1 for x in out if x["n_totale"] >= 2), "con n>=5:", sum(1 for x in out if x["n_totale"] >= 5))
print("ricette:", dict(n_ric), "con >=2 principali:", dict(n_ric_utili), "N:", N)
print("TOP 10")
for x in out[:10]:
    print(x["n_totale"], foods[x["food_a"]], "+", foods[x["food_b"]], "pmi", x["pmi"])
import sys as _s
def cerca(a, b):
    k = tuple(sorted((a, b)))
    for x in out:
        if (x["food_a"], x["food_b"]) == k:
            return x
    return None
print("CLASSICHE")
for a, b in [("pasta_it", "175206"), ("170457", "170845"), ("pasta_it", "170457"), ("172420", "168877"), ("171955", "170000"), ("171077", "170028"),
             ("172420", "pasta_it"), ("173686", "limone_it"), ("pasta_it", "uovo_grande_it"), ("riso_basmati_it", "170419"), ("168877", "170419"),
             ("spinaci_it", "ricotta_it"), ("170457", "basilico_it"), ("pasta_it", "pancetta_it"), ("uovo_grande_it", "pancetta_it"), ("173686", "baccala_it"), ("170028", "fagiolini_it")]:
    x = cerca(a, b)
    print(foods.get(a, a), "+", foods.get(b, b), "->", (x["n_totale"], {f: x["n_" + f] for f in FONTI}, "pmi", x["pmi"]) if x else 0)
