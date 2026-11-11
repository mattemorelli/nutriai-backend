"""Ricerca A-B in due fasi a partire da un solo modello settimanale."""

import copy
from fractions import Fraction
import json
import sys
import time

_INIZIO_CLI = time.monotonic() if __name__ == '__main__' else None

from . import ab, servizio_ab
from .catalogo import carica
from .punto_verificato_ab import verifica as completa_scelte
from .ripara_punto_ab import cerca as ripara_punto

CALCIO = 'calcium_mg_100g'
TOT_S = 20.0
FASE1_S = 4.0
FASE2_S = 5.0
MINIMO_TENTATIVO_S = 4.0
MINIMO_FASE2_S = 1.0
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
    if all(i in hint for i in calcio.vars):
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


def genera_due_fasi(request, cat0, inizio=None):
    t0 = time.monotonic() if inizio is None else inizio
    seme = request['seme']
    deadline = t0 + TOT_S
    fine_ricerca = deadline - RISERVA_USCITA_S
    cat, profilo, componenti = servizio_ab.prepara_richiesta(request, cat0)
    tentativi = []
    tempi = {'costruzione_ms': 0, 'fase1_ms': 0, 'fase2_ms': 0, 'per_tentativo': []}
    with ab.contesto(profilo, 0, componenti):
        costruzione = time.monotonic()
        w = ab.ModelloAB(cat, profilo, seme, request['protein_g_min'], False, 0)
        tempi['costruzione_ms'] = (time.monotonic() - costruzione) * 1000

        while deadline - (fase1 := time.monotonic()) >= MINIMO_TENTATIVO_S:
            seme_solver = _deriva_seme(seme, len(tentativi))
            limite1 = min(fase1 + FASE1_S, fine_ricerca - MINIMO_FASE2_S) - RISERVA_FASE_S
            hint = _fase1(w, seme_solver, limite1)

            fase2 = time.monotonic()
            limite2 = min(fase2 + FASE2_S - RISERVA_FASE_S, fine_ricerca)
            hint = _prepara_hint_integrale(w, hint, limite2)
            out = servizio_ab.esegui_modello(
                request, w, t0, limite2, [], seme_solver=seme_solver, hint_integrale=hint,
            )
            esito = out.get('stato_ricerca', out['esito']) if out is not None else 'INFEASIBLE'
            if esito == 'piano' and not _rispetta_ar_calcio(out, cat, profilo):
                esito = 'AR_calcio'
            fine = time.monotonic()
            durata1 = (fase2 - fase1) * 1000
            durata2 = (fine - fase2) * 1000
            tempi['fase1_ms'] += durata1
            tempi['fase2_ms'] += durata2
            tempi['per_tentativo'].append({'fase1_ms': durata1, 'fase2_ms': durata2})
            tentativi.append((seme_solver, esito, round(fine - fase1, 2)))
            if esito == 'piano' and fine < deadline:
                break
        else:
            out = servizio_ab.vuoto(
                request, 'UNKNOWN', [], 0, (time.monotonic() - t0) * 1000,
                'Due fasi: nessun tentativo concluso nel budget totale.',
            )

    out['tempo_ms'] = (time.monotonic() - t0) * 1000
    out['diagnostica']['due_fasi_tentativi'] = tentativi
    out['diagnostica']['due_fasi_tempi'] = tempi
    return out


def main():
    inizio = time.monotonic() if _INIZIO_CLI is None else _INIZIO_CLI
    from .main import blocca_rete, pulisci_ambiente
    blocca_rete()
    try:
        richiesta = json.load(sys.stdin)
        seme = richiesta['seme']
        if isinstance(seme, bool) or not isinstance(seme, int) or not 0 <= seme <= 0xffffffff:
            raise ValueError('Seme fuori intervallo uint32 del formato v1')
        pulisci_ambiente()
        catalogo = carica(richiesta['fotografia'], richiesta['fotografia_sha256'])
        out = genera_due_fasi(richiesta, catalogo, inizio=inizio)
        out['tempo_ms'] = (time.monotonic() - inizio) * 1000
        json.dump(out, sys.stdout, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        sys.stdout.write("\n")
    except Exception as errore:
        print(f"{type(errore).__name__}: {errore}", file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
