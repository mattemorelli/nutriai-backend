"""Quali piatti principali reggono le kcal minime di pranzo e cena, profilo per profilo (REGOLE-PASTI.md, punto 6).

Uso: python banco/potenza-pasti.py P20 P07 BR-E11 [--elenco]
Per ogni principale cerca il pasto più calorico possibile (contorni, pane e olio compresi) dentro le regole del
pasto, senza le regole del giorno e della settimana. Servono almeno 7 pranzi e 7 cene diversi, 14 in tutto.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generatore-py'))

from ortools.sat.python import cp_model
from quadrio_gen import ab, regole as R, regole_pasti, servizio_ab
from quadrio_gen.catalogo import carica
from quadrio_gen.modello import lin

REGOLE_DEL_PASTO = {'porzioni', 'tempo', 'modelli', 'scelte_utente', 'olio', 'pane', 'amido_unico', 'attrezzi',
                    'tecnica_feriali', 'voto_salute', 'piatti_occasionali', 'trasportabili', 'ripetizioni', 'olio_minimo'}


def catalogo():
    file = Path(os.environ.get('SETACCIO_FOTO') or ROOT / json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())['file'])
    return carica(str(file), hashlib.sha256(file.read_bytes()).hexdigest())


def persone():
    return {p['id']: p for f in ('persone-e2', 'profili-realistici-non-graditi', 'profili')
            for p in json.loads((ROOT / f'banco/{f}.json').read_text())}


def massimi(profilo, cat0, pasto):
    """{nome del principale: (kcal massime, proteine lì)} per quel pasto di lunedì."""
    p = {k: v for k, v in profilo.items() if k not in ('scelta', 'seme', 'calendario', 'numero_spuntini')}
    p.setdefault('inizio_settimana', '2026-12-21')
    porta = pasto == 'pranzo' and (p.get('pranzo_fuori') or 1 in (p.get('pranzo_fuori_giorni') or ()))
    stato = {q: 'fuori' for q in ('colazione', 'pranzo', 'cena')}
    p['calendario'] = {'scelta': 'solo_' + pasto, 'giorni_cucina': [1], 'stati': {
        g: {**stato, pasto: ('da_portare' if porta else 'a_casa') if g == 1 else 'fuori'} for g in range(1, 8)}}
    p['pranzo_fuori'], p['pranzo_fuori_giorni'] = porta, [1] if porta else []
    p['giorni_cucina'] = [1]
    req = {'profilo': p, 'kcal': p['kcal'], 'seme': 1, 'protein_g_min': None}
    cat, q, componenti = servizio_ab.prepara_richiesta(req, cat0)
    originale = ab.ModelloAB.regola
    ab.ModelloAB.regola = lambda w, g, e: originale(w, g, e if g in REGOLE_DEL_PASTO else True)
    out = {}
    try:
        with ab.contesto(q, ab.ultimo_passo(req), componenti):
            w = ab.ModelloAB(cat, q, 1, None, step=ab.ultimo_passo(req), preferenze=False)
            energia = lin([t for v in w.pasti[1, pasto] for t in v.nutrienti['kcal']])
            massimo = regole_pasti.limiti(pasto, p['kcal'], p.get('numero_spuntini') if p.get('numero_spuntini') is not None else 2)[1]
            w.m.add(energia <= int(massimo*R.SCALA_NUTRIENTI))
            for v in w.pasti[1, pasto]:
                if 'proteina_principale' not in (v.ricetta.riga.get('ruoli_coperti') or []) or v.ricetta.riga['meal_slot'] == 'contorno':
                    continue
                m = w.m.clone()
                m.add(m.get_bool_var_from_proto_index(v.scelta.index) == 1)
                m.maximize(energia)
                s = cp_model.CpSolver()
                s.parameters.num_workers = 1
                s.parameters.max_time_in_seconds = 1
                s.parameters.relative_gap_limit = .01
                if s.solve(m) in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                    prot = sum(s.value(x)*c for u in w.pasti[1, pasto] for x, c in u.nutrienti['proteine_g'])/R.SCALA_NUTRIENTI
                    out[v.ricetta.riga['name']] = (round(s.objective_value/R.SCALA_NUTRIENTI), round(prot))
    finally:
        ab.ModelloAB.regola = originale
    return out


def main(argomenti):
    elenco = '--elenco' in argomenti
    cat0, tutti = catalogo(), persone()
    for idp in (a for a in argomenti if not a.startswith('--')):
        p = tutti[idp]
        print(idp, p.get('descrizione', '')[:150])
        buoni = {}
        for pasto in ('pranzo', 'cena'):
            r = massimi(p, cat0, pasto)
            minimo = float(regole_pasti.limiti(pasto, p['kcal'], p.get('numero_spuntini') if p.get('numero_spuntini') is not None else 2)[0])
            ok = {n: x for n, x in r.items() if x[0] >= minimo}
            buoni[pasto] = set(ok)
            valori = sorted((x[0] for x in r.values()), reverse=True)
            print(f'  {pasto}: minimo {minimo:.0f}, arrivano {len(ok)} su {len(r)}; migliori {valori[:14]}')
            if elenco:
                for n, x in sorted(r.items(), key=lambda z: -z[1][0]):
                    print(f'    {"si" if n in ok else "no"} {x[0]} kcal {x[1]} g proteine  {n}')
        print(f'  principali diversi buoni in tutto: {len(buoni["pranzo"] | buoni["cena"])} (ne servono 14)', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
