"""BLOCCO R / R2: ciclo Livello A -> Livello B, con tagli di Benders a nucleo minimo.

Se il Livello B è impossibile per la selezione corrente, il ciclo non
esclude più la combinazione intera (BLOCCO R, primo incremento): cerca il
nucleo minimo d'infattibilità con un filtro per rimozione (un piatto alla
volta: se togliendolo l'LP resta impossibile non serviva, se lo rende
fattibile era necessario) e aggiunge al Livello A il taglio "non scegliere
insieme tutti i piatti di questo nucleo" — un taglio combinatorio di
Benders, molto più generale dell'esclusione di una singola combinazione:
esclude ogni settimana che contenga quello stesso nucleo, non solo quella
appena tentata (BLOCCO R2, PARTE1 punto 1).

Localizzazione (punto 2): il nucleo si cerca prima giorno per giorno (un
LivelloB limitato a quel solo giorno, senza vincoli di settimana); se un
giorno preso da solo è già impossibile, il nucleo (e il taglio) riguardano
SOLO quel giorno. Se tutti i giorni sono fattibili singolarmente ma la
settimana intera no, il nucleo si cerca sulla settimana intera: può
contenere piatti di più giorni, ed è dichiarato come "di settimana" nel log.

Diagnosi (punto 3): pywraplp/GLOP non espone un certificato di Farkas a
questo livello di API (verificato: nessun metodo raggio/infeasibility,
vedi livello_b.py); al suo posto, sul nucleo minimo trovato si risolve una
versione con uno scarto per ogni vincolo di aggregato e si minimizza la
somma degli scarti — i vincoli con scarto positivo sono quelli coinvolti,
registrati nel log.

Se il Livello A diventa INFEASIBLE dopo soli tagli validi e condizioni
necessarie, è un'impossibilità dimostrata della settimana reale: ogni
combinazione davvero fattibile sarebbe sopravvissuta a tutti i tagli
(ciascuno valido per costruzione), quindi nessuna sopravvive davvero.
Tempo finito senza piano: "ricerca inconclusa", mai "impossibile".

Non ancora fatto (dichiarato, non simulato): la scala di allentamento del
Livello 3 quando l'impossibilità è dimostrata; il livello AB (ab.py) con le
sue regole aggiuntive; le funzioni blocchi/sostituzione/storico/riuso.
"""
import time
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
from .. import regole as R
from .livello_a import LivelloA
from .livello_b import LivelloB, nucleo_minimo, vincoli_del_nucleo, _rimanente

MASSIMO_TENTATIVI = 200


def _olio_fisso_risolto(scelti, solver):
    """BLOCCO R3 PARTE3: {(g,pasto,rid):(valore,e_normale)} per le voci la
    cui scelta del Livello A include un livello d'olio fisso."""
    out = {}
    for v in scelti:
        if v.olio_livelli is None:
            continue
        ridotto, normale, extra = v.olio_livelli
        e_normale = extra is None or bool(solver.boolean_value(extra))
        out[v.giorno, v.pasto, v.ricetta.riga['id']] = (normale if e_normale else ridotto, e_normale)
    return out


def _taglio_a_nucleo_minimo(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza):
    """BLOCCO R4 PARTE1: ogni passo controlla la scadenza VERA (assoluta,
    time.monotonic()) prima di procedere - se è già passata, si ferma senza
    applicare un taglio (il ciclo tornerà "non concluso" al prossimo giro).
    """
    for g in range(1, R.GIORNI + 1):
        if _rimanente(scadenza) <= 0.02:
            return
        voci_g = [v for v in scelti if v.giorno == g]
        if not voci_g:
            continue
        _, status = LivelloB(catalogo, profilo, kcal, protein_g_min, voci_g, unico_per_pasto, giorni=[g], olio_fisso=olio_fisso).risolvi(deadline_s=_rimanente(scadenza))
        if status not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            nucleo = nucleo_minimo(catalogo, profilo, kcal, protein_g_min, voci_g, unico_per_pasto, [g], olio_fisso, scadenza)
            vincoli = vincoli_del_nucleo(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, [g], olio_fisso, scadenza)
            log.append({'livello': 'giorno', 'giorno': g, 'nucleo_dimensione': len(nucleo), 'vincoli': vincoli})
            a.aggiungi_taglio([v.scelta for v in nucleo])
            return
    if _rimanente(scadenza) <= 0.02:
        return
    nucleo = nucleo_minimo(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, None, olio_fisso, scadenza)
    vincoli = vincoli_del_nucleo(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, None, olio_fisso, scadenza)
    log.append({'livello': 'settimana', 'giorno': None, 'nucleo_dimensione': len(nucleo), 'vincoli': vincoli})
    a.aggiungi_taglio([v.scelta for v in nucleo])


def genera(catalogo, kcal, seme, profilo, protein_g_min=None, deadline_s=20.0, olio_a_livelli=False, informato=False,
           num_workers=None, tolleranza_ottimo=None, instrumenta=False, usa_suggerimento=False):
    """BLOCCO R4 PARTE1: una sola scadenza VERA (assoluta, time.monotonic()),
    non un budget proprio per ogni pezzo. Ogni solve del Livello A, ogni
    solve del Livello B e la ricerca del nucleo minimo ricevono il tempo
    che resta fino a questa stessa scadenza, mai un timeout indipendente.
    Allo scadere, "ricerca_inconclusa" (non concluso), mai "impossibile
    dimostrato" - un'impossibilità richiede comunque un INFEASIBLE provato
    del Livello A (mai un prodotto del tempo scaduto: CP-SAT non dichiara
    mai INFEASIBLE per timeout, solo UNKNOWN - vedi risolvi() in livello_a.py).

    BLOCCO R4 PARTE3/4: num_workers e tolleranza_ottimo passano al Livello A
    (misure (b) e (a)); instrumenta=True aggiunge al risultato 'tempo_a',
    'tempo_b', 'tempo_nucleo' (secondi, cumulati su tutti i tentativi),
    'variabili'/'vincoli' (dimensione del modello A, fissa per tutti i
    tentativi: i tagli aggiungono vincoli ma qui si registra la prima
    costruzione) e 'soluzioni_per_tentativo' (una lista di
    self.soluzioni_informazioni per tentativo, vedi risolvi() in livello_a.py).
    """
    inizio = time.monotonic()
    scadenza = inizio + deadline_s
    a = LivelloA(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli=olio_a_livelli, informato=informato)
    tentativi = 0
    tagli = 0
    log = []
    tempo_a = tempo_b = tempo_nucleo = 0.0
    soluzioni_per_tentativo = []

    def fine(esito):
        out = {'esito': esito, 'tentativi': tentativi, 'tagli': tagli, 'tempo_s': time.monotonic() - inizio, 'log': log}
        if instrumenta:
            out.update(tempo_a=tempo_a, tempo_b=tempo_b, tempo_nucleo=tempo_nucleo, variabili=a.variabili, vincoli=a.vincoli, soluzioni_per_tentativo=soluzioni_per_tentativo)
        return out

    while True:
        rimanente = _rimanente(scadenza)
        if rimanente <= 0.05 or tentativi >= MASSIMO_TENTATIVI:
            return fine('ricerca_inconclusa')
        t0 = time.monotonic()
        scelti, status, solver = a.risolvi(deadline_s=rimanente, num_workers=num_workers, tolleranza_ottimo=tolleranza_ottimo, instrumenta=instrumenta)
        tempo_a += time.monotonic() - t0
        if instrumenta:
            soluzioni_per_tentativo.append(list(getattr(a, 'soluzioni_informazioni', [])))
        if status == cp_model.INFEASIBLE:
            return fine('impossibile_dimostrato')
        if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            return fine('ricerca_inconclusa')
        if _rimanente(scadenza) <= 0.02:
            return fine('ricerca_inconclusa')
        tentativi += 1
        unico_per_pasto = {(g, p): bool(solver.boolean_value(m['unico'])) for (g, p), m in a.modelli.items()}
        olio_fisso = _olio_fisso_risolto(scelti, solver) if olio_a_livelli else None
        t0 = time.monotonic()
        b = LivelloB(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, olio_fisso=olio_fisso)
        out, bstatus = b.risolvi(deadline_s=_rimanente(scadenza))
        tempo_b += time.monotonic() - t0
        if bstatus not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            if _rimanente(scadenza) <= 0.02:
                return fine('ricerca_inconclusa')
            t0 = time.monotonic()
            _taglio_a_nucleo_minimo(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza)
            tempo_nucleo += time.monotonic() - t0
            if usa_suggerimento:
                a.imposta_suggerimento(solver)
            tagli += 1
            continue
        try:
            from ..formato import piano as formato_piano
            risultato = formato_piano(catalogo, out, seme, protein_g_min, False, None, None, profilo, kcal)
        except ValueError as e:
            # L'arrotondamento ha rotto un vincolo: la stessa selezione non è
            # stata dimostrata impossibile, solo questo tentativo di grammi.
            # Per questo incremento la trattiamo come il Livello B
            # impossibile (nucleo sulla selezione intera, nessun margine
            # extra ancora dichiarato dal brief).
            log.append({'livello': 'arrotondamento', 'giorno': None, 'errore': str(e)})
            if _rimanente(scadenza) <= 0.02:
                return fine('ricerca_inconclusa')
            t0 = time.monotonic()
            _taglio_a_nucleo_minimo(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza)
            tempo_nucleo += time.monotonic() - t0
            if usa_suggerimento:
                a.imposta_suggerimento(solver)
            tagli += 1
            continue
        risultato['tentativi'] = tentativi
        risultato['tagli'] = tagli
        risultato['tempo_s'] = time.monotonic() - inizio
        risultato['log'] = log
        if instrumenta:
            risultato.update(tempo_a=tempo_a, tempo_b=tempo_b, tempo_nucleo=tempo_nucleo, variabili=a.variabili, vincoli=a.vincoli, soluzioni_per_tentativo=soluzioni_per_tentativo)
        return risultato


def genera_elastico(catalogo, kcal, seme, profilo, protein_g_min=None, deadline_s=20.0, olio_a_livelli=False, informato=False,
                     num_workers=None, instrumenta=False):
    """BLOCCO R6 PARTE3: variante "obiettivi elastici" (livello_a.py,
    elastica=True - disegno completo in notte.md). Restano RIGIDI le
    scelte dell'utente, la struttura dei pasti, i tetti di porzione,
    l'olio e il pane; diventano elastici (una variabile di scarto>=0,
    minimizzata nell'obiettivo con R.PESO_ELASTICO) solo gli obiettivi
    nutrizionali e le quote settimanali - vedi livello_a.py/_scarto().

    Un piano si promuove SOLO se formato.piano lo passa con zero
    violazioni (brief punto7), esattamente come genera(): qui cambia solo
    come il Livello A reagisce quando le uniche regole violate sono
    quelle rese elastiche - invece di un taglio, minimizza lo scarto.

    Se un tentativo chiude con scarto totale >0, NON si tenta il Livello
    B su quella selezione: la stessa condizione necessaria che a Livello A
    richiede scarto>0 vale anche sui grammi veri (sono condizioni NECES-
    SARIE, mai più stringenti del vero - livello_a.py, _condizioni_
    necessarie), quindi nessuna scelta di grammi reali potrebbe comunque
    soddisfarla: tentare il Livello B sarebbe provatamente inutile. Dato
    che la ricerca (tolleranza_ottimo=0.0, ferma_su_scarto_zero=True) usa
    comunque tutto il tempo residuo prima di arrendersi con scarto>0, non
    c'è comunque più tempo per un altro tentativo in quel caso.
    """
    inizio = time.monotonic()
    scadenza = inizio + deadline_s
    a = LivelloA(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli=olio_a_livelli, informato=informato, elastica=True)
    tentativi = 0
    tagli = 0
    log = []
    soluzioni_per_tentativo = []
    migliore = None  # (scarto_totale, {nome:valore}) più basso visto finora, su tutti i tentativi.

    def fine(esito):
        out = {'esito': esito, 'tentativi': tentativi, 'tagli': tagli, 'tempo_s': time.monotonic() - inizio, 'log': log}
        if migliore is not None:
            out['scarto_totale'] = migliore[0]
            out['scarti'] = migliore[1]
        if instrumenta:
            out['soluzioni_per_tentativo'] = soluzioni_per_tentativo
        return out

    while True:
        rimanente = _rimanente(scadenza)
        if rimanente <= 0.05 or tentativi >= MASSIMO_TENTATIVI:
            return fine('ricerca_inconclusa')
        scelti, status, solver = a.risolvi(deadline_s=rimanente, num_workers=num_workers, tolleranza_ottimo=0.0,
                                            instrumenta=True, ferma_su_scarto_zero=True)
        if instrumenta:
            soluzioni_per_tentativo.append(list(getattr(a, 'soluzioni_informazioni', [])))
        if status == cp_model.INFEASIBLE:
            return fine('impossibile_dimostrato')
        if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            return fine('ricerca_inconclusa')
        tentativi += 1
        scarti = a.scarti_valori(solver)
        totale = sum(scarti.values())
        if migliore is None or totale < migliore[0]:
            migliore = (totale, scarti)
        if totale > 0:
            return fine('ricerca_inconclusa')
        if _rimanente(scadenza) <= 0.02:
            return fine('ricerca_inconclusa')
        unico_per_pasto = {(g, p): bool(solver.boolean_value(m['unico'])) for (g, p), m in a.modelli.items()}
        olio_fisso = _olio_fisso_risolto(scelti, solver) if olio_a_livelli else None
        b = LivelloB(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, olio_fisso=olio_fisso)
        out, bstatus = b.risolvi(deadline_s=_rimanente(scadenza))
        if bstatus not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            if _rimanente(scadenza) <= 0.02:
                return fine('ricerca_inconclusa')
            _taglio_a_nucleo_minimo(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza)
            a.imposta_suggerimento(solver)
            tagli += 1
            continue
        try:
            from ..formato import piano as formato_piano
            risultato = formato_piano(catalogo, out, seme, protein_g_min, False, None, None, profilo, kcal)
        except ValueError as e:
            log.append({'livello': 'arrotondamento', 'giorno': None, 'errore': str(e)})
            if _rimanente(scadenza) <= 0.02:
                return fine('ricerca_inconclusa')
            _taglio_a_nucleo_minimo(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza)
            a.imposta_suggerimento(solver)
            tagli += 1
            continue
        risultato['tentativi'] = tentativi
        risultato['tagli'] = tagli
        risultato['tempo_s'] = time.monotonic() - inizio
        risultato['log'] = log
        risultato['scarto_totale'] = 0
        if instrumenta:
            risultato['soluzioni_per_tentativo'] = soluzioni_per_tentativo
        return risultato
