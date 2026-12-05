"""Monte Carlo sul solo gradino (default AB_6): quanti piani entro il budget, con più semi di base.
Uso: python3 mc.py <nome> '<json manopole>' <passo> <caso,caso,..> <seme,seme,..> [tot_s=57] [par=3]
Le 3 corse in parallelo riproducono il carico dei 3 gradini del sistema reale."""
import json, os, subprocess, sys, tempfile, time, statistics
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
aqui = Path(__file__).resolve().parent; gp = aqui.parents[1]
M = Path('/Users/matte/Progetti/nutriai-backend/banco/tracce-velocita/misure')
nome, cfg, passo, casi, semi = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4].split(','), [int(x) for x in sys.argv[5].split(',')]
tot = float(sys.argv[6]) if len(sys.argv) > 6 else 57.0
par = int(sys.argv[7]) if len(sys.argv) > 7 else 3
(gp / '.sperimento.json').write_text(cfg)
out = M / f'mc-{nome}'; out.mkdir(parents=True, exist_ok=True)
WORKER = {0: 4, 2: 3, 6: 3}
def richiesta(caso):
    p = out / f'{caso}.richiesta.json'
    if not p.exists():
        id_, m = caso.split('-')
        r = subprocess.run(['node', str(aqui / 'richiesta.cjs'), str(gp.parent), str(aqui / f'profili-{m}.json'), id_, 'banco/catalogo/2026-12-03-2I.json'],
                           cwd=gp.parent, capture_output=True, text=True, check=True)
        p.write_text(r.stdout)
    return json.loads(p.read_text())
def corri(job):
    caso, seme = job
    req = richiesta(caso); req['seme'] = seme
    with tempfile.TemporaryDirectory() as scambio:
        inizio = time.monotonic()
        dati = {'richiesta': req, 'inizio': inizio, 'deadline': inizio + tot, 'passo': passo, 'worker': WORKER[passo], 'scambio_solve': scambio}
        pr = subprocess.run([sys.executable, '-B', '-m', 'quadrio_gen.due_fasi_calcio', '--lavoratore'], cwd=gp,
                            input=json.dumps(dati), capture_output=True, text=True,
                            env={'PATH': os.environ['PATH'], 'TZ': 'Europe/Rome', 'PYTHONPATH': str(gp)})
        fine = time.monotonic() - inizio
    try:
        o = json.loads(pr.stdout)
    except Exception:
        return {'caso': caso, 'seme': seme, 'errore': (pr.stderr or pr.stdout)[:200]}
    t = o.get('diagnostica', {}).get('due_fasi_tentativi', [])
    return {'caso': caso, 'seme': seme, 'piano': o['esito'] == 'piano', 'tempo_s': round(fine, 1), 'tentativi': len(t), 'esiti': [x[1][:4] for x in t]}
jobs = [(c, s) for s in semi for c in casi]
t0 = time.time()
with ThreadPoolExecutor(par) as ex: ris = list(ex.map(corri, jobs))
(out / f'{nome}.json').write_text(json.dumps({'cfg': json.loads(cfg), 'passo': passo, 'tot': tot, 'ris': ris}, indent=1))
(gp / '.sperimento.json').write_text('{}')
ok = [r for r in ris if r.get('piano')]
print(f"{nome} AB_{passo} cfg={cfg} tot={tot}: piani {len(ok)}/{len(ris)}  (mediana tempo piano {statistics.median([r['tempo_s'] for r in ok]) if ok else '—'} s; tentativi medi {statistics.mean([r.get('tentativi',0) for r in ris]):.1f}; {time.time()-t0:.0f}s)")
for c in casi:
    rr = [r for r in ris if r['caso'] == c]
    print('  ', c, ' '.join(('%.0f' % r['tempo_s'] + ('*' if r.get('piano') else '-')) if 'tempo_s' in r else 'ERR' for r in rr))
