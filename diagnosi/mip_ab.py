"""Diagnosi offline del gradino A con il modello integrale tradotto per SCIP.

Da generatore-py: .venv/bin/python -B ../diagnosi/mip_ab.py < richiesta.json
Usa il formato di richiesta del generatore. Restituisce una riga RISULTATO
con le misure e, se disponibile, il piano da valutare nel giudice esistente.
"""

from math import floor, gcd, isfinite
import json
from pathlib import Path
import sys
from time import monotonic

INIZIO = monotonic()
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'generatore-py'))

from ortools.linear_solver import pywraplp
from ortools.sat.python import cp_model
from quadrio_gen import ab, servizio_ab
from quadrio_gen.catalogo import carica
from quadrio_gen.main import blocca_rete
from quadrio_gen.rilassamento_conflitti import leggi
from quadrio_gen.rilassamento_lineare_ab import Rilassamento

LIMITE_S = 57.0
RISERVA_USCITA_S = 1.0
STATI = {getattr(pywraplp.Solver, s): s for s in
         ('OPTIMAL', 'FEASIBLE', 'INFEASIBLE', 'NOT_SOLVED', 'UNBOUNDED', 'ABNORMAL', 'MODEL_INVALID')}


def esatto(n):
    if int(float(n)) != n:
        raise ValueError(f'Intero non rappresentabile esattamente da pywraplp: {n}')
    return float(n)


class ModelloSCIP(Rilassamento):
    """Riusa la forma lineare delle disgiunzioni, con i domini ora interi."""

    def __init__(self, proto, solver, scadenza):
        self.solver = solver
        self.scadenza = scadenza
        domini = [leggi(v.domain) for v in proto.variables]
        self.domini = [(d[0], d[-1]) for d in domini]
        self.var = [solver.IntVar(esatto(lo), esatto(hi), '') for lo, hi in self.domini]
        self.righe = []
        for i, d in enumerate(domini):
            if len(d) > 2:
                self._intervalli({i: 1}, d)

    def _binaria(self):
        i = len(self.var)
        self.var.append(self.solver.BoolVar(''))
        self.domini.append((0, 1))
        return i

    def _intervalli(self, termini, dominio):
        selettori = [self._binaria() for _ in dominio[::2]]
        self._uno(selettori)
        for j, s in enumerate(selettori):
            self._minore(termini, dominio[2 * j + 1], (s,))
            self._minore({i: -c for i, c in termini.items()}, -dominio[2 * j], (s,))

    def _minore(self, termini, rhs, guardie=()):
        if any(i < 0 or i >= len(self.domini) for i in termini):
            raise ValueError('Indice inatteso in un’espressione intera CP-SAT')
        termini = {i: c for i, c in termini.items() if c}
        margine = sum(c * self.domini[i][c > 0] for i, c in termini.items()) - rhs
        if margine <= 0:
            return
        # Con guardie attive la disuguaglianza è identica. Quando una è
        # falsa, il massimo scarto sui domini la rende automaticamente vera.
        for l in guardie:
            i = l if l >= 0 else -l - 1
            lo, hi = self.domini[i]
            if not 0 <= lo <= hi <= 1:
                raise ValueError('Guardia CP-SAT non booleana')
            if lo == hi:
                if bool(lo) != (l >= 0):
                    return
                continue
            if l >= 0:
                termini[i] = termini.get(i, 0) + margine
                rhs += margine
            else:
                termini[i] = termini.get(i, 0) - margine
        termini = {i: c for i, c in termini.items() if c}
        divisore = gcd(*termini.values())
        if divisore > 1:
            termini = {i: c // divisore for i, c in termini.items()}
            rhs //= divisore
        riga = self.solver.RowConstraint(-self.solver.infinity(), esatto(rhs), '')
        for i, c in termini.items():
            riga.SetCoefficient(self.var[i], esatto(c))
        self.righe.append((termini, rhs))

    def valori(self):
        valori = []
        for v, (lo, hi) in zip(self.var, self.domini):
            n = v.solution_value()
            if not isfinite(n):
                raise ValueError(f'Valore SCIP non finito nella colonna {len(valori)}: {n}')
            z = round(n)
            if abs(n - z) > 1e-6 or not lo <= z <= hi:
                raise ValueError(f'Valore SCIP fuori dominio nella colonna {len(valori)}: {n}')
            valori.append(z)
        for j, (termini, rhs) in enumerate(self.righe):
            lhs = sum(c * valori[i] for i, c in termini.items())
            if lhs > rhs:
                raise ValueError(f'Valori SCIP non conformi alla riga intera {j}: {lhs} > {rhs}')
        return valori


class Punto:
    """Interfaccia di lettura per il formattatore già usato da CP-SAT."""

    deterministic_time = 0

    def __init__(self, valori):
        self.valori = valori

    def value(self, var):
        return self.valori[var.index]

    def boolean_value(self, var):
        return bool(self.value(var))

    @staticmethod
    def status_name(status):
        return status.name


def misura(req):
    cat, p, componenti = servizio_ab.prepara_richiesta(req, carica(req['fotografia'], req['fotografia_sha256']))
    with ab.contesto(p, 0, componenti):
        w = ab.ModelloAB(cat, p, req['seme'], req['protein_g_min'], False, 0)
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if solver is None:
            raise RuntimeError('SCIP non disponibile in questa installazione di OR-Tools')
        fine = INIZIO + LIMITE_S - RISERVA_USCITA_S
        with ab.sola_fattibilita(w.m):
            integrale = ModelloSCIP(w.m.proto, solver, fine)
            if errore := integrale.compila(w.m.proto):
                if errore == 'VINCOLO_NON_SUPPORTATO':
                    for i, c in enumerate(w.m.proto.constraints):
                        if not (c.has_linear() or c.has_bool_or() or c.has_bool_and() or c.has_lin_max()):
                            tipo = next((r for r in str(c).splitlines() if r.endswith('{')), '?')
                            raise ValueError(f'Vincolo CP-SAT {i} non tradotto: {c.name} {tipo}')
                raise ValueError(f'Traduzione MIP interrotta: {errore}')
        modello_s = monotonic() - INIZIO
        residuo_ms = floor((fine - monotonic()) * 1000)
        if residuo_ms <= 0:
            raise ValueError('Budget esaurito prima di avviare SCIP')
        solver.SetTimeLimit(residuo_ms)
        parametri = f'randomization/randomseedshift = {req["seme"]}\ndisplay/freq = 1'
        if not solver.SetSolverSpecificParametersAsString(parametri):
            raise ValueError('SCIP ha rifiutato i parametri')
        solver.EnableOutput()
        t = monotonic()
        codice = solver.Solve()
        solve_s = monotonic() - t
        stato = STATI[codice]
        risultato = {
            'motore': solver.SolverVersion(), 'stato': stato, 'variabili': solver.NumVariables(),
            'vincoli': solver.NumConstraints(), 'nonzeri': sum(len(c) for c, _ in integrale.righe),
            'modello_s': modello_s, 'limite_scip_ms': residuo_ms, 'solve_s': solve_s,
            'nodi': solver.nodes(), 'gap': None, 'piano': None,
        }
        if stato in ('OPTIMAL', 'FEASIBLE'):
            punto = Punto(integrale.valori())
            days = ab.scelte_risolte(w, punto)
            status = cp_model.OPTIMAL if stato == 'OPTIMAL' else cp_model.FEASIBLE
            obj = solver.Objective().Value()
            bound = solver.Objective().BestBound()
            if not isfinite(obj) or not isfinite(bound):
                raise ValueError(f'Obiettivo o bound SCIP non finiti: {obj}, {bound}')
            risultato['gap'] = abs(obj - bound) / max(1, abs(obj))
            risultato['verifica_colazioni'] = not servizio_ab.duplicati_colazioni(w, days, aggiungi_tagli=False)
            piano = servizio_ab.verifica_e_formatta(req, w, INIZIO, [], days, punto, status)
            piano['diagnostica']['risolutore'] = solver.SolverVersion()
            risultato['piano'] = piano
        return risultato


def main():
    blocca_rete()
    print('RISULTATO ' + json.dumps(misura(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
