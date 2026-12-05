"""Riepilogo delle tracce di una cartella di corse (una sottocartella per caso, es. P25-07).

Uso: python3 riassumi.py <cartella-corse> [--json]
Per ogni caso e gradino: costruzione del modello, primo solve, istante in cui il gradino
conclude (o viene arrestato), esito, e l'attesa fra "un gradino ha un piano" e "il piano
viene restituito".
"""
import json
import sys
from collections import Counter
from pathlib import Path


def _righe(p):
    return [json.loads(r) for r in p.read_text().splitlines() if r.strip()]


def caso(d):
    ris = d / 'risultato.json'
    if not ris.exists() or not ris.stat().st_size:
        return None
    data = json.loads(ris.read_text())
    ev = _righe(d / 'traccia.jsonl')
    t0 = next(x['istante'] for x in ev if x['evento'] == 'generazione_avvio')
    t_fine = next(x['istante'] for x in ev if x['evento'] == 'generazione_risposta') - t0
    gradini = {}
    for g in data['diagnostica']['gradini_paralleli']:
        n = int(g['id'].removeprefix('AB_'))
        e = [x for x in ev if x['gradino'] == n]
        ist = {}
        for x in e:
            ist.setdefault(x['evento'], x['istante'] - t0)
        solves = [x for x in e if x['evento'] == 'solve_fine']
        inizi = [x for x in e if x['evento'] == 'solve_inizio']
        conclusione = ist.get('gradino_ricevuto', ist.get('gradino_arresto'))
        gradini[g['id']] = {
            'status': g['status'],
            'costruzione_s': (ist['costruzione_fine'] - ist['costruzione_inizio'])
            if 'costruzione_fine' in ist and 'costruzione_inizio' in ist else None,
            'primo_solve_s': inizi[0]['istante'] - t0 if inizi else None,
            'conclude_s': conclusione,
            'n_solve': len(solves),
            'solve_esiti': dict(Counter(x.get('stato', '') for x in solves)),
            'piano_s': conclusione if g['status'] == 'PIANO' else None,
        }
    piani = [v['piano_s'] for v in gradini.values() if v['piano_s'] is not None]
    primo = min(piani) if piani else None
    return {
        'esito': data['esito'], 'totale_s': data['tempo_ms'] / 1000, 'traccia_fine_s': t_fine,
        'gradino_usato': (data.get('gradino') or {}).get('id'),
        'primo_piano_s': primo,
        'attesa_s': (data['tempo_ms'] / 1000 - primo) if primo is not None else None,
        'tentativi': data['diagnostica'].get('due_fasi_tentativi'),
        'gradini': gradini,
    }


def f(x):
    return '   —  ' if x is None else f'{x:6.1f}'


if __name__ == '__main__':
    base = Path(sys.argv[1])
    out = {}
    for d in sorted(p for p in base.iterdir() if p.is_dir()):
        r = caso(d)
        if r:
            out[d.name] = r
    if '--json' in sys.argv:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        raise SystemExit
    print(f'{"caso":7} {"esito":6} {"usato":5} {"tot":>6} {"1°piano":>7} {"attesa":>6}  gradini (costruz / 1°solve / conclude / stato)')
    for k, r in out.items():
        gs = '  '.join(f"{i[3:]}:{f(g['costruzione_s']).strip()}/{f(g['primo_solve_s']).strip()}/{f(g['conclude_s']).strip()}/{g['status'][:4]}"
                       for i, g in r['gradini'].items())
        print(f"{k:7} {r['esito'][:6]:6} {str(r['gradino_usato'])[-1:]:5} {f(r['totale_s'])} {f(r['primo_piano_s']):>7} {f(r['attesa_s']):>6}  {gs}")
