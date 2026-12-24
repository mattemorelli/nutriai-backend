"""Setaccio veloce: per ogni caso cerca un piano solo sul gradino più largo, tre casi alla volta.

Serve a capire dove mancano piatti, non sostituisce i banchi. Uso: python banco/setaccio.py <secondi> <caso ...>
Caso: P20, P20/pranzo_e_cena, P20/solo_cena/minima. «@file.json» aggiunge tutte le persone di banco/file.json.
"""
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generatore-py'))

from quadrio_gen import ab, ricerca_campione, ricerca_riparazione, servizio_ab
from quadrio_gen.calendario import FLAG_QUOTA_MINIMA, da_profilo_banco
from quadrio_gen.catalogo import carica
from quadrio_gen.due_fasi_calcio import _recupera_punto

FOTO = Path(os.environ.get('SETACCIO_FOTO') or ROOT / json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())['file'])
PERSONE = {p['id']: p for f in ('persone-e2', 'profili-realistici-non-graditi', 'profili')
           for p in json.loads((ROOT / f'banco/{f}.json').read_text())}
CAT = None


def prova(caso, secondi):
    global CAT
    CAT = CAT or carica(str(FOTO), hashlib.sha256(FOTO.read_bytes()).hexdigest())
    idp, *resto = caso.split('/')
    p = {'inizio_settimana': '2026-12-21', **PERSONE[idp]}
    scelta = next((r for r in resto if r != 'minima'), p.get('scelta', 'tutti'))
    p = {k: v for k, v in p.items() if k not in ('scelta', 'seme')}
    p['calendario'] = da_profilo_banco(p, scelta=scelta).come_dict()
    if 'minima' in resto:
        p[FLAG_QUOTA_MINIMA] = True
    req = {'profilo': p, 'kcal': p['kcal'], 'seme': 101, 'protein_g_min': None}
    cat, p2, componenti = servizio_ab.prepara_richiesta(req, CAT)
    passo = ab.ultimo_passo(p2)
    with ab.contesto(p2, passo, componenti):
        w = ab.ModelloAB(cat, p2, 101, None, step=passo)
        inizio = time.monotonic()
        fine = inizio + secondi
        _, stato, traccia = (ricerca_riparazione if ricerca_riparazione.serve(w) else ricerca_campione).cerca(w, 101, fine, 3, lambda x: _recupera_punto(req, w, inizio, fine, x))
    storia = ' '.join(f"{r['stato'][:3]}{r['secondi']:.0f}{'!' if 'ricontrollo' in r else ''}" for r in traccia) + ' manca ' + ' '.join(str(r['manca_kcal']) for r in traccia if 'manca_kcal' in r)
    return f"{caso} {scelta} {p['kcal']:.0f} AB_{passo} {stato} {time.monotonic()-inizio:.0f}s [{storia}] voci {len(w.voci)}"


def main(argv):
    secondi, casi = float(argv[0]), []
    for a in argv[1:]:
        casi += [p['id'] for p in json.loads((ROOT / f'banco/{a[1:]}').read_text())] if a[0] == '@' else [a]
    with ProcessPoolExecutor(3) as squadra:
        for riga in squadra.map(prova, casi, [secondi]*len(casi)):
            print(riga, flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
