"""Vincoli di abbinamento per pranzo e cena."""
import csv
from itertools import combinations
from collections import defaultdict
from functools import lru_cache
from fractions import Fraction
from math import ceil
from pathlib import Path

from .regole import FATTORE_SCALA

SOFFRITTO = {'cipolla', 'carota', 'sedano', 'porro'}


@lru_cache(maxsize=1)
def famiglie_ingredienti():
    percorso = Path(__file__).parents[2] / 'ricette-fonti/dati/famiglie-ingredienti.csv'
    with percorso.open(encoding='utf-8', newline='') as file:
        return {r['food_id']: (r['famiglia'], r['ruolo']) for r in csv.DictReader(file)}


def profilo(ingredienti):
    famiglie = famiglie_ingredienti()
    principali = defaultdict(Fraction)
    formaggio = Fraction(0)
    peso = sum(Fraction(str(i['grams'])) for i in ingredienti)
    soglia = min(15, peso / 10)
    for i in ingredienti:
        fid = i['food_id']
        famiglia, ruolo = famiglie.get(fid, (fid, 'principale'))
        grammi = Fraction(str(i['grams']))
        if famiglia.startswith('formaggio_') or famiglia in {'ricotta', 'panna_mascarpone'}:
            formaggio += grammi
        if ruolo == 'principale' and famiglia not in SOFFRITTO and grammi >= soglia:
            principali[famiglia] += grammi
    totale = sum(principali.values())
    return tuple(sorted(f for f, g in principali.items() if 4 * g >= totale)), formaggio


def aggiungi(modello):
    profili = {}
    for (_, tipo), voci in modello.pasti.items():
        if tipo not in {'pranzo', 'cena'}:
            continue
        per_famiglia = defaultdict(list)
        pesce = []
        latticini = []
        for voce in voci:
            ricetta = voce.ricetta
            ident = ricetta.riga['id']
            if ident not in profili:
                profili[ident] = profilo(ricetta.ingredienti)
            famiglie, formaggio = profili[ident]
            for famiglia in famiglie:
                per_famiglia[famiglia].append(voce.scelta)
            is_pesce = ricetta.gruppo_proteico == 'pesce'
            if is_pesce:
                pesce.append(voce.scelta)
            if formaggio:
                latticini.append((voce, is_pesce, ceil(20 * FATTORE_SCALA / formaggio)))
        for scelte in per_famiglia.values():
            if len(scelte) > 1:
                modello.m.add(sum(scelte) <= 1)
        for voce, is_pesce, soglia in latticini:
            altri = [scelta for scelta in pesce if not is_pesce or scelta.index != voce.scelta.index]
            if altri:
                abbondante = modello.m.new_bool_var('formaggio_' + str(voce.scelta.index))
                modello.m.add(voce.fattore >= soglia).only_enforce_if(abbondante)
                modello.m.add(voce.fattore < soglia).only_enforce_if(abbondante.Not())
                modello.m.add(sum(altri) == 0).only_enforce_if([abbondante, voce.scelta])


def verifica(giorni):
    for righe in giorni:
        pasti = defaultdict(list)
        for tipo, ricetta, fattore, _, _ in righe:
            if tipo in {'pranzo', 'cena'}:
                famiglie, formaggio = profilo(ricetta.ingredienti)
                pasti[tipo].append((set(famiglie), formaggio * fattore, ricetta.gruppo_proteico == 'pesce'))
        for piatti in pasti.values():
            for (a, formaggio_a, pesce_a), (b, formaggio_b, pesce_b) in combinations(piatti, 2):
                if a & b or (pesce_a and formaggio_b >= 20) or (pesce_b and formaggio_a >= 20):
                    raise ValueError('Ricontrollo esatto: abbinamento non ammesso')
