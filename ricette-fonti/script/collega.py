# -*- coding: utf-8 -*-
"""Costruisce la tabella di collegamento ingrediente -> food_id e la copertura.
Uso: python3 -I collega.py <ricette-fonti> <foods.json>   (foods.json = SELECT id, name_it da Quadrio)
Scrive dati/collegamento-ingredienti.csv e dati/copertura-collegamento.json
"""
import csv, json, os, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessico as L

BASE, FOODS = sys.argv[1], sys.argv[2]
foods = {x["id"]: x["n"] for x in json.load(open(FOODS, encoding="utf-8"))}
nomi_norm = {L.normalizza(n): i for i, n in foods.items()}
ric = json.load(open(os.path.join(BASE, "dati/ricette.json"), encoding="utf-8"))

# eng originali per canonico (granita)
orig = defaultdict(set)
for r in ric:
    if r["fonte"] == "granita":
        for o in r["ingredienti_originali"]:
            c = L.ENG.get(o) or L.ENG.get(o + " ") or L.ENG.get(o.title()) or L.ENG.get(o.capitalize())
            if c:
                orig[c].add(o)

freq = defaultdict(Counter)   # canonico -> fonte -> n ricette
for r in ric:
    for c in r["ingredienti"]:
        freq[c][r["fonte"]] += 1

righe = []
for c, per in freq.items():
    fid, cls = L.CANON.get(c, (None, "P"))
    if fid and fid not in foods:
        print("ATTENZIONE food_id inesistente:", c, fid)
    if fid is None:
        metodo = "non collegato"
    elif L.normalizza(c) in nomi_norm and nomi_norm[L.normalizza(c)] == fid:
        metodo = "nome"
    else:
        metodo = "dizionario"
    appr = "si" if (fid and c in L.APPROSSIMATI) else ""
    righe.append({
        "ingrediente": c, "food_id": fid or "", "food_nome": foods.get(fid, "") if fid else "",
        "metodo": metodo, "approssimato": appr,
        "classe": "principale" if cls == "P" else cls,
        "freq_totale": sum(per.values()), "freq_granita": per.get("granita", 0), "freq_artusi": per.get("artusi", 0),
        "freq_focolare": per.get("focolare", 0), "freq_genovese": per.get("genovese", 0),
        "nomi_inglesi_granita": "|".join(sorted(orig.get(c, ()))),
    })
righe.sort(key=lambda x: -x["freq_totale"])
with open(os.path.join(BASE, "dati/collegamento-ingredienti.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
    w.writeheader()
    w.writerows(righe)

# copertura: per occorrenza (ricetta, ingrediente)
cop = {}
for fonte in ["granita", "artusi", "focolare", "genovese", "TOTALE"]:
    tot = col = totp = colp = 0
    for r in ric:
        if fonte != "TOTALE" and r["fonte"] != fonte:
            continue
        for c in r["ingredienti"]:
            fid, cls = L.CANON.get(c, (None, "P"))
            tot += 1
            col += bool(fid)
            if cls == "P":
                totp += 1
                colp += bool(fid)
    cop[fonte] = {"occorrenze": tot, "collegate": col, "copertura_%": round(100 * col / tot, 1),
                  "occorrenze_principali": totp, "principali_collegate": colp,
                  "copertura_principali_%": round(100 * colp / totp, 1)}
json.dump(cop, open(os.path.join(BASE, "dati/copertura-collegamento.json"), "w"), indent=1)
print(json.dumps(cop, indent=1))
print("principali non collegati piu' frequenti:")
for x in righe:
    if x["metodo"] == "non collegato" and x["classe"] == "principale":
        print(" ", x["ingrediente"], x["freq_totale"])
    if sum(1 for _ in [0]) and False:
        pass
