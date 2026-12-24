"""Prova veloce di singoli casi con lo stesso servizio dell'app (60 s ciascuno).

Uso: python banco/prova-casi.py <fotografia.json|corrente> P07/tutti/101 P06/tutti/202/bassa N20261224-014 [...]
Le persone di persone-e2.json hanno già scelta e seme. I piani vanno in banco/risultati/prova-casi (non versionata):
li giudica node banco/giudica-prove.js.
Stampa una riga per caso e, in fondo, quante volte compare ogni piatto nuovo della fotografia.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generatore-py'))

from quadrio_gen import servizio_ab
from quadrio_gen.calendario import da_profilo_banco
from quadrio_gen.catalogo import carica

SALVA = ROOT / 'banco/risultati/prova-casi'


def main(foto, casi):
    corrente = json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())['file']
    file = ROOT / corrente if foto == 'corrente' else Path(foto)
    cat = carica(str(file), hashlib.sha256(file.read_bytes()).hexdigest())
    base = json.loads((ROOT / 'banco/catalogo/2026-12-18-lancio-italia.json').read_text())
    vecchi = {d['id'] for d in base['tabelle']['dishes']['righe']}
    nuovi = {r.riga['id']: r.riga['name'] for r in cat.ricette if r.riga['id'] not in vecchi}
    profili = {p['id']: p for f in ('persone-e2', 'profili-realistici-non-graditi', 'profili')
               for p in json.loads((ROOT / f'banco/{f}.json').read_text())}
    usi = Counter()
    for caso in casi:
        idp, *resto = caso.split('/')
        p = {'inizio_settimana': '2026-12-21', **profili[idp]}
        scelta = (resto or [p.get('scelta', 'tutti')])[0]
        seme = (resto[1:] or [p.get('seme', 101)])[0]
        if resto[2:]:
            p['budget_fascia'] = resto[2]
        p = {k: v for k, v in p.items() if k not in ('scelta', 'seme')}
        p['calendario'] = da_profilo_banco(p, scelta=scelta).come_dict()
        t = time.monotonic()
        piano = servizio_ab.esegui({'profilo': p, 'kcal': p['kcal'], 'seme': int(seme), 'protein_g_min': None}, cat)
        SALVA.mkdir(parents=True, exist_ok=True)
        (SALVA / (caso.replace('/', '_') + '.json')).write_text(json.dumps({'profilo': p, 'scelta': scelta, 'piano': piano}))
        nomi = Counter(d['nome'] for g in piano['giorni'] for m in g['pasti'] for d in m['piatti'] if d['nome'] in nuovi.values())
        usi += nomi
        print(caso, piano['esito'], piano['gradino'], (piano.get('motivo') or {}).get('status', ''),
              f'{time.monotonic() - t:.1f}s', dict(nomi), flush=True)
    print('Usi:', dict(usi.most_common()))
    print('Mai usati:', sorted(set(nuovi.values()) - set(usi)))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
