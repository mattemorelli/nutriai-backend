"""Giudizio sulle modifiche a una settimana nata intera e poi cambiata (mangio fuori, sgarro).

Il cambio tiene i pasti com'erano, come in cambio_pasto. Qui si usano le stesse regole, altrimenti
la settimana appena confermata non sarebbe più modificabile. I limiti di ogni pasto sono in regole_pasti.
"""
from fractions import Fraction
from math import ceil, floor

from . import ab, regole as R
from .calendario import GIORNI, da_profilo


def nata_intera(richiesta, profilo):
    origine = richiesta.get('calendario_origine')
    return (origine is not None and da_profilo(profilo).parziale
            and not da_profilo({**profilo, 'calendario': origine}).parziale)


class Calorie:
    giorni_interi = frozenset(GIORNI)

    def __init__(self, cal, kcal, piano):
        self.cal = cal
        self.kcal = Fraction(str(kcal))
        self.attuali = sum(Fraction(str(x['totali']['kcal'])) for d in piano['giorni']
                           for m in d['pasti'] for x in m['piatti'])

    def verifica(self, g, energie):
        atteso = self.kcal * self.cal.quota(g)
        tolleranza = R.TOLLERANZA_GIORNO
        if not atteso*(1-tolleranza) <= sum(energie.values()) <= atteso*(1+tolleranza):
            raise ValueError('Ricontrollo esatto: calorie giorno')


class ModelloDopoCambio(ab.ModelloAB):
    def __init__(self, *argomenti, calorie, **opzioni):
        self.calorie_modificabili = calorie
        super().__init__(*argomenti, **opzioni)

    def giorno_intero(self, g):
        return g in self.calorie_modificabili.giorni_interi

    def calorie_media(self, k):
        # Il cambio non riporta la media nella fascia: una modifica non deve allontanarla di più.
        minimo, massimo = self.fascia_calorica_settimana()
        attuali = self.calorie_modificabili.attuali
        S = R.SCALA_NUTRIENTI
        return (self.regola('calorie', k >= ceil(min(minimo, attuali - 1)*S)),
                self.regola('calorie', k <= floor(max(massimo, attuali + 1)*S)))
