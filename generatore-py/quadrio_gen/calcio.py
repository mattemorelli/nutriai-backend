"""Calcio della settimana quando è la persona a togliere dei pasti (decisione di Matteo del 25/12).

Un piano creato dall'app, una sostituzione e uno spostamento devono sempre arrivare al minimo.
Se la persona toglie pasti e con quelli rimasti non ci si arriva, la modifica si accetta con questo avviso.
"""
from fractions import Fraction

from .calendario import GIORNI, da_profilo

CODICE = 'CALCIO_BASSO_DOPO_CAMBIO'
CAMPO = 'calcium_mg_100g'


def previsto(piano, foods):
    """mg nella settimana. I piatti saltati non contano."""
    return sum((Fraction(str(i['grammi'])) * Fraction(str(foods[i['food_id']].get(CAMPO) or 0)) / 100
                for g in piano['giorni'] for m in g['pasti'] for d in m['piatti'] if d.get('stato') != 'saltato'
                for i in d['ingredienti']), Fraction(0))


def minimo(profilo):
    from .ab import target_micro
    return da_profilo(profilo).D * target_micro(profilo)[CAMPO]


def avviso(piano, foods, profilo):
    """L'avviso, oppure None se la settimana arriva al minimo."""
    mg, serve = previsto(piano, foods), minimo(profilo)
    if mg >= serve:
        return None
    return {
        'codice': CODICE,
        'frase': "Questa settimana il calcio è un po' basso, perché hai tolto dei pasti.",
        'frase_en': 'Calcium is a little low this week because you removed some meals.',
        'calcio_previsto_mg': round(float(mg), 1), 'calcio_minimo_mg': round(float(serve), 1),
    }


def con_avviso(piano, foods, profilo):
    piano['avvisi'] = [a for a in piano.get('avvisi', []) if not (isinstance(a, dict) and a.get('codice') == CODICE)]
    nota = avviso(piano, foods, profilo)
    if nota:
        piano['avvisi'].insert(0, nota)
    return piano


def pasti_tolti(richiesta, profilo):
    """La settimana aveva pasti che adesso non ci sono più."""
    origine = richiesta.get('calendario_origine')
    if origine is None:
        return False
    prima, ora = da_profilo({**profilo, 'calendario': origine}), da_profilo(profilo)
    return any(set(prima.pasti_richiesti(g)) - set(ora.pasti_richiesti(g)) for g in GIORNI)


def togli_vincolo(m, w):
    if w.vincolo_ar_calcio is not None:
        # Un AND vuoto è sempre vero e mantiene l'indice del vincolo.
        vincolo = m.proto.constraints[w.vincolo_ar_calcio]
        vincolo.clear_linear()
        vincolo.bool_and.literals.extend(())


def controlla(richiesta):
    """Operazione `controlla_calcio`: la settimana salvata, senza i piatti saltati."""
    from .calendario import con_quota_del_piano, normalizza
    from .catalogo import carica
    piano = richiesta['piano']
    profilo = con_quota_del_piano(normalizza(richiesta['profilo']), piano)
    foods = carica(richiesta['fotografia'], richiesta['fotografia_sha256']).foods
    return {'esito': 'calcio', 'avviso': avviso(piano, foods, profilo)}
