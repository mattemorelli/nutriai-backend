"""Una singola fase diagnostica in un processo supervisionato dall'esterno."""
import argparse
import json
import os
from pathlib import Path
import sys
from threading import Event, Thread
from time import monotonic

from ortools.sat.python import cp_model as cp
from elastico import ab, blocca_rete, costruisci, servizio_ab
from modello_elastico import Elastico, SCALA

LIMITE_S = 90
WORKER = 10


def scrivi_atomico(file, dati):
    provvisorio = file.with_suffix('.tmp')
    with provvisorio.open('w') as f:
        json.dump(dati, f, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
        f.flush()
        os.fsync(f.fileno())
    provvisorio.replace(file)


class Pubblica(cp.CpSolverSolutionCallback):
    def __init__(self, directory):
        super().__init__()
        self.directory = directory
        self.num = 0
        self.primo_s = None

    def on_solution_callback(self):
        soluzione = self.response_proto
        self.num += 1
        if self.primo_s is None:
            self.primo_s = self.wall_time
        scrivi_atomico(self.directory / f'candidato-{self.num:05d}.json',
                       {'punti': list(soluzione.solution), 'secondi': self.wall_time,
                        'tempo_deterministico': soluzione.deterministic_time})


def risolvi(m, seme, directory, traccia_progressi, con_hint=False):
    s = cp.CpSolver()
    s.parameters.num_workers = WORKER
    s.parameters.random_seed = seme
    s.parameters.max_time_in_seconds = LIMITE_S
    if con_hint:
        s.parameters.repair_hint = False
        s.parameters.stop_after_first_solution = True
    if traccia_progressi:
        s.parameters.log_search_progress = True
        s.parameters.log_to_stdout = False
        def log(riga):
            print(f'{monotonic():.6f} {riga.rstrip()}', file=sys.stderr, flush=True)
        s.log_callback = log
    pub = Pubblica(directory)
    finito = Event()
    stop = directory / 'richiesta-stop'

    def sorveglia():
        while not finito.is_set():
            if stop.exists():
                s.stop_search()
                scrivi_atomico(directory / 'stop-eseguito.json', {'istante': monotonic()})
                return
            finito.wait(.025)

    thread = Thread(target=sorveglia, daemon=True)
    t0 = monotonic()
    scrivi_atomico(directory / 'inizio-solve.json', {'istante': t0, 'variabili': len(m.proto.variables)})
    thread.start()
    try:
        stato = s.solve(m, pub)
        termine = monotonic()
    finally:
        finito.set()
        thread.join()
    if stato == cp.MODEL_INVALID:
        raise ValueError(s.solution_info())
    return s, stato, {'stato': s.status_name(stato), 'prima_soluzione_s': pub.primo_s,
                      'ricerca_s': s.wall_time, 'parete_solve_s': termine-t0,
                      'limite_inferiore': s.best_objective_bound}


class ValoriOriginali:
    def __init__(self, candidato):
        self.punti = candidato['punti']
        self.deterministic_time = candidato['tempo_deterministico']

    def value(self, v):
        return self.punti[v.index]

    def boolean_value(self, v):
        return bool(self.value(v))

    @staticmethod
    def status_name(stato):
        return stato.name


def formatta(req, w, candidato, stato):
    s = ValoriOriginali(candidato)
    if len(s.punti) != len(w.m.proto.variables):
        raise ValueError('Vettore originale incompleto')
    partenza = monotonic()
    risultato = servizio_ab.verifica_e_formatta(req, w, partenza, [], ab.scelte_risolte(w, s), s, stato)
    risultato['tempo_ms'] = 1000*(candidato['secondi'] + monotonic()-partenza)
    return risultato


def misura_elastica(e, punti):
    if len(punti) != len(e.m.proto.variables):
        raise ValueError('Vettore elastico incompleto')
    gruppi, score, obj = e.risultato(punti)
    return {'violazioni': gruppi, 'famiglie': len(gruppi), 'score': score,
            'obiettivo_ricostruito': obj, 'score_punti_percentuali': score / (SCALA/100)}


def run(caso, porzioni, directory, fase, candidato):
    req, step = caso['richiesta'], caso['gradino']
    caso_id = req['profilo']['id']
    if req['seme'] != 101 or step != (ab.PASSO_C if caso_id == 'BR-E06' else ab.ULTIMO_PASSO):
        raise ValueError(f'Caso fuori protocollo: {caso_id} {step} {req["seme"]}')
    inizio = monotonic()
    w, traccia, componenti = costruisci(req, step)
    with ab.contesto(w.profilo, step, componenti):
        if fase == 'recupera_hint':
            return {'piano': formatta(req, w, candidato, cp.FEASIBLE)}
        e = Elastico(w, traccia, porzioni)
        out = {'caso': caso_id, 'step': step, 'seme': req['seme'], 'worker': WORKER,
               'preparazione_s': monotonic()-inizio, 'variabili': len(e.m.proto.variables),
               'vincoli': len(e.m.proto.constraints), 'peso_lessicografico': e.peso, 'violazioni': None}
        scrivi_atomico(directory / 'modello.json', out)
        if fase == 'recupera_elastico':
            return {**out, **misura_elastica(e, candidato['punti'])}
        hint = fase == 'hint'
        m = e.hint_originale(candidato['punti']) if hint else e.m
        s, stato, dati = risolvi(m, w.seme, directory, caso_id == 'BR-A09' and not hint, con_hint=hint)
        out.update(dati)
        if stato not in (cp.FEASIBLE, cp.OPTIMAL):
            return out
        soluzione = {'punti': list(s.response_proto.solution),
                     'secondi': dati['prima_soluzione_s'] if dati['prima_soluzione_s'] is not None else s.wall_time,
                     'tempo_deterministico': s.deterministic_time}
        scrivi_atomico(directory / 'soluzione-finale.json', soluzione)
        if hint:
            out['piano'] = formatta(req, w, soluzione, stato)
        else:
            out.update(misura_elastica(e, soluzione['punti']), obiettivo_solver=s.objective_value)
        return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('porzioni', type=Path)
    parser.add_argument('directory', type=Path)
    parser.add_argument('fase', choices=('elastico', 'hint', 'recupera_elastico', 'recupera_hint'))
    parser.add_argument('candidato', nargs='?', type=Path)
    args = parser.parse_args()
    blocca_rete()
    candidato = json.loads(args.candidato.read_text()) if args.candidato else None
    r = run(json.load(sys.stdin), json.loads(args.porzioni.read_text()), args.directory, args.fase, candidato)
    print(json.dumps(r, ensure_ascii=False, allow_nan=False), flush=True)


if __name__ == '__main__':
    main()
