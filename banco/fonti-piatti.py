#!/usr/bin/env python3
"""Cerca un piatto sui siti di cucina italiani, APRE le pagine e tiene titolo e ingredienti letti (REGOLE-PIATTI.md, parte B).

Uso: fonti-piatti.py cerca <candidati.txt>   una riga per piatto: nome | ricerca | radici che devono stare nell'indirizzo
     fonti-piatti.py leggi <indirizzi.txt>   apre indirizzi già noti, uno per riga
Scrive in banco/fonti-lette.json: {indirizzo: {titolo, ingredienti, data}}. Solo pagine aperte davvero.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import html
import json
from pathlib import Path
import re
import sys
import threading
from urllib.parse import quote_plus, urljoin, urlparse
import urllib.request

LETTE = Path(__file__).with_name('fonti-lette.json')
SITI = ['https://www.fattoincasadabenedetta.it/?s=', 'https://www.misya.info/?s=', 'https://www.tavolartegusto.it/?s=',
        'https://www.giallozafferano.it/ricerca-ricette/', 'https://www.salepepe.it/?s=', 'https://www.vegolosi.it/?s=',
        'https://www.ricettedellanonna.net/?s=', 'https://www.dissapore.com/?s=', 'https://www.cookist.it/?s=',
        'https://www.melarossa.it/?s=', 'https://primochef.it/?s=', 'https://www.buttalapasta.it/?s=']
PER_SITO, PER_PIATTO = 3, 6
limiti = {}


def apri(u):
    sito = limiti.setdefault(urlparse(u).netloc, threading.Semaphore(PER_SITO))
    with sito:
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=12)
            return r.read(3_000_000).decode('utf8', 'replace')
        except Exception:
            return ''


def pulito(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html.unescape(html.unescape(str(t))))).strip()


def leggi(u):
    t = apri(u)
    titolo = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S) or re.search(r'<title[^>]*>(.*?)</title>', t, re.S)
    ingredienti = []
    m = re.search(r'"recipeIngredient"\s*:\s*(\[.*?\])\s*[,}]', t, re.S)
    if m:
        try:
            ingredienti = [pulito(x) for x in json.loads(m.group(1), strict=False)]
        except ValueError:
            ingredienti = [pulito(x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))]
    if not ingredienti:
        ingredienti = [pulito(x) for x in re.findall(r'<(?:li|span|p|dd)[^>]*ingredient[^>]*>(.*?)</(?:li|span|p|dd)>', t, re.S)][:25]
    if not ingredienti:   # pagine senza formato standard: le voci d'elenco subito dopo la parola «Ingredienti»
        for m in re.finditer(r'ngredienti', t):
            voci = [pulito(x) for x in re.findall(r'<li[^>]*>(.*?)</li>', t[m.end():m.end() + 6000], re.S)]
            voci = [v for v in voci if re.search(r'\d|q\.? ?b|cucchia', v) and len(v) < 120]
            if len(voci) >= 2:
                ingredienti = voci[:25]
                break
    ingredienti = [i for i in ingredienti if 2 < len(i) < 120]
    if not titolo or not ingredienti:
        return u, None
    dati = {'titolo': pulito(titolo.group(1)), 'ingredienti': ingredienti, 'data': date.today().isoformat()}
    minuti = {c: durata(t, c) for c in ('totalTime', 'prepTime', 'cookTime')}
    totale = minuti['totalTime'] or (minuti['prepTime'] or 0) + (minuti['cookTime'] or 0)
    if totale:
        dati['minuti'] = totale
    porzioni = re.search(r'"recipeYield"\s*:\s*\[?\s*"?\D{0,20}?(\d+)', t)
    if porzioni:
        dati['porzioni'] = int(porzioni.group(1))
    energia = re.search(r'"calories"\s*:\s*"?\s*(\d+)', t)
    if energia:
        dati['kcal_dichiarate'] = int(energia.group(1))
    return u, dati


def durata(t, campo):
    m = re.search(r'"%s"\s*:\s*"P?(?:0?D)?T?(?:(\d+)H)?(?:(\d+)M)?' % campo, t)
    return int(m.group(1) or 0) * 60 + int(m.group(2) or 0) if m else None


def cerca(riga):
    nome, domanda, radici = (x.strip() for x in riga.split('|'))
    radici = [r.split('/') for r in radici.split()]

    def su_sito(s):
        t = apri(s + quote_plus(domanda) + ('/' if 'giallozafferano' in s else ''))
        buoni = {}
        for h in re.findall(r'href="([^"#]+)"', t):
            u = urljoin(s, html.unescape(h))
            slug = urlparse(u).path.lower()
            if '?' in u or re.search(r'/(search|ricerca|ricerca-ricette|tag|t|feed|category|categorie|speciali)/|\.(jpg|png|webp)', slug):
                continue
            if urlparse(u).netloc.split('.')[-2:] == urlparse(s).netloc.split('.')[-2:] and all(any(r in slug for r in a) for a in radici):
                buoni[u] = len(slug)
        return sorted(buoni, key=buoni.get)[:2]
    with ThreadPoolExecutor(len(SITI)) as ex:
        per_sito = list(ex.map(su_sito, SITI))
    scelti = [l[0] for l in per_sito if l] + [l[1] for l in per_sito if len(l) > 1]
    with ThreadPoolExecutor(PER_PIATTO) as ex:
        return nome, [x for x in ex.map(leggi, scelti[:PER_PIATTO]) if x[1]]


def main(modo, elenco):
    righe = [r for r in Path(elenco).read_text().splitlines() if r.strip()]
    lette = json.loads(LETTE.read_text()) if LETTE.exists() else {}
    with ThreadPoolExecutor(12) as ex:
        esiti = [(u, [(u, d)] if d else []) for u, d in ex.map(leggi, righe)] if modo == 'leggi' else list(ex.map(cerca, righe))
    for nome, trovate in esiti:
        print(f'## {nome}: {len(trovate)}')
        for u, d in trovate:
            lette[u] = d
            print(f"  {u.split('//')[1][:95]} «{d['titolo'][:60]}»: {'; '.join(i[:28] for i in d['ingredienti'][:14])}")
    LETTE.write_text(json.dumps(dict(sorted(lette.items())), ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
