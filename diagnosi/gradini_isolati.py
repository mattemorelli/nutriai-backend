"""Misura le pubblicazioni di CP-SAT in un gradino A-B completo e isolato."""
from time import monotonic

INIZIO = monotonic()

import json
from pathlib import Path
import re
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd() / 'generatore-py'))

from ortools.sat.python import cp_model
from quadrio_gen import ab, due_fasi_calcio as df, servizio_ab, solve_scadenza as sc
from quadrio_gen.catalogo import carica
from quadrio_gen.main import blocca_rete

LIMITE_S = 180.


def misura(richiesta, catalogo, step, workers):
    fase = None
    pubblicazioni = []
    prepara = df._prepara_hint_integrale
    esegui = servizio_ab.esegui_modello
    leggi = sc._leggi_eventi

    def prepara_tracciato(w, *args):
        nonlocal fase
        fase = (w, 'hint_integrale')
        try:
            return prepara(w, *args)
        finally:
            fase = None

    def esegui_tracciato(req, w, *args, **kwargs):
        nonlocal fase
        fase = (w, 'solve_integrale')
        try:
            return esegui(req, w, *args, **kwargs)
        finally:
            fase = None

    def leggi_tracciato(file):
        eventi = leggi(file)
        if fase is not None:
            w, origine = fase
            candidati = [e for e in eventi if e['tipo'] == 'candidato']
            if not candidati:
                # Il valore finale può essere pubblicato senza passare dal callback.
                candidati = [e for e in eventi if e['tipo'] == 'fine'
                             and re.search(r'^status: (FEASIBLE|OPTIMAL)$', e['risposta'], re.M)]
            for e in candidati:
                secondi = e['istante'] - INIZIO
                if 0 <= secondi <= LIMITE_S:
                    pubblicazioni.append((secondi, origine, file.parent.name, w, e))
        return eventi

    scadenza = INIZIO + LIMITE_S - df.MARGINE_COORDINATORE_S
    with (patch.object(df, '_prepara_hint_integrale', prepara_tracciato),
          patch.object(servizio_ab, 'esegui_modello', esegui_tracciato),
          patch.object(sc, '_leggi_eventi', leggi_tracciato),
          sc.entro(scadenza - df.RISERVA_USCITA_S) as traccia):
        out = df._cerca_gradino(richiesta, catalogo, INIZIO, scadenza, step, workers)
    fine_ricerca = monotonic() - INIZIO
    pubblicazioni.sort(key=lambda p: p[0])
    candidati = []
    for numero, (secondi, origine, solve, w, evento) in enumerate(pubblicazioni, 1):
        risposta = sc._risposta(evento['risposta'])
        if risposta.status not in (cp_model.FEASIBLE, cp_model.OPTIMAL) or not risposta.solution:
            raise ValueError(f'Pubblicazione senza una soluzione completa al solve {solve}')
        candidati.append({'numero': numero, 'arrivo_s': secondi, 'origine': origine, 'solve': solve,
                          'fonte': evento['tipo'], 'stato_cp_sat': risposta.status.name})
        if numero not in (1, len(pubblicazioni)):
            continue
        solver = sc.SolverConScadenza(scadenza, [], None, None)
        solver._risposta = risposta
        componenti = ['componente:' + fid for fid, food in w.catalogo.foods.items() if food.get('componente_colazione')]
        with ab.contesto(w.profilo, w.step, componenti, concesse=w.concesse):
            try:
                scelte = ab.scelte_risolte(w, solver)
                inizio_formato = monotonic()
                piano = servizio_ab.verifica_e_formatta(richiesta, w, INIZIO, [], scelte, solver, risposta.status)
                # Il giudice vede il tempo reale della pubblicazione più il ricontrollo, senza l'attesa della misura.
                piano['tempo_ms'] = (secondi + monotonic() - inizio_formato) * 1000
                candidati[-1]['piano'] = piano
            except ValueError as e:
                candidati[-1]['errore_formato'] = str(e)

    if out['esito'] == 'piano' and not candidati:
        raise ValueError('Piano restituito senza una pubblicazione integrale registrata')
    return {'stato': 'FEASIBLE' if out['esito'] == 'piano' else out['motivo']['status'],
            'stato_cp_sat_consegnato': out['diagnostica']['settimana'][0]['status'] if out['esito'] == 'piano' else None,
            'piano_consegnato': out if out['esito'] == 'piano' else None,
            'fine_ricerca_s': fine_ricerca, 'candidati': candidati,
            'solve': len(traccia), 'tentativi': len(out['diagnostica']['due_fasi_tentativi'])}


def main():
    blocca_rete()
    richiesta = json.load(sys.stdin)
    step, workers = map(int, sys.argv[1:])
    if step not in (0, ab.PASSO_C, ab.ULTIMO_PASSO) or not 1 <= workers or richiesta['seme'] != 101:
        raise ValueError('Parametri di misura inattesi')
    if step == ab.ULTIMO_PASSO and richiesta['kcal'] < ab.SOGLIA_ALTA:
        raise ValueError('Gradino D fuori perimetro')
    catalogo = carica(richiesta['fotografia'], richiesta['fotografia_sha256'])
    print(json.dumps(misura(richiesta, catalogo, step, workers), ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
