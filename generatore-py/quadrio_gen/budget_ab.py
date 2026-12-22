"""Budget settimanale facoltativo (spento di default).

Si attiva solo se il profilo contiene `budget_settimanale_eur`: il modello di
ogni gradino riceve il vincolo rigido costo <= budget. Le regole di salute e
le scelte dell'utente restano vincoli rigidi come prima.

Misure del 10/12/2026 (RESOCONTO-PREZZI.md): una penalità morbida
nell'obiettivo non cambia il piano, perché la ricerca si ferma quasi sempre
sulla prima soluzione valida; il vincolo rigido funziona ma, se il budget è
troppo basso per il gradino 0, il coordinatore passa a gradini con
concessioni. La guardia "il budget non provoca concessioni" (tenere il piano
senza budget e dichiarare budget_troppo_basso) è una DECISIONE APERTA: oggi è
solo misurata, non applicata. Per questo il budget resta spento di default.

A fine generazione il piano riceve `budget`: costo ed esito `nel_budget`
oppure `budget_troppo_basso`.

Il costo usa i prezzi di `dati/prezzi-alimenti.json` (euro al grammo, media
italiana) moltiplicati per `coefficiente_prezzi` del profilo (1 = media
italiana; per esempio 0,87 per una catena più economica). Gli alimenti senza
prezzo valgono zero nel conto e sono dichiarati in `grammi_senza_prezzo`: un
dato mancante non diventa un risparmio nascosto.
"""
import json
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

from . import regole as R
from .modello import lin

FILE_PREZZI = Path(__file__).parents[1] / 'dati/prezzi-alimenti.json'
# Unità intera del costo nel modello: 1e-6 euro (un piatto da 1 euro ha
# coefficienti nell'ordine di 1000: errore di arrotondamento sotto lo 0,1%).
UNITA = 10**6


@lru_cache(maxsize=4)
def _leggi_prezzi(percorso):
    dati = json.loads(Path(percorso).read_text())
    return {fid: F(str(v['eur_per_g'])) for fid, v in dati['prezzi'].items()}


def prezzi(percorso=FILE_PREZZI):
    return _leggi_prezzi(str(percorso))


def leggi_richiesta(profilo):
    """Budget e coefficiente dal profilo, oppure None se il budget è spento."""
    if 'budget_settimanale_eur' not in profilo:
        return None
    b = profilo['budget_settimanale_eur']
    c = profilo.get('coefficiente_prezzi', 1)
    for nome, x in (('budget_settimanale_eur', b), ('coefficiente_prezzi', c)):
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not x > 0:
            raise ValueError(nome + ' deve essere un numero positivo')
    if b > 10000 or not 0.3 <= c <= 3:
        raise ValueError('budget o coefficiente fuori intervallo')
    return F(str(b)), F(str(c))


def costo_piano(plan, listino, coefficiente=F(1)):
    """Costo esatto in euro dai grammi serviti del piano formattato."""
    totale = F(0)
    senza = {}
    for day in plan['giorni']:
        for meal in day['pasti']:
            for dish in meal['piatti']:
                for i in dish['ingredienti']:
                    g = F(str(i['grammi']))
                    if g <= 0:
                        continue
                    p = listino.get(i['food_id'])
                    if p is None:
                        senza[i['food_id']] = senza.get(i['food_id'], 0) + float(g)
                    else:
                        totale += g * p
    return totale * coefficiente, senza


def _termini_costo(w, listino, coefficiente):
    """Costo lineare del modello, in unità 1e-8 euro, voce per voce."""
    termini = []
    cache = {}
    for v in w.voci:
        rid = v.ricetta.riga['id']
        if rid not in cache:
            base = F(0)
            for i in v.ricetta.ingredienti:
                if i['grams'] <= 0 or i['food_id'] in v.oli:
                    continue
                p = listino.get(i['food_id'])
                if p is not None:
                    base += p * F(str(i['grams']))
            # grammi serviti = grammi ricetta * fattore / FATTORE_SCALA
            cache[rid] = round(base * coefficiente * UNITA / R.FATTORE_SCALA)
        if cache[rid]:
            termini.append((v.fattore, cache[rid]))
        for fid, o in v.oli.items():
            p = listino.get(fid)
            if p is not None:
                # olio in milligrammi: grammi = o / SCALA_OLIO
                termini.append((o, round(p * coefficiente * UNITA / R.SCALA_OLIO)))
    return termini


def aggiungi_vincolo(w):
    """Vincolo rigido: costo della settimana <= budget. Nessun effetto senza budget."""
    richiesta = leggi_richiesta(w.profilo)
    if richiesta is None:
        return None
    budget, coefficiente = richiesta
    termini = _termini_costo(w, prezzi(), coefficiente)
    return w.m.add(lin(termini) <= int(budget * UNITA))  # per difetto: mai sopra il budget


def annota(out, profilo, listino=None):
    """Aggiunge al piano il costo e l'esito del budget. Il piano non cambia."""
    richiesta = leggi_richiesta(profilo)
    if richiesta is None or out.get('esito') != 'piano':
        return out
    budget, coefficiente = richiesta
    costo, senza = costo_piano(out, prezzi() if listino is None else listino, coefficiente)
    out['budget'] = {'budget_eur': float(budget), 'coefficiente_prezzi': float(coefficiente),
                     'costo_eur': round(float(costo), 2), 'grammi_senza_prezzo': senza,
                     'esito': 'nel_budget' if costo <= budget else 'budget_troppo_basso'}
    if costo > budget:
        out['budget']['costo_minimo_eur'] = round(float(costo), 2)
        out['budget']['minimo_dimostrato'] = False
    return out
