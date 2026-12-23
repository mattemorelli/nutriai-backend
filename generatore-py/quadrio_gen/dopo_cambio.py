"""Giudizio sulle modifiche a una settimana nata intera e poi cambiata (mangio fuori, sgarro).

Il cambio tiene i pasti com'erano: la fascia calorica per singolo pasto vale solo nei giorni
rimasti a metà, come in cambio_pasto. Qui si usano le stesse regole, altrimenti la settimana
appena confermata non sarebbe più modificabile.
"""
from fractions import Fraction
from math import ceil, floor

from . import ab, regole as R
from .calendario import GIORNI, PERCENTUALI_KCAL, da_profilo


def nata_intera(richiesta, profilo):
    origine = richiesta.get('calendario_origine')
    return (origine is not None and da_profilo(profilo).parziale
            and not da_profilo({**profilo, 'calendario': origine}).parziale)


class Calorie:
    giorni_interi = frozenset(GIORNI)

    def __init__(self, cal, kcal, piano):
        self.cal = cal
        self.kcal = Fraction(str(kcal))
        self.fasce_pasto = {g: cal.pasti_richiesti(g) if cal.quota(g) < 1 else () for g in GIORNI}
        self.attuali = sum(Fraction(str(x['totali']['kcal'])) for d in piano['giorni']
                           for m in d['pasti'] for x in m['piatti'])

    def verifica(self, g, energie):
        atteso = self.kcal * self.cal.quota(g)
        tolleranza = R.TOLLERANZA_GIORNO
        if not atteso*(1-tolleranza) <= sum(energie.values()) <= atteso*(1+tolleranza):
            raise ValueError('Ricontrollo esatto: calorie giorno')
        for p in self.fasce_pasto[g]:
            atteso = self.kcal * PERCENTUALI_KCAL[p] / 100
            if not atteso*Fraction(4, 5) <= energie[p] <= atteso*Fraction(6, 5):
                raise ValueError('Ricontrollo esatto: calorie pasto')


class ModelloDopoCambio(ab.ModelloAB):
    def __init__(self, *argomenti, calorie, **opzioni):
        self.calorie_modificabili = calorie
        super().__init__(*argomenti, **opzioni)

    def pasti_con_fascia_calorica(self, g):
        return self.calorie_modificabili.fasce_pasto[g]

    def giorno_intero(self, g):
        return g in self.calorie_modificabili.giorni_interi

    def calorie_media(self, k):
        # Il cambio non riporta la media nella fascia: una modifica non deve allontanarla di più.
        minimo, massimo = self.fascia_calorica_settimana()
        attuali = self.calorie_modificabili.attuali
        S = R.SCALA_NUTRIENTI
        return (self.regola('calorie', k >= ceil(min(minimo, attuali - 1)*S)),
                self.regola('calorie', k <= floor(max(massimo, attuali + 1)*S)))
