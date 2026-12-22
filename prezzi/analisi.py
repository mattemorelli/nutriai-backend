"""Fase 4: costo dei piatti e delle settimane del banco (solo misura).

Uso: python3 prezzi/analisi.py <cartella risultati>... > prezzi/analisi-fase4.json
Le cartelle sono quelle di banco/risultati/ (una per mese). Legge risultati.json,
il listino del generatore (media italiana) e i coefficienti per catena.
"""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
CATALOGO = RADICE / 'banco/catalogo/2026-12-06-allergeni.json'
GEN = ('mediterraneo_generico', 'asia_generico', 'latino_generico', 'centro_nord_generico')


def listino():
    d = json.load(open(RADICE / 'generatore-py/dati/prezzi-alimenti.json'))
    return {k: v['eur_per_g'] for k, v in d['prezzi'].items()}


def coefficienti():
    return {c['catena']: c['coefficiente'] for c in json.load(open(RADICE / 'prezzi/coefficienti_catena.json'))
            if c['catena'] != 'Listini rilevati'}


def costo_ingredienti(ingr, prezzi, chiave_g):
    costo, senza, tot = 0.0, 0.0, 0.0
    for i in ingr:
        g = float(i[chiave_g] or 0)
        tot += g
        p = prezzi.get(i['food_id'])
        if p is None:
            senza += g
        else:
            costo += g * p
    return costo, senza, tot


def costo_piatti(prezzi):
    c = json.load(open(CATALOGO))['tabelle']
    dishes = {d['id']: d for d in c['dishes']['righe']}
    pool = {i for i, d in dishes.items() if 'it' in (d.get('mercati') or []) and
            (d['paese'] == 'italia' or d['paese'] in GEN and d['profilo'] == 'neutro')}
    ingr = defaultdict(list)
    for r in c['dish_ingredients']['righe']:
        if r['dish_id'] in pool:
            ingr[r['dish_id']].append(r)
    out = []
    for did, rr in ingr.items():
        costo, senza, tot = costo_ingredienti(rr, prezzi, 'grams')
        d = dishes[did]
        out.append({'dish_id': did, 'nome': d['name'], 'slot': d['meal_slot'], 'grammi': round(tot),
                    'costo_eur': round(costo, 3), 'grammi_senza_prezzo': round(senza),
                    'copertura': round(1 - senza / tot, 3) if tot else 0})
    # componenti della colazione: una porzione standard come nel generatore (latte 125, base 30, frutta 150 g)
    return out


def settimane(cartelle, prezzi):
    out = []
    for cart in cartelle:
        r = json.load(open(Path(cart) / 'risultati.json'))
        prof = {p['id']: p for p in r['profili']}
        for g in r['generazioni']:
            piano = g['piano']
            riga = {'cartella': Path(cart).name, 'profilo': g['profilo'], 'seme': g['seme'],
                    'esito': g['valutazione']['esito'], 'tempo_ms': (g.get('tempi') or {}).get('parete_ms')}
            p = prof.get(g['profilo'], {})
            riga['kcal'] = p.get('kcal')
            riga['dieta'] = p.get('dieta')
            riga['inizio'] = (piano or {}).get('inizio_settimana')
            if not piano or piano.get('esito') != 'piano':
                out.append(riga)
                continue
            costo, senza, tot = 0.0, 0.0, 0.0
            per_gruppo = defaultdict(float)
            piatti = []
            for day in piano['giorni']:
                for meal in day['pasti']:
                    for dish in meal['piatti']:
                        c, s, t = costo_ingredienti(dish['ingredienti'], prezzi, 'grammi')
                        costo += c; senza += s; tot += t
                        piatti.append(dish['dish_id'])
                        for i in dish['ingredienti']:
                            per_gruppo[i.get('gruppo') or 'altro'] += float(i['grammi']) * prezzi.get(i['food_id'], 0)
            riga.update({'costo_eur': round(costo, 2), 'grammi_totali': round(tot), 'grammi_senza_prezzo': round(senza),
                         'copertura_grammi': round(1 - senza / tot, 4), 'piatti_distinti': len(set(piatti)),
                         'concessioni': len(piano.get('concessioni') or []),
                         'per_gruppo': {k: round(v, 2) for k, v in sorted(per_gruppo.items(), key=lambda x: -x[1])},
                         'budget': piano.get('budget')})
            out.append(riga)
    return out


def fascia(kcal):
    for lo, hi in ((0, 1800), (1800, 2300), (2300, 2800), (2800, 99999)):
        if lo <= kcal < hi:
            return f'{lo}-{hi - 1}' if hi < 99999 else f'{lo}+'


def riassunto(sett, coeff):
    ok = [s for s in sett if 'costo_eur' in s]
    per_fascia = defaultdict(list)
    for s in ok:
        per_fascia[fascia(s['kcal'])].append(s)
    lo_c, hi_c = min(coeff, key=coeff.get), max(coeff, key=coeff.get)
    rng = {}
    for f, ss in sorted(per_fascia.items()):
        cmin = min(ss, key=lambda s: s['costo_eur']); cmax = max(ss, key=lambda s: s['costo_eur'])
        rng[f] = {'settimane': len(ss), 'media_italiana_mediana': round(statistics.median(s['costo_eur'] for s in ss), 2),
                  'piu_economica': {'eur': round(cmin['costo_eur'] * coeff[lo_c], 2), 'catena': lo_c, 'profilo': cmin['profilo'], 'inizio': cmin['inizio']},
                  'piu_cara': {'eur': round(cmax['costo_eur'] * coeff[hi_c], 2), 'catena': hi_c, 'profilo': cmax['profilo'], 'inizio': cmax['inizio']},
                  'piu_cara_senza_crai': {'eur': round(cmax['costo_eur'] * max(v for k, v in coeff.items() if k != 'Crai'), 2)}}
    per_catena = {k: round(statistics.median(s['costo_eur'] for s in ok) * v, 2) for k, v in sorted(coeff.items(), key=lambda x: x[1])}
    per_prof = defaultdict(list)
    for s in ok:
        per_prof[s['profilo']].append(s)
    profili = sorted(({'profilo': k, 'kcal': v[0]['kcal'], 'dieta': v[0]['dieta'],
                       'costo_medio_eur': round(statistics.mean(x['costo_eur'] for x in v), 2),
                       'eur_per_1000_kcal_giorno': round(statistics.mean(x['costo_eur'] for x in v) / 7 / v[0]['kcal'] * 1000, 2),
                       'gruppi_piu_cari': list(v[0]['per_gruppo'].items())[:3]} for k, v in per_prof.items()),
                     key=lambda x: -x['costo_medio_eur'])
    return {'settimane_con_piano': len(ok), 'settimane_totali': len(sett),
            'copertura_grammi_min': min(s['copertura_grammi'] for s in ok),
            'copertura_grammi_media': round(statistics.mean(s['copertura_grammi'] for s in ok), 4),
            'costo_settimana_media_italiana': {'min': min(s['costo_eur'] for s in ok), 'mediana': round(statistics.median(s['costo_eur'] for s in ok), 2), 'max': max(s['costo_eur'] for s in ok)},
            'mediana_per_catena': per_catena, 'range_onboarding': rng, 'profili': profili}


def main():
    prezzi = listino()
    coeff = coefficienti()
    piatti = costo_piatti(prezzi)
    ben_coperti = [p for p in piatti if p['copertura'] >= 0.9]
    sett = settimane(sys.argv[1:], prezzi)
    out = {'piatti_totali': len(piatti), 'piatti_copertura_90': len(ben_coperti),
           'piatti_piu_cari': sorted(ben_coperti, key=lambda p: -p['costo_eur'])[:20],
           'piatti_piu_economici': sorted(ben_coperti, key=lambda p: p['costo_eur'])[:20],
           'piatti': piatti, 'riassunto': riassunto(sett, coeff) if any('costo_eur' in s for s in sett) else None,
           'settimane': sett}
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
