"""Settimane per i test, trovate con la stessa ricerca del generatore."""
import time

from quadrio_gen import ricerca_campione, servizio_ab
from quadrio_gen.due_fasi_calcio import _recupera_punto


def scelte_e_punto(w, seme=101, secondi=30):
    """(scelte, stato, solver) di una settimana che rispetta tutto il modello, colazioni varie comprese."""
    from quadrio_gen import ab

    def accetta(punto):
        scelte = ab.scelte_risolte(w, punto[0])
        return None if servizio_ab.duplicati_colazioni(w, scelte, aggiungi_tagli=False) else (scelte, punto[1], punto[0])

    out, stato, _ = ricerca_campione.cerca(w, seme, time.monotonic() + secondi, 3, accetta)
    assert out is not None, stato
    return out


def genera(req, w, secondi=30):
    inizio = time.monotonic()
    fine = inizio + secondi
    return ricerca_campione.cerca(w, req['seme'], fine, 3, lambda p: _recupera_punto(req, w, inizio, fine, p))[0]
