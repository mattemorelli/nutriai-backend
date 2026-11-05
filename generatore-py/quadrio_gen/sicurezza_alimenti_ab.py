"""Scelta prudente sui semi di lino:15g/die,senza credito dalla cottura.

BfR2026raccomanda al massimo15–20g/die di lino macinato per adulti.
Si sceglie l'estremo inferiore come decisione di progetto non allentabile.
Fonte:https://www.bfr.bund.de/en/notification/hydrocyanic-acid-and-cadmium-in-linseeds/
"""
import re
from collections import defaultdict
from fractions import Fraction
from math import lcm
from . import regole as R

LINO_GIORNO_G=15

def aggiungi(w):
    ids=set()
    for fid,f in w.catalogo.foods.items():
        name=f.get('name_it')or f.get('name')or''
        if re.search(r'\b(olio|oil)\b',name,re.I):
            continue
        if re.match(r'^(semi di lino\b|flaxseed\b|linseed\b|seeds,\s*flaxseed\b)',name,re.I):
            ids.add(fid)
    daily=defaultdict(list)
    for v in w.voci:
        for i in v.ricetta.ingredienti:
            if i['food_id']in ids:
                daily[v.giorno].append((v.fattore,Fraction(str(i['grams']))))
    for rows in daily.values():
        denominator=lcm(*(g.denominator for _,g in rows))
        expression=sum(q*int(g*denominator)for q,g in rows)
        w.regola('sicurezza_lino',expression<=LINO_GIORNO_G*R.FATTORE_SCALA*denominator)
