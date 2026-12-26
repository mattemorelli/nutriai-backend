"""Ricerca A-B in due fasi, con gradini di concessioni in parallelo.

QUADRIO_SUGGERIMENTO_LINEARE=1 abilita il rilassamento sperimentale dalla CLI.
"""

import copy
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from contextlib import ExitStack
from fractions import Fraction
import json
from itertools import combinations
import os
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

_INIZIO_CLI = time.monotonic() if __name__ == '__main__' else None

from ortools.sat.python import cp_model

from . import ab, budget_ab, capacita_ab, cena_breve, colazione_corta, ricerca_campione, ricerca_riparazione, servizio_ab, solve_scadenza
from .calcio import togli_vincolo
from .calendario import FLAG_QUOTA_MINIMA, FLAG_SPUNTINI_PASTI_SCELTI, da_profilo, normalizza
from .catalogo import Catalogo, carica
from .punto_verificato_ab import verifica as completa_scelte
from .ripara_punto_ab import cerca as ripara_punto
from .solve_scadenza import ENV_LOG_TEMPI, PREFISSO_PROVA_NON_VALIDA, entro, registra_tempo, tempo_gradino
from .varieta_colazioni import aggiungi as aggiungi_varieta_colazioni

CALCIO = 'calcium_mg_100g'
TOT_S = 60.0
MARGINE_COORDINATORE_S = 2.5
# Salta le ricerche che non hanno mai dato un piano (riparazione del punto, ricerca senza suggerimento, ricerca
# con suggerimento incompleto): restano proiezione e verifiche. QUADRIO_SALTA_RICERCHE_LUNGHE=0 lo spegne.
SALTA_RICERCHE_LUNGHE = os.environ.get('QUADRIO_SALTA_RICERCHE_LUNGHE', '1') != '0'  # letto all'import: blocca_rete() svuota l'ambiente
NON_FATTIBILE = object()
FASE1_S = (6.0, 1.5)  # finestre lunghe a 6 s: con più di 5 s residui si apre il ramo della proiezione (decisione D1, 20/11/2026)
FASE2_S = 5.0
INTEGRALE_INIZIALE_S = 28.0
PROVA_QUOTA_MINIMA_S = 30.0  # il massimo di una singola ricerca CP-SAT (solve_scadenza.MAX_SOLVE_S)
SOGLIA_INTEGRALE_INIZIALE_KCAL = 1800
RILASSAMENTO_S = 8.0
MINIMO_TENTATIVO_S = 4.0
MINIMO_ULTIMO_SOLVE_S = 0.75
RICERCA_A_CAMPIONE = True  # spenta solo nei test della vecchia ricerca in due fasi
TENTATIVI_GRADINI_STRETTI = 6


def _tentativi(step, ultimo, da_riparare, thread):
    """Quanti campioni prova un gradino; None = fino alla fine del tempo.

    Se l'ultimo gradino deve riparare, gli altri fanno un giro solo: per BR-A17 tenevano 8 processori su 10
    per 40-57 secondi senza mai trovare un piano, e la riparazione finiva a pochi grammi dalla fine.
    """
    if da_riparare and not ultimo:
        return thread
    return TENTATIVI_GRADINI_STRETTI if step < ab.PASSO_C else None

MINIMO_FASE2_S = 1.0
RISERVA_USCITA_S = 0.35
RISERVA_FASE_S = 0.15
TEMPO_PRECONTROLLO_PASTI_SCELTI_S = 1.0
MARGINE_CAPACITA_PASTI_SCELTI = 1.18
TEMPO_CON_QUOTA_CENTRALE_S = 36.0  # il resto dei 60 s va alla quota minima
PASTI_SINGOLI_CON_PRECONTROLLO_ESTESO = ('solo_pranzo', 'solo_cena')
SEME_PROVA_PRANZO_CENA = 202
FINESTRE_INTEGRALE_PRANZO_CENA_S = (29, 26)
RISERVA_CONTROPROVA_BUDGET_S = 20.0
RICERCA_ORDINARIA_BUDGET_S = 9.0
RICERCA_VICINO_AL_PIANO_S = 3.0
# La ricerca libera trova un piano quasi sempre, poi bastano pochi secondi per abbassarne la spesa: ha quasi tutto
# il tempo. Solo il gradino C passa presto alla ricerca con il tetto nel modello, che riesce in casi diversi.
RISERVA_DOPO_LIBERA_S = 14.0
DISCESA_COSTO_S = 12.0
PASSO_DISCESA_S = 2.5
MINIMA_CONTROPROVA_DOPO_ORDINARIA_S = 12.0
GRADINI_PARALLELI = ((0, 4), (2, 3), (ab.PASSO_C, 3))
GRADINI_CON_D = ((0, 3), (2, 2), (ab.PASSO_C, 3), (ab.ULTIMO_PASSO, 2))
WORKER_TOTALI = 10
THREAD_PER_SOLVE_MAX = 3  # con al massimo 3 gradini restano core liberi; con 4 gradini si resta a 2 thread


def thread_per_solve(numero_gradini):
    """Thread di ogni solve CP-SAT: 3 con al massimo 3 gradini (9 core su 10), altrimenti 2 (8 core con 4 gradini)."""
    return THREAD_PER_SOLVE_MAX if numero_gradini <= 3 else solve_scadenza.THREAD_CP_SAT
# Ordine di partenza dei gradini.
# 'tutti_insieme' (default): tutti i gradini subito.
# 'AB_prima' (F1, prova F): A e B subito, C (e D) a 25 s solo se né A né B hanno
#   un piano. Adozione sospesa, vedi la nota del 19/11/2026.
# 'A_solo': A da solo con 4 worker, gli altri a 20 s solo se A non ha un piano.
# 'B_prima': B (e, se presente, l'ultimo gradino) subito, poi dopo 8 s anche gli altri gradini.
SCHEMI_GRADINI = ('tutti_insieme', 'AB_prima', 'A_solo', 'B_prima')
SCHEMA_GRADINI_DEFAULT = 'tutti_insieme'
PARTENZA_AB_PRIMA_S = 25.0
PARTENZA_A_SOLO_S = 20.0
PARTENZA_B_PRIMA_S = 8.0
WORKER_A_SOLO = 4


def _scala_worker(gradini, totale):
    """Riparte i worker su un totale diverso, in proporzione; A tiene il resto."""
    if totale == WORKER_TOTALI:
        return tuple(gradini)
    altri = [(step, max(1, w * totale // WORKER_TOTALI)) for step, w in gradini[1:]]
    a = totale - sum(w for _, w in altri)
    if a < 1 or any(w >= a for _, w in altri):
        raise ValueError(f'worker_totali={totale} non lascia ad A più worker degli altri gradini')
    return ((gradini[0][0], a), *altri)


def gradini_e_partenze(kcal, schema=SCHEMA_GRADINI_DEFAULT, worker_totali=WORKER_TOTALI):
    """Gradini con i loro worker e gruppi di partenza (secondi, gradini, gradini da controllare)."""
    if schema not in SCHEMI_GRADINI:
        raise ValueError(f'schema_gradini deve essere uno di {SCHEMI_GRADINI}')
    if isinstance(worker_totali, bool) or not isinstance(worker_totali, int) or worker_totali < 1:
        raise ValueError('worker_totali deve essere un intero positivo')
    base = GRADINI_CON_D if kcal >= ab.SOGLIA_ALTA else GRADINI_PARALLELI
    if schema == 'A_solo':
        a = WORKER_A_SOLO * worker_totali // WORKER_TOTALI
        resto = (worker_totali - a) // (len(base) - 1)
        if resto < 1 or resto >= a:
            raise ValueError(f'worker_totali={worker_totali} non lascia ad A più worker degli altri gradini')
        gradini = ((base[0][0], a), *((step, resto) for step, _ in base[1:]))
        return gradini, ((0.0, gradini[:1], ()), (PARTENZA_A_SOLO_S, gradini[1:], (gradini[0][0],)))
    gradini = _scala_worker(base, worker_totali)
    if schema == 'AB_prima':
        primi = tuple(g for g in gradini if g[0] in (0, 2))
        return gradini, ((0.0, primi, ()),
                         (PARTENZA_AB_PRIMA_S, tuple(g for g in gradini if g not in primi), tuple(s for s, _ in primi)))
    if schema == 'B_prima':
        # B e, per le calorie alte, anche l'ultimo gradino (AB_7) partono subito; gli altri a 8 s.
        subito = (2, ab.ULTIMO_PASSO)
        primi = tuple(g for g in gradini if g[0] in subito)
        altri = tuple(g for g in gradini if g[0] not in subito)
        return gradini, ((0.0, primi, ()), (PARTENZA_B_PRIMA_S, altri, ()))
    return gradini, ((0.0, gradini, ()),)


def _deriva_seme(seme, k):
    """Seme del tentativo k nella diagnosi (run_2fr.py)."""
    return seme if k == 0 else (seme * 2654435761 + k * 40503) % (2 ** 32)


def _clona_senza_ar_calcio(w):
    fase1 = copy.copy(w)
    fase1.m = w.m.clone()
    togli_vincolo(fase1.m, w)
    # La proiezione legge questi indici. Il clone di OR-Tools copia solo il proto.
    fase1.m.booleani = w.m.booleani
    fase1.m.vincoli_booleani = w.m.vincoli_booleani
    return fase1


def _fase1(w, seme, scadenza, salta=False):
    fase1 = _clona_senza_ar_calcio(w)
    fase1.seme = seme
    days, _, solver = fase1.risolvi_ab(scadenza, **({'salta_ricerche': True} if salta else {}))
    if days is not None:
        return dict(enumerate(solver.response_proto.solution))
    hint = fase1.m.proto.solution_hint
    return dict(zip(hint.vars, hint.values))


def _prepara_hint_integrale(w, hint, scadenza, salta=False):
    w.riparazione_ab = None
    if salta and len(hint or ()) != len(w.m.proto.variables):
        # Interruttore: il modello integrale parte solo da un punto completo.
        if hint and w.vincolo_ar_calcio is not None and len(hint) < len(w.m.proto.variables):
            scelte = {v.scelta.index: hint[v.scelta.index] for v in w.voci if v.scelta.index in hint}
            completo, w.riparazione_ab = completa_scelte(w, scelte, scadenza - 1.0)
            if completo is not None:
                solver, _ = completo
                return dict(enumerate(solver.response_proto.solution)), completo
        return None, NON_FATTIBILE
    if not hint or w.vincolo_ar_calcio is None:
        return hint, None
    calcio = w.m.proto.constraints[w.vincolo_ar_calcio].linear
    if len(hint) == len(w.m.proto.variables) and all(i in hint for i in calcio.vars):
        quantita = sum(hint[i] * c for i, c in zip(calcio.vars, calcio.coeffs))
        if quantita >= calcio.domain[0]:
            return hint, None
    # Prima prova a cambiare le quantità a parità di piatti. I solutori
    # ausiliari lavorano su copie del modello integrale.
    scadenza_hint = scadenza - 1.0
    scelte = {v.scelta.index: hint[v.scelta.index] for v in w.voci if v.scelta.index in hint}
    completo, w.riparazione_ab = completa_scelte(w, scelte, scadenza_hint)
    if completo is None and salta:
        return None, NON_FATTIBILE
    if completo is None:
        completo, w.riparazione_ab = ripara_punto(w, hint, scadenza_hint)
    if completo is not None:
        solver, _ = completo
        return dict(enumerate(solver.response_proto.solution)), completo
    # Se il punto resta incompleto o inammissibile, usa solo le voci del menu.
    return {
        var.index: hint[var.index]
        for v in w.voci
        for var in (v.scelta, v.fattore, *v.oli.values())
        if var.index in hint
    }, None


def _rispetta_ar_calcio(out, cat, profilo):
    calcio = sum(
        Fraction(str(i['grammi'])) * Fraction(str(cat.foods[i['food_id']].get(CALCIO) or 0)) / 100
        for giorno in out['giorni']
        for pasto in giorno['pasti']
        for piatto in pasto['piatti']
        for i in piatto['ingredienti']
    )
    giorni = da_profilo(profilo).D if 'calendario' in profilo else len(out['giorni'])
    return calcio >= giorni * ab.target_micro(profilo)[CALCIO]


def _recupera_punto(request, w, t0, scadenza, punto):
    solver, status = punto
    days = ab.scelte_risolte(w, solver)
    if servizio_ab.duplicati_colazioni(w, days, aggiungi_tagli=False):
        return None
    try:
        out = servizio_ab.verifica_e_formatta(request, w, t0, [], days, solver, status)
    except ValueError:
        return None
    if not _rispetta_ar_calcio(out, w.catalogo, w.profilo):
        return None
    out['diagnostica']['punto_integrale_recuperato'] = True
    try:
        finale = servizio_ab.completa_piano(request, w, t0, scadenza, out, solver)
    except budget_ab.RicontrolloBudget:
        return None
    return finale if _rispetta_ar_calcio(finale, w.catalogo, w.profilo) else None


def _diagnostica(out, t0, tentativi, tempi):
    out['tempo_ms'] = (time.monotonic() - t0) * 1000
    out['diagnostica']['due_fasi_tentativi'] = tentativi
    out['diagnostica']['due_fasi_tempi'] = tempi
    return out


def _senza_piano(request, inizio, status):
    chiusura, spiegazione = {
        'IMPOSSIBILE_CAPACITA': ('impossibile_capacita', 'Il limite superiore delle calorie disponibili è sotto il minimo richiesto.'),
        'INFEASIBLE': ('impossibilita_dimostrata', 'CP-SAT ha dimostrato che il modello integrale non ammette piani.'),
        'UNKNOWN': ('tempo_esaurito', 'La ricerca è terminata senza trovare un piano nel tempo disponibile.'),
        'INTERROTTO': ('processo_interrotto', 'Almeno un processo di ricerca è stato interrotto prima di concludere.'),
    }[status]
    # Il giudice distingue le prove CP-SAT da un limite aritmetico.
    out = servizio_ab.vuoto(request, status, [], 0, (time.monotonic() - inizio) * 1000, spiegazione)
    # Il formato del giudice riserva la dichiarazione formale ai nuclei minimi.
    out['motivo'].update(chiusura=chiusura, spiegazione=[spiegazione])
    return out


def _esito_finale_budget(request, inizio, esiti, stati, *, capacita=None, due_calendari=False):
    prove = [(out['diagnostica'].get('budget_controprova', {}), out['motivo'])
             if out is not None else ({}, {}) for out in esiti]
    if all(stato == 'IMPOSSIBILE_CAPACITA' or prova.get('stato_senza_budget') == 'INFEASIBLE'
           for (prova, _), stato in zip(prove, stati)):
        stato = 'IMPOSSIBILE_CAPACITA' if all(s == 'IMPOSSIBILE_CAPACITA' for s in stati) else 'INFEASIBLE'
        return _senza_piano(request, inizio, stato)

    if capacita is not None or all(stato == 'IMPOSSIBILE_CAPACITA' or prova.get('stato_con_tetto') == 'INFEASIBLE'
           or motivo.get('codice') == 'BUDGET_TROPPO_BASSO'
           for (prova, motivo), stato in zip(prove, stati)):
        candidati = [out for out in esiti if out is not None
                     and out['motivo']['codice'] == 'BUDGET_TROPPO_BASSO']
        if candidati:
            out = min(candidati, key=lambda candidato: candidato['motivo']['costo_minimo_eur'])
            if capacita is not None:
                out['motivo']['costo_minimo_necessario_eur'] = float(Fraction(capacita))
            out['motivo']['minimo_dimostrato'] = not due_calendari and all(
                stato == 'IMPOSSIBILE_CAPACITA' or prova.get('stato_minimo') == 'INFEASIBLE'
                or motivo.get('codice') == 'BUDGET_TROPPO_BASSO' and motivo['minimo_dimostrato']
                for (prova, motivo), stato in zip(prove, stati))
            return out

    if 'INTERROTTO' in stati:
        return _senza_piano(request, inizio, 'INTERROTTO')
    specifico = next((out for out in esiti if out is not None
                      and out['motivo'].get('chiusura') in (
                          'costo_non_verificabile', 'ricontrollo_costo_non_superato')), None)
    return specifico or _senza_piano(request, inizio, 'UNKNOWN')


def _cerca_gradino(request, cat0, t0, deadline, step, workers, variante='', *, lineare=False, salta_lunghe=False,
                   riserva_controprova=RISERVA_CONTROPROVA_BUDGET_S, limite_capacita=None):
    cat, profilo, componenti = servizio_ab.prepara_richiesta(request, cat0)
    fine_ricerca = deadline - RISERVA_USCITA_S
    fine_controprova = fine_ricerca
    seme = request['seme']
    tentativi = []
    status = 'UNKNOWN'
    ricerca_lunga = variante == 'X' or variante == 'Y' and step in (ab.PASSO_C, ab.ULTIMO_PASSO)
    hint_migliore, punto_migliore = {}, None
    qualita_migliore = (-1, 0)
    tempi = {'costruzione_ms': 0, 'fase1_ms': 0, 'fase2_ms': 0, 'per_tentativo': []}
    with ab.contesto(profilo, step, componenti):
        inizio_capacita = time.monotonic()
        capacita = capacita_ab.limite(cat, profilo)
        capacita['tempo_ms'] = (time.monotonic() - inizio_capacita) * 1000
        tempi['capacita'] = capacita
        if capacita['impossibile']:
            out = _senza_piano(request, t0, 'IMPOSSIBILE_CAPACITA')
            out['motivo']['capacita'] = capacita
            return _diagnostica(out, t0, tentativi, tempi)
        costruzione = time.monotonic()
        tempo_gradino('costruzione_inizio')
        w = ab.ModelloAB(cat, profilo, seme, request['protein_g_min'], False, step)
        w.num_workers_ricerca = workers
        tempi['costruzione_ms'] = (time.monotonic() - costruzione) * 1000
        tempo_gradino('costruzione_fine')
        budget_attivo = budget_ab.richiesta(profilo) is not None
        if budget_attivo:
            budget_ab.applica(w)
            fine_ricerca -= riserva_controprova

        def chiudi(stato):
            opzioni_budget = {} if limite_capacita is None else {'limite_capacita': limite_capacita}
            out = (budget_ab.concludi(w, request, t0, fine_controprova, stato, **opzioni_budget)
                   if budget_attivo else _senza_piano(request, t0, stato))
            return _diagnostica(out, t0, tentativi, tempi)

        hint_lineare = None
        if lineare:
            from .rilassamento_lineare_ab import prepara
            scadenza_lp = min(time.monotonic() + RILASSAMENTO_S, fine_ricerca - MINIMO_TENTATIVO_S)
            if time.monotonic() < scadenza_lp:
                hint_lineare, prova_lp = prepara(w, scadenza_lp)
                tempi['rilassamento_lineare'] = prova_lp
                if prova_lp['certificato'] is not None:
                    if budget_attivo:
                        return chiudi('INFEASIBLE')
                    out = _senza_piano(request, t0, 'IMPOSSIBILE_CAPACITA')
                    out['motivo']['spiegazione'] = ['Il rilassamento lineare è impossibile con un certificato verificato.']
                    out['motivo']['capacita'] = prova_lp
                    return _diagnostica(out, t0, tentativi, tempi)

        if RICERCA_A_CAMPIONE and not variante and not lineare:
            inizio_campione = time.monotonic()
            tempo_gradino('campione_avvio')
            argomenti = (w, seme, fine_ricerca, solve_scadenza.thread_per_solve or solve_scadenza.THREAD_CP_SAT,
                         lambda punto: _recupera_punto(request, w, t0, fine_ricerca, punto))
            out = None
            ultimo, da_riparare = step == ab.ultimo_passo(profilo), not budget_attivo and ricerca_riparazione.serve(w)
            if ultimo and da_riparare:
                out, status, tempi['riparazione'] = ricerca_riparazione.cerca(*argomenti)
            if out is None:
                # I gradini senza concessioni si arrendono prima: se no la persona aspetta sempre tutti i 60 secondi.
                out, status, tempi['campione'] = ricerca_campione.cerca(
                    *argomenti, _tentativi(step, ultimo, da_riparare, argomenti[3]))
            tempi['integrale_iniziale'] = {'tempo_ms': (time.monotonic() - inizio_campione) * 1000, 'esito': status}
            tempo_gradino('campione_fine')
            return _diagnostica(out, t0, tentativi, tempi) if out is not None else chiudi(status)

        if not variante and not lineare and step in (0, ab.PASSO_C) and (profilo['kcal'] < SOGLIA_INTEGRALE_INIZIALE_KCAL or 'calendario' in profilo and da_profilo(profilo).parziale):
            inizio_integrale = time.monotonic()
            budget = min(INTEGRALE_INIZIALE_S, (fine_ricerca - inizio_integrale) / 2)
            # Con un pasto solo e la quota minima resta un'unica risposta possibile oltre al piano:
            # la prova sul gradino piu' largo. A meta' tempo spesso non finisce. Il piano lo cercano gli altri gradini.
            if (step == ab.PASSO_C and not budget_attivo and profilo.get(FLAG_QUOTA_MINIMA)
                    and da_profilo(profilo).scelta in PASTI_SINGOLI_CON_PRECONTROLLO_ESTESO):
                budget = min(PROVA_QUOTA_MINIMA_S, fine_ricerca - inizio_integrale)
            if budget >= MINIMO_TENTATIVO_S:
                tempo_gradino('integrale_iniziale_avvio')
                out = servizio_ab.esegui_modello(
                    request, w, t0, inizio_integrale + budget, [],
                    seme_solver=seme, hint_integrale={},
                )
                fine = time.monotonic()
                piano_valido = (out is not None and out['esito'] == 'piano' and fine < deadline
                                and _rispetta_ar_calcio(out, cat, profilo))
                esito_iniziale = ('INFEASIBLE' if out is None else
                                  'piano' if piano_valido else 'percorso_due_fasi')
                tempi['integrale_iniziale'] = {'tempo_ms': (fine - inizio_integrale) * 1000,
                                               'esito': esito_iniziale}
                tempo_gradino('integrale_iniziale_fine')
                if out is None:
                    return chiudi('INFEASIBLE')
                if piano_valido:
                    return _diagnostica(out, t0, tentativi, tempi)

        while fine_ricerca - (inizio1 := time.monotonic()) >= MINIMO_ULTIMO_SOLVE_S:
            k = len(tentativi)
            seme_solver = _deriva_seme(seme, k)
            lungo = ricerca_lunga and k == 2
            if lungo:
                inizio2, limite2 = inizio1, fine_ricerca
                hint, punto = hint_migliore, punto_migliore
                tempi['tentativo_integrale_lungo'] = True
            elif hint_lineare:
                inizio2, limite2 = inizio1, min(inizio1 + FASE2_S - RISERVA_FASE_S, fine_ricerca)
                hint, punto = hint_lineare, None
            else:
                limite1 = min(inizio1 + FASE1_S[k % len(FASE1_S)], fine_ricerca - MINIMO_FASE2_S) - RISERVA_FASE_S
                fase1_eseguita = fine_ricerca - inizio1 >= MINIMO_TENTATIVO_S
                # L'interruttore salta le ricerche solo se la fase 1 è partita davvero. Se è stata
                # evitata per mancanza di tempo, il comportamento resta quello di prima (solve col tempo rimasto).
                salta = salta_lunghe and not ricerca_lunga and fase1_eseguita
                hint = _fase1(w, seme_solver, limite1, **({'salta': True} if salta else {})) if fase1_eseguita else {}
                inizio2 = time.monotonic()
                limite2 = min(inizio2 + FASE2_S - RISERVA_FASE_S, fine_ricerca)
                hint, punto = _prepara_hint_integrale(w, hint, limite2, **({'salta': True} if salta else {}))
                if punto is NON_FATTIBILE:
                    fine = time.monotonic()
                    tempi['fase1_ms'] += (inizio2 - inizio1) * 1000
                    tempi['fase2_ms'] += (fine - inizio2) * 1000
                    tempi['per_tentativo'].append({'passo': step, 'fase1_ms': (inizio2 - inizio1) * 1000,
                                                  'fase2_ms': (fine - inizio2) * 1000, 'saltato': True})
                    tentativi.append((seme_solver, 'saltato', round(fine - inizio1, 2)))
                    continue
            out = servizio_ab.esegui_modello(
                request, w, t0, limite2, [], seme_solver=seme_solver, hint_integrale=hint,
            )
            esito = out.get('stato_ricerca', out['esito']) if out is not None else 'INFEASIBLE'
            if esito == 'piano' and not _rispetta_ar_calcio(out, cat, profilo):
                esito = 'AR_calcio'
            if esito not in ('piano', 'INFEASIBLE') and punto is not None:
                recuperato = _recupera_punto(request, w, t0, limite2, punto)
                if recuperato is not None:
                    out, esito = recuperato, 'piano'
            fine = time.monotonic()
            durata1 = (inizio2 - inizio1) * 1000
            durata2 = (fine - inizio2) * 1000
            tempi['fase1_ms'] += durata1
            tempi['fase2_ms'] += durata2
            tempi['per_tentativo'].append({'passo': step, 'fase1_ms': durata1, 'fase2_ms': durata2})
            tentativi.append((seme_solver, esito, round(fine - inizio1, 2)))
            if esito == 'piano' and fine < deadline:
                return _diagnostica(out, t0, tentativi, tempi)
            if esito == 'INFEASIBLE':
                status = 'INFEASIBLE'
                break
            if lungo:
                break
            if ricerca_lunga:
                # Preferisci un punto verificato sul modello integrale, poi l'hint più completo.
                qualita = (punto is not None, len(hint))
                if qualita >= qualita_migliore:
                    hint_migliore, punto_migliore = hint, punto
                    qualita_migliore = qualita

        return chiudi(status)


def _precontrollo_quota(request, cat0, step, scadenza, *, fine_breve=None):
    if cat0 is None:
        cat0 = carica(request['fotografia'], request['fotografia_sha256'])
    cat, profilo, componenti = servizio_ab.prepara_richiesta(request, cat0)
    cal = da_profilo(profilo)
    selezione = cal.scelta != 'tutti'

    def controlla(fine, *, ordinario=False):
        with ab.contesto(profilo, step, componenti):
            verifica = capacita_ab.limite(cat, profilo) if selezione else {'impossibile': False}
            if not verifica['impossibile']:
                if ordinario and fine_breve is not None:
                    minimo = verifica['minimo_media_kcal']
                    if not minimo or verifica['limite_media_kcal'] > MARGINE_CAPACITA_PASTI_SCELTI * minimo:
                        fine = min(fine, fine_breve)
                estesa = capacita_ab.estesa(cat, profilo, request['protein_g_min'], step, fine)
                if estesa['impossibile']:
                    verifica.update(estesa)
                verifica['prova_estesa'] = estesa
        return verifica

    # La prova sulla quota centrale lascia sempre tempo per quella sulla quota minima.
    fine_senza = min(scadenza, time.monotonic() + capacita_ab.TEMPO_QUOTA_CENTRALE_S) if selezione else scadenza
    senza = controlla(fine_senza, ordinario=True)
    if not selezione or not senza['impossibile']:
        return {'quota_minima': False, 'limite_quota_centrale': senza, 'limite_quota_minima': None}
    profilo[FLAG_QUOTA_MINIMA] = True
    con = controlla(scadenza)
    return {'quota_minima': not con['impossibile'],
            'limite_quota_centrale': senza, 'limite_quota_minima': con}


def _calorie_non_raggiungibili(request, inizio, verifica):
    limite = verifica['limite_quota_minima']
    frase = 'Con i pasti che hai scelto, anche riducendo la parte di giornata che coprono, non riusciamo a raggiungere le calorie minime.'
    frase_en = 'We cannot reach the minimum calorie target with your selected meals, even when they cover a smaller share of the day.'
    out = _senza_piano(request, inizio, 'IMPOSSIBILE_CAPACITA')
    out.update(stato_ricerca='impossibilita_dimostrata', ricerca_esaurita=True)
    out['motivo'].update(
        codice='CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI',
        frase=frase,
        frase_en=frase_en,
        spiegazione=[frase],
        criterio=limite['criterio'],
        giorno=limite['giorno'],
        kcal_massime_giorno=limite['limite_kcal'],
        kcal_massime_media_settimana=limite['limite_media_kcal'],
        kcal_minime_richieste=limite['minimo_kcal' if limite['criterio'] == 'giorno' else 'minimo_media_kcal'],
        quota_minima_provata=True,
    )
    out['diagnostica'].update(verifica)
    return out


def _avviso_colazione(request, cat0, inizio, deadline):
    """La sola colazione impossibile, spiegata coi numeri; None se il motivo non è dimostrato."""
    if (cat0 is None and 'fotografia' not in request or not colazione_corta.da_controllare(request)
            or deadline - time.monotonic() < colazione_corta.TEMPO_MINIMO_S):
        return None
    cat0 = cat0 if cat0 is not None else carica(request['fotografia'], request['fotografia_sha256'])
    return colazione_corta.avviso(request, cat0, inizio, min(deadline, time.monotonic() + colazione_corta.TEMPO_PROVA_S))


def _gradino_piu_largo_impossibile(risultati, passo):
    """La prova del modello integrale vale solo sul gradino con piu' concessioni."""
    out = risultati.get(passo, (None, None))[0]
    return bool(out) and out['esito'] != 'piano' and out['diagnostica'].get('due_fasi_tempi', {}).get(
        'integrale_iniziale', {}).get('esito') == 'INFEASIBLE'


def _impossibile_anche_senza_budget(risultati, passo):
    """Il gradino piu' largo ha dimostrato che con questa quota non c'e' un piano, nemmeno senza tetto di spesa."""
    out = risultati.get(passo, (None, None))[0]
    return bool(out) and out['diagnostica'].get('budget_controprova', {}).get('stato_senza_budget') == 'INFEASIBLE'


def _nessun_menu_compatibile(request, inizio, verifica=None, *, minima_provata=False):
    frase = 'Con i pasti e le regole che hai scelto non riusciamo a comporre un menu.'
    frase_en = 'We cannot put together a menu that meets your meal choices and requirements.'
    if minima_provata or verifica and verifica['limite_quota_minima'] is not None:
        frase = 'Con i pasti e le regole che hai scelto non riusciamo a comporre un menu, anche riducendo la parte di giornata che coprono.'
        frase_en = 'We cannot put together a menu that meets your meal choices and requirements, even when they cover a smaller share of the day.'
    out = _senza_piano(request, inizio, 'INFEASIBLE')
    out.update(stato_ricerca='impossibilita_dimostrata', ricerca_esaurita=True)
    out['motivo'].update(codice='VINCOLI_INCOMPATIBILI', codice_app='VINCOLI_INCOMPATIBILI',
                         frase=frase, frase_en=frase_en, spiegazione=[frase])
    if verifica is not None:
        out['diagnostica']['capacita'] = verifica
    return out


def _risolvi_pranzo_cena(request, cat0, inizio, fine, passo, minima, seme):
    avvio = time.monotonic()
    profilo = {**request['profilo'], FLAG_QUOTA_MINIMA: minima}
    cat, profilo, componenti = servizio_ab.prepara_richiesta({**request, 'profilo': profilo}, cat0)
    with ab.contesto(profilo, passo, componenti), entro(fine):
        w = ab.ModelloAB(cat, profilo, request['seme'], request['protein_g_min'], step=passo)
        if w.varieta_colazioni_metodo == 'tagli_validi':
            aggiungi_varieta_colazioni(w)
            w.varieta_colazioni_metodo = 'codice'
        costruzione = time.monotonic() - avvio
        solver = solve_scadenza.nuovo_solver(thread=6)
        parametri = solver.parameters
        parametri.num_workers = 6
        parametri.interleave_search = True
        parametri.share_binary_clauses = False
        parametri.random_seed = seme
        if not minima:
            parametri.randomize_search = True
            parametri.permute_variable_randomly = True
            parametri.linearization_level = 2
        with ab.sola_fattibilita(w.m):
            stato = solver.solve(w.m)
        if stato == cp_model.MODEL_INVALID:
            raise ValueError(w.m.validate() or solver.solution_info())
        esito = {'stato': stato.name, 'quota_minima': minima, 'gradino': passo,
                 'costruzione_ms': costruzione * 1000, 'solve_ms': solver.wall_time * 1000,
                 'seme_solver': seme, 'tempo_deterministico': solver.deterministic_time,
                 'arresto': solver.diagnostica_stop['arresto']}
        if stato in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            out = servizio_ab.verifica_e_formatta(
                request, w, inizio, [], ab.scelte_risolte(w, solver), solver, stato)
            if _rispetta_ar_calcio(out, cat, profilo):
                out = servizio_ab.completa_piano(request, w, inizio, fine, out, solver)
                if _rispetta_ar_calcio(out, cat, profilo):
                    esito['stato'] = 'PIANO'
                    return out, esito
            esito['stato'] = 'RICONTROLLO_NON_SUPERATO'
        return None, esito


def _integrale_pranzo_cena(request, cat0, inizio, deadline, passo):
    tentativi = []
    for minima, finestra in zip((False, True), FINESTRE_INTEGRALE_PRANZO_CENA_S):
        # La prova usa un ordine fisso. Quando resta da cercare un piano con
        # la quota minima, il seme richiesto può produrre un menu diverso.
        seme = SEME_PROVA_PRANZO_CENA
        if minima and tentativi[0]['stato'] != 'INFEASIBLE':
            seme = request['seme'] % 2147483648
        fine = min(deadline - RISERVA_USCITA_S, time.monotonic() + finestra)
        out, tentativo = _risolvi_pranzo_cena(request, cat0, inizio, fine, passo, minima, seme)
        tentativi.append(tentativo)
        if out is not None:
            return out, tentativi
    if all(t['stato'] == 'INFEASIBLE' for t in tentativi):
        return _nessun_menu_compatibile(request, inizio, minima_provata=True), tentativi
    return None, tentativi


def genera_due_fasi(request, cat0, inizio=None, **opzioni):
    """Ingresso del generatore: prepara i vincoli dell'utente (campo Other, nomi alternativi) e cerca il piano."""
    from . import limiti_input, sostenibili, testo_other
    inizio = time.monotonic() if inizio is None else inizio
    rifiuto = limiti_input.controlla(request)
    if rifiuto is not None:
        return rifiuto
    request, avviso_limite = limiti_input.limita_kcal(request)
    if avviso_limite is not None:
        out = genera_due_fasi(request, cat0, inizio=inizio, **opzioni)
        out['avvisi'] = [avviso_limite] + list(out.get('avvisi', []))
        return out
    riepilogo_sostenibili = None
    if sostenibili.attivi(request):
        catalogo = cat0 if cat0 is not None else carica(request['fotografia'], request['fotografia_sha256'])
        riepilogo_sostenibili = sostenibili.riepilogo(catalogo)
    profilo = request.get('profilo', {})
    serve = bool(testo_other._lista_testi(profilo.get('testo_other'))) or any(
        v.get('categoria') and not v.get('alimento') for v in profilo.get('vincoli', []))
    indice = None
    if serve:
        if cat0 is not None:
            indice = testo_other.Indice(cat0.fotografia['tabelle'])
        elif 'fotografia' in request and 'fotografia_sha256' in request:
            indice = testo_other.indice_da_fotografia(request['fotografia'], request['fotografia_sha256'])
    try:
        richiesta, avvisi, interpretazioni = testo_other.espandi_profilo(request, indice)
        if indice is not None:
            gia = {c for a in avvisi for c in a.get('categorie', [])}
            avvisi = avvisi + [a for a in testo_other.avvisi_vincoli_vuoti(richiesta.get('profilo', {}), indice) if a['categorie'][0] not in gia]
    except (ValueError, KeyError, OSError) as errore:
        raise ValueError(f'Vincoli del profilo non validi: {errore}') from errore
    blocchi_incompatibili = (riepilogo_sostenibili is not None and
                             sostenibili.blocchi_incompatibili(richiesta, riepilogo_sostenibili))
    if blocchi_incompatibili:
        out = _senza_piano(richiesta, inizio, 'INFEASIBLE')
        out.update(stato_ricerca='impossibilita_dimostrata', ricerca_esaurita=True)
        out['motivo']['chiusura'] = 'piatto_bloccato_non_sostenibile'
    else:
        out = _genera_due_fasi(richiesta, cat0, inizio, **opzioni)
    if testo_other._lista_testi(profilo.get('testo_other')):
        out['testo_other'] = {'interpretazioni': interpretazioni}
    if avvisi:
        out['avvisi'] = list(out.get('avvisi', [])) + avvisi
    _etichetta_vincoli_incompatibili(out, richiesta.get('profilo', {}))
    if riepilogo_sostenibili is not None:
        out['sostenibili'] = riepilogo_sostenibili
        if out['esito'] == 'impossibile' and out['motivo']['codice'] not in (
                'BUDGET_TROPPO_BASSO', 'CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI'):
            sostenibili.annota_mancanza(out, piatti_bloccati=blocchi_incompatibili)
    return out


def _scelte_assolute(profilo):
    return profilo.get('dieta', 'onnivoro') != 'onnivoro' or any(
        (v.get('categoria') or v.get('alimento')) and not (v.get('tipo') == 'non_gradito' and v.get('severita') == 'preferibile')
        for v in profilo.get('vincoli', []))


def _etichetta_vincoli_incompatibili(out, profilo):
    """Un'impossibilita' dimostrata con scelte alimentari assolute si presenta come VINCOLI_INCOMPATIBILI (campo aggiuntivo)."""
    motivo = out.get('motivo')
    if out.get('esito') != 'impossibile' or not motivo or not _scelte_assolute(profilo):
        return
    conflitto = (motivo.get('codice') == 'vincoli_in_conflitto' and motivo.get('minimo_dimostrato')
                 and 'scelte_utente' in motivo.get('gruppi', []))
    if conflitto or motivo.get('chiusura') == 'impossibile_capacita' and motivo.get('codice') == 'ricerca_non_conclusa':
        motivo.update(
            codice_app='VINCOLI_INCOMPATIBILI',
            frase='Con le tue esclusioni alimentari e le altre regole non riusciamo a preparare una settimana di pasti.',
            frase_en='With your food exclusions and the other rules we cannot plan a week of meals.')


def _genera_due_fasi(request, cat0, inizio=None, *, variante='', lineare=False, log_tempi=None,
                     schema_gradini=None, worker_totali=WORKER_TOTALI):
    inizio = time.monotonic() if inizio is None else inizio
    deadline = inizio + TOT_S - MARGINE_COORDINATORE_S
    profilo = request.get('profilo', {})
    if 'calendario' in profilo or FLAG_QUOTA_MINIMA in profilo or FLAG_SPUNTINI_PASTI_SCELTI in profilo:
        profilo = dict(normalizza(profilo))
        profilo.pop(FLAG_QUOTA_MINIMA, None)
        profilo.pop(FLAG_SPUNTINI_PASTI_SCELTI, None)
        request = {**request, 'profilo': profilo}
    if not variante and not lineare and cena_breve.da_controllare(request) and (cat0 is not None or 'fotografia' in request):
        cat0 = cat0 if cat0 is not None else carica(request['fotografia'], request['fotografia_sha256'])
        out = cena_breve.avviso(request, cat0, inizio, lambda r: _genera_due_fasi(r, cat0, inizio))
        if out is not None:
            return out
    dati = {'richiesta': request, 'inizio': inizio, 'deadline': deadline}
    if log_tempi:
        dati['log_tempi'] = log_tempi
        registra_tempo((log_tempi, None), 'generazione_avvio', istante=inizio)
    if variante not in ('', 'X', 'Y'):
        raise ValueError('QUADRIO_RICERCA_LUNGA deve essere X, Y oppure vuoto')
    if variante:
        dati['variante'] = variante
    if lineare:
        dati['lineare'] = True
    if cat0 is not None:
        dati['catalogo'] = [cat0.fotografia, cat0.classificazione]
    if schema_gradini is None:
        schema_gradini = SCHEMA_GRADINI_DEFAULT
        if not variante and not lineare and worker_totali == WORKER_TOTALI:
            if request['kcal'] < SOGLIA_INTEGRALE_INIZIALE_KCAL:
                schema_gradini = 'A_solo'
            elif request['kcal'] >= ab.SOGLIA_ALTA:
                schema_gradini = 'B_prima'
    gradini, gruppi = gradini_e_partenze(request['kcal'], schema_gradini, worker_totali)
    budget_attivo = budget_ab.richiesta(profilo) is not None
    verifica_quota = None
    tentativi_integrali = []
    centrale_impossibile = minima_provata = False
    catalogo_disponibile = cat0 is not None or 'fotografia' in request
    scelta = da_profilo(profilo).scelta if catalogo_disponibile and 'calendario' in profilo else 'tutti'
    # Il precontrollo serve a scegliere se cercare con la quota minima.
    # Con «tutti», tetto e controprova del budget sono già nei gradini.
    if scelta != 'tutti':
        ora = time.monotonic()
        fine_breve = min(deadline - RISERVA_USCITA_S, ora + TEMPO_PRECONTROLLO_PASTI_SCELTI_S)
        fine_precontrollo = fine_breve
        opzioni_precontrollo = {}
        if scelta in PASTI_SINGOLI_CON_PRECONTROLLO_ESTESO:
            fine_precontrollo = min(deadline - RISERVA_USCITA_S, ora + capacita_ab.TEMPO_PROVA_S)
            opzioni_precontrollo['fine_breve'] = fine_breve
        verifica_quota = _precontrollo_quota(
            request, cat0, max(step for step, _ in gradini), fine_precontrollo, **opzioni_precontrollo,
        )
        if log_tempi:
            registra_tempo((log_tempi, None), 'precontrollo_quota', **verifica_quota)
        prova = verifica_quota['limite_quota_minima'] or verifica_quota['limite_quota_centrale']
        senza = verifica_quota['limite_quota_centrale']
        con = verifica_quota['limite_quota_minima']
        usa_minima = con is not None
        if prova['impossibile']:
            prove_budget = [p for p in (senza, con) if p is not None and p['criterio'] == 'budget']
            if not prove_budget:
                corta = _avviso_colazione(request, cat0, inizio, deadline) if not variante and not lineare else None
                if corta is not None:
                    return corta
                if prova['criterio'] == 'nessun_menu_compatibile':
                    return _nessun_menu_compatibile(request, inizio, verifica_quota)
                return _calorie_non_raggiungibili(request, inizio, verifica_quota)
            minimo = min(Fraction(p['limite_intero'], p['scala']) for p in prove_budget)
            dati['limite_capacita_budget'] = str(minimo)
            dati['due_calendari_budget'] = len(prove_budget) == 2
            # Il testimone sopra il tetto deve provenire da una modalità
            # ancora compatibile con le regole dei pasti.
            usa_minima = con is not None and con['criterio'] == 'budget'
        if usa_minima:
            dati['richiesta'] = {**request, 'profilo': {**profilo, FLAG_QUOTA_MINIMA: True}}
        minimo = senza.get('minimo_media_kcal', 0)
        if (not budget_attivo and not variante and not lineare and not senza['impossibile'] and minimo > 0
                and scelta == 'pranzo_e_cena'
                and senza['limite_media_kcal'] <= MARGINE_CAPACITA_PASTI_SCELTI * minimo):
            catalogo = cat0 if cat0 is not None else carica(request['fotografia'], request['fotografia_sha256'])
            out, tentativi_integrali = _integrale_pranzo_cena(
                request, catalogo, inizio, deadline, max(step for step, _ in gradini))
            if out is not None:
                out['diagnostica']['prove_modello_integrale'] = tentativi_integrali
                return out
            if tentativi_integrali[0]['stato'] == 'INFEASIBLE':
                centrale_impossibile = True
                dati['richiesta'] = {**request, 'profilo': {**profilo, FLAG_QUOTA_MINIMA: True}}
    dati['thread_cp_sat'] = thread_per_solve(len(gradini))
    dati['salta_ricerche_lunghe'] = SALTA_RICERCHE_LUNGHE
    partenze = {'gruppi': gruppi, 'non_avviati': set()} if len(gruppi) > 1 else None
    with TemporaryDirectory(prefix='quadrio-gradini-') as scambio:
        dati['scambio_solve'] = scambio
        # Se con la quota centrale non arriva un piano, il tempo rimasto va alla quota minima.
        minima_da_provare = (verifica_quota is not None and not budget_attivo and not variante and not lineare
                               and verifica_quota['limite_quota_minima'] is None and not centrale_impossibile)
        piu_largo = max(step for step, _ in gradini)
        # Escluso il gradino piu' largo, gli altri non possono dare un piano: inutile far aspettare.
        if verifica_quota is not None and not budget_attivo and not variante and not lineare:
            dati['fermati_se_impossibile'] = piu_largo
        if minima_da_provare:
            dati['deadline'] = min(deadline, inizio + TEMPO_CON_QUOTA_CENTRALE_S)
        if partenze is None:
            risultati, troncati = _attendi_gradini(dati, gradini, dati['deadline'] - RISERVA_FASE_S)
        else:
            risultati, troncati = _attendi_gradini(dati, gradini, dati['deadline'] - RISERVA_FASE_S, partenze)
        # Col budget la quota scende solo se la centrale e' impossibile per le regole, non perche' costa troppo.
        if (budget_attivo and verifica_quota is not None and not variante and not lineare
                and verifica_quota['limite_quota_minima'] is None and _impossibile_anche_senza_budget(risultati, piu_largo)):
            minima_da_provare = True
        if (minima_da_provare and not any(out and out['esito'] == 'piano' for out, _ in risultati.values())
                and not any(errore for _, errore in risultati.values())):
            centrale_impossibile = _gradino_piu_largo_impossibile(risultati, piu_largo)
            minima_provata = True
            dati['deadline'] = deadline
            dati['richiesta'] = {**request, 'profilo': {**profilo, FLAG_QUOTA_MINIMA: True}}
            if partenze is None:
                risultati, troncati = _attendi_gradini(dati, gradini, deadline - RISERVA_FASE_S)
            else:
                partenze = {'gruppi': gruppi, 'non_avviati': set()}
                risultati, troncati = _attendi_gradini(dati, gradini, deadline - RISERVA_FASE_S, partenze)
        prove_non_valide = sorted(Path(scambio).glob(f'{PREFISSO_PROVA_NON_VALIDA}*'))
        if prove_non_valide:
            dettagli = ' / '.join(p.read_text() for p in prove_non_valide)
            raise RuntimeError(f'PROVA_NON_VALIDA: thread CP-SAT diversi da quelli previsti. {dettagli}')
    piani = {step: out for step, (out, _) in risultati.items() if out and out['esito'] == 'piano'}
    errori = {step: errore for step, (_, errore) in risultati.items() if errore is not None}
    if piani:
        out = piani[min(piani)]
    elif errori:
        raise RuntimeError(' / '.join(f'AB_{step}: {errore}' for step, errore in sorted(errori.items())))
    else:
        esiti = [risultati.get(step, (None, None))[0] for step, _ in gradini]
        stati = [out['motivo']['status'] if out is not None else 'INTERROTTO' for out in esiti]
        # La prova vale solo se viene dal gradino piu' largo: un gradino piu' stretto
        # impossibile non esclude un piano con piu' allentamenti.
        piu_largo = max(step for step, _ in gradini)
        prova_iniziale = any(
            esito['diagnostica'].get('due_fasi_tempi', {}).get('integrale_iniziale', {}).get('esito') == 'INFEASIBLE'
            for (step, _), esito in zip(gradini, esiti) if esito is not None and step == piu_largo
        )
        status = ('IMPOSSIBILE_CAPACITA' if all(s == 'IMPOSSIBILE_CAPACITA' for s in stati)
                  else 'INFEASIBLE' if prova_iniziale or all(s in ('INFEASIBLE', 'IMPOSSIBILE_CAPACITA') for s in stati)
                  else 'INTERROTTO' if 'INTERROTTO' in stati else 'UNKNOWN')
        primo = next((esito for esito in esiti if esito is not None), None)
        out = (_esito_finale_budget(request, inizio, esiti, stati,
                                    capacita=dati.get('limite_capacita_budget'),
                                    due_calendari=dati.get('due_calendari_budget', False)) if budget_attivo
               else _senza_piano(request, inizio, status))
        # L'esito con la quota centrale non esclude un piano con la quota minima.
        if (verifica_quota is not None and verifica_quota['limite_quota_minima'] is None
                and not centrale_impossibile
                and out['motivo']['status'] in ('INFEASIBLE', 'IMPOSSIBILE_CAPACITA')):
            status = 'UNKNOWN'
            out = _senza_piano(request, inizio, status)
        # Entrambi i calendari sono esclusi: e' una risposta definitiva, non una ricerca da ripetere.
        if (verifica_quota is not None and not budget_attivo
                and out['motivo']['status'] in ('INFEASIBLE', 'IMPOSSIBILE_CAPACITA')):
            capacita_esaurita = status == 'IMPOSSIBILE_CAPACITA'
            out = _nessun_menu_compatibile(request, inizio, minima_provata=True)
            if capacita_esaurita:
                out['motivo'].update(status='IMPOSSIBILE_CAPACITA', chiusura='impossibile_capacita')
            corta = _avviso_colazione(request, cat0, inizio, deadline) if not variante and not lineare else None
            if corta is not None:
                return corta
        if status == 'IMPOSSIBILE_CAPACITA':
            out['motivo']['capacita_per_gradino'] = {
                f'AB_{step}': risultati[step][0]['motivo']['capacita'] for step, _ in gradini
            }
            if any(cap.get('certificato') for cap in out['motivo']['capacita_per_gradino'].values()):
                out['motivo']['spiegazione'] = ['Nessun gradino supera i controlli di capacità verificati.']
        if verifica_quota and status in ('UNKNOWN', 'INTERROTTO') and out['motivo']['codice'] == 'ricerca_non_conclusa':
            out['motivo'].update(
                frase='Non abbiamo potuto confermare un piano per i pasti che hai scelto. Puoi riprovare.',
                frase_en='We could not confirm a plan for your selected meals. You can try again.',
            )
        if primo is not None:
            if budget_attivo:
                out['diagnostica'] = {**primo['diagnostica'], **out['diagnostica']}
            else:
                out['diagnostica'].update(primo['diagnostica'])
        else:
            out['diagnostica']['due_fasi_tentativi'] = []
        if troncati:
            out['diagnostica']['limite_tempo_raggiunto'] = True
    out['diagnostica']['gradini_paralleli'] = [
        {
            'id': f'AB_{step}', 'worker': workers,
            'esito': risultati[step][0]['esito'] if step in risultati and step not in errori else (
                'errore' if step in errori else 'interrotto'
            ),
            **({'tempo_ms': risultati[step][0]['tempo_ms']} if step in risultati and step not in errori else {}),
            **({'capacita': risultati[step][0]['diagnostica']['due_fasi_tempi']['capacita']}
               if step in risultati and step not in errori
               and 'capacita' in risultati[step][0]['diagnostica'].get('due_fasi_tempi', {})
               else {}),
            **({'rilassamento_lineare': risultati[step][0]['diagnostica']['due_fasi_tempi']['rilassamento_lineare']}
               if step in risultati and step not in errori
               and 'rilassamento_lineare' in risultati[step][0]['diagnostica'].get('due_fasi_tempi', {})
               else {}),
            **({'integrale_iniziale': risultati[step][0]['diagnostica']['due_fasi_tempi']['integrale_iniziale']}
               if step in risultati and step not in errori
               and 'integrale_iniziale' in risultati[step][0]['diagnostica'].get('due_fasi_tempi', {})
               else {}),
            **({'arresti_cp_sat': risultati[step][0]['diagnostica']['arresti_cp_sat']}
               if step in risultati and step not in errori
               and 'arresti_cp_sat' in risultati[step][0]['diagnostica'] else {}),
            **({'budget_controprova': risultati[step][0]['diagnostica']['budget_controprova']}
               if budget_attivo and step in risultati and step not in errori
               and 'budget_controprova' in risultati[step][0]['diagnostica'] else {}),
            **({'budget_ricerca_ordinaria': risultati[step][0]['diagnostica']['budget_ricerca_ordinaria']}
               if budget_attivo and step in risultati and step not in errori
               and 'budget_ricerca_ordinaria' in risultati[step][0]['diagnostica'] else {}),
            'status': ('ERRORE' if step in errori else risultati[step][0].get('motivo', {}).get('status')
                       if step in risultati and risultati[step][0]['esito'] != 'piano'
                       else 'PIANO' if step in risultati else 'INTERROTTO'),
            **({'tentativo_integrale_lungo': bool(risultati[step][0]['diagnostica'].get('due_fasi_tempi', {}).get('tentativo_integrale_lungo'))}
               if variante and step in risultati and step not in errori else {}),
            **({'errore': errori[step]} if step in errori else {}),
        }
        for step, workers in gradini
    ]
    if partenze is not None:
        out['diagnostica']['schema_gradini'] = schema_gradini
        for g, (step, _) in zip(out['diagnostica']['gradini_paralleli'], gradini):
            if step in partenze['non_avviati']:
                g['esito'] = g['status'] = 'non_avviato'
    if worker_totali != WORKER_TOTALI:
        out['diagnostica']['worker_totali'] = worker_totali
    if variante:
        out['diagnostica']['esperimento_ricerca_lunga'] = variante
    if lineare:
        out['diagnostica']['suggerimento_lineare'] = True
    if centrale_impossibile or minima_provata:
        out['diagnostica'].update(verifica_quota, quota_minima=True,
                                  quota_centrale_impossibile_dimostrata=centrale_impossibile)
    if verifica_quota and verifica_quota['quota_minima']:
        out['diagnostica'].update(verifica_quota)
    if 'limite_capacita_budget' in dati:
        out['diagnostica']['capacita_budget'] = verifica_quota
    if tentativi_integrali:
        out['diagnostica']['prove_modello_integrale'] = tentativi_integrali
    out['tempo_ms'] = (time.monotonic() - inizio) * 1000
    return out


def _leggi_gradino(figlio, ingresso, conserva):
    if conserva:
        figlio.stdin.write(ingresso + '\n')
        figlio.stdin.flush()
        stdout = figlio.stdout.readline()
        if stdout:
            stderr = ''
        else:
            figlio.wait()
            stderr = figlio.stderr.read()
    else:
        stdout, stderr = figlio.communicate(ingresso)
    fine = time.monotonic()
    if figlio.returncode is not None and figlio.returncode < 0:
        request = json.loads(ingresso)
        return fine, _senza_piano(request['richiesta'], request['inizio'], 'INTERROTTO'), None
    if figlio.returncode not in (None, 0):
        return fine, None, stderr.strip().splitlines()[0] if stderr.strip() else f'Processo terminato ({figlio.returncode})'
    try:
        return fine, json.loads(stdout), None
    except json.JSONDecodeError as errore:
        return fine, None, f'Risposta del lavoratore non valida: {errore}'


def _attendi_gradini(dati, gradini, scadenza, partenze=None):
    if time.monotonic() >= scadenza:
        return {}, True
    # Senza partenze differite tutti i gradini partono subito, come in produzione.
    gruppi = list(partenze['gruppi']) if partenze else [(0.0, tuple(gradini), ())]
    non_avviati = partenze['non_avviati'] if partenze else set()
    # Senza un ordine fisso degli insiemi lo stesso seme darebbe modelli scritti in ordine diverso, e piani diversi.
    ambiente = {**{k: os.environ[k] for k in ('PATH', 'TZ') if k in os.environ}, 'PYTHONHASHSEED': '0'}
    file_log = dati.get('log_tempi')
    conserva = dati['richiesta'].get('prepara_sostituzioni') is True
    fermati_se_impossibile = dati.get('fermati_se_impossibile')
    comando = [sys.executable, '-B', '-m', 'quadrio_gen.due_fasi_calcio',
               '--sessione' if conserva else '--lavoratore']
    cartella = Path(__file__).resolve().parents[1]
    from .sessioni_remote import chiudi, interrompi, registra
    figli = {}
    conservato = None
    pendenti = {}
    conclusi = {}

    def chiudi_se_non_conservato(figlio):
        if figlio is not conservato:
            chiudi(figlio)

    with ExitStack() as stack, ThreadPoolExecutor(max_workers=len(gradini)) as lettori:
        def lancia(step, workers):
            if file_log:
                registra_tempo((file_log, step), 'gradino_lancio')
            figlio = subprocess.Popen(
                comando, cwd=cartella, env=ambiente, text=True,
                start_new_session=True,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            figli[step] = figlio
            stack.callback(chiudi_se_non_conservato, figlio)
            ingresso = json.dumps({**dati, 'passo': step, 'worker': workers})
            pendenti[lettori.submit(_leggi_gradino, figlio, ingresso, conserva)] = step

        def con_piano(step):
            fine, out, _ = conclusi.get(step, (0, None, None))
            return fine <= scadenza and out is not None and out['esito'] == 'piano'

        try:
            for step, workers in gruppi.pop(0)[1]:
                lancia(step, workers)
            while pendenti or gruppi:
                # Se nessun gradino sta lavorando, il gruppo dopo parte subito.
                prossimo = dati['inizio'] + gruppi[0][0] * bool(pendenti) if gruppi else scadenza
                attesa = max(0, min(scadenza, prossimo) - time.monotonic())
                if pendenti:
                    pronti, _ = wait(pendenti, timeout=attesa, return_when=FIRST_COMPLETED)
                else:
                    pronti = ()
                    time.sleep(attesa)
                for futuro in pronti:
                    risultato = futuro.result()
                    step = pendenti.pop(futuro)
                    conclusi[step] = risultato
                    if file_log:
                        registra_tempo((file_log, step), 'gradino_ricevuto', istante=conclusi[step][0])
                if con_piano(0):
                    break
                if (fermati_se_impossibile is not None
                        and _gradino_piu_largo_impossibile(
                            {s: (o, e) for s, (_, o, e) in conclusi.items()}, fermati_se_impossibile)):
                    break
                if gruppi and time.monotonic() >= prossimo:
                    _, membri, controllati = gruppi.pop(0)
                    if time.monotonic() < scadenza and not any(con_piano(s) for s in controllati):
                        for step, workers in membri:
                            lancia(step, workers)
                    else:
                        non_avviati.update(step for step, _ in membri)
                    continue
                if not pronti:
                    break
            for _, membri, _ in gruppi:
                non_avviati.update(step for step, _ in membri)
            ricevuti = {step: (out, errore) for step, (fine, out, errore) in conclusi.items() if fine <= scadenza}
            if conserva:
                piani = [step for step, (out, _) in ricevuti.items() if out and out['esito']=='piano']
                if piani:
                    vincitore = min(piani)
                    token = ricevuti[vincitore][0]['sessione_sostituzioni']
                    registra(figli[vincitore], token)
                    conservato = figli[vincitore]
        finally:
            for step, figlio in figli.items():
                if figlio is not conservato:
                    interrompi(figlio, gruppo=True)
                    if file_log and step not in conclusi:
                        registra_tempo((file_log, step), 'gradino_arresto')
    fuori_tempo = any(fine > scadenza for fine, _, _ in conclusi.values())
    return ricevuti, (bool(pendenti) or fuori_tempo) and time.monotonic() >= scadenza


def _riequilibra_con_tetto(richiesta, sessione, inizio, scadenza):
    """Prova le stesse scelte, riaprendo i pasti con ricette senza prezzo."""
    w, valori = sessione.w, sessione.valori
    esclusi = {w.m.proto.constraints[i].linear.vars[0]
               for i in range(w.budget.prima_esclusione, w.budget.indice_tetto)}
    pasti_da_cambiare = {(v.giorno, v.pasto) for v in w.voci
                        if v.scelta.index in esclusi and valori[v.scelta.index]}
    scelte = {v.scelta.index: valori[v.scelta.index] for v in w.voci
              if (v.giorno, v.pasto) not in pasti_da_cambiare}
    componenti = ['componente:' + fid for fid, f in w.catalogo.foods.items() if f.get('componente_colazione')]
    with ab.contesto(w.profilo, w.step, componenti, concesse=w.concesse):
        with ab.sola_fattibilita(w.m):
            punto, prova = completa_scelte(w, scelte, scadenza, budget=RICERCA_VICINO_AL_PIANO_S)
        out = _recupera_punto(richiesta, w, inizio, scadenza, punto) if punto is not None else None
    if out is not None and time.monotonic() >= scadenza:
        out = None
    return out, {**prova, 'pasti_riaperti': len(pasti_da_cambiare)}


def _scendi_di_costo(richiesta, sessione, inizio, scadenza, workers):
    """Parte dal piano libero, già valido, e ne abbassa la spesa cambiando i piatti di due giorni alla volta.

    Gli altri giorni tengono i loro piatti ma non le quantità. Ogni passo resta un piano valido per il modello
    integrale. A zero la spesa è dentro il tetto e ci si ferma: non si insegue il piano più economico.
    """
    w, b = sessione.w, sessione.w.budget
    soluzione, prova = sessione.soluzione, {'passi': 0}
    if len(soluzione) != len(w.m.proto.variables):
        return None, {**prova, 'status': 'PUNTO_INCOMPLETO'}
    base = w.m.clone()
    base.clear_objective()
    base.clear_hints()
    budget_ab._disattiva_vincoli(base, (b.indice_tetto,))
    # Un piatto senza prezzo non è ammesso: il suo pasto va riaperto per primo.
    senza_prezzo = {base.proto.constraints[i].linear.vars[0] for i in range(b.prima_esclusione, b.indice_tetto)}
    giorni = sorted({v.giorno for v in w.voci})
    da_riaprire = {v.giorno for v in w.voci if v.scelta.index in senza_prezzo and soluzione[v.scelta.index]}
    caso, coppie, eccesso = random.Random(richiesta['seme']), [], max(1, sessione.costo_intero - b.tetto)
    componenti = ['componente:' + fid for fid, f in w.catalogo.foods.items() if f.get('componente_colazione')]
    prova['eccesso_iniziale_eur'] = eccesso / b.scala
    eccesso_massimo = max(1, sessione.costo_intero)
    with ab.contesto(w.profilo, w.step, componenti, concesse=w.concesse), ThreadPoolExecutor(workers) as squadra:
        while (residuo := scadenza - time.monotonic()) > MINIMO_ULTIMO_SOLVE_S:
            limite_passo = min(PASSO_DISCESA_S, residuo)
            prove = []
            for _ in range(workers):
                if not coppie:
                    coppie = list(combinations(giorni, min(2, len(giorni))))
                    caso.shuffle(coppie)
                aperti = da_riaprire | set(coppie.pop())
                modello = base.clone()
                for v in w.voci:
                    if v.giorno not in aperti:
                        modello.add(modello.get_bool_var_from_proto_index(v.scelta.index) == soluzione[v.scelta.index])
                for indice, valore in enumerate(soluzione):
                    modello.add_hint(modello.get_int_var_from_proto_index(indice), valore)
                oltre = modello.new_int_var(0, eccesso_massimo, 'spesa_oltre_il_tetto')
                modello.add(oltre >= b.costo - b.tetto)
                modello.minimize(oltre)
                # Un thread per coppia di giorni: con più thread a turno il risolutore resta sul punto di partenza.
                solver = cp_model.CpSolver()
                parametri = solver.parameters
                parametri.num_workers = 1
                parametri.random_seed = w.seme % 2147483648
                parametri.max_time_in_seconds = limite_passo
                parametri.cp_model_probing_level = 0
                parametri.symmetry_level = 0
                prove.append((solver, modello, oltre))
            stati = list(squadra.map(lambda x: x[0].solve(x[1]), prove))
            prova['passi'] += 1
            riusciti = [(solver.value(oltre), n, solver, stato)
                        for n, ((solver, _, oltre), stato) in enumerate(zip(prove, stati))
                        if stato in budget_ab.FATTIBILE]
            if not riusciti:
                continue
            nuovo, _, solver, stato = min(riusciti, key=lambda x: x[:2])
            if nuovo == 0:
                out = _recupera_punto(richiesta, w, inizio, scadenza, (solver, stato))
                if out is not None:
                    return out, {**prova, 'status': 'DENTRO_IL_TETTO', 'eccesso_finale_eur': 0}
                prova['ricontrollo'] = 'non_superato'
            elif nuovo < eccesso:
                eccesso, da_riaprire = nuovo, set()
                soluzione = list(solver.response_proto.solution)[:len(w.m.proto.variables)]
    return None, {'status': 'OLTRE_IL_TETTO', **prova, 'eccesso_finale_eur': eccesso / b.scala}


def _cerca_con_budget(dati, catalogo, log, spec, opzioni):
    from .sostituzioni_ab import applica_budget_sessione, chiudi_sessione

    richiesta = dati['richiesta']
    inizio, deadline = dati['inizio'], dati['deadline']
    partenza = time.monotonic()
    fine_ordinaria = min(partenza + RICERCA_ORDINARIA_BUDGET_S, deadline - RISERVA_CONTROPROVA_BUDGET_S)
    if dati['passo'] != ab.PASSO_C:
        fine_ordinaria = deadline - RISERVA_DOPO_LIBERA_S
    if fine_ordinaria - RISERVA_USCITA_S <= partenza:
        return _senza_piano(richiesta, inizio, 'UNKNOWN'), []

    profilo = richiesta['profilo']
    fascia, euro = spec
    calendario = da_profilo(profilo)
    limite = budget_ab.limite_persona(fascia, euro, calendario, richiesta['kcal'])
    capacita = Fraction(dati['limite_capacita_budget']) if 'limite_capacita_budget' in dati else None
    listino = budget_ab.prezzi()
    profilo_libero = {k: v for k, v in profilo.items() if k not in ('budget_fascia', 'budget_settimanale_eur')}
    richiesta_libera = {**richiesta, 'profilo': profilo_libero, 'prepara_sostituzioni': True}
    argomenti = (dati['passo'], dati['worker'], dati.get('variante', ''))
    token = None
    traccia_vicino = []
    registra_tempo(log, 'budget_ordinaria_avvio')
    try:
        with entro(fine_ordinaria - RISERVA_USCITA_S, dati.get('scambio_solve'), log=log) as traccia:
            ordinario = _cerca_gradino(richiesta_libera, catalogo, inizio, fine_ordinaria, *argomenti, **opzioni)
            token = ordinario.get('sessione_sostituzioni')
        durata = time.monotonic() - partenza
        registra_tempo(log, 'budget_ordinaria_fine', esito=ordinario['esito'])
        dettaglio = {'tempo_ms': durata * 1000, 'esito': ordinario['esito'],
                     'tentativi': ordinario['diagnostica'].get('due_fasi_tentativi', [])}
        if ordinario['esito'] == 'piano':
            try:
                budget_ab.annota(ordinario, fascia, calendario, limite, listino, profilo)
            except budget_ab.RicontrolloBudget:
                dettaglio['esito'] = 'costo_non_ammesso'
                if capacita is not None and capacita > limite:
                    costo, scoperti = budget_ab.costo_piano(ordinario, listino)
                    if not scoperti and costo > limite:
                        out = budget_ab.esito_budget(richiesta, inizio, limite, costo,
                                                     budget_ab.cp_model.FEASIBLE, limite_capacita=capacita)
                        out['diagnostica']['budget_ricerca_ordinaria'] = dettaglio
                        return out, traccia
            else:
                if richiesta.get('prepara_sostituzioni') and token is not None:
                    applica_budget_sessione(ordinario, profilo)
                    token = None
                else:
                    ordinario.pop('sessione_sostituzioni', None)
                ordinario['diagnostica']['budget_ricerca_ordinaria'] = dettaglio
                return ordinario, traccia
            adesso = time.monotonic()
            fine_vicino = min(adesso + RICERCA_VICINO_AL_PIANO_S,
                              deadline - MINIMA_CONTROPROVA_DOPO_ORDINARIA_S)
            if token is not None and fine_vicino - RISERVA_USCITA_S > adesso:
                with entro(fine_vicino - RISERVA_USCITA_S, dati.get('scambio_solve'), log=log) as traccia_vicino:
                    sessione = applica_budget_sessione(ordinario, profilo)
                    out, prova = _riequilibra_con_tetto(richiesta, sessione, inizio, fine_vicino)
                dettaglio['ricerca_vicino_al_piano'] = prova
                if out is None:
                    fine_discesa = min(time.monotonic() + DISCESA_COSTO_S, deadline - RISERVA_USCITA_S)
                    with entro(fine_discesa - RISERVA_USCITA_S, dati.get('scambio_solve'), log=log) as traccia_discesa:
                        out, dettaglio['discesa_del_costo'] = _scendi_di_costo(
                            richiesta, sessione, inizio, fine_discesa - RISERVA_USCITA_S, dati['worker'])
                    traccia_vicino = traccia_vicino + traccia_discesa
                if out is not None:
                    out['diagnostica']['budget_ricerca_ordinaria'] = dettaglio
                    return out, traccia + traccia_vicino
    finally:
        if token is not None:
            chiudi_sessione(token)

    # La prima ricerca usa parte della riserva di controprova. La seconda
    # mantiene la scadenza complessiva e il tetto nel modello.
    if deadline - RISERVA_USCITA_S <= time.monotonic():
        return _senza_piano(richiesta, inizio, 'UNKNOWN'), traccia + traccia_vicino
    riserva = max(MINIMA_CONTROPROVA_DOPO_ORDINARIA_S,
                  RISERVA_CONTROPROVA_BUDGET_S - (time.monotonic() - partenza))
    registra_tempo(log, 'budget_tetto_avvio', riserva_controprova_s=riserva)
    if capacita is not None:
        opzioni = {**opzioni, 'limite_capacita': capacita}
    with entro(deadline - RISERVA_USCITA_S, dati.get('scambio_solve'), log=log) as traccia_tetto:
        out = _cerca_gradino(richiesta, catalogo, inizio, deadline, *argomenti,
                             riserva_controprova=riserva, **opzioni)
    if out['esito'] == 'piano':
        try:
            budget_ab.annota(out, fascia, calendario, limite, listino, profilo)
        except budget_ab.RicontrolloBudget:
            if (token := out.get('sessione_sostituzioni')) is not None:
                chiudi_sessione(token)
            out = _senza_piano(richiesta, inizio, 'UNKNOWN')
            out['motivo']['chiusura'] = 'ricontrollo_costo_non_superato'
    out['diagnostica']['budget_ricerca_ordinaria'] = dettaglio
    return out, traccia + traccia_vicino + traccia_tetto


def _lavoratore(dati):
    file_log = dati.get('log_tempi')
    log = (file_log, dati['passo']) if file_log else None
    registra_tempo(log, 'gradino_avvio', istante=_INIZIO_CLI)
    richiesta = dati['richiesta']
    solve_scadenza.thread_per_solve = dati.get('thread_cp_sat')
    if 'catalogo' in dati:
        catalogo = Catalogo(*dati['catalogo'])
    else:
        catalogo = carica(richiesta['fotografia'], richiesta['fotografia_sha256'])
    spec = budget_ab.richiesta(richiesta['profilo'])
    opzioni = {'lineare': dati.get('lineare', False)}
    if dati.get('salta_ricerche_lunghe'):
        opzioni['salta_lunghe'] = True
    if spec is not None:
        out, traccia = _cerca_con_budget(dati, catalogo, log, spec, opzioni)
    else:
        with entro(dati['deadline'] - RISERVA_USCITA_S, dati.get('scambio_solve'), log=log) as traccia:
            out = _cerca_gradino(richiesta, catalogo, dati['inizio'], dati['deadline'], dati['passo'],
                                 dati['worker'], dati.get('variante', ''), **opzioni)
    out['diagnostica']['arresti_cp_sat'] = traccia
    return out


def main():
    inizio = time.monotonic() if _INIZIO_CLI is None else _INIZIO_CLI
    variante = os.environ.get('QUADRIO_RICERCA_LUNGA', '')
    lineare = os.environ.get('QUADRIO_SUGGERIMENTO_LINEARE') == '1'
    file_log = os.environ.get(ENV_LOG_TEMPI)
    log = None
    from .main import ENV_CALENDARIO, applica_calendario_banco, blocca_rete
    scelta = os.environ.get(ENV_CALENDARIO)
    blocca_rete()
    try:
        sessione = sys.argv[1:] == ['--sessione']
        dati = json.loads(sys.stdin.readline()) if sessione else json.load(sys.stdin)
        if sessione or sys.argv[1:] == ['--lavoratore']:
            if dati.get('log_tempi'):
                log = (dati['log_tempi'], dati['passo'])
            out = _lavoratore(dati)
        else:
            applica_calendario_banco(dati, scelta)
            seme = dati['seme']
            if isinstance(seme, bool) or not isinstance(seme, int) or not 0 <= seme <= 0xffffffff:
                raise ValueError('Seme fuori intervallo uint32 del formato v1')
            opzioni = {'lineare': True} if lineare else {}
            if file_log:
                log = (file_log, None)
                opzioni['log_tempi'] = file_log
            out = genera_due_fasi(dati, None, inizio=inizio, variante=variante, **opzioni)
        json.dump(out, sys.stdout, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        sys.stdout.write("\n")
        sys.stdout.flush()
        registra_tempo(log, 'gradino_risposta' if log and log[1] is not None else 'generazione_risposta')
        if sessione and out['esito']=='piano':
            from .sostituzioni_ab import esegui_richiesta
            for raw in sys.stdin:
                try:
                    risposta = esegui_richiesta(json.loads(raw))
                except Exception as errore:
                    risposta = {'esito':'errore_richiesta','tipo':type(errore).__name__,'messaggio':str(errore)[:500]}
                print(json.dumps(risposta, ensure_ascii=False, allow_nan=False, separators=(',', ':')), flush=True)
    except Exception as errore:
        print(f"{type(errore).__name__}: {errore}", file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
