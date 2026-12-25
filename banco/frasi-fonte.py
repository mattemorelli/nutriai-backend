#!/usr/bin/env python3
"""Apre pagine senza formato ricetta e tiene le frasi con le parole cercate in banco/fonti-lette.json.

Uso: frasi-fonte.py <parole con | > <indirizzo> [indirizzo ...]   aggiungere --salva per scrivere
"""
from datetime import date
import importlib.util
import json
from pathlib import Path
import re
import sys

spec = importlib.util.spec_from_file_location('fonti', Path(__file__).with_name('fonti-piatti.py'))
fonti = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fonti)

salva = '--salva' in sys.argv
parole, *indirizzi = [a for a in sys.argv[1:] if a != '--salva']
lette = json.loads(fonti.LETTE.read_text())
for u in indirizzi:
    pagina = fonti.apri(u)
    titolo = re.search(r'<h1[^>]*>(.*?)</h1>', pagina, re.S) or re.search(r'<title[^>]*>(.*?)</title>', pagina, re.S)
    testo = fonti.pulito(re.sub(r'<(script|style)\b.*?</\1>', ' ', pagina, flags=re.S))
    frasi, fine = [], 0
    for m in re.finditer(parole, testo, re.I):
        if m.start() >= fine and len(frasi) < 5:
            fine = m.end() + 60
            frasi.append(testo[max(0, m.start() - 60):fine])
    print('##', u, len(testo), titolo and fonti.pulito(titolo.group(1)))
    for f in frasi:
        print('  -', f)
    if salva and titolo and frasi:
        lette[u] = {'titolo': fonti.pulito(titolo.group(1)), 'frasi': frasi, 'data': date.today().isoformat()}
if salva:
    fonti.LETTE.write_text(json.dumps(dict(sorted(lette.items())), ensure_ascii=False, indent=1) + '\n')
