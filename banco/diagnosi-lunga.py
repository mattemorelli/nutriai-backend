"""Un caso senza piano: il piano esiste e non lo troviamo, oppure non esiste? (Fase 4, tempo davvero lungo)

Uso: python banco/diagnosi-lunga.py <cartella> P07/tutti P25/pranzo_e_cena/minima [...] [--minuti 20] [--allenta 40]
Cerca solo un piano valido nel gradino piu' largo, con tutti i core. Se non lo trova toglie una famiglia di regole
alla volta e dice quali bloccano. Scrive <cartella>/diagnosi.jsonl, una riga per prova.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generatore-py'))

from ortools.sat.python import cp_model
from quadrio_gen import ab, servizio_ab
from quadrio_gen.calendario import FLAG_QUOTA_MINIMA, da_profilo_banco
from quadrio_gen.catalogo import carica
from quadrio_gen.varieta_colazioni import aggiungi as varieta_colazioni

FAMIGLIE = {
    'calorie': ('calorie',), 'proteine': ('proteine_minime',), 'saturi': ('saturi',), 'sale': ('sale',),
    'zuccheri': ('zuccheri_liberi',), 'fibra_verdura': ('fibra', 'frutta_verdura'), 'micronutrienti': ('micronutriente_',),
    'tempo': ('tempo',), 'porzioni': ('porzioni',), 'olio': ('olio',), 'pane': ('pane',), 'modelli': ('modelli',),
    'quote': ('quota_',), 'varieta': ('varieta', 'ripetizioni', 'ingrediente'), 'spuntini': ('spuntini',),
    'qualita': ('voto_salute', 'piatti_occasionali', 'tecnica_feriali', 'carni_trasformate'),
}


def risolvi(req, cat0, secondi, tolte=()):
    cat, profilo, componenti = servizio_ab.prepara_richiesta(req, cat0)
    passo = ab.ultimo_passo(req)
    originale, viste = ab.ModelloAB.regola, set()

    def regola(w, gruppo, espressione):
        viste.add(gruppo)
        return originale(w, gruppo, True if gruppo.startswith(tuple(tolte)) and tolte else espressione)

    ab.ModelloAB.regola = regola
    t0 = time.monotonic()
    try:
        with ab.contesto(profilo, passo, componenti):
            w = ab.ModelloAB(cat, profilo, req['seme'], req['protein_g_min'], step=passo)
            if w.varieta_colazioni_metodo == 'tagli_validi':
                varieta_colazioni(w)
                w.varieta_colazioni_metodo = 'codice'
            solver = cp_model.CpSolver()
            solver.parameters.num_workers = 10
            solver.parameters.random_seed = req['seme']
            solver.parameters.max_time_in_seconds = secondi
            with ab.sola_fattibilita(w.m):
                stato = solver.solve(w.m)
            out = {'stato': stato.name, 'secondi': round(time.monotonic() - t0, 1), 'gradino': passo}
            if stato in (cp_model.OPTIMAL, cp_model.FEASIBLE) and not tolte:
                piano = servizio_ab.verifica_e_formatta(req, w, t0, [], ab.scelte_risolte(w, solver), solver, stato)
                out['piano'] = piano
    finally:
        ab.ModelloAB.regola = originale
    return out, viste


def main():
    a = argparse.ArgumentParser()
    a.add_argument('cartella', type=Path)
    a.add_argument('casi', nargs='+')
    a.add_argument('--minuti', type=float, default=20)
    a.add_argument('--allenta', type=float, default=40)
    o = a.parse_args()
    o.cartella.mkdir(parents=True, exist_ok=True)
    file = ROOT / json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())['file']
    cat0 = carica(str(file), hashlib.sha256(file.read_bytes()).hexdigest())
    profili = {p['id']: p for f in ('persone-e2', 'profili-realistici-non-graditi', 'profili')
               for p in json.loads((ROOT / f'banco/{f}.json').read_text())}
    for caso in o.casi:
        idp, scelta, *resto = caso.split('/')
        p = {k: v for k, v in {'inizio_settimana': '2026-12-21', **profili[idp]}.items() if k not in ('scelta', 'seme')}
        p['calendario'] = da_profilo_banco(p, scelta=scelta).come_dict()
        if 'minima' in resto:
            p[FLAG_QUOTA_MINIMA] = True
        req = {'profilo': p, 'kcal': p['kcal'], 'seme': 101, 'protein_g_min': None}

        def scrivi(prova, esito):
            piano = esito.pop('piano', None)
            if piano:
                (o.cartella / (caso.replace('/', '-') + '.json')).write_text(json.dumps(piano, ensure_ascii=False))
            riga = {'caso': caso, 'prova': prova, **esito}
            with open(o.cartella / 'diagnosi.jsonl', 'a') as f:
                f.write(json.dumps(riga) + '\n')
            print(json.dumps(riga), flush=True)

        esito, viste = risolvi(req, cat0, o.minuti * 60)
        trovato = esito['stato'] in ('OPTIMAL', 'FEASIBLE')
        scrivi('tutte le regole', esito)
        if trovato or not o.allenta:
            continue
        for nome, prefissi in FAMIGLIE.items():
            if any(v.startswith(prefissi) for v in viste):
                scrivi('senza ' + nome, risolvi(req, cat0, o.allenta, prefissi)[0])


if __name__ == '__main__':
    main()
