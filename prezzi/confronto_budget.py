"""Fase 5: confronto banco senza budget / con budget (solo misura).

Uso: python3 prezzi/confronto_budget.py base=<cartella>... basso=<cartella>... medio=... alto=...
Ogni argomento è livello=cartella di banco/risultati (un mese per cartella; ripetere
il livello per più mesi). Scrive JSON su stdout: per livello piani promossi,
tempo, concessioni, varietà, voto salute medio dei piatti, costo e esito budget.
"""
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from analisi import CATALOGO, costo_ingredienti, listino  # noqa: E402


def voti():
    c = json.load(open(CATALOGO))['tabelle']['dishes']['righe']
    return {d['id']: d.get('health_score') for d in c}


def righe(cartella, prezzi, voto):
    r = json.load(open(Path(cartella) / 'risultati.json'))
    for g in r['generazioni']:
        p = g['piano'] or {}
        x = {'profilo': g['profilo'], 'mese': Path(cartella).name, 'esito_banco': g['valutazione']['esito'],
             'piano': p.get('esito') == 'piano', 'tempo_s': ((g.get('tempi') or {}).get('parete_ms') or 0) / 1000}
        if x['piano']:
            piatti = [d for day in p['giorni'] for m in day['pasti'] for d in m['piatti']]
            costo = sum(costo_ingredienti(d['ingredienti'], prezzi, 'grammi')[0] for d in piatti)
            vv = [voto[d['dish_id']] for d in piatti if voto.get(d['dish_id']) is not None]
            x.update({'concessioni': len(p.get('concessioni') or []), 'gradino': (p.get('gradino') or {}).get('id'),
                      'piatti_distinti': len({d['dish_id'] for d in piatti}), 'voto_salute': st.mean(vv) if vv else None,
                      'costo_eur': costo, 'budget': p.get('budget')})
        yield x


def riassunto(rr):
    ok = [x for x in rr if x['piano']]
    b = [x['budget'] for x in ok if x.get('budget')]
    m = lambda k: round(st.mean(x[k] for x in ok), 2) if ok else None
    return {'settimane': len(rr), 'con_piano': len(ok),
            'promosse_banco': sum(x['esito_banco'] == 'PASSA' for x in rr),
            'tempo_medio_s': round(st.mean(x['tempo_s'] for x in rr), 1),
            'tempo_max_s': round(max(x['tempo_s'] for x in rr), 1),
            'con_concessioni': sum(x['concessioni'] > 0 for x in ok), 'concessioni_medie': m('concessioni'),
            'piatti_distinti_medi': m('piatti_distinti'), 'voto_salute_medio': m('voto_salute'),
            'costo_medio_eur': m('costo_eur'), 'costo_mediano_eur': round(st.median(x['costo_eur'] for x in ok), 2) if ok else None,
            'nel_budget': sum(x['esito'] == 'nel_budget' for x in b),
            'budget_troppo_basso': sum(x['esito'] == 'budget_troppo_basso' for x in b)}


def main():
    prezzi, voto = listino(), voti()
    per = defaultdict(list)
    for a in sys.argv[1:]:
        liv, cart = a.split('=', 1)
        per[liv].extend(righe(cart, prezzi, voto))
    out = {liv: riassunto(rr) for liv, rr in per.items()}
    # passaggi a concessioni causati dal budget: stesso profilo e mese, base senza concessioni
    for liv, rr in per.items():
        if liv == 'base' or len(rr) != len(per.get('base', [])):
            continue
        nuove = [(x['profilo'], x['mese']) for x, b in zip(rr, per['base'])
                 if x['piano'] and b['piano'] and x['concessioni'] > b['concessioni']]
        perse = [(x['profilo'], x['mese']) for x, b in zip(rr, per['base']) if b['piano'] and not x['piano']]
        out[liv]['concessioni_in_piu_per_budget'] = nuove
        out[liv]['piani_persi_per_budget'] = perse
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
