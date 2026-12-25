"""Metadati calcolati in Python dai dati della fotografia e classificazione offline."""
import re,json
from functools import lru_cache
from pathlib import Path
from . import regole as R

# Eccezione alla colazione approvata il 6 dicembre, identificata dal piatto di catalogo.
UOVA_STRAPAZZATE_CON_PANE = 'c0000001-0000-0000-0000-000000000004'


@lru_cache
def pane_a_colazione():
    """Elenco unico dei piatti col pane ammessi, letto anche dal giudice (banco/criteri-ab.js)."""
    return frozenset(json.loads((Path(__file__).parents[1] / 'dati/pane-colazione.json').read_text())['piatti'])


def pane_ammesso_a_colazione(dish_id):
    return dish_id in pane_a_colazione()


def gruppo_proteico(ingredienti,catalogo):
    valori=[(catalogo.foods[i['food_id']]['protein_100g']*i['grams']/100,i) for i in ingredienti]
    valori=sorted((v for v in valori if v[0]>0),key=lambda v:-v[0])
    if valori:
        p,i=valori[0]
        if p>=R.ANCORA_G or p/sum(v[0] for v in valori)>=R.ANCORA_FRAZIONE:
            cats=catalogo.categorie.get(i['food_id'],[])
            for gruppo,cc in R.GRUPPI_PROTEICI:
                if any(c in cats for c in cc):return gruppo
    gruppi={catalogo.classificazione[i['food_id']]['gruppo_regex'] for i in ingredienti if i['grams']>=R.REGEX_PESO}
    return next((g for g in R.REGEX_ORDINE if g in gruppi),None)

def pronto(d,ingredienti,catalogo):
    passi=d.get('steps') or []
    if not isinstance(passi,str):passi=json.dumps(passi,ensure_ascii=False,separators=(',',':'))
    return all(catalogo.classificazione[i['food_id']]['gruppo'] in R.PRONTI_GRUPPI or re.search(R.PRONTI_NOMI,catalogo.foods[i['food_id']].get('name_it') or catalogo.foods[i['food_id']]['name'],re.I|re.ASCII) for i in ingredienti) and not re.search(R.COTTURA,passi,re.I)

def modello(piatti):
    # banco/catalogo.js:36-46, inclusa la decisione 2C.
    principali=[p for p in piatti if p['slot'] in ('primo','secondo')]
    ruoli={r for p in piatti for r in p['ruoli_coperti'] if r!='proteina_principale' or p['slot']!='contorno'}
    if not {'proteina_principale','verdura'}<=ruoli:return None
    if len(principali)==1 and {'proteina_principale','base_amidacea'}<=set(principali[0]['ruoli_coperti']) and all(p is principali[0] or p['slot']=='contorno' for p in piatti):return 'piatto_unico'
    primo=any(p['slot']=='primo' and 'proteina_principale' not in p['ruoli_coperti'] for p in piatti)
    secondo=any(p['slot']=='secondo' and 'proteina_principale' in p['ruoli_coperti'] for p in piatti)
    if primo and secondo and 'base_amidacea' in ruoli:return 'completo'
    if secondo and not any(p['slot']=='primo' for p in piatti):return 'secondo_contorno'
    return None

def minuti_pasto(tipo,giorno,profilo):
    if tipo=='colazione':return R.COLAZIONE_MIN
    if tipo=='spuntino':return R.SPUNTINO_MIN
    if giorno>5:return max(R.WEEKEND_MIN,min(R.WEEKEND_MAX,profilo['cena_min']+R.WEEKEND_EXTRA))
    return R.PRANZO_FERIALE if tipo=='pranzo' else profilo['cena_min']


def pranzo_fuori_il(profilo,giorno):
    # Il calendario esplicito serve ai profili temporanei del blocco 4.
    # Il booleano preesistente conserva esattamente i soli giorni feriali.
    giorni=profilo.get('pranzo_fuori_giorni')
    return giorno in giorni if giorni is not None else bool(profilo['pranzo_fuori'] and giorno<=5)
