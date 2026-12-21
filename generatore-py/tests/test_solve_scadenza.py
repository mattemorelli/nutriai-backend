import subprocess
import sys
from time import monotonic

from ortools.sat.python import cp_model
import pytest

from quadrio_gen import solve_scadenza


def test_stato_nativo_e_id_candidato():
    m = cp_model.CpModel()
    x = m.new_int_var(-8, 17, 'x')
    m.maximize(x)
    with solve_scadenza.entro(monotonic() + 5) as traccia:
        solver = solve_scadenza.nuovo_solver()
        solver.parameters.num_workers = 1
        assert solver.solve(m) == cp_model.OPTIMAL
    assert solver.value(x) == 17
    assert solver.status_name() == 'OPTIMAL'
    assert traccia[0]['arresto'] == 'naturale'
    assert traccia[0]['candidato_usato'] == 1
    assert len(traccia[0]['candidati_s']) == 1


@pytest.mark.parametrize('stato_atteso', ['morbido', 'rigido'])
def test_stop_conserva_i_candidati_completi(monkeypatch, tmp_path, stato_atteso):
    avvia = subprocess.Popen
    codice = '''
import json
from pathlib import Path
import sys
import time

with (Path(sys.argv[1]) / 'eventi.jsonl').open('w', buffering=1) as f:
    def evento(tipo, risposta=None):
        f.write(json.dumps(dict(tipo=tipo, istante=time.monotonic(), risposta=risposta)) + '\\n')
    print(time.monotonic(), flush=True)
    evento('candidato', 'status: FEASIBLE solution: 2')
    evento('candidato', 'status: FEASIBLE solution: 7')
    evento('stop_morbido')
    if sys.argv[2] == 'morbido':
        evento('fine', 'status: FEASIBLE solution: 7 wall_time: 0.001')
    else:
        f.write('{troncato'); f.flush()
        time.sleep(60)
'''

    def avvia_finto(comando, **kwargs):
        processo = avvia([sys.executable, '-B', '-c', codice, comando[-2], stato_atteso], **kwargs)
        processi.append(processo)
        return processo

    processi = []
    monkeypatch.setattr(subprocess, 'Popen', avvia_finto)
    m = cp_model.CpModel()
    x = m.new_int_var(0, 10, 'valore')
    with solve_scadenza.entro(monotonic() + 1.25, tmp_path) as traccia:
        solver = solve_scadenza.nuovo_solver()
        assert solver.solve(m) == cp_model.FEASIBLE
    assert processi[0].poll() is not None
    assert traccia[0]['arresto'] == stato_atteso
    assert traccia[0]['stop_morbido_s'] >= 0
    assert len(traccia[0]['candidati_s']) == 2
    assert traccia[0]['candidato_usato'] == 2
    assert solver.value(x) == 7
    if stato_atteso == 'rigido':
        recuperati = solver.candidati_recuperati()
        next(recuperati)  # Il candidato più recente può fallire il controllo esatto.
        assert next(recuperati).value(x) == 2
        assert traccia[0]['candidato_usato'] == 1
    assert list(tmp_path.iterdir()) == []


def test_solve_supervisionato_accetta_i_worker_del_tentativo(monkeypatch, tmp_path):
    def avvia(cartella, scadenza, log):
        assert (cartella / 'thread').read_text() == '6'
        return None, monotonic(), 'budget_esaurito'

    monkeypatch.setattr(solve_scadenza, '_supervisiona', avvia)
    modello = cp_model.CpModel()
    with solve_scadenza.entro(monotonic() + 2, tmp_path):
        solver = solve_scadenza.nuovo_solver(thread=6)
        assert solver.solve(modello) == cp_model.UNKNOWN
