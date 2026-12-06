# -*- coding: utf-8 -*-
"""Scrive i giudizi (fatti a mano dal controllore leggendo ogni riga) nel CSV del campione.
Uso: python3 -I giudica.py <csv> <errori.json>   errori.json = {"numero riga": "motivo errore", ...}
     Le altre righe sono 'giusto'. Le note a mano per i giusti sono in chiave "ok:<n>".
Stampa percentuale errori.
"""
import csv, json, sys
p, ej = sys.argv[1], sys.argv[2]
err = json.load(open(ej, encoding="utf-8"))
rows = list(csv.DictReader(open(p, encoding="utf-8")))
for r in rows:
    n = r["n"]
    if n in err:
        r["giudizio"], r["motivo"] = "sbagliato", err[n]
    else:
        r["giudizio"] = "giusto"
        r["motivo"] = err.get("ok:" + n, "ingrediente e alimento corrispondono")
with open(p, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
tot = len(rows); sb = sum(r["giudizio"] == "sbagliato" for r in rows)
for tipo in ("pesato", "non pesato"):
    t = [r for r in rows if r["tipo"] == tipo]
    print(tipo, len(t), "errori", sum(r["giudizio"] == "sbagliato" for r in t))
print("TOTALE", tot, "errori", sb, "= %.1f%%" % (100 * sb / tot))
