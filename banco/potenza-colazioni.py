"""Quante kcal può dare ogni colazione a una persona, dentro le regole del pasto (REGOLE-PIATTI.md, parte I).

Uso: python banco/potenza-colazioni.py BR-C11 BR-E14   (pancake a parte: al massimo 3 a settimana)
"""
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location('potenza', Path(__file__).with_name('potenza-pasti.py'))
potenza = importlib.util.module_from_spec(spec)
spec.loader.exec_module(potenza)
from quadrio_gen import ab, piatto_normale, regole as R, regole_pasti, servizio_ab
from quadrio_gen.calendario import da_profilo_banco


def main(ids):
    cat0, tutti = potenza.catalogo(), potenza.persone()
    for i in ids:
        p = {k: v for k, v in tutti[i].items() if k not in ('scelta', 'seme')}
        p.setdefault('inizio_settimana', '2026-12-21')
        p['calendario'] = da_profilo_banco(p, scelta='tutti').come_dict()
        cat, q, componenti = servizio_ab.prepara_richiesta({'profilo': p, 'kcal': p['kcal'], 'seme': 1, 'protein_g_min': None}, cat0)
        spuntini = p.get('numero_spuntini', 2)
        d = regole_pasti.divisore(spuntini)
        with ab.contesto(q, ab.ultimo_passo(q), componenti):
            w = ab.ModelloAB(cat, q, 1, None, step=ab.ultimo_passo(q), preferenze=False)
            piatti, gruppi = {}, {}
            for v in w.pasti[1, 'colazione']:
                r = v.ricetta
                kcal = float(r.nutrienti_base['kcal']) * regole_pasti.limiti_fattore(w, r, 'colazione')[1] / R.FATTORE_SCALA
                if r.riga.get('_ab_componente'):
                    gruppi.setdefault(r.riga['ruoli_coperti'][0], []).append((round(min(kcal, w.m.proto.variables[v.fattore.index].domain[1]*float(r.nutrienti_base['kcal'])/R.FATTORE_SCALA)), r.riga['name']))
                else:
                    tetto = w.m.proto.variables[v.fattore.index].domain[1] / R.FATTORE_SCALA
                    piatti[r.riga['name']] = (round(min(kcal, tetto*float(r.nutrienti_base['kcal']))), r.riga['id'] in piatto_normale.PANCAKE)
        print(i, p['kcal'], 'media minima', round(15*p['kcal']/d), 'giorno', round(13*p['kcal']/d), '-', round(22*p['kcal']/d))
        print('  sfusi:', sum(max(x)[0] for x in gruppi.values()), {k: sorted(x, reverse=True)[:3] for k, x in gruppi.items()})
        for pan in (False, True):
            print('  pancake:' if pan else '  altre:', sorted(((k, n) for n, (k, z) in piatti.items() if z == pan), reverse=True)[:12])


if __name__ == '__main__':
    main(sys.argv[1:])
