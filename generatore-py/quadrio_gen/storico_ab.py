"""Esiti passati come preferenze esplicite, mai come esclusioni."""
from collections import Counter, defaultdict
from itertools import product
import hashlib


def pesi(events):
    if not isinstance(events, list):
        raise ValueError('storico_esiti deve essere una lista')
    cooked = Counter(); avoided = Counter()
    for event in events:
        if not isinstance(event, dict) or set(event) != {'dish_id', 'esito'}:
            raise ValueError('Ogni esito richiede soltanto dish_id ed esito')
        rid = event['dish_id']; status = event['esito']
        if not isinstance(rid, str) or not rid.strip() or status not in ('cucinato', 'cambiato', 'saltato'):
            raise ValueError('dish_id o esito non valido')
        if status == 'cucinato':
            cooked[rid] += 1
        else:
            avoided[rid] += 1
    return {rid: -min(30, 10 * avoided[rid]) if avoided[rid] else min(3, cooked[rid])
            for rid in sorted(set(cooked) | set(avoided))}


def coefficiente(score):
    # Il premio dei cucinati è deliberatamente lieve. Nessun coefficiente
    # aggiunge vincoli; tutti i nutrienti obbligatori e la varietà restano tali.
    return score * (10_000 if score < 0 else .1)


def colazioni_storiche(w, ids):
    composed = {rid for rid in ids if rid.startswith('colazione_composta:')}
    if not composed:
        return
    byday = defaultdict(dict)
    kinds = {'latte': set(), 'base': set(), 'frutta': set()}
    for v in getattr(w, 'componenti', []):
        fid = v.ricetta.riga['_ab_componente']; gr = w.catalogo.classificazione[fid]['gruppo']
        kind = 'latte' if gr in ('latte', 'yogurt') else 'base' if gr in ('cereali_colazione', 'fette_biscottate', 'biscotti_secchi') else 'frutta'
        byday[v.giorno][fid] = v.scelta
        kinds[kind].add(fid)
    for foods in product(*(sorted(kinds[k]) for k in ('latte', 'base', 'frutta'))):
        rid = 'colazione_composta:' + hashlib.sha256('|'.join(sorted(foods)).encode()).hexdigest()[:20]
        if rid in composed:
            yield rid, [(day, [choices[fid] for fid in foods])
                        for day, choices in sorted(byday.items()) if all(fid in choices for fid in foods)]


def aggiungi(w):
    weights = pesi(w.profilo.get('storico_esiti', []))
    w.storico_pesi = weights
    w.storico_termini = []
    for v in w.voci:
        score = weights.get(v.ricetta.riga['id'], 0)
        if score:
            w.storico_termini.append((v.scelta, -coefficiente(score)))

    unresolved = set(weights) - {v.ricetta.riga['id'] for v in w.voci}
    for rid, days in colazioni_storiche(w, unresolved):
        unresolved.discard(rid)
        for day, choices in days:
            z = w.m.new_bool_var(f'storico_colazione_{day}_{rid}')
            w.m.add_min_equality(z, choices)
            w.storico_termini.append((z, -coefficiente(weights[rid])))
    w.storico_non_riconosciuti = sorted(unresolved)
    w.preferenze_ab.extend(c * x for x, c in w.storico_termini)


def riepilogo(plan, weights):
    used = {d['dish_id'] for day in plan.get('giorni', []) for meal in day['pasti'] for d in meal['piatti']}
    return {'modalita': 'preferenze_senza_esclusioni', 'pesi': weights,
            'piatti_da_evitare_presenti': sorted(rid for rid in used if weights.get(rid, 0) < 0),
            'piatti_cucinati_presenti': sorted(rid for rid in used if weights.get(rid, 0) > 0)}
