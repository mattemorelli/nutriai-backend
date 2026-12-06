# -*- coding: utf-8 -*-
"""Estrae un campione casuale (seme fisso) di occorrenze ingrediente->food_id collegate.
Uso: python3 -I campiona.py <ricette-fonti> <seme> <round> [n_pesato n_nonpesato]
 - pesato: occorrenza scelta a caso fra TUTTE le occorrenze (gli ingredienti frequenti pesano di piu')
 - non pesato: prima si sceglie a caso una coppia (ingrediente->food_id) distinta, poi una sua occorrenza
Scrive dati/controllo-collegamento-round<N>.csv (colonne giudizio/motivo vuote da compilare).
"""
import csv, json, os, random, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessico as L

BASE, seme, rnd = sys.argv[1], int(sys.argv[2]), sys.argv[3]
npes = int(sys.argv[4]) if len(sys.argv) > 4 else 60
nnp = int(sys.argv[5]) if len(sys.argv) > 5 else 60
foods = {x["id"]: x["n"] for x in json.load(open(os.path.join(BASE, "dati/foods-quadrio-snapshot.json"), encoding="utf-8"))}
ric = json.load(open(os.path.join(BASE, "dati/ricette.json"), encoding="utf-8"))
snip = json.load(open(os.path.join(BASE, "grezzi/snippets.json"), encoding="utf-8"))
occ = []
for r in ric:
    for c in r["ingredienti"]:
        fid, cls = L.CANON.get(c, (None, "P"))
        if fid:
            occ.append((r, c, fid))
rng = random.Random(seme)
pes = rng.sample(occ, npes)
per_coppia = defaultdict(list)
for o in occ:
    per_coppia[(o[1], o[2])].append(o)
coppie = sorted(per_coppia)
usate = set()
chiave = lambda o: (o[0]["id"], o[1])
for o in pes:
    usate.add(chiave(o))
nonp = []
for k in rng.sample(coppie, nnp):
    nonp.append(rng.choice(per_coppia[k]))
righe = []
def contesto(r, c):
    if r["fonte"] == "granita":
        return "ingredienti originali: " + ", ".join(r["ingredienti_originali"])
    return snip.get(r["id"], {}).get(c, "")
for tipo, lst in (("pesato", pes), ("non pesato", nonp)):
    for r, c, fid in lst:
        righe.append({"n": len(righe) + 1, "tipo": tipo, "ricetta_id": r["id"], "titolo": r["titolo"],
                      "ingrediente": c, "food_id": fid, "food_nome": foods.get(fid, "?"),
                      "contesto": contesto(r, c), "giudizio": "", "motivo": ""})
p = os.path.join(BASE, "dati/controllo-collegamento-round%s.csv" % rnd)
with open(p, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
    w.writeheader(); w.writerows(righe)
print(p, len(righe), "coppie distinte totali:", len(coppie), "occorrenze:", len(occ))
