"""Esclusioni alimentari richieste per la lista di specie a rischio."""
import json
from functools import lru_cache
from pathlib import Path

from .blocchi_ab import normalizza as normalizza_blocchi
from .calendario import da_profilo


@lru_cache
def _elenco():
    percorso = Path(__file__).parents[1] / 'dati' / 'sostenibili.json'
    return json.loads(percorso.read_text(encoding='utf-8'))


def attivi(request):
    valore = request.get('sostenibili', False)
    if type(valore) is not bool:
        raise ValueError('sostenibili deve essere un booleano')
    return valore


def _alimenti(catalogo):
    return [voce for voce in _elenco() if voce['food_id'] in catalogo.foods]


def vincoli(catalogo):
    return [
        {'alimento': voce['food_id'], 'tipo': 'altro', 'severita': 'assoluto', 'origine': 'sostenibili'}
        for voce in _alimenti(catalogo)
    ]


def riepilogo(catalogo):
    alimenti = _alimenti(catalogo)
    vietati = {voce['food_id'] for voce in alimenti}
    tabelle = catalogo.fotografia['tabelle']
    per_piatto = {}
    for ing in tabelle['dish_ingredients']['righe']:
        if ing['food_id'] in vietati:
            per_piatto.setdefault(ing['dish_id'], set()).add(ing['food_id'])
    piatti = [
        {'dish_id': p['id'], 'nome': p['name'], 'food_id': sorted(per_piatto[p['id']])}
        for p in sorted(tabelle['dishes']['righe'], key=lambda p: p['id'])
        if p['id'] in per_piatto
    ]
    return {'alimenti_esclusi': alimenti, 'piatti_esclusi': piatti}


def blocchi_incompatibili(request, riepilogo):
    profilo = request['profilo']
    cal = da_profilo(profilo)
    blocchi, _ = normalizza_blocchi(request.get('bloccati', profilo.get('bloccati', [])),
                                    {g: cal.pasti_richiesti(g) for g in range(1, 8)})
    piatti = {p['dish_id'] for p in riepilogo['piatti_esclusi']}
    alimenti = {a['food_id'] for a in riepilogo['alimenti_esclusi']}
    return any(b['piatto']['dish_id'] in piatti or
               any(i['food_id'] in alimenti for i in b['piatto']['ingredienti'])
               for b in blocchi)


def contiene_esclusi(piano, riepilogo):
    alimenti = {a['food_id'] for a in riepilogo['alimenti_esclusi']}
    return any(i['food_id'] in alimenti
               for giorno in piano['giorni'] for pasto in giorno['pasti']
               for piatto in pasto['piatti'] for i in piatto['ingredienti'])


def annota_mancanza(out, *, piatti_bloccati=False):
    motivo = out['motivo']
    if piatti_bloccati:
        it = 'Un piatto bloccato contiene un alimento escluso dalla scelta sostenibile.'
        en = 'A locked dish contains a food excluded by the sustainability setting.'
    elif motivo.get('chiusura') in ('impossibile_capacita', 'impossibilita_dimostrata'):
        it = 'Con la scelta sostenibile e le altre regole non riusciamo a preparare una settimana di pasti.'
        en = 'We cannot plan a week of meals with the sustainability setting and the other rules.'
    else:
        if motivo.get('frase'):
            return
        it = 'La ricerca non ha trovato un piano che rispetti la scelta sostenibile.'
        en = 'The search did not find a plan that respects the sustainability setting.'
        motivo.update(frase=it, frase_en=en, spiegazione=[it, *motivo['spiegazione']])
        return
    motivo.update(codice_app='SOSTENIBILI_INCOMPATIBILI', frase=it, frase_en=en)
