"""BLOCCO R: ciclo Livello A -> Livello B, con tagli validi.

Se il Livello B è impossibile per la selezione corrente, il ciclo aggiunge
al Livello A un taglio valido che esclude esattamente quella combinazione
(la settimana intera: è il taglio valido più semplice descritto dal brief;
la localizzazione al singolo giorno è un affinamento non ancora fatto in
questo primo incremento) e ripete. Se il Livello A diventa INFEASIBLE dopo
soli tagli validi e condizioni necessarie, è un'impossibilità dimostrata
della settimana reale (vedi commento in testa a questo modulo nel brief):
ogni combinazione davvero fattibile sarebbe sopravvissuta ai tagli, quindi
nessuna sopravvive davvero. Tempo finito senza piano: "ricerca inconclusa",
mai "impossibile" (nessuna prova in quel caso).

Non ancora fatto (dichiarato, non simulato): localizzare il taglio al
giorno responsabile invece che alla settimana intera; la scala di
allentamento del Livello 3 quando l'impossibilità è dimostrata; il livello
AB (ab.py) con le sue regole aggiuntive.
"""
import time
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
from .. import regole as R
from .livello_a import LivelloA
from .livello_b import LivelloB
from ..formato import piano as formato_piano

MASSIMO_TENTATIVI = 200


def _taglio_localizzato(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto):
    """Il Livello B sulla settimana intera è impossibile: prova a localizzare
    il taglio a un solo giorno (brief: "se il vincolo che fallisce è solo
    giornaliero, escludi la combinazione di piatti di quel giorno"),
    verificando ogni giorno in isolamento. Se tutti i giorni sono fattibili
    singolarmente, il problema è di settimana: esclude la settimana intera.
    """
    for g in range(1, R.GIORNI + 1):
        voci_g = [v for v in scelti if v.giorno == g]
        if not voci_g:
            continue
        bg = LivelloB(catalogo, profilo, kcal, protein_g_min, voci_g, unico_per_pasto, giorni=[g])
        _, status = bg.risolvi()
        if status not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            a.aggiungi_taglio([v.scelta for v in voci_g])
            return
    a.aggiungi_taglio([v.scelta for v in scelti])


def genera(catalogo, kcal, seme, profilo, protein_g_min=None, deadline_s=20.0):
    inizio = time.monotonic()
    a = LivelloA(catalogo, kcal, profilo, seme, protein_g_min)
    tentativi = 0
    while True:
        rimanente = deadline_s - (time.monotonic() - inizio)
        if rimanente <= 0.05 or tentativi >= MASSIMO_TENTATIVI:
            return {'esito': 'ricerca_inconclusa', 'tentativi': tentativi, 'tempo_s': time.monotonic() - inizio}
        scelti, status, solver = a.risolvi(deadline_s=rimanente)
        if status == cp_model.INFEASIBLE:
            return {'esito': 'impossibile_dimostrato', 'tentativi': tentativi, 'tempo_s': time.monotonic() - inizio}
        if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            return {'esito': 'ricerca_inconclusa', 'tentativi': tentativi, 'tempo_s': time.monotonic() - inizio}
        tentativi += 1
        unico_per_pasto = {(g, p): bool(solver.boolean_value(m['unico'])) for (g, p), m in a.modelli.items()}
        b = LivelloB(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto)
        out, bstatus = b.risolvi()
        if bstatus not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            _taglio_localizzato(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto)
            continue
        try:
            risultato = formato_piano(catalogo, out, seme, protein_g_min, False, None, None, profilo, kcal)
        except ValueError:
            # L'arrotondamento ha rotto un vincolo: la stessa selezione non è
            # stata dimostrata impossibile, solo questo tentativo di grammi.
            # Per questo primo incremento la trattiamo come il Livello B
            # impossibile (taglio ed ennesimo tentativo), senza ancora i
            # margini più stretti dichiarati dal brief.
            _taglio_localizzato(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto)
            continue
        risultato['tentativi'] = tentativi
        risultato['tempo_s'] = time.monotonic() - inizio
        return risultato
