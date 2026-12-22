"""Esiti passati: preferenze, tranne due «non mi piace», che escludono il piatto."""
from collections import Counter, defaultdict
from itertools import product
import hashlib

SOGLIA_RIFIUTO = 2  # come genera.js


def rifiutati(events):
    """I piatti segnati «non mi piace» almeno due volte: non si ripropongono."""
    conta = Counter(e['dish_id'] for e in events if e['esito'] == 'non_piaciuto')
    return {rid for rid, n in conta.items() if n >= SOGLIA_RIFIUTO}


def pesi(events):
    if not isinstance(events, list):
        raise ValueError('storico_esiti deve essere una lista')
    cooked = Counter(); avoided = Counter()
    for event in events:
        if not isinstance(event, dict) or set(event) != {'dish_id', 'esito'}:
            raise ValueError('Ogni esito richiede soltanto dish_id ed esito')
        rid = event['dish_id']; status = event['esito']
        if not isinstance(rid, str) or not rid.strip() or status not in ('cucinato', 'cambiato', 'saltato', 'non_piaciuto'):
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


def vieta_rifiutati(w):
    vietati = rifiutati(w.profilo.get('storico_esiti', []))
    if not vietati:
        return
    # Restano solo dove la persona li ha bloccati o dove sono già nel piano da modificare.
    from .blocchi_ab import normalizza
    presenti = {tuple(x) for x in w.profilo.get('_piatti_presenti', [])}
    richiesti = {g: () for g in range(1, 8)}
    presenti |= {(r['giorno'], r['pasto'], r['piatto']['dish_id'])
                 for r in normalizza(w.profilo.get('bloccati', []), richiesti)[0]}
    for v in w.voci:
        rid = v.ricetta.riga['id']
        if rid in vietati and (v.giorno, v.pasto, rid) not in presenti:
            w.m.add(v.scelta == 0)
    for rid, days in colazioni_storiche(w, vietati):
        for day, choices in days:
            if (day, 'colazione', rid) not in presenti:
                w.m.add(sum(choices) <= len(choices) - 1)


def aggiungi(w):
    weights = pesi(w.profilo.get('storico_esiti', []))
    vieta_rifiutati(w)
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
    return {'modalita': 'preferenze_ed_esclusione_dopo_due_rifiuti', 'pesi': weights,
            'piatti_da_evitare_presenti': sorted(rid for rid in used if weights.get(rid, 0) < 0),
            'piatti_cucinati_presenti': sorted(rid for rid in used if weights.get(rid, 0) > 0)}
