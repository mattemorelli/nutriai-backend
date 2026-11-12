"""Ricerca A-B in due fasi, con concessioni progressive entro il budget."""

import copy
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import sys
import time

_INIZIO_CLI = time.monotonic() if __name__ == '__main__' else None

from . import ab, servizio_ab
from .catalogo import Catalogo, carica
from .energia_disponibile import serve_terzo_spuntino
from .punto_verificato_ab import verifica as completa_scelte
from .ripara_punto_ab import cerca as ripara_punto

CALCIO = 'calcium_mg_100g'
TOT_S = 20.0
FASE1_S = (4.0, 1.5)
FASE2_S = 5.0
MINIMO_TENTATIVO_S = 4.0
MINIMO_FASE2_S = 1.8
RISERVA_FASE2_A_S = 2.3
SCALA = ((0, 8.5), (2, 14.0), (ab.ULTIMO_PASSO, 19.5))
RISERVA_USCITA_S = 0.35
RISERVA_FASE_S = 0.15


def _deriva_seme(seme, k):
    """Seme del tentativo k nella diagnosi (run_2fr.py)."""
    return seme if k == 0 else (seme * 2654435761 + k * 40503) % (2 ** 32)


def _clona_senza_ar_calcio(w):
    fase1 = copy.copy(w)
    fase1.m = w.m.clone()
    if w.vincolo_ar_calcio is not None:
        # Un AND vuoto è sempre vero e mantiene l'indice del vincolo.
        vincolo = fase1.m.proto.constraints[w.vincolo_ar_calcio]
        vincolo.clear_linear()
        vincolo.bool_and.literals.extend(())
    # La proiezione legge questi indici. Il clone di OR-Tools copia solo il proto.
    fase1.m.booleani = w.m.booleani
    fase1.m.vincoli_booleani = w.m.vincoli_booleani
    return fase1


def _fase1(w, seme, scadenza):
    fase1 = _clona_senza_ar_calcio(w)
    fase1.seme = seme
    days, _, solver = fase1.risolvi_ab(scadenza)
    if days is not None:
        return dict(enumerate(solver.response_proto.solution))
    hint = fase1.m.proto.solution_hint
    return dict(zip(hint.vars, hint.values))


def _prepara_hint_integrale(w, hint, scadenza):
    w.riparazione_ab = None
    if not hint or w.vincolo_ar_calcio is None:
        return hint
    calcio = w.m.proto.constraints[w.vincolo_ar_calcio].linear
    if len(hint) == len(w.m.proto.variables) and all(i in hint for i in calcio.vars):
        quantita = sum(hint[i] * c for i, c in zip(calcio.vars, calcio.coeffs))
        if quantita >= calcio.domain[0]:
            return hint
    # Prima prova a cambiare le quantità a parità di piatti. I solutori
    # ausiliari lavorano su copie e producono soltanto un hint.
    scadenza_hint = scadenza - 1.0
    scelte = {v.scelta.index: hint[v.scelta.index] for v in w.voci if v.scelta.index in hint}
    completo, w.riparazione_ab = completa_scelte(w, scelte, scadenza_hint)
    if completo is None:
        completo, w.riparazione_ab = ripara_punto(w, hint, scadenza_hint)
    if completo is not None:
        solver, _ = completo
        return dict(enumerate(solver.response_proto.solution))
    # Se il punto resta incompleto o inammissibile, usa solo le voci del menu.
    return {
        var.index: hint[var.index]
        for v in w.voci
        for var in (v.scelta, v.fattore, *v.oli.values())
        if var.index in hint
    }


def _rispetta_ar_calcio(out, cat, profilo):
    calcio = sum(
        Fraction(str(i['grammi'])) * Fraction(str(cat.foods[i['food_id']].get(CALCIO) or 0)) / 100
        for giorno in out['giorni']
        for pasto in giorno['pasti']
        for piatto in pasto['piatti']
        for i in piatto['ingredienti']
    )
    return calcio >= len(out['giorni']) * ab.target_micro(profilo)[CALCIO]


def _variabili_menu(w):
    for v in w.voci:
        yield v.scelta
        yield v.fattore
        yield from v.oli.values()


def _hint_per_gradino(w, hint):
    return {var.index: hint[var.name] for var in _variabili_menu(w) if var.name in hint}


def _genera_due_fasi(request, cat0, t0, deadline):
    seme = request['seme']
    cat, profilo, componenti = servizio_ab.prepara_richiesta(request, cat0)
    tentativi = []
    tempi = {'costruzione_ms': 0, 'fase1_ms': 0, 'fase2_ms': 0, 'per_tentativo': []}
    hint_precedente = {}
    spuntino_iniziale = False
    w = None

    def costruisci(step, concesse):
        inizio = time.monotonic()
        modello = ab.ModelloAB(cat, profilo, seme, request['protein_g_min'], False, step, concesse=concesse)
        tempi['costruzione_ms'] += (time.monotonic() - inizio) * 1000
        return modello

    for step, termine in SCALA:
        limite_gradino = min(t0 + termine, deadline - RISERVA_USCITA_S)
        if time.monotonic() >= limite_gradino:
            continue
        concesse = ab.concessioni_attive(profilo, step, spuntino_iniziale=spuntino_iniziale)
        with ab.contesto(profilo, step, componenti, concesse=concesse):
            if step == 2 and w is not None:
                w.passa_a_calorie_e_varieta(step, concesse)
            else:
                w = costruisci(step, concesse)
            if step == 0 and ab.puo_aggiungere_spuntino(profilo):
                spuntino_iniziale = serve_terzo_spuntino(w)
        if step == 0 and spuntino_iniziale:
            concesse = ab.concessioni_attive(profilo, step, spuntino_iniziale=True)
            with ab.contesto(profilo, step, componenti, concesse=concesse):
                w = costruisci(step, concesse)

        with ab.contesto(profilo, step, componenti, concesse=concesse):
            hint_trasferito = _hint_per_gradino(w, hint_precedente)
            primo = True
            while limite_gradino - (inizio1 := time.monotonic()) >= (0.8 if primo else MINIMO_TENTATIVO_S):
                k = len(tentativi)
                seme_solver = _deriva_seme(seme, k)
                hint = hint_trasferito if primo and step == ab.ULTIMO_PASSO else {}
                if not hint:
                    durata1 = FASE1_S[(0 if primo else k) % len(FASE1_S)]
                    riserva = RISERVA_FASE2_A_S if step == 0 else MINIMO_FASE2_S
                    limite1 = min(inizio1 + durata1, limite_gradino - riserva) - RISERVA_FASE_S
                    if limite1 > inizio1:
                        hint = _fase1(w, seme_solver, limite1)
                    if primo and not hint:
                        hint = hint_trasferito
                if hint:
                    hint_precedente = {var.name: hint[var.index] for var in _variabili_menu(w) if var.index in hint}

                inizio2 = time.monotonic()
                limite2 = min(inizio2 + FASE2_S, limite_gradino) - RISERVA_FASE_S
                hint = _prepara_hint_integrale(w, hint, limite2)
                out = servizio_ab.esegui_modello(
                    request, w, t0, limite2, [], seme_solver=seme_solver, hint_integrale=hint,
                )
                esito = out.get('stato_ricerca', out['esito']) if out is not None else 'INFEASIBLE'
                if esito == 'piano' and not _rispetta_ar_calcio(out, cat, profilo):
                    esito = 'AR_calcio'
                fine = time.monotonic()
                durata1 = (inizio2 - inizio1) * 1000
                durata2 = (fine - inizio2) * 1000
                tempi['fase1_ms'] += durata1
                tempi['fase2_ms'] += durata2
                tempi['per_tentativo'].append({'passo': step, 'fase1_ms': durata1, 'fase2_ms': durata2})
                tentativi.append((seme_solver, esito, round(fine - inizio1, 2)))
                if esito == 'piano' and fine <= min(t0 + SCALA[-1][1], deadline):
                    return _diagnostica(out, t0, tentativi, tempi, spuntino_iniziale)
                primo = False
                if esito == 'INFEASIBLE':
                    break

    out = _inconcluso(request, t0, 'Due fasi: nessun piano trovato entro il budget.')
    return _diagnostica(out, t0, tentativi, tempi, spuntino_iniziale)


def _diagnostica(out, t0, tentativi, tempi, spuntino_iniziale):
    out['tempo_ms'] = (time.monotonic() - t0) * 1000
    out['diagnostica']['due_fasi_tentativi'] = tentativi
    out['diagnostica']['due_fasi_tempi'] = tempi
    out['diagnostica']['spuntino_iniziale'] = spuntino_iniziale
    return out


def _inconcluso(request, inizio, motivo):
    return servizio_ab.vuoto(request, 'UNKNOWN', [], 0, (time.monotonic() - inizio) * 1000, motivo)


def genera_due_fasi(request, cat0, inizio=None):
    inizio = time.monotonic() if inizio is None else inizio
    deadline = inizio + TOT_S
    dati = {'richiesta': request, 'inizio': inizio, 'deadline': deadline}
    if cat0 is not None:
        dati['catalogo'] = [cat0.fotografia, cat0.classificazione]
    ingresso = json.dumps(dati)
    out = _attendi_lavoratore(ingresso, deadline - RISERVA_FASE_S)
    if out is None:
        out = _inconcluso(request, inizio, 'Due fasi: scaduto il limite di generazione.')
        out['diagnostica']['due_fasi_tentativi'] = []
        out['diagnostica']['limite_tempo_raggiunto'] = True
    out['tempo_ms'] = (time.monotonic() - inizio) * 1000
    return out


def _attendi_lavoratore(ingresso, scadenza):
    if time.monotonic() >= scadenza:
        return None
    ambiente = {k: os.environ[k] for k in ('PATH', 'TZ') if k in os.environ}
    with subprocess.Popen(
        [sys.executable, '-B', '-m', 'quadrio_gen.due_fasi_calcio', '--lavoratore'],
        cwd=Path(__file__).resolve().parents[1], env=ambiente, text=True,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ) as figlio:
        # Misura il tempo residuo anche dopo l'avvio. Il padre può interrompere
        # il lavoro se una chiamata nativa non rispetta la scadenza cooperativa.
        try:
            stdout, stderr = figlio.communicate(ingresso, timeout=max(0, scadenza - time.monotonic()))
        except subprocess.TimeoutExpired:
            figlio.kill()
            return None
        except BaseException:
            figlio.kill()
            raise
    if figlio.returncode != 0:
        raise RuntimeError(stderr.strip() or f'Generatore terminato ({figlio.returncode})')
    return json.loads(stdout)


def _lavoratore(dati):
    richiesta = dati['richiesta']
    if 'catalogo' in dati:
        catalogo = Catalogo(*dati['catalogo'])
    else:
        catalogo = carica(richiesta['fotografia'], richiesta['fotografia_sha256'])
    return _genera_due_fasi(richiesta, catalogo, dati['inizio'], dati['deadline'])


def main():
    inizio = time.monotonic() if _INIZIO_CLI is None else _INIZIO_CLI
    from .main import blocca_rete
    blocca_rete()
    try:
        dati = json.load(sys.stdin)
        if sys.argv[1:] == ['--lavoratore']:
            out = _lavoratore(dati)
        else:
            seme = dati['seme']
            if isinstance(seme, bool) or not isinstance(seme, int) or not 0 <= seme <= 0xffffffff:
                raise ValueError('Seme fuori intervallo uint32 del formato v1')
            out = genera_due_fasi(dati, None, inizio=inizio)
        json.dump(out, sys.stdout, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        sys.stdout.write("\n")
    except Exception as errore:
        print(f"{type(errore).__name__}: {errore}", file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
