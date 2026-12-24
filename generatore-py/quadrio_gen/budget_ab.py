"""Costo delle porzioni e limite settimanale del modello A-B."""
import copy
from dataclasses import dataclass
from decimal import Decimal
import json
from fractions import Fraction
from functools import lru_cache
from math import ceil, floor, lcm
from pathlib import Path
import time

from ortools.sat.python import cp_model

from . import regole as R
from .calendario import Calendario, da_profilo
from .modello import lin
from .solve_scadenza import nuovo_solver

DATI = Path(__file__).parents[1] / 'dati' / 'budget'
FASCE = ('bassa', 'media', 'alta')
FATTIBILE = (cp_model.FEASIBLE, cp_model.OPTIMAL)


class RicontrolloBudget(ValueError):
    pass


@dataclass(frozen=True)
class VincoloBudget:
    fascia: str | None
    calendario: Calendario
    limite: Fraction
    costo: cp_model.LinearExpr
    scala: int
    prima_esclusione: int
    indice_tetto: int

    @property
    def tetto(self):
        return floor(self.limite * self.scala)


@lru_cache
def prezzi():
    base = json.loads((DATI / 'prezzi-alimenti.json').read_text())['prezzi']
    aggiornamenti = json.loads((DATI / 'aggiornamenti.json').read_text())
    valori = {fid: r['eur_per_g'] for fid, r in base.items() if not r['stimato']}
    for fid, riga in aggiornamenti.items():
        valori.pop(fid, None)
        if 'eur_per_g' in riga:
            valori[fid] = riga['eur_per_g']
    return {fid: Fraction(str(valore)) for fid, valore in valori.items()}


@lru_cache
def fasce():
    dati = json.loads((DATI / 'fasce.json').read_text())
    if dati['unita'] != 'EUR/1000_kcal':
        raise ValueError('Unità delle fasce budget non valida: attesi euro per 1.000 kcal.')
    # Lo stato descrive la solidità della misura. Una soglia numerica è utilizzabile anche in via provvisoria.
    return dati['soglie']


@lru_cache
def curva():
    """Chi mangia poco spende di più ogni 1.000 kcal: (base, parte divisa per le migliaia di kcal)."""
    dati = json.loads((DATI / 'fasce.json').read_text())['curva']
    return Fraction(str(dati['base'])), Fraction(str(dati['per_1000_kcal']))


@lru_cache
def fasce_diete():
    """Moltiplicatori delle diete che costano di più per forza, misurate a parte."""
    return json.loads((DATI / 'fasce.json').read_text()).get('soglie_diete', {})


NOTE_DIETE = {'senza_glutine': (
    'I prodotti senza glutine costano di più: questa fascia di spesa è calcolata sulla tua dieta.',
    'Gluten-free products cost more: this price range is calculated for your diet.')}


def dieta_costosa(profilo):
    if any(v.get('categoria') == 'glutine' and v.get('severita') == 'assoluto' for v in profilo.get('vincoli') or ()):
        return 'senza_glutine'
    return None


def richiesta(profilo):
    """Restituisce fascia e moltiplicatore della curva di spesa, importo fisso, oppure None."""
    fascia = profilo.get('budget_fascia')
    euro = profilo.get('budget_settimanale_eur')
    if fascia is None or fascia is False:
        if euro is None or euro is False:
            return None
        if type(euro) not in (int, float) or not 0 < euro <= 10000:
            raise ValueError('budget_settimanale_eur deve essere tra 0 escluso e 10000')
        return None, Fraction(str(euro))
    if fascia not in FASCE or (euro is not None and euro is not False):
        raise ValueError('Indica una sola fascia budget tra bassa, media e alta')
    soglia = fasce_diete().get(dieta_costosa(profilo), fasce()).get(fascia)
    if soglia is None:
        raise ValueError(f'La soglia della fascia budget {fascia} è ancora da misurare (euro per 1.000 kcal).')
    if type(soglia) not in (int, float) or not 0 < soglia < float('inf'):
        raise ValueError(f'Soglia della fascia budget {fascia} non valida.')
    return fascia, Fraction(str(soglia))


def limite_persona(fascia, euro, calendario, kcal):
    if fascia is None:
        return euro
    base, fissa = curva()
    return euro * (base * Fraction(str(kcal)) / 1000 + fissa) * calendario.D


def verifica_originale(piano, profilo, cal, kcal):
    spec = richiesta(profilo)
    if spec is None and 'budget' not in piano:
        return
    if spec is not None:
        fascia, euro = spec
        limite = limite_persona(fascia, euro, cal, kcal)
        blocco = piano.get('budget')
        if (isinstance(blocco, dict) and 'fascia' in blocco and blocco['fascia'] == fascia
                and blocco.get('limite_eur') == float(limite)):
            _verifica_costo(piano, limite, prezzi())
            return
    raise ValueError('Serve il budget originale del piano.')


def costo_piano(piano, listino):
    """Totale noto e ingredienti scoperti, dalle quantità effettive servite."""
    totale = Fraction(0)
    senza_prezzo = set()
    for giorno in piano['giorni']:
        for pasto in giorno['pasti']:
            for piatto in pasto['piatti']:
                for i in piatto['ingredienti']:
                    fid = i['food_id']
                    if i['grammi'] <= 0:
                        continue
                    if fid in listino:
                        totale += Fraction(str(i['grammi'])) * listino[fid]
                    else:
                        senza_prezzo.add(fid)
    return totale, senza_prezzo


def espressione_costo(w, listino, *, ottimistico=False):
    """Costo intero esatto. Nel rilassamento le voci scoperte valgono zero."""
    termini = []
    ricette = {}
    for voce in w.voci:
        rid = voce.ricetta.riga['id']
        if rid not in ricette:
            ingredienti = [(i['food_id'], Fraction(str(i['grams'])))
                           for i in voce.ricetta.ingredienti if i['grams'] > 0]
            scoperti = set(fid for fid, _ in ingredienti).union(voce.oli).difference(listino)
            ricette[rid] = None if scoperti and not ottimistico else sum(
                (g * listino.get(fid, Fraction(0)) for fid, g in ingredienti if fid not in voce.oli),
                Fraction(0)) / R.FATTORE_SCALA
        coefficiente = ricette[rid]
        if coefficiente is None:
            w.m.add(voce.scelta == 0)
            continue
        if coefficiente:
            termini.append((voce.fattore, coefficiente))
        termini.extend((var, listino[fid] / R.SCALA_OLIO) for fid, var in voce.oli.items() if fid in listino)
    scala = lcm(*(c.denominator for _, c in termini))
    return lin([(var, int(c * scala)) for var, c in termini]), scala


def applica(w):
    """Aggiunge il costo massimo e le esclusioni per i prezzi mancanti."""
    spec = richiesta(w.profilo)
    if spec is not None:
        fascia, euro = spec
        cal = da_profilo(w.profilo)
        limite = limite_persona(fascia, euro, cal, w.profilo['kcal'])
        prima_esclusione = len(w.m.proto.constraints)
        costo, scala = espressione_costo(w, prezzi())
        indice = w.m.add(costo <= floor(limite * scala)).index
        w.budget = VincoloBudget(fascia, cal, limite, costo, scala, prima_esclusione, indice)


def annota_modello(out, w):
    if hasattr(w, 'budget'):
        b = w.budget
        annota(out, b.fascia, b.calendario, b.limite, prezzi(), w.profilo)


def esito_budget(request, inizio, limite, minimo, status, *, limite_capacita=None):
    from .servizio_ab import vuoto

    cifra = (Decimal(ceil(minimo * 100)) / 100 if limite_capacita is not None
             else Decimal(minimo.numerator) / Decimal(minimo.denominator))
    intero, _, decimali = format(cifra, 'f').partition('.')
    decimali = decimali.rstrip('0').ljust(2, '0')
    frase = (f'Con il budget indicato non riusciamo a preparare una settimana che rispetti le tue esigenze. '
             f'Abbiamo trovato un piano da {intero},{decimali} € a settimana.')
    out = vuoto(request, 'INFEASIBLE', [], 0, (time.monotonic() - inizio) * 1000, frase)
    out.update(stato_ricerca='impossibilita_dimostrata', ricerca_esaurita=True)
    out['motivo'].update(
        codice='BUDGET_TROPPO_BASSO', chiusura='impossibilita_dimostrata',
        frase=frase, frase_en=(
            'We could not plan a week that meets your needs within this budget. '
            f'We found a plan that costs €{intero}.{decimali} per week.'),
        spiegazione=[frase], limite_eur=float(limite), costo_minimo_eur=float(minimo),
        minimo_dimostrato=status == cp_model.OPTIMAL,
    )
    if limite_capacita is not None:
        out['motivo']['costo_minimo_necessario_eur'] = float(limite_capacita)
    return out


def _risolvi(w, modello, request, inizio, scadenza):
    from .ab import scelte_risolte
    from .due_fasi_calcio import _rispetta_ar_calcio
    from .servizio_ab import duplicati_colazioni, verifica_e_formatta

    vista = copy.copy(w)
    vista.m = modello
    while (residuo := scadenza - time.monotonic()) > .55:
        solver = nuovo_solver(scadenza - .35)
        solver.parameters.num_workers = w.num_workers_ricerca
        solver.parameters.random_seed = w.seme % 2147483648
        solver.parameters.max_time_in_seconds = residuo - .55
        status = solver.solve(modello)
        if status == cp_model.MODEL_INVALID:
            raise ValueError(solver.solution_info())
        if status not in FATTIBILE:
            return status, None, solver
        scelte = scelte_risolte(w, solver)
        if duplicati_colazioni(vista, scelte):
            continue
        try:
            out = verifica_e_formatta(request, w, inizio, [], scelte, solver, status)
        except ValueError:
            return cp_model.UNKNOWN, None, solver
        if not _rispetta_ar_calcio(out, w.catalogo, w.profilo):
            return cp_model.UNKNOWN, None, solver
        return status, out, solver
    return cp_model.UNKNOWN, None, None


def _disattiva_vincoli(modello, indici):
    for i in indici:
        vincolo = modello.proto.constraints[i]
        vincolo.clear_linear()
        vincolo.clear_bool_or()
        vincolo.bool_and.literals.extend(())


def concludi(w, request, inizio, scadenza, stato_tetto, *, limite_capacita=None):
    """Controprova e costo minimo dopo una ricerca con tetto senza piano."""
    from .due_fasi_calcio import _senza_piano
    from .servizio_ab import completa_piano

    b = w.budget
    inizio_minimo = time.monotonic()
    senza_tetto = w.m.clone()
    senza_tetto.clear_hints()
    _disattiva_vincoli(senza_tetto, (b.indice_tetto,))
    senza_tetto.minimize(b.costo)
    esclusioni = range(b.prima_esclusione, b.indice_tetto)
    riserva = min(5.0, max(0., (scadenza - inizio_minimo) / 4)) if esclusioni else 0
    stato_min, candidato, solver = _risolvi(w, senza_tetto, request, inizio, scadenza - riserva)
    prova = {'stato_con_tetto': stato_tetto, 'stato_minimo': stato_min.name,
             'minimizzazione_ms': (time.monotonic() - inizio_minimo) * 1000}
    out = None
    if candidato is not None:
        valore = solver.value(b.costo)
        costo = Fraction(valore, b.scala)
        limite_solver = getattr(getattr(solver, 'response_proto', None), 'inner_objective_lower_bound', None)
        if limite_solver is None and isinstance(solver.best_objective_bound, int):
            limite_solver = solver.best_objective_bound
        try:
            _verifica_costo(candidato, costo, prezzi(), atteso=costo)
            prova['costo_trovato_eur'] = float(costo)
            if valore <= b.tetto:
                out = completa_piano(request, w, inizio, scadenza, candidato, solver)
            elif (stato_tetto == 'INFEASIBLE' or stato_min == cp_model.OPTIMAL
                  or limite_solver is not None and limite_solver > b.tetto
                  or limite_capacita is not None and limite_capacita > b.limite):
                out = esito_budget(request, inizio, b.limite, costo, stato_min, limite_capacita=limite_capacita)
                prova['stato_con_tetto'] = 'INFEASIBLE'
        except RicontrolloBudget:
            prova['ricontrollo_costo'] = 'non_superato'
    if stato_min == cp_model.INFEASIBLE:
        prova['stato_con_tetto'] = 'INFEASIBLE'
    if candidato is None:
        if esclusioni:
            _disattiva_vincoli(senza_tetto, esclusioni)
            senza_tetto.clear_objective()
            stato_libero, piano_libero, solver_libero = _risolvi(w, senza_tetto, request, inizio, scadenza)
            prova['stato_senza_budget'] = stato_libero.name
            if piano_libero is not None:
                _, scoperti = costo_piano(piano_libero, prezzi())
                prova['ingredienti_senza_prezzo'] = sorted(scoperti)
                if not scoperti:
                    valore = solver_libero.value(b.costo)
                    costo = Fraction(valore, b.scala)
                    try:
                        _verifica_costo(piano_libero, costo, prezzi(), atteso=costo)
                        if valore <= b.tetto and prova['stato_con_tetto'] != 'INFEASIBLE':
                            out = completa_piano(request, w, inizio, scadenza, piano_libero, solver_libero)
                        elif valore > b.tetto and (prova['stato_con_tetto'] == 'INFEASIBLE'
                                                   or limite_capacita is not None and limite_capacita > b.limite):
                            out = esito_budget(request, inizio, b.limite, costo, cp_model.FEASIBLE,
                                               limite_capacita=limite_capacita)
                    except RicontrolloBudget:
                        prova['ricontrollo_costo'] = 'non_superato'
        else:
            prova['stato_senza_budget'] = stato_min.name
    if out is None:
        stato = 'INFEASIBLE' if prova.get('stato_senza_budget') == 'INFEASIBLE' else 'UNKNOWN'
        out = _senza_piano(request, inizio, stato)
        if prova.get('ingredienti_senza_prezzo') and prova['stato_con_tetto'] == 'INFEASIBLE':
            out['motivo'].update(
                chiusura='costo_non_verificabile',
                spiegazione=['Il piano trovato senza il tetto contiene ingredienti senza prezzo verificabile.'],
            )
        elif prova.get('ricontrollo_costo') == 'non_superato':
            out['motivo'].update(
                chiusura='ricontrollo_costo_non_superato',
                spiegazione=['Il costo del candidato non ha superato il ricontrollo.'],
            )
    out['diagnostica']['budget_controprova'] = prova
    return out


def _verifica_costo(out, limite, listino, *, atteso=None):
    totale, scoperti = costo_piano(out, listino)
    if scoperti or totale > limite or atteso is not None and totale != atteso:
        raise RicontrolloBudget('Ricontrollo del budget non superato.')
    return totale


def annota(out, fascia, cal, limite, listino, profilo=None):
    totale = _verifica_costo(out, limite, listino)
    out.update(budget_fascia=fascia, budget_limite_euro_settimana=float(limite),
               costo_piano_euro_settimana=float(totale))
    out['budget'] = {'fascia': fascia, 'quota_calorie': float(cal.D / 7),
                     'limite_eur': out['budget_limite_euro_settimana'],
                     'costo_eur': out['costo_piano_euro_settimana']}
    dieta = fascia and dieta_costosa(profilo or {})
    if dieta in fasce_diete():
        out['budget']['nota'], out['budget']['nota_en'] = NOTE_DIETE[dieta]
