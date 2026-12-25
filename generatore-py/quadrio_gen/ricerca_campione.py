"""Ricerca sul modello intero con meno piatti accesi.

Ogni piatto si può usare solo in alcuni giorni estratti a sorte. I vincoli restano tutti: cambia solo la grandezza
della ricerca, quindi un piano trovato è valido anche per il modello intero. Un campione impossibile non prova nulla;
la prova vale solo quando tutti i piatti sono accesi. Ogni tentativo usa un solo thread e un limite deterministico:
a parità di seme il risultato non cambia.
"""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import random
import time

from ortools.sat.python import cp_model

from . import obiettivo, regole as R

# Giorni accesi per piatto: (primi e secondi, contorni/colazioni/spuntini, componenti sfusi). 7 = sempre.
DENSITA = ((2, 3, 4), (2, 3, 4), (3, 4, 4), (2, 3, 4), (4, 5, 6), (3, 4, 4), (7, 7, 7), (4, 5, 6))
SENZA_SCELTE_SCOMODE = 4  # nei primi tentativi niente non graditi, recenti o rifiutati
# Se senza non graditi non si riesce, prima si prova con pochi e solo dopo senza contarli.
POCHI_NON_GRADITI, TENTATIVI_CON_POCHI = 4, 8
MODELLO_PICCOLO = 700     # sotto questo numero di voci si accende tutto
LIMITE_DETERMINISTICO = 12.0
# Chi ha molte esclusioni ha pochi piatti: dopo tre campioni falliti si cerca a lungo sul modello intero.
MODELLO_MEDIO = 2000
TENTATIVO_INTERO, LIMITE_INTERO = 3, 70.0
FATTIBILE = (cp_model.OPTIMAL, cp_model.FEASIBLE)


def _scomodi(w):
    recenti = set(w.profilo.get('principali_recenti', [])) | {r for r, p in w.storico_pesi.items() if p < 0}
    return {v.ricetta.riga['id'] for v in w.voci
            if v.ricetta.riga['id'] in recenti or w.gruppi_quote[v.ricetta.riga['id']] in w.gruppi_non_graditi
            or any(i['food_id'] in w.sgraditi and i['grams'] > 0 for i in v.ricetta.ingredienti)}


def _fissi(w):
    return {i for i, valore in w.hint_blocchi.items() if valore}


def solo_pronti(w):
    """Giorni in cui non si cucina e non c'è ancora un avanzo valido: lì si mangiano solo piatti pronti, e sono pochi."""
    return {g for g in range(1, 8) if g not in w.cucina and not w.cucina & set(range(max(1, g - R.AVANZO_GIORNI), g))}


def giorni_accesi(w, densita, caso):
    """Giorni in cui ogni piatto è acceso. Gli avanzi seguono i giorni in cui lo si è potuto cucinare."""
    cucina, sempre = sorted(w.cucina), solo_pronti(w)
    accesi = {}
    for rid, ricetta in {v.ricetta.riga['id']: v.ricetta for v in w.voci}.items():
        riga = ricetta.riga
        quanti = densita[2 if riga.get('_ab_componente') else 0 if riga['meal_slot'] in ('primo', 'secondo') else 1]
        possibili = list(range(1, 8)) if ricetta.pronto else cucina
        scelti = set(caso.sample(possibili, min(quanti, len(possibili))))
        if ricetta.pronto:
            scelti |= sempre
        else:
            scelti |= {g for g in range(1, 8) if g not in w.cucina
                       and scelti & set(range(max(1, g - R.AVANZO_GIORNI), g))}
        accesi[rid] = scelti
    return accesi


def _campione(base, w, densita, caso, esclusi, fissi):
    modello = base.clone()
    accesi = giorni_accesi(w, densita, caso)
    for v in w.voci:
        rid = v.ricetta.riga['id']
        if v.scelta.index in fissi or rid not in esclusi and v.giorno in accesi[rid]:
            continue
        for x in (v.scelta, v.fattore, *v.oli.values()):
            dominio = modello.proto.variables[x.index].domain
            dominio.clear()
            dominio.extend([0, 0])
    return modello


def cerca(w, seme, scadenza, thread, accetta, massimo_tentativi=None):
    """Restituisce (esito, stato, traccia). `accetta` ricontrolla un punto e rende il piano, oppure None."""
    base = w.m.clone()
    obiettivo.togli(w, base)
    base.clear_hints()
    scomodi, fissi = _scomodi(w), _fissi(w)
    # Solo dove i non graditi sono ammessi. I piatti bloccati dalla persona non contano.
    sgraditi = [] if w.sgraditi_esclusi else [
        v.scelta for v in w.voci if v.scelta.index not in fissi
        and any(i['food_id'] in w.sgraditi and i['grams'] > 0 for i in v.ricetta.ingredienti)]
    tentativo_intero = SENZA_SCELTE_SCOMODE + 1 if sgraditi else TENTATIVO_INTERO
    piccolo = len(w.voci) < MODELLO_PICCOLO
    medio = not piccolo and len(w.voci) < MODELLO_MEDIO and massimo_tentativi is None
    traccia, coda, solver_attivi = [], deque(), []

    def risolvi(k):
        inizio = time.monotonic()
        if scadenza - inizio <= 0:
            return None, None, None, 0
        intero = medio and k == tentativo_intero
        densita = (7, 7, 7) if piccolo or intero else DENSITA[k % len(DENSITA)]
        esclusi = scomodi if k < SENZA_SCELTE_SCOMODE and not intero else set()
        modello = _campione(base, w, densita, random.Random(f'{seme}/{k}'), esclusi, fissi)
        if sgraditi and SENZA_SCELTE_SCOMODE <= k < TENTATIVI_CON_POCHI and not intero:
            modello.add(sum(sgraditi) <= POCHI_NON_GRADITI)
            contati = True
        else:
            contati = False
        solver = cp_model.CpSolver()
        p = solver.parameters
        p.num_workers = 1
        p.random_seed = (seme + 7919 * k) % 2147483648
        p.cp_model_probing_level = 0
        p.symmetry_level = 0
        p.max_deterministic_time = LIMITE_INTERO if intero else LIMITE_DETERMINISTICO * (1 + k // len(DENSITA))
        if intero:
            p.linearization_level = 2
        p.max_time_in_seconds = max(.01, scadenza - time.monotonic())
        solver_attivi.append(solver)
        return solver, solver.solve(modello), densita == (7, 7, 7) and not esclusi and not contati, time.monotonic() - inizio

    with ThreadPoolExecutor(thread) as squadra:
        k = 0
        try:
            while time.monotonic() < scadenza:
                while len(coda) < thread and (massimo_tentativi is None or k < massimo_tentativi):
                    coda.append((k, squadra.submit(risolvi, k)))
                    k += 1
                # Si guarda sempre il tentativo più vecchio: così vince sempre lo stesso.
                if not coda:
                    break
                numero, futuro = coda.popleft()
                solver, stato, completo, durata = futuro.result()
                if solver is None:
                    break
                riga = {'tentativo': numero, 'stato': solver.status_name(stato), 'secondi': round(durata, 2),
                        'deterministico': round(solver.deterministic_time, 2)}
                traccia.append(riga)
                if stato in FATTIBILE:
                    out = accetta((solver, stato))
                    if out is not None:
                        return out, 'piano', traccia
                    riga['ricontrollo'] = 'non superato'
                elif stato == cp_model.INFEASIBLE and completo:
                    return None, 'INFEASIBLE', traccia
        finally:
            for _, futuro in coda:
                futuro.cancel()
            for solver in solver_attivi:
                solver.stop_search()
    return None, 'UNKNOWN', traccia
