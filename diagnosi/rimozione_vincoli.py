"""Diagnosi offline A-B. Traccia il proto di produzione e prova copie integrali.

Da generatore-py, fornire una richiesta JSON su stdin:
  .venv/bin/python -B ../diagnosi/rimozione_vincoli.py certificato 0
  .venv/bin/python -B ../diagnosi/rimozione_vincoli.py famiglie
  .venv/bin/python -B ../diagnosi/rimozione_vincoli.py prova [famiglia ...]
"""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
from linecache import getline
from pathlib import Path
import re
import sys
from time import monotonic
from types import SimpleNamespace
from unittest.mock import patch

PROGETTO = Path(__file__).resolve().parents[1] / 'generatore-py'
sys.path.insert(0, str(PROGETTO if PROGETTO.is_dir() else Path.cwd()))

from ortools.linear_solver import pywraplp
from ortools.sat.python import cp_model

from quadrio_gen import ab, due_fasi_calcio, modello, regole, servizio_ab
from quadrio_gen.catalogo import CAMPI, carica
from quadrio_gen.main import blocca_rete
from quadrio_gen.metadati import modello as struttura_pasto
from quadrio_gen.nutrienti import ricostruisci
from quadrio_gen.rilassamento_conflitti import leggi
from quadrio_gen.rilassamento_lineare_ab import PROVA_BITS, Rilassamento

SOLVE_S = 30.0
DEFINIZIONI = 'definizioni_ausiliarie'
POLITICHE_PREFILTRATE = ('solo_italia', 'voto_salute', 'piatti_occasionali', 'trasportabili')

# Righe nude del proto di produzione in 3d0cc44. Qualsiasi altra riga nuda
# deve essere classificata prima di poter estendere l'esperimento.
RIGHE = {
    'modello.py': {
        112: (DEFINIZIONI,), 126: (DEFINIZIONI,), 155: ('modelli',),
        186: ('modelli',), 189: ('modelli',), 207: ('modelli',), 239: (DEFINIZIONI,),
    },
    'ab.py': {184: (DEFINIZIONI,), 196: (DEFINIZIONI,), 250: (DEFINIZIONI,),
              270: (DEFINIZIONI,), 274: (DEFINIZIONI,), 278: (DEFINIZIONI,)},
    'varieta_colazioni.py': {15: (DEFINIZIONI,), 23: (DEFINIZIONI,), 24: (DEFINIZIONI,)},
    'olio_minimo.py': {9: (DEFINIZIONI,), 14: ('olio_minimo',)},
    'vincoli_settimana.py': {
        29: (DEFINIZIONI,), 60: (DEFINIZIONI,), 61: (DEFINIZIONI,), 85: ('modelli',),
        95: ('modelli', 'ripetizioni'), 104: ('ripetizioni', 'modelli'),
        110: ('modelli', 'quote', 'ripetizioni'),
    },
    'obiettivo.py': {11: (DEFINIZIONI,), 24: (DEFINIZIONI,), 33: (DEFINIZIONI,)},
    'storico_ab.py': {57: (DEFINIZIONI,)},
}
RIGHE_SETTIMANALI = {
    'modello.py': {59, 243, 244, 249, 250},
    'ab.py': {251, 265, 270, 274},
    'vincoli_settimana.py': {63, 64, 65, 76, 77, 85, 95, 104, 110},
    'varieta.py': {13, 14},
}


@dataclass(frozen=True)
class Origine:
    famiglie: tuple
    regole: tuple
    file: str
    linea: int
    istruzione: str
    giorno: int | None
    pasto: str | None
    piatto: str | None


def famiglia(regola, file, linea):
    if regola.startswith('quota_'):
        return 'quote'
    if regola.startswith('micronutriente_'):
        return 'micronutrienti'
    if regola == 'calorie' and file == 'modello.py' and linea in (249, 250):
        return 'calorie_media'
    return regola


def origine(frame, regole=(), famiglie=()):
    percorso = frame.f_code.co_filename
    file, linea = Path(percorso).name, frame.f_lineno
    scope = frame.f_locals
    voce = scope.get('v')
    g = scope.get('g', scope.get('day', getattr(voce, 'giorno', None)))
    p = scope.get('pasto', scope.get('p', getattr(voce, 'pasto', None)))
    d = scope.get('d')
    if not isinstance(d, dict) and voce is not None and hasattr(voce, 'ricetta'):
        d = voce.ricetta.riga
    if linea in RIGHE_SETTIMANALI.get(file, set()):
        g = p = d = None
    elif file == 'ab.py' and linea >= 254:
        p = d = None
    return Origine(
        tuple(famiglie or sorted({famiglia(k, file, linea) for k in regole})),
        tuple(regole), file, linea, getline(percorso, linea).strip(),
        g if type(g) is int else None, p if isinstance(p, str) else None,
        d.get('id') if isinstance(d, dict) else None,
    )


def costruisci(req, step):
    catalogo = carica(req['fotografia'], req['fotografia_sha256'])
    cat, p, componenti = servizio_ab.prepara_richiesta(req, catalogo)
    traccia = {}
    modello_base = modello.ModelloCP
    regola_base = modello.Settimana.regola
    conseguenza_base = modello.Settimana.conseguenza

    def nudo(vincolo, frame):
        if (i := vincolo.index) not in traccia:
            file = Path(frame.f_code.co_filename).name
            traccia[i] = origine(frame, famiglie=RIGHE.get(file, {}).get(frame.f_lineno, ()))
        return vincolo

    class ModelloTracciato(modello_base):
        def add(self, expr):
            return nudo(super().add(expr), sys._getframe(1))

        def add_min_equality(self, target, exprs):
            return nudo(super().add_min_equality(target, exprs), sys._getframe(1))

        def add_max_equality(self, target, exprs):
            return nudo(super().add_max_equality(target, exprs), sys._getframe(1))

        def add_abs_equality(self, target, expr):
            return nudo(super().add_abs_equality(target, expr), sys._getframe(1))

    def regola(w, gruppo, expr):
        c = regola_base(w, gruppo, expr)
        traccia[c.index] = origine(sys._getframe(1), (gruppo,))
        return c

    def conseguenza(w, gruppi, expr):
        c = conseguenza_base(w, gruppi, expr)
        traccia[c.index] = origine(sys._getframe(1), gruppi)
        return c

    with ab.contesto(p, step, componenti), patch.object(modello, 'ModelloCP', ModelloTracciato), \
         patch.object(modello.Settimana, 'regola', regola), patch.object(modello.Settimana, 'conseguenza', conseguenza):
        w = ab.ModelloAB(cat, p, req['seme'], req['protein_g_min'], False, step)
    attesi = set(range(len(w.m.proto.constraints)))
    if attesi != set(traccia):
        raise ValueError(f'Righe non tracciate o inattese: {sorted(attesi ^ set(traccia))[:10]}')
    sconosciuti = sorted({(o.file, o.linea, o.istruzione) for o in traccia.values() if not o.famiglie})
    if sconosciuti:
        raise ValueError(f'Vincoli nudi da classificare: {sconosciuti}')
    return w, traccia, componenti


class RilassamentoTracciato(Rilassamento):
    """Registra l'indice CP a ogni riga LP senza alterare la traduzione."""

    def __init__(self, proto, scadenza):
        super().__init__(proto, scadenza)
        self.origini = []
        self.indice = None

    def compila(self, proto):
        def righe():
            for self.indice, c in enumerate(proto.constraints):
                yield c
        if len(proto.assumptions):
            raise ValueError('Assunzioni inattese nel proto di produzione')
        return super().compila(SimpleNamespace(constraints=righe(), assumptions=proto.assumptions))

    def _minore(self, termini, rhs, guardie=()):
        prima = len(self.righe)
        super()._minore(termini, rhs, guardie)
        if len(self.righe) != prima:
            self.origini.append(self.indice)


COORDINATE = re.compile(r'(?:^|_)([1-7])_(colazione|pranzo|cena|spuntino_[123])(?:_|$)')


def contesto_riga(proto, termini, fonte):
    riferimenti = set()
    esempi = []
    for i in termini:
        if i >= len(proto.variables):
            continue
        nome = proto.variables[i].name
        if m := COORDINATE.search(nome):
            riferimenti.add((int(m[1]), m[2]))
        if len(esempi) < 4:
            esempi.append(nome)
    giorni = sorted({g for g, _ in riferimenti})
    pasti = sorted({p for _, p in riferimenti})
    return {
        'giorni': str(fonte.giorno) if fonte.giorno is not None else ','.join(map(str, giorni)),
        'pasto': fonte.pasto or (pasti[0] if len(pasti) == 1 else ''),
        'piatto': fonte.piatto or '',
        'variabili': ' | '.join(esempi),
    }


def certificato(w, traccia):
    t = monotonic()
    proto = w.m.proto
    r = RilassamentoTracciato(proto, t + 120.0)
    if errore := r.compila(proto):
        raise ValueError(f'Traduzione BR-E14 non conclusa: {errore}')
    r.solver.SetTimeLimit(120_000)
    if r.solver.Solve() != pywraplp.Solver.OPTIMAL or r.scarto.solution_value() <= 1e-7:
        raise ValueError('Atteso un ottimo GLOP a scarto positivo')
    r.scadenza = monotonic() + 30.0
    prova = r.certificato()
    if prova is None or len(r.origini) != len(r.righe):
        raise ValueError('Certificato assente o tracciamento LP incompleto')
    righe = []
    denominatore = 1 << PROVA_BITS
    aggregato = defaultdict(int)
    rhs = 0
    for i, (riga, coefficienti, limite, esponente) in enumerate(r.righe):
        duale = -riga.dual_value()
        if duale <= 0:
            continue
        num, den = duale.as_integer_ratio()
        peso = (num * denominatore) // (den << esponente)
        if not peso:
            continue
        cp = r.origini[i]
        f = traccia[cp]
        for j, c in coefficienti.items():
            aggregato[j] += peso * c
        rhs += peso * limite
        righe.append({
            'gradino': ('A' if w.step == 0 else 'B' if w.step == 2 else 'C'),
            'famiglia': ' + '.join(f.famiglie), 'regola': ' + '.join(f.regole),
            'indice_cp': cp, 'indice_lp': i, 'fonte': f'{f.file}:{f.linea}',
            **contesto_riga(proto, coefficienti, f), 'istruzione': f.istruzione,
            'limite_riga': limite, 'nonzeri_riga': sum(c != 0 for c in coefficienti.values()),
            'peso_riga_normalizzata': peso * (1 << esponente) / denominatore,
            'esponente_scala': esponente, 'peso_intero': str(peso), 'denominatore': str(denominatore),
            'peso_riga_esatta': peso / denominatore,
        })
    margine = sum(v for v in aggregato.values() if v < 0) - rhs
    if (len(righe) != prova['righe_usate'] or str(margine) != prova['margine_intero']
            or margine <= 0):
        raise ValueError('Ricostruzione dei pesi incoerente con il certificato')
    return {
        'gradino': w.step, 'variabili_cp_sat': len(proto.variables), 'vincoli_cp_sat': len(proto.constraints),
        'righe_lp': len(r.righe), 'scarto': r.scarto.solution_value(), 'certificato': prova,
        'tempo_s': monotonic() - t, 'righe': righe,
    }


def conta(w, traccia):
    famiglie = Counter({f: 0 for f in POLITICHE_PREFILTRATE})
    combinazioni = Counter()
    for row in traccia.values():
        famiglie.update(row.famiglie)
        combinazioni[' + '.join(row.famiglie)] += 1
    return {
        'famiglie': dict(sorted(famiglie.items())), 'partizione': dict(sorted(combinazioni.items())),
        'variabili': len(w.m.proto.variables), 'vincoli': len(w.m.proto.constraints),
    }


def occorrenze(traccia, famiglie):
    rimossi = {i for i, o in traccia.items() if not set(o.famiglie).isdisjoint(famiglie)}
    if 'porzioni' in famiglie:
        # L'inviluppo ridondante del minimo d'olio dipende dal vecchio
        # dominio di q. Resta la definizione esatta del minimo.
        rimossi.update(i for i, o in traccia.items() if (o.file, o.linea) == ('olio_minimo.py', 14))
    return rimossi


def neutro(vincolo):
    vuoto = type(vincolo)()
    vuoto.bool_and.literals.extend(())
    vincolo.copy_from(vuoto)


def clone(w, rimossi, famiglie):
    m = w.m.clone()
    m.clear_objective()
    m.clear_hints()
    for i in rimossi:
        neutro(m.proto.constraints[i])
    domini_liberati = set()
    if 'porzioni' in famiglie:
        for v in w.voci:
            q = m.get_int_var_from_proto_index(v.fattore.index)
            s = m.get_bool_var_from_proto_index(v.scelta.index)
            hi = regole.DIAGNOSI_FATTORE_DOMINIO
            q.proto.domain.clear()
            q.proto.domain.extend([0, hi])
            domini_liberati.add(q.index)
            m.add(q >= s)
            m.add(q <= hi * s)
            for var in v.oli.values():
                o = m.get_int_var_from_proto_index(var.index)
                massimo = max(leggi(o.proto.domain)[-1], regole.OLIO_PASTO * regole.SCALA_OLIO)
                o.proto.domain.clear()
                o.proto.domain.extend([0, massimo])
                domini_liberati.add(o.index)
    return m, domini_liberati


def letterale(l, punti):
    return punti[l] != 0 if l >= 0 else punti[-l - 1] == 0


def espressione(e, punti):
    return sum(punti[i] * c for i, c in zip(leggi(e.vars), leggi(e.coeffs)))


def rispetta(c, punti):
    if not all(letterale(l, punti) for l in leggi(c.enforcement_literal)):
        return True
    if c.has_linear():
        valore = espressione(c.linear, punti)
        d = leggi(c.linear.domain)
        return any(a <= valore <= b for a, b in zip(d[::2], d[1::2]))
    if c.has_bool_or():
        return any(letterale(l, punti) for l in leggi(c.bool_or.literals))
    if c.has_bool_and():
        return all(letterale(l, punti) for l in leggi(c.bool_and.literals))
    if c.has_lin_max():
        z = c.lin_max
        ev = lambda e: espressione(e, punti) + e.offset
        return ev(z.target) == max(ev(e) for e in z.exprs)
    raise ValueError('Tipo di vincolo non riconosciuto nel controllo esatto')


class Prima(cp_model.CpSolverSolutionCallback):
    def __init__(self):
        super().__init__()
        self.secondi = None

    def on_solution_callback(self):
        if self.secondi is None:
            self.secondi = self.wall_time


def piano_per_il_giudice(req, w, scelti, tempo):
    # Il formattatore di produzione rifiuta piani sperimentali non conformi
    # prima del giudice. Qui ricostruisce soltanto ingredienti e metadati.
    out = {
        'versione_formato': 1, 'esito': 'piano', 'stato_ricerca': 'diagnosi',
        'ricerca_esaurita': False, 'motivo': None, 'gradino': {'id': 'AB_0', 'soglia_salute': 6},
        'concessioni': [], 'tempo_ms': tempo * 1000, 'seme': req['seme'],
        'protein_g_min': req['protein_g_min'], 'giorni': [],
        'diagnostica': {'prove_allentamenti': []}, 'inizio_settimana': w.profilo['inizio_settimana'],
    }
    for g, voci in enumerate(scelti, 1):
        pasti = {}
        totali = dict.fromkeys(CAMPI, 0.0)
        for nome, r, fattore, oli, avanzo in voci:
            tipo = 'spuntino' if nome.startswith('spuntino_') else nome
            pasto = pasti.setdefault(nome, {'id': nome, 'tipo': tipo, 'piatti': []})
            d, _ = ricostruisci(r, r.peso * fattore, w.catalogo, oli, avanzo)
            pasto['piatti'].append(d)
            for k in CAMPI:
                totali[k] += d['totali'][k]
        for pasto in pasti.values():
            tipo = pasto['tipo']
            pasto['modello'] = struttura_pasto(pasto['piatti']) if tipo in ('pranzo', 'cena') else tipo
        out['giorni'].append({'giorno': g, 'pasti': list(pasti.values()), 'totali': totali})
    return ab.metadati_nutrizionali(out, w.catalogo, w.profilo)


def prova(req, w, traccia, famiglie, componenti, inizio):
    inventario = conta(w, traccia)
    if not all(inventario['famiglie'].get(f, 0) > 0 and f != DEFINIZIONI for f in famiglie):
        raise ValueError(f'Famiglia diagnostica senza vincoli rimovibili: {famiglie}')
    rimossi = occorrenze(traccia, famiglie)
    m, domini_liberati = clone(w, rimossi, famiglie)
    s = cp_model.CpSolver()
    p = s.parameters
    p.num_workers = (due_fasi_calcio.GRADINI_CON_D if w.kcal >= ab.SOGLIA_ALTA
                     else due_fasi_calcio.GRADINI_PARALLELI)[0][1]
    p.random_seed = w.seme % 2147483648
    p.interleave_search = True
    p.share_binary_clauses = False
    p.cp_model_probing_level = 0
    p.symmetry_level = 0
    p.repair_hint = False
    p.hint_conflict_limit = 10000
    p.max_time_in_seconds = SOLVE_S
    arrivo = Prima()
    fine_costruzione = monotonic()
    status = s.solve(m, arrivo)
    stato = s.status_name(status)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(s.solution_info())
    out = {'famiglie_rimosse': famiglie, 'vincoli_rimossi': len(rimossi), 'stato': stato,
           'prima_soluzione_s': arrivo.secondi, 'solve_s': s.wall_time,
           'tempo_deterministico': s.deterministic_time,
           'preparazione_s': fine_costruzione - inizio, 'workers': p.num_workers,
           'violati_proto': {}, 'domini_liberati': len(domini_liberati),
           'domini_originali_violati': 0, 'piano': None}
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        if arrivo.secondi is not None:
            raise ValueError('Callback senza uno stato con soluzione')
        return out
    if arrivo.secondi is None:
        raise ValueError('Soluzione CP-SAT senza timestamp del callback')
    valori = list(s.response_proto.solution)
    cattivi = [i for i, c in enumerate(w.m.proto.constraints) if not rispetta(c, valori)]
    if not set(cattivi) <= rimossi:
        raise ValueError(f'La soluzione viola righe mantenute: {sorted(set(cattivi) - rimossi)[:10]}')
    out['violati_proto'] = dict(Counter(' + '.join(traccia[i].famiglie) for i in cattivi))
    for i in domini_liberati:
        d = leggi(w.m.proto.variables[i].domain)
        out['domini_originali_violati'] += not any(lo <= valori[i] <= hi for lo, hi in zip(d[::2], d[1::2]))
    with ab.contesto(w.profilo, 0, componenti):
        out['piano'] = piano_per_il_giudice(req, w, ab.scelte_risolte(w, s), monotonic() - inizio)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modo', choices=('certificato', 'famiglie', 'prova'))
    parser.add_argument('args', nargs='*')
    args = parser.parse_args()
    blocca_rete()
    req = json.load(sys.stdin)
    if args.modo == 'certificato':
        if len(args.args) != 1 or args.args[0] not in ('0', '2', '6'):
            parser.error('Indicare uno fra 0, 2 e 6')
        step = int(args.args[0])
    else:
        step = 0
    inizio = monotonic()
    w, traccia, componenti = costruisci(req, step)
    if args.modo == 'certificato':
        out = certificato(w, traccia)
    elif args.modo == 'famiglie':
        out = conta(w, traccia)
    else:
        out = prova(req, w, traccia, args.args, componenti, inizio)
    print(json.dumps(out, ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
