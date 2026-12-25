"""Filtro «piatto normale» (dati/notte/REGOLE-PIATTI.md, parte I): ogni piatto solo a chi lo mangerebbe davvero.

Il campo esplicito di ogni piatto e componente sta in dati/piatti-per-chi.json, mai dedotto dal nome.
"""
import json
from pathlib import Path

from . import regole as R

TABELLA = json.loads((Path(__file__).parents[1] / 'dati/piatti-per-chi.json').read_text())
PANCAKE = frozenset(i for i, r in TABELLA['piatti'].items() if r.get('pancake'))
PANCAKE_MAX = TABELLA['pancake_max_settimana']
_CATEGORIE = {'glutine': 'glutine', 'lattosio': 'latte', 'proteine_latte': 'latte', 'latticini': 'latte',
              'uova': 'uova', 'soia': 'soia'}


def evita(profilo):
    """Che cosa evita la persona fra glutine, latte, uova e soia. «Non gradito, se si può» non basta."""
    out = {'latte', 'uova'} if profilo.get('dieta') == 'vegano' else set()
    for v in profilo.get('vincoli', []):
        c = v.get('categoria')
        if c and (v.get('tipo'), v.get('severita')) != ('non_gradito', 'preferibile'):
            c = ' '.join(str(c).casefold().replace('_', ' ').replace('-', ' ').split())
            out.add(_CATEGORIE.get(R.ALIAS_VINCOLO.get(c, c).replace(' ', '_')))
    return out - {None}


def _riservati(voce, profilo):
    evitati = evita(profilo)
    return {i for i, r in TABELLA[voce].items()
            if r['per'] != 'tutti' and (r['per'] == 'nessuno' or not set(r['per']) <= evitati)}


def piatti_riservati(profilo):
    return _riservati('piatti', profilo)


def alimenti_riservati(profilo):
    return _riservati('alimenti', profilo)


def componenti_riservati(profilo):
    return _riservati('componenti_colazione', profilo)
