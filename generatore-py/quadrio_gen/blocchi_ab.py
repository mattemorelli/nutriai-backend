"""Blocchi esatti della persona: selezioni, quantità e posizioni nel pasto."""
import copy
import math
from collections import Counter
from fractions import Fraction as F
from . import regole as R


def intero(value, label, minimo=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimo:
        raise ValueError('Blocco non valido: ' + label)
    return value


def normalizza(blocks, richiesti=None):
    if not isinstance(blocks, list):
        raise ValueError('bloccati deve essere una lista')
    rows = []; full_days = set(); cells = set()
    for block in blocks:
        if not isinstance(block, dict):
            raise ValueError('Blocco non valido')
        day = intero(block.get('giorno'), 'giorno', 1)
        if day > 7:
            raise ValueError('Giorno bloccato fuori settimana')
        if 'pasti' in block:
            if set(block) != {'giorno', 'pasti'} or day in full_days or any(d == day for d, _, _ in cells):
                raise ValueError('Giorno bloccato duplicato o ambiguo')
            meals = block['pasti']
            necessari = {'colazione','pranzo','cena'} if richiesti is None else set(richiesti[day])
            if not isinstance(meals, list) or necessari and not meals:
                raise ValueError('Pasti del giorno bloccato assenti')
            names = [m.get('id') for m in meals if isinstance(m, dict)]
            if len(names) != len(meals) or len(set(names)) != len(names) or not necessari <= set(names):
                raise ValueError('Giorno bloccato incompleto o con pasti duplicati')
            full_days.add(day)
            for meal in meals:
                if not isinstance(meal.get('piatti'), list) or not meal['piatti']:
                    raise ValueError('Piatto del giorno bloccato assente')
                for position, dish in enumerate(meal['piatti']):
                    rows.append({'giorno': day, 'pasto': meal['id'], 'posizione': position, 'piatto': copy.deepcopy(dish)})
        else:
            if set(block) != {'giorno', 'pasto', 'posizione', 'piatto'}:
                raise ValueError('Casella bloccata non valida')
            position = intero(block['posizione'], 'posizione')
            key = (day, block['pasto'], position)
            if day in full_days or key in cells:
                raise ValueError('Casella bloccata duplicata o ambigua')
            cells.add(key); rows.append(copy.deepcopy(block))
    for row in rows:
        meal = row['pasto']; position = row['posizione']; dish = row['piatto']
        if meal not in ('colazione', 'pranzo', 'cena', 'spuntino_1', 'spuntino_2', 'spuntino_3') or position > 3 or meal not in ('pranzo', 'cena') and position != 0:
            raise ValueError('Posizione bloccata non ammessa')
        if not isinstance(dish, dict) or not isinstance(dish.get('dish_id'), str) or not isinstance(dish.get('ingredienti'), list) or not dish['ingredienti']:
            raise ValueError('Piatto bloccato incompleto')
    if len({(r['giorno'], r['pasto'], r['piatto']['dish_id']) for r in rows}) != len(rows):
        raise ValueError('Lo stesso piatto non può occupare due posizioni bloccate nel pasto')
    return rows, full_days


def quantizzato(value, scale, label):
    if isinstance(value, bool) or not isinstance(value, (int, float, F)) or not math.isfinite(float(value)) or value < 0:
        raise ValueError('Quantità bloccata non valida: ' + label)
    result = round(F(str(value)) * scale)
    if abs(float(F(result, scale) - F(str(value)))) > 1e-8:
        raise ValueError('Quantità non rappresentabile senza cambiare il blocco: ' + label)
    return result


def ingredienti(dish):
    amounts = Counter()
    for i in dish['ingredienti']:
        if not isinstance(i, dict) or not isinstance(i.get('food_id'), str):
            raise ValueError('Ingrediente bloccato non valido')
        g = i.get('grammi')
        if isinstance(g, bool) or not isinstance(g, (int, float)) or not math.isfinite(g) or g < 0:
            raise ValueError('Grammi del blocco non validi')
        amounts[i['food_id']] += F(str(g))
    return amounts


def fissa(w, row):
    dish = row['piatto']; rid = dish['dish_id']; day = row['giorno']; meal = row['pasto']
    available = {v.ricetta.riga['id']: v for v in w.pasti.get((day, meal), [])}
    amounts = ingredienti(dish)
    if rid.startswith('colazione_composta:'):
        import hashlib
        components = dish.get('componenti_colazione')
        if meal != 'colazione' or not isinstance(components, list) or len(components) != 3 or set(components) != set(amounts):
            raise ValueError('Colazione componibile bloccata non valida')
        expected = 'colazione_composta:' + hashlib.sha256('|'.join(sorted(components)).encode()).hexdigest()[:20]
        if rid != expected:
            raise ValueError('Identificativo della colazione bloccata incoerente')
        selected = []
        for fid in components:
            v = available.get('componente:' + fid)
            if v is None:
                raise ValueError('Componente bloccato incompatibile con la persona o il catalogo: ' + fid)
            q = quantizzato(amounts[fid] / v.ricetta.peso, R.FATTORE_SCALA, fid)
            w.regola('scelte_utente', v.scelta == 1); w.regola('scelte_utente', v.fattore == q)
            w.hint_blocchi.update({v.scelta.index: 1, v.fattore.index: q})
            selected.append(v.ricetta.riga['id'])
        return selected
    v = available.get(rid)
    if v is None:
        raise ValueError('Piatto bloccato incompatibile con la persona o il catalogo: ' + rid)
    factor = dish.get('fattore_scala')
    if not isinstance(factor, dict) or set(factor) != {'numeratore', 'denominatore'}:
        raise ValueError('Manca il fattore esatto del piatto bloccato')
    numerator = intero(factor['numeratore'], 'numeratore', 1); denominator = intero(factor['denominatore'], 'denominatore', 1)
    q = F(numerator * R.FATTORE_SCALA, denominator)
    if q.denominator != 1:
        raise ValueError('Fattore bloccato non rappresentabile')
    original = Counter()
    for i in v.ricetta.ingredienti:
        original[i['food_id']] += F(str(i['grams'])) * F(numerator, denominator)
    if set(original) != set(amounts):
        raise ValueError('Ingredienti bloccati diversi dalla ricetta corrente')
    for fid, expected in original.items():
        if fid in v.oli:
            if amounts[fid] > expected + F(1, 100_000_000):
                raise ValueError('Olio bloccato aumentato rispetto alla ricetta')
            oil = quantizzato(amounts[fid], R.SCALA_OLIO, fid)
            w.regola('scelte_utente', v.oli[fid] == oil)
            w.hint_blocchi[v.oli[fid].index] = oil
        elif abs(float(amounts[fid] - expected)) > 1e-8:
            raise ValueError('Grammi bloccati diversi dal fattore esatto')
    w.regola('scelte_utente', v.scelta == 1); w.regola('scelte_utente', v.fattore == int(q))
    w.hint_blocchi.update({v.scelta.index: 1, v.fattore.index: int(q)})
    return [rid]


def aggiungi(w):
    richiesti = {g: w.calendario.pasti_richiesti(g) for g in range(1,8)} if getattr(w,'parziale',False) else None
    rows, full_days = normalizza(w.profilo.get('bloccati', []), richiesti)
    w.hint_blocchi = {}
    selected = {}; positions = {}
    for row in rows:
        key = row['giorno'], row['pasto']
        selected.setdefault(key, set()).update(fissa(w, row))
        positions[key] = max(positions.get(key, -1), row['posizione'])
    for key, last in positions.items():
        if key[1] in ('pranzo', 'cena'):
            w.regola('scelte_utente', sum(v.scelta for v in w.pasti[key]) >= last + 1)
    for (day, meal), choices in w.pasti.items():
        if day in full_days:
            keep = selected.get((day, meal), set())
            for v in choices:
                if v.ricetta.riga['id'] not in keep:
                    w.regola('scelte_utente', v.scelta == 0)
                    w.hint_blocchi.update({x.index: 0 for x in [v.scelta, v.fattore, *v.oli.values()]})
    w.blocchi_applicati = rows


def riordina(plan, rows):
    """Ordina soltanto la rappresentazione; scelte e grammi sono già vincolati."""
    for day in plan['giorni']:
        for meal in day['pasti']:
            fixed = {r['posizione']: r['piatto']['dish_id'] for r in rows if r['giorno'] == day['giorno'] and r['pasto'] == meal['id']}
            if not fixed:
                continue
            dishes = meal['piatti']; byid = {d['dish_id']: d for d in dishes}
            if len(byid) != len(dishes) or any(i >= len(dishes) or rid not in byid for i, rid in fixed.items()):
                raise ValueError('Ricontrollo dei blocchi: posizione o piatto non rispettato')
            rest = iter(d for d in dishes if d['dish_id'] not in set(fixed.values()))
            meal['piatti'] = [byid[fixed[i]] if i in fixed else next(rest) for i in range(len(dishes))]
    return plan


def verifica_piano(plan, blocks):
    copertura = plan.get('copertura', {}).get('giorni', [])
    richiesti = {g['giorno']: g['richiesti'] for g in copertura}
    rows, full_days = normalizza(blocks, richiesti or None)
    actual = {(d['giorno'], m['id']): m['piatti'] for d in plan['giorni'] for m in d['pasti']}
    for row in rows:
        key = row['giorno'], row['pasto']; position = row['posizione']; expected = row['piatto']
        dishes = actual.get(key, [])
        if position >= len(dishes) or dishes[position]['dish_id'] != expected['dish_id']:
            raise ValueError('Ricontrollo blocchi: piatto o posizione cambiati')
        aa = ingredienti(dishes[position]); ee = ingredienti(expected)
        if set(aa) != set(ee) or any(abs(float(aa[fid] - ee[fid])) > 1e-8 for fid in ee):
            raise ValueError('Ricontrollo blocchi: grammi cambiati')
    for day in full_days:
        expected = {(r['pasto'], r['posizione']) for r in rows if r['giorno'] == day}
        observed = {(meal, position) for (d, meal), dishes in actual.items() if d == day for position in range(len(dishes))}
        if expected != observed:
            raise ValueError('Ricontrollo blocchi: giorno intero cambiato')
