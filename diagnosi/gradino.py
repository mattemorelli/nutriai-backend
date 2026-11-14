"""Esegue un gradino A-B con 600 s, oppure estrae un nucleo per famiglie."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import sys
from time import monotonic
from unittest.mock import patch

INIZIO = monotonic()
sys.path.insert(0, str(Path.cwd() / 'generatore-py'))
from ortools.sat.python import cp_model
from quadrio_gen import ab, due_fasi_calcio as df, servizio_ab
from quadrio_gen.catalogo import carica
from quadrio_gen.main import blocca_rete

LIMITE_S = 600
FAMIGLIE = {
    'calorie': 'kcal',
    'porzioni': 'tetti di porzione',
    'modelli': 'modelli di pasto',
    'amido_unico': 'modelli di pasto',
    'tempo': 'tempo',
    'tecnica_feriali': 'tempo',
    'ripetizioni': 'ripetizioni',
    'varieta_settimanale': 'ripetizioni',
    'varieta_giornaliera': 'ripetizioni',
    'spuntini': 'spuntini',
    'scelte_utente': 'scelte utente',
    'attrezzi': 'scelte utente',
    'trasportabili': 'scelte utente',
    'avanzi_giorni_senza_cucina': 'scelte utente',
}


def famiglia(nome):
    return 'quote proteiche' if nome.startswith('quota_') else FAMIGLIE.get(nome, nome)


def misura(request, catalogo, step, workers):
    eventi = []
    misure = {'fase1_s': 0., 'hint_s': 0., 'ricerca_s': 0.}
    fase = None
    risolvi = ab.ModelloAB.risolvi_ab
    fase1 = df._fase1
    hint = df._prepara_hint_integrale
    recupera = df._recupera_punto
    costruisci = ab.ModelloAB.__init__
    solve = cp_model.CpSolver.solve
    arrivo_punto = None
    arrivi = {}

    class PrimaSoluzione(cp_model.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__()
            self.arrivo = None

        def on_solution_callback(self):
            if self.arrivo is None:
                self.arrivo = monotonic() - INIZIO

    def traccia_solve(solver, modello, solution_callback=None):
        if fase not in ('integrale', 'hint') or solution_callback is not None:
            return solve(solver, modello, solution_callback)
        callback = PrimaSoluzione()
        stato = solve(solver, modello, callback)
        arrivi[solver] = callback.arrivo
        return stato

    def prepara(modello, *args, **kwargs):
        t = monotonic()
        try:
            return costruisci(modello, *args, **kwargs)
        finally:
            misure['costruzione_s'] = monotonic() - t

    def calcola_hint(*args):
        nonlocal fase
        fase = 'fase1'
        t = monotonic()
        try:
            return fase1(*args)
        finally:
            misure['fase1_s'] += monotonic() - t
            fase = None

    def completa_hint(*args):
        nonlocal arrivo_punto, fase
        t = monotonic()
        fase = 'hint'
        try:
            out, punto = hint(*args)
            arrivo_punto = arrivi.pop(punto[0], None) if punto is not None else None
            if punto is not None and arrivo_punto is None:
                arrivo_punto = monotonic() - INIZIO
            arrivi.clear()
            return out, punto
        finally:
            misure['hint_s'] += monotonic() - t
            fase = None

    def ricerca(modello, *args, **kwargs):
        nonlocal fase
        if fase == 'fase1':
            return risolvi(modello, *args, **kwargs)
        t = monotonic()
        fase = 'integrale'
        try:
            days, status, solver = risolvi(modello, *args, **kwargs)
        finally:
            fase = None
        elapsed = monotonic() - t
        wall = solver.wall_time if solver is not None else 0.
        misure['ricerca_s'] += wall
        misure['hint_s'] += max(0., elapsed - wall)
        arrivo = arrivi.pop(solver, None)
        eventi.append({
            'status': cp_model.CpSolver().status_name(status), 'origine': 'integrale',
            'wall_s': wall, 'arrivo_s': (arrivo if arrivo is not None else monotonic() - INIZIO)
            if days is not None else None,
        })
        return days, status, solver

    def recupero(*args):
        out = recupera(*args)
        if out is not None:
            solver, status = args[-1]
            eventi.append({'status': solver.status_name(status), 'origine': 'punto recuperato',
                           'wall_s': solver.wall_time, 'arrivo_s': arrivo_punto})
        return out

    with ExitStack() as stack:
        for obj, name, replacement in (
            (ab.ModelloAB, '__init__', prepara), (ab.ModelloAB, 'risolvi_ab', ricerca),
            (df, '_fase1', calcola_hint), (df, '_prepara_hint_integrale', completa_hint),
            (df, '_recupera_punto', recupero),
            (cp_model.CpSolver, 'solve', traccia_solve),
        ):
            stack.enter_context(patch.object(obj, name, replacement))
        out = df._cerca_gradino(request, catalogo, INIZIO, INIZIO + LIMITE_S, step, workers)

    ultimo = eventi[-1] if eventi else None
    piano = out if out['esito'] == 'piano' else None
    return {
        **misure,
        'status': ultimo['status'] if ultimo else 'UNKNOWN',
        'status_gradino': out['motivo']['status'] if piano is None else ultimo['status'],
        'primo_fattibile_s': min((e['arrivo_s'] for e in eventi if e['arrivo_s'] is not None), default=None),
        'piano_fattibile_s': ultimo['arrivo_s'] if piano is not None else None,
        'primo_piano_s': out['tempo_ms'] / 1000 if piano is not None else None,
        'secondi': out['tempo_ms'] / 1000,
        'tentativi': len(out['diagnostica']['due_fasi_tentativi']),
        'origine_piano': ultimo['origine'] if piano is not None else None,
        'eventi': eventi,
        'piano': piano,
    }


def nucleo(request, catalogo, step):
    cat, profilo, componenti = servizio_ab.prepara_richiesta(request, catalogo)
    with ab.contesto(profilo, step, componenti):
        w = ab.ModelloAB(cat, profilo, request['seme'], request['protein_g_min'], True, step)

    # Le assunzioni esistenti del modello diagnostico sono legate a
    # un solo letterale per famiglia, incluse le famiglie fuori dalle otto richieste.
    m = w.m
    m.clear_objective()
    m.clear_assumptions()
    gruppi = {}
    for nome, var in w.assunzioni.items():
        key = famiglia(nome)
        if key not in gruppi:
            gruppi[key] = m.new_bool_var('famiglia_' + key.replace(' ', '_'))
        m.add(var == gruppi[key])
    indici = {v.index: k for k, v in gruppi.items()}
    scadenza = INIZIO + LIMITE_S
    prove = []

    def solve(attivi, budget):
        remaining = min(budget, scadenza - monotonic())
        if remaining <= .05:
            return 'UNKNOWN', None
        m.clear_assumptions()
        m.add_assumptions([v for k, v in gruppi.items() if k in attivi])
        for k, v in gruppi.items():
            if k not in attivi:
                m.add_assumption(v.Not())
        s = cp_model.CpSolver()
        s.parameters.num_workers = 1
        s.parameters.random_seed = request['seme']
        s.parameters.max_time_in_seconds = remaining
        s.parameters.cp_model_probing_level = 0
        s.parameters.symmetry_level = 0
        status = s.status_name(s.solve(m))
        if status == 'MODEL_INVALID':
            raise RuntimeError(s.solution_info())
        return status, s

    status, s = solve(set(gruppi), 240.)
    if status != 'INFEASIBLE':
        return {'status': status, 'nucleo': [], 'minimo': False, 'prove': [], 'secondi': monotonic() - INIZIO}
    iniziale = sorted(indici[i] for i in s.sufficient_assumptions_for_infeasibility())
    attivi = set(iniziale)
    for k in iniziale:
        status, s = solve(attivi - {k}, 35.)
        prove.append({'famiglia_rimossa': k, 'status': status, 'secondi': s.wall_time if s else 0.})
        if status == 'INFEASIBLE':
            attivi.remove(k)
    return {
        'status': 'INFEASIBLE', 'nucleo': sorted(attivi), 'nucleo_iniziale': iniziale,
        'minimo': all(p['status'] in ('OPTIMAL', 'FEASIBLE') for p in prove if p['famiglia_rimossa'] in attivi),
        'prove': prove, 'secondi': monotonic() - INIZIO,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modo', choices=('misura', 'nucleo'))
    parser.add_argument('step', type=int, choices=(0, 2, 6, 7))
    parser.add_argument('workers', type=int)
    args = parser.parse_args()
    blocca_rete()
    request = json.load(sys.stdin)
    catalogo = carica(request['fotografia'], request['fotografia_sha256'])
    out = (misura(request, catalogo, args.step, args.workers) if args.modo == 'misura'
           else nucleo(request, catalogo, args.step))
    print(json.dumps(out, ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
