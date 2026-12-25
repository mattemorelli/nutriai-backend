"""Quali giorni non arrivano ai minimi di energia e proteine: il modello intero, con i minimi di un solo gruppo di giorni.

Uso: python banco/diagnosi-giorni.py <secondi> BR-E06 1 2 1+2 1+2+3 ...   (i minimi degli altri giorni sono tolti)
"""
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generatore-py'))

from ortools.sat.python import cp_model
from quadrio_gen import ab, obiettivo, ricerca_riparazione as rr, servizio_ab
from quadrio_gen.calendario import da_profilo_banco
from quadrio_gen.catalogo import carica


def prova(idp, giorni, secondi, processi=3, a_turno=False, seme=101):
    file = ROOT / json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())['file']
    cat = carica(str(file), hashlib.sha256(file.read_bytes()).hexdigest())
    p = next({**x} for f in ('persone-e2', 'profili-realistici-non-graditi', 'profili')
             for x in json.loads((ROOT / f'banco/{f}.json').read_text()) if x['id'] == idp)
    p = {k: v for k, v in {'inizio_settimana': '2026-12-21', **p}.items() if k not in ('scelta', 'seme')}
    p['calendario'] = da_profilo_banco(p, scelta='tutti').come_dict()
    req = {'profilo': p, 'kcal': p['kcal'], 'seme': seme, 'protein_g_min': None}
    c, q, componenti = servizio_ab.prepara_richiesta(req, cat)
    passo, inizio = ab.ultimo_passo(q), time.monotonic()
    with ab.contesto(q, passo, componenti):
        w = ab.ModelloAB(c, q, seme, None, step=passo)
        base = w.m.clone()
        obiettivo.togli(w, base)
        base.clear_hints()
        for i, di in zip(rr._minimi(w), rr._giorni_dei_minimi(w)):
            if not di <= giorni:
                base.proto.constraints[i].linear.domain[0] = -2**62
        s = cp_model.CpSolver()
        s.parameters.num_workers = processi
        s.parameters.interleave_search = a_turno
        s.parameters.random_seed = seme
        s.parameters.max_time_in_seconds = secondi
        stato = s.solve(base)
        menu = ''
        if stato in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            for g in sorted(giorni):
                voci = [v for v in w.voci if v.giorno == g and s.value(v.scelta)]
                menu += f'\n    {g}: ' + ' + '.join(
                    f"{v.pasto[:3]} {v.ricetta.riga['name']} {sum(s.value(x)*k for x, k in v.nutrienti['kcal'])/rr.R.SCALA_NUTRIENTI:.0f}" for v in voci)
        return f"{idp} giorni {'+'.join(map(str, sorted(giorni)))}: {s.status_name(stato)} {time.monotonic()-inizio:.0f}s{menu}"


if __name__ == '__main__':
    secondi, idp, *gruppi = sys.argv[1:]
    with ProcessPoolExecutor(3) as squadra:
        for riga in squadra.map(prova, [idp]*len(gruppi), [set(map(int, g.split('+'))) for g in gruppi], [float(secondi)]*len(gruppi)):
            print(riga, flush=True)
