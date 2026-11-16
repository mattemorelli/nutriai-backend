"""Rilassa il proto integrale A-B e verifica i certificati con interi esatti."""

from collections import defaultdict
from math import floor, isfinite
from time import monotonic

from ortools.linear_solver import pywraplp

from .rilassamento_conflitti import leggi


PROVA_BITS = 100
LIMITE_INFERIORE = -(1 << 63)
LIMITE_SUPERIORE = (1 << 63) - 1


def _somma(a, b, fattore=1):
    out = a.copy()
    for i, c in b.items():
        out[i] = out.get(i, 0) + c * fattore
    return out


def _coefficienti(e):
    termini = defaultdict(int)
    for i, c in zip(leggi(e.vars), leggi(e.coeffs)):
        termini[i] += c
    return termini


def _espressione(e):
    return _coefficienti(e), e.offset


def _negazione(termini):
    return {i: -c for i, c in termini.items()}


def _minimo(termini, rhs):
    # Ogni colonna è in [0, 1], comprese le variabili introdotte qui.
    return sum(c for c in termini.values() if c < 0) - rhs


class Rilassamento:
    def __init__(self, proto, scadenza):
        self.scadenza = scadenza
        self.domini = [(d[0], d[len(d) - 1]) for d in (v.domain for v in proto.variables)]
        self.solver = pywraplp.Solver.CreateSolver('GLOP')
        self.var = [None if lo == hi else self.solver.NumVar(0., 1., '') for lo, hi in self.domini]
        self.scarto = self.solver.NumVar(0., self.solver.infinity(), '')
        self.righe = []
        self.solver.Minimize(self.scarto)

    def _binaria(self):
        i = len(self.var)
        self.var.append(self.solver.NumVar(0., 1., ''))
        self.domini.append((0, 1))
        return i

    def _normalizza(self, termini, rhs):
        cambiati = {}
        for i, c in termini.items():
            lo, hi = self.domini[i]
            rhs -= c * lo
            if c and hi != lo:
                cambiati[i] = c * (hi - lo)
        return cambiati, rhs

    def _minore(self, termini, rhs, guardie=()):
        # T(x) <= b + M * sum(1 - valore(guardia)). Con tutte le guardie
        # vere ai punti interi vale il vincolo originale. M è il massimo
        # scarto sull'inviluppo dei domini, calcolato con interi Python.
        termini, rhs = self._normalizza(termini, rhs)
        m = sum(c for c in termini.values() if c > 0) - rhs
        if m <= 0:
            return
        for l in guardie:
            i = l if l >= 0 else -l - 1
            lo, hi = self.domini[i]
            if lo == hi:
                if bool(lo) != (l >= 0):
                    return
                continue
            if l >= 0:
                termini[i] = termini.get(i, 0) + m
                rhs += m
            else:
                termini[i] = termini.get(i, 0) - m
        esponente = max(1, abs(rhs), max(map(abs, termini.values()), default=0)).bit_length()
        scala = 1 << esponente
        riga = self.solver.RowConstraint(-self.solver.infinity(), rhs / scala, '')
        for i, c in termini.items():
            if c:
                riga.SetCoefficient(self.var[i], c / scala)
        riga.SetCoefficient(self.scarto, -1.)
        self.righe.append((riga, termini, rhs, esponente))

    def _uno(self, indici):
        termini = dict.fromkeys(indici, 1)
        self._minore(termini, 1)
        self._minore(_negazione(termini), -1)

    def _lineare(self, lineare, guardie):
        termini = _coefficienti(lineare)
        dominio = leggi(lineare.domain)
        if not dominio:
            self._minore({}, -1, guardie)
            return
        # Ogni punto intero del proto può attivare l'intervallo che lo
        # contiene. Con selettori continui l'unione resta una maggiorazione.
        intervalli = len(dominio) // 2
        selettori = [self._binaria() for _ in range(intervalli)] if intervalli > 1 else []
        if selettori:
            self._uno(selettori)
        opposto = _negazione(termini)
        for j in range(intervalli):
            attivo = (*guardie, selettori[j]) if selettori else guardie
            lo, hi = dominio[2 * j:2 * j + 2]
            if hi != LIMITE_SUPERIORE:
                self._minore(termini, hi, attivo)
            if lo != LIMITE_INFERIORE:
                self._minore(opposto, -lo, attivo)

    def _booleano(self, letterali, minimo, guardie):
        termini = defaultdict(int)
        negati = 0
        for l in letterali:
            if l >= 0:
                termini[l] -= 1
            else:
                termini[-l - 1] += 1
                negati += 1
        self._minore(termini, negati - minimo, guardie)

    def _massimo(self, massimo, guardie):
        target, off_target = _espressione(massimo.target)
        exprs = [_espressione(e) for e in massimo.exprs]
        for termini, offset in exprs:
            self._minore(_somma(termini, target, -1), off_target - offset, guardie)
        # L'altro lato è una disgiunzione: il target non supera almeno un
        # argomento. Un punto intero può sempre selezionare un massimizzatore.
        selettori = [self._binaria() for _ in exprs] if len(exprs) > 1 else []
        if selettori:
            self._uno(selettori)
        for j, (termini, offset) in enumerate(exprs):
            attivo = (*guardie, selettori[j]) if selettori else guardie
            self._minore(_somma(target, termini, -1), offset - off_target, attivo)

    def compila(self, proto):
        for n, c in enumerate(proto.constraints):
            if n % 512 == 0 and monotonic() >= self.scadenza:
                return 'TIMEOUT_COSTRUZIONE'
            guardie = leggi(c.enforcement_literal)
            if c.has_linear():
                self._lineare(c.linear, guardie)
            elif c.has_bool_or():
                self._booleano(leggi(c.bool_or.literals), 1, guardie)
            elif c.has_bool_and():
                letterali = leggi(c.bool_and.literals)
                self._booleano(letterali, len(letterali), guardie)
            elif c.has_lin_max():
                self._massimo(c.lin_max, guardie)
            else:
                return 'VINCOLO_NON_SUPPORTATO'
        for l in leggi(proto.assumptions):
            self._booleano((l,), 1, ())
        return None

    def certificato(self):
        # Per ogni riga esatta a*x <= b si sceglie un moltiplicatore >= 0
        # suggerito dal duale. Se min_{[0,1]} sum peso*(a*x-b) > 0, non
        # esiste un x che soddisfi le righe. Il duale in virgola mobile
        # serve solo a proporre i pesi, la verifica è tutta in interi.
        termini = defaultdict(int)
        rhs = 0
        usate = 0
        for n, (riga, coeff, b, esponente) in enumerate(self.righe):
            if n % 512 == 0 and monotonic() >= self.scadenza:
                return None
            duale = -riga.dual_value()
            if not isfinite(duale) or duale <= 0:
                continue
            num, den = duale.as_integer_ratio()
            peso = (num << PROVA_BITS) // (den << esponente)
            if not peso:
                continue
            for i, c in coeff.items():
                termini[i] += peso * c
            rhs += peso * b
            usate += 1
        margine = _minimo(termini, rhs)
        if margine > 0:
            return {'righe_usate': usate, 'margine_intero': str(margine),
                    'denominatore': str(1 << PROVA_BITS)}
        return None

    def valore(self, i):
        lo, hi = self.domini[i]
        return lo if lo == hi else lo + (hi - lo) * min(1., max(0., self.var[i].solution_value()))

    def suggerimento(self, voci):
        hint = {}
        for v in voci:
            indice = v.scelta.index
            probabilita = self.valore(indice)
            if probabilita < .5:
                continue
            hint[indice] = 1
            for variabile in (v.fattore, *v.oli.values()):
                i = variabile.index
                lo, hi = self.domini[i]
                hint[i] = max(lo, min(hi, floor(self.valore(i) / probabilita + .5)))
        return hint


def prepara(w, scadenza):
    """Restituisce un hint parziale, o una prova verificata di impossibilità."""
    inizio = monotonic()
    proto = w.m.proto
    r = Rilassamento(proto, scadenza)
    stato = r.compila(proto)
    integrita = {'variabili_cp_sat': len(proto.variables), 'vincoli_cp_sat': len(proto.constraints)}
    certificato = None
    hint = None
    tempo_costruzione = monotonic() - inizio
    residuo_ms = int((scadenza - monotonic()) * 1000)
    if stato is None and residuo_ms > 10:
        r.solver.SetTimeLimit(residuo_ms)
        codice = r.solver.Solve()
        stato = {
            pywraplp.Solver.OPTIMAL: 'OPTIMAL',
            pywraplp.Solver.FEASIBLE: 'FEASIBLE',
            pywraplp.Solver.INFEASIBLE: 'INFEASIBLE_NON_CERTIFICATO',
            pywraplp.Solver.NOT_SOLVED: 'TIMEOUT',
        }.get(codice, 'INCONCLUSO')
        if codice in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            scarto = r.scarto.solution_value()
            if scarto <= 1e-7:
                hint = r.suggerimento(w.voci)
            elif codice == pywraplp.Solver.OPTIMAL:
                certificato = r.certificato()
                stato = 'INFEASIBLE_CERTIFICATO' if certificato else 'INFEASIBLE_NON_CERTIFICATO'
    return hint, {
        **integrita,
        'stato': stato or 'TIMEOUT_COSTRUZIONE',
        'righe_lp': len(r.righe),
        'tempo_costruzione_ms': tempo_costruzione * 1000,
        'tempo_ms': (monotonic() - inizio) * 1000,
        'hint_variabili': len(hint or {}),
        'certificato': certificato,
    }
