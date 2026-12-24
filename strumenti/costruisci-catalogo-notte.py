#!/usr/bin/env python3
"""Applica banco/catalogo-overlay/<nome>.json alla fotografia del lancio e crea una nuova fotografia locale.

Uso: strumenti/costruisci-catalogo-notte.py <overlay.json> <nuova-fotografia.json>
Scrive anche la classificazione legata al nuovo SHA-256. Non tocca Supabase.
"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'banco/catalogo/2026-12-18-lancio-italia.json'
DATI = ROOT / 'generatore-py/dati'


def serializza(dati):
    return (json.dumps(dati, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()


def applica(foto, classificazione, overlay):
    tab = foto['tabelle']
    alimenti = {r['id']: r for r in tab['foods']['righe']}
    for fid, campi in overlay.get('foods', {}).items():
        if fid not in alimenti:
            raise ValueError('Alimento inesistente: ' + fid)
        sconosciuti = set(campi) - set(tab['foods']['colonne'])
        if sconosciuti:
            raise ValueError(f'Campi sconosciuti per {fid}: {sorted(sconosciuti)}')
        alimenti[fid].update(campi)
    foto['origine_offline']['notte'] = {
        'base': str(BASE.relative_to(ROOT)), 'data': overlay['data'],
        'decisione': overlay['decisione'], 'database_modificato': False}
    return foto, classificazione


def main(overlay, uscita):
    raw = BASE.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    classificazione = json.loads((DATI / f'classificazione-{sha}.json').read_text())
    foto, classificazione = applica(json.loads(raw), classificazione, json.loads(Path(overlay).read_text()))
    nuovo = serializza(foto)
    Path(uscita).write_bytes(nuovo)
    digest = hashlib.sha256(nuovo).hexdigest()
    classificazione['fotografia_sha256'] = digest
    (DATI / f'classificazione-{digest}.json').write_bytes(serializza(classificazione))
    print(digest)


if __name__ == '__main__':
    main(*sys.argv[1:])
