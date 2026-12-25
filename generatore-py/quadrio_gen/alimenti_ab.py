"""Interpretazione prudente del brief:frutta fresca e verdure,senza succhi.

Non cambia la fotografia o le categorie allergeniche. I pelati interi
conservati nel proprio succo restano verdura:si usa il nome italiano
principale,non una parola della descrizione del liquido di governo.
"""
import re
from fractions import Fraction
from math import lcm

from . import regole as R

def succo(food):
 name=(food.get('name_it')or food.get('name')or'').split(',')[0]
 return bool(re.search(r'\b(succo|succhi|juice)\b',name,re.I))

# L'avocado ha il tetto delle verdure ma il giudice non lo conta nei 400 g di frutta e verdura al giorno.
FUORI_DAI_400_G=frozenset({'171705'})

def frutta_verdura(food,gruppo):
 return gruppo in('verdura','frutta_fresca')and food.get('id')not in FUORI_DAI_400_G and not succo(food)


def frutta_fresca(food, gruppo):
    return gruppo == 'frutta_fresca' and not succo(food)


def aggiungi_tetto_frutta(w):
    """Somma i grammi di frutta fresca delle portate di ogni pasto."""
    from .modello import lin

    masse = {}
    cat = w.catalogo
    for voci in w.pasti.values():
        termini = []
        for v in voci:
            rid = v.ricetta.riga['id']
            if rid not in masse:
                masse[rid] = sum((
                    Fraction(str(i['grams'])) for i in v.ricetta.ingredienti
                    if frutta_fresca(cat.foods[i['food_id']], cat.classificazione[i['food_id']]['gruppo'])
                ), Fraction(0))
            if masse[rid]:
                termini.append((v.fattore, masse[rid]))
        if termini:
            denominatore = lcm(*(massa.denominator for _, massa in termini))
            grammi = lin([(fattore, int(massa * denominatore)) for fattore, massa in termini])
            w.regola('frutta_pasto', grammi <= R.FRUTTA_FRESCA_PASTO * R.FATTORE_SCALA * denominatore)
