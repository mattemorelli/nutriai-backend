"""Serie diagnostica con candidato iniziale, hint e limite esterno di 300+10 s."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from threading import Event, Lock, Thread
from time import monotonic

from corse_elastiche import scrivi_atomico
from ortools.sat.python import cp_model as cp

DURATA = 300
MARGINE = 10
WORKERS = 10


def leggi(file):
    return json.loads(file.read_text())


def ambiente():
    r = subprocess.run(['/usr/sbin/ioreg','-r','-c','AppleSmartBattery','-d','1'],capture_output=True,text=True,check=True,timeout=5)
    m = re.search(r'^\s*"ExternalConnected"\s*=\s*(Yes|No)\s*$',r.stdout,re.M)
    if not m:
        raise ValueError('ExternalConnected non leggibile')
    r = subprocess.run(['/usr/sbin/ioreg','-r','-k','AppleClamshellState','-d','3'],capture_output=True,text=True,check=True,timeout=5)
    aperto = bool(re.search(r'"AppleClamshellState"\s*=\s*No\b',r.stdout))
    return m[1]=='Yes', aperto, os.getloadavg()[0]


def worker(directory):
    m = cp.CpModel()
    if not m.proto.parse_text_format((directory/'modello.pbtxt').read_text()):
        raise ValueError('Proto diagnostico non leggibile')
    s = cp.CpSolver()
    s.parameters.num_workers = WORKERS
    s.parameters.random_seed = 101
    s.parameters.max_time_in_seconds = DURATA
    s.parameters.log_search_progress = True
    s.parameters.log_to_stdout = False
    log_lock = Lock()
    fine = Event()
    t0 = monotonic()
    scrivi_atomico(directory/'inizio-solve.json',{'istante':t0})
    eventi = directory/'bounds.jsonl'
    def salva_bound(v):
        with log_lock, eventi.open('a') as f:
            f.write(json.dumps({'secondi':monotonic()-t0,'bound':v})+'\n')
            f.flush();os.fsync(f.fileno())
    s.best_bound_callback = salva_bound
    def progressi(msg):
        print(f'{monotonic()-t0:.6f} {msg.rstrip()}',file=sys.stderr,flush=True)
    s.log_callback = progressi
    def ferma():
        while not fine.wait(.025):
            if (directory/'richiesta-stop').exists():
                s.stop_search()
                scrivi_atomico(directory/'stop-eseguito.json',{'secondi':monotonic()-t0})
                return
    thread = Thread(target=ferma,daemon=True)
    obiettivo = m.proto.objective
    if obiettivo.offset != 0 or obiettivo.scaling_factor != 1:
        raise ValueError('Scala obiettivo diagnostico inattesa')
    termini = list(zip(obiettivo.vars,obiettivo.coeffs,strict=True))
    class Pubblica(cp.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__();self.num=0
        def on_solution_callback(self):
            self.num+=1
            risposta=self.response_proto
            punti=list(risposta.solution)
            obj=sum(punti[i]*a for i,a in termini)
            scrivi_atomico(directory/f'candidato-{self.num:05d}.json',
                           {'punti':punti,'secondi':self.wall_time,'tempo_deterministico':risposta.deterministic_time,
                            'obiettivo_ricostruito':obj,'bound':self.best_objective_bound})
    pubblica=Pubblica()
    thread.start()
    try:
        stato=s.solve(m,pubblica)
        real=monotonic()-t0
    finally:
        fine.set();thread.join()
    if stato==cp.MODEL_INVALID:
        raise ValueError(s.solution_info())
    risposta={'stato':s.status_name(stato),'ricerca_s':s.wall_time,'solve_parete_s':real,
              'bound':s.best_objective_bound,'candidati_pubblicati':pubblica.num}
    if stato in (cp.FEASIBLE,cp.OPTIMAL):
        punti=list(s.response_proto.solution)
        soluzione={'punti':punti,'secondi':s.wall_time,'tempo_deterministico':s.deterministic_time,
                   'obiettivo_ricostruito':sum(punti[i]*a for i,a in termini),'bound':s.best_objective_bound}
        scrivi_atomico(directory/'soluzione-finale.json',soluzione)
        risposta['obiettivo_ricostruito']=soluzione['obiettivo_ricostruito']
        risposta['obiettivo_solver']=s.objective_value
    scrivi_atomico(directory/'risposta-solver.json',risposta)


def serie(directory):
    manifest=leggi(directory/'manifest.json')
    nomi=['BR-A09','BR-A11','BR-A13','BR-A17','BR-A19','BR-C17','E05','E06','BR-E06']
    if [r['caso'] for r in manifest]!=nomi:
        raise ValueError('Manifest diverso dai nove casi autorizzati')
    if (directory/'run.jsonl').exists():
        raise ValueError('Serie già avviata; usare una cartella dedicata')
    attesa=Event()
    for r in manifest:
        folder=directory/r['caso']
        while True:
            corrente, aperto, carico=ambiente()
            if corrente and aperto and carico<4:
                break
            attesa.wait(3)
        if not (folder/'candidato-00000.json').exists():
            raise ValueError('Manca il candidato iniziale')
        fine_controllo=Event()
        problemi=[]
        def controlla_alimentazione():
            while not fine_controllo.wait(1.5):
                try:
                    corrente,aperto,_=ambiente()
                    if not corrente or not aperto:
                        problemi.append('Alimentazione o coperchio cambiati')
                        return
                except Exception as e:
                    problemi.append(repr(e))
                    return
        guardia=Thread(target=controlla_alimentazione,daemon=True)
        t0=monotonic();soft=hard=None
        avvio=datetime.now(timezone.utc).isoformat()
        with (folder/'progressi.log').open('w') as log, (folder/'stdout.log').open('w') as stdout:
            figlio=subprocess.Popen([sys.executable,'-B',__file__,'worker',str(folder)],stdout=stdout,stderr=log)
            guardia.start()
            try:
                while figlio.poll() is None:
                    elapsed=monotonic()-t0
                    if elapsed>=DURATA and soft is None:
                        (folder/'richiesta-stop').touch()
                        soft=elapsed
                    if elapsed>=DURATA+MARGINE:
                        figlio.kill();hard=elapsed;break
                    if problemi:
                        raise ValueError(f'{r["caso"]}: {problemi[0]}')
                    attesa.wait(.025)
                figlio.wait()
            except BaseException:
                figlio.kill();figlio.wait();raise
            finally:
                fine_controllo.set()
        real=monotonic()-t0
        guardia.join()
        corrente,aperto,_=ambiente()
        if not corrente or not aperto:
            raise ValueError(f'Alimentazione o coperchio cambiati alla fine di {r["caso"]}')
        if figlio.returncode!=0 and hard is None:
            raise ValueError(f'Worker {r["caso"]} terminato con {figlio.returncode}: leggere {folder/"progressi.log"}')
        risposta=leggi(folder/'risposta-solver.json') if (folder/'risposta-solver.json').exists() else {}
        record={'caso':r['caso'],'step':r['step'],'esito':'INTERROTTO_ESTERNO' if soft is not None else risposta.get('stato'),
                'tipo_stop':'rigido' if hard is not None else 'morbido' if soft is not None else 'naturale',
                'stato_cp_sat':risposta.get('stato'),'tempo_reale_s':real,'stop_richiesto_s':soft,'stop_rigido_s':hard,
                'avvio':avvio,'alla_corrente':corrente,'carico_1m':carico,'worker':WORKERS}
        with (directory/'run.jsonl').open('a') as f:
            f.write(json.dumps(record)+'\n');f.flush();os.fsync(f.fileno())
    scrivi_atomico(directory/'FINE.json',{'run':len(manifest),'fine':datetime.now(timezone.utc).isoformat()})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modo',choices=('worker','serie'));parser.add_argument('cartella',type=Path)
    args=parser.parse_args()
    directory=args.cartella.resolve()
    try:
        (worker if args.modo=='worker' else serie)(directory)
    except BaseException as e:
        if args.modo=='serie':
            scrivi_atomico(directory/'ERRORE.json',{'errore':repr(e)})
        raise


if __name__=='__main__':
    main()
