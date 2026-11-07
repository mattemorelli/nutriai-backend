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
from .livello_b import LivelloB, nucleo_minimo, vincoli_del_nucleo, prepara_taglio, _rimanente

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


def _taglio_a_nucleo_minimo(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza, tagli_corretti=True):
    """BLOCCO R9 PARTE1 (decisione permanente, vedi decisioni-notte.md):
    il tipo di taglio dipende dalla causa diagnosticata (prepara_taglio,
    livello_b.py) - 'nucleo' (filtro per rimozione, solo cause di TETTO:
    aggiungere piatti non può mai farle rientrare), 'copertura' (solo
    cause di MINIMO: togliere piatti le aggrava sempre, mai un
    sotto-insieme - BLOCCO R8 PUNTO4 aveva trovato il difetto del
    vecchio filtro applicato anche qui), 'combinazione' (cause MISTE o
    non diagnosticate - invariato, sempre sicuro). Ogni passo controlla
    la scadenza VERA prima di procedere - se è già passata, si ferma
    senza applicare un taglio (il ciclo tornerà "non concluso" al
    prossimo giro).

    tagli_corretti=False (BLOCCO R9 PARTE3, solo per la colonna di
    misura "base (c)" prima della correzione): usa il VECCHIO
    `_nucleo_da_tagliare` (filtro per rimozione sempre, il difetto di
    BLOCCO R8 PUNTO4) - solo per confronto, mai il percorso di default.
    """
    if not tagli_corretti:
        nucleo = _nucleo_da_tagliare(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza)
        if nucleo is not None:
            a.aggiungi_taglio([v.scelta for v in nucleo])
        return
    taglio = _decidi_taglio(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza)
    if taglio is None:
        return
    if taglio['tipo'] == 'copertura':
        a.aggiungi_taglio_copertura(taglio['giorno'], taglio['insieme'])
    else:
        a.aggiungi_taglio([v.scelta for v in taglio['insieme']])


def _decidi_taglio(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza):
    """Localizza l'infattibilità (giorno per giorno, poi di settimana,
    come sempre) e classifica la causa con `prepara_taglio` SOLO per il
    caso di giorno (il caso di settimana resta la combinazione esatta
    intera, invariato - raro, mai osservato in BLOCCO R2-R4). Ritorna
    {'tipo','giorno','insieme'} o None se il tempo è scaduto."""
    for g in range(1, R.GIORNI + 1):
        if _rimanente(scadenza) <= 0.02:
            return None
        voci_g = [v for v in scelti if v.giorno == g]
        if not voci_g:
            continue
        _, status = LivelloB(catalogo, profilo, kcal, protein_g_min, voci_g, unico_per_pasto, giorni=[g], olio_fisso=olio_fisso).risolvi(deadline_s=_rimanente(scadenza))
        if status not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            taglio = prepara_taglio(catalogo, profilo, kcal, protein_g_min, voci_g, unico_per_pasto, [g], olio_fisso, scadenza)
            log.append({'livello': 'giorno', 'giorno': g, 'tipo_taglio': taglio['tipo'],
                        'nucleo_dimensione': len(taglio['insieme']), 'vincoli': taglio['vincoli']})
            return {'tipo': taglio['tipo'], 'giorno': g, 'insieme': taglio['insieme']}
    if _rimanente(scadenza) <= 0.02:
        return None
    nucleo = nucleo_minimo(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, None, olio_fisso, scadenza)
    vincoli = vincoli_del_nucleo(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, None, olio_fisso, scadenza)
    log.append({'livello': 'settimana', 'giorno': None, 'tipo_taglio': 'combinazione', 'nucleo_dimensione': len(nucleo), 'vincoli': vincoli})
    return {'tipo': 'combinazione', 'giorno': None, 'insieme': nucleo}


def _nucleo_da_tagliare(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza):
    """Come sopra, ma restituisce il nucleo (lista di VoceB) invece di
    applicare subito il taglio - BLOCCO R6 PARTE3: genera_elastico() deve
    applicare lo STESSO taglio a due modelli diversi (fase1 e fase2, voci
    diverse sulla stessa identità pasto/ricetta), quindi serve il nucleo
    prima di tradurlo sulle chiavi di ciascun modello."""
    for g in range(1, R.GIORNI + 1):
        if _rimanente(scadenza) <= 0.02:
            return None
        voci_g = [v for v in scelti if v.giorno == g]
        if not voci_g:
            continue
        _, status = LivelloB(catalogo, profilo, kcal, protein_g_min, voci_g, unico_per_pasto, giorni=[g], olio_fisso=olio_fisso).risolvi(deadline_s=_rimanente(scadenza))
        if status not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            nucleo = nucleo_minimo(catalogo, profilo, kcal, protein_g_min, voci_g, unico_per_pasto, [g], olio_fisso, scadenza)
            vincoli = vincoli_del_nucleo(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, [g], olio_fisso, scadenza)
            log.append({'livello': 'giorno', 'giorno': g, 'nucleo_dimensione': len(nucleo), 'vincoli': vincoli})
            return nucleo
    if _rimanente(scadenza) <= 0.02:
        return None
    nucleo = nucleo_minimo(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, None, olio_fisso, scadenza)
    vincoli = vincoli_del_nucleo(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, None, olio_fisso, scadenza)
    log.append({'livello': 'settimana', 'giorno': None, 'nucleo_dimensione': len(nucleo), 'vincoli': vincoli})
    return nucleo


def _taglia_su_chiavi(a, nucleo):
    """Applica a `a` (un LivelloA qualunque) il taglio di un nucleo trovato
    su UN ALTRO modello, traducendo per chiave (giorno,pasto,ricetta_id) -
    le voci sono oggetti diversi fra due istanze di LivelloA anche se
    rappresentano la stessa selezione (BLOCCO R6 PARTE3, due modelli
    paralleli in genera_elastico: fase1 elastica e fase2 rigida)."""
    indice = {(v.giorno, v.pasto, v.ricetta.riga['id']): v.scelta for v in a.voci}
    variabili = [indice[k] for v in nucleo if (k := (v.giorno, v.pasto, v.ricetta.riga['id'])) in indice]
    if variabili:
        a.aggiungi_taglio(variabili)


def _hint_fra_modelli(a_destinazione, a_origine, solver_origine):
    """Suggerimento per `a_destinazione` a partire dalla soluzione di
    `a_origine` (un modello DIVERSO, stessa settimana/profilo) - traduzione
    per chiave, come _taglia_su_chiavi. BLOCCO R6 PARTE3: usato per passare
    la zona trovata dalla fase1 (elastica) alla fase2 (rigida)."""
    a_destinazione.m.clear_hints()
    indice = {(v.giorno, v.pasto, v.ricetta.riga['id']): v for v in a_destinazione.voci}
    for v1 in a_origine.voci:
        v2 = indice.get((v1.giorno, v1.pasto, v1.ricetta.riga['id']))
        if v2 is None:
            continue
        a_destinazione.m.add_hint(v2.scelta, int(solver_origine.boolean_value(v1.scelta)))
        if v2.step is not None and v1.step is not None:
            a_destinazione.m.add_hint(v2.step, solver_origine.value(v1.step))
        if v2.olio_livelli is not None and v2.olio_livelli[2] is not None and v1.olio_livelli is not None and v1.olio_livelli[2] is not None:
            a_destinazione.m.add_hint(v2.olio_livelli[2], int(solver_origine.boolean_value(v1.olio_livelli[2])))
    for chiave, mm2 in a_destinazione.modelli.items():
        mm1 = a_origine.modelli.get(chiave)
        if mm1 is None:
            continue
        for k in ('unico', 'completo', 'secondo_contorno'):
            a_destinazione.m.add_hint(mm2[k], int(solver_origine.boolean_value(mm1[k])))


def genera(catalogo, kcal, seme, profilo, protein_g_min=None, deadline_s=20.0, olio_a_livelli=False, informato=False,
           num_workers=None, tolleranza_ottimo=None, instrumenta=False, usa_suggerimento=False, ancora_precomposta=False,
           usa_costruttore=False, budget_costruttore_s=2.5, tagli_corretti=True):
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

    BLOCCO R9 PARTE2 punto7: usa_costruttore=True chiama il costruttore
    veloce (due_livelli/costruttore.py) PRIMA di tutto, dentro la stessa
    scadenza unica (`budget_costruttore_s`, sottratto dal tempo
    disponibile per il resto). Se la settimana migliore passa già il
    verificatore esatto, è un piano - si ritorna subito, senza toccare
    Livello A/B. Altrimenti il candidato diventa l'hint INIZIALE del
    Livello A (costruttore.imposta_suggerimento) - "insieme" al
    suggerimento (c), non "al posto": (c) prende il sopravvento dal
    secondo tentativo in poi (hint dal solver vero, più informato),
    il costruttore serve solo a non partire a freddo sul PRIMO tentativo
    (motivazione in notte.md: il costruttore è un punto di partenza
    ragionevole ma euristico, (c) affina da un tentativo CP-SAT reale,
    i due non competono per lo stesso ruolo)."""
    inizio = time.monotonic()
    scadenza = inizio + deadline_s
    tempo_costruttore = 0.0
    risultato_costruttore = None
    if usa_costruttore:
        from . import costruttore
        giorni_c, violazioni_c, tentativi_c, tempo_costruttore = costruttore.migliore_settimana(
            catalogo, kcal, profilo, seme, protein_g_min, budget_s=min(budget_costruttore_s, max(0.1, deadline_s - 0.5)))
        try:
            from ..formato import piano as formato_piano
            risultato_costruttore = formato_piano(catalogo, giorni_c, seme, protein_g_min, False, None, None, profilo, kcal)
        except ValueError:
            risultato_costruttore = None
        if risultato_costruttore is not None:
            risultato_costruttore['tentativi'] = 0
            risultato_costruttore['tagli'] = 0
            risultato_costruttore['tempo_s'] = time.monotonic() - inizio
            risultato_costruttore['log'] = [{'livello': 'costruttore', 'esito': 'piano_diretto', 'tentativi_costruttore': tentativi_c}]
            risultato_costruttore['costruttore_diretto'] = True
            return risultato_costruttore
    a = LivelloA(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli=olio_a_livelli, informato=informato, ancora_precomposta=ancora_precomposta)
    if usa_costruttore:
        from . import costruttore
        costruttore.imposta_suggerimento(a, giorni_c)
    tentativi = 0
    tagli = 0
    log = [{'livello': 'costruttore', 'esito': 'hint', 'tentativi_costruttore': tentativi_c, 'tempo_costruttore_s': tempo_costruttore,
            'violazioni_stimate': violazioni_c}] if usa_costruttore else []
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
            _taglio_a_nucleo_minimo(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza, tagli_corretti)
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
            _taglio_a_nucleo_minimo(a, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza, tagli_corretti)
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
    """BLOCCO R6 PARTE3: variante "obiettivi elastici", in DUE fasi per
    ogni tentativo (non un'unica somma pesata - vedi notte.md per il
    perché: farla coesistere con le preferenze esistenti in un'unica
    somma ha superato 1e20, il tetto di CP-SAT, MODEL_INVALID).

    Due modelli paralleli, STESSI tagli applicati a entrambi via
    _taglia_su_chiavi (Livello A-fase1 elastica e Livello A-fase2 rigida
    sono istanze diverse, le voci non sono gli stessi oggetti anche per
    la stessa selezione):
    - fase1 (`a1`, elastica=True): minimizza SOLO la somma degli scarti,
      pesi d'ordine1 (R.PESO_ELASTICO/soglia, senza le preferenze
      esistenti - vedi livello_a.py/_obiettivo). Suggerimento dal proprio
      tentativo precedente (a1.imposta_suggerimento), come sempre.
    - se fase1 trova scarto totale=0 (provato: la stessa condizione
      necessaria che altrimenti richiederebbe scarto>0 vale anche sui
      grammi veri - livello_a.py, _condizioni_necessarie - quindi un
      Livello A rigido con le STESSE restrizioni è garantito FEASIBLE,
      non serve riprovarlo "a rischio"): fase2 (`a2`, elastica=False,
      le preferenze di sempre, non toccate) riparte dalla zona trovata
      da fase1 (`_hint_fra_modelli`) e trova in fretta (stop_after_
      first_solution, come base(c)) una selezione concreta.
    - se fase1 chiude con scarto totale>0, "non concluso": nessun
      Livello A rigido con queste restrizioni potrebbe fare meglio,
      provarlo sarebbe inutile (stessa ragione di sopra, al contrario).

    Un piano si promuove SOLO se formato.piano lo passa con zero
    violazioni (brief punto7), esattamente come genera().
    """
    inizio = time.monotonic()
    scadenza = inizio + deadline_s
    a1 = LivelloA(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli=olio_a_livelli, informato=informato, elastica=True)
    a2 = LivelloA(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli=olio_a_livelli, informato=informato, elastica=False)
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
        # FASE 1 - trova una selezione a scarto minimo (idealmente 0).
        scelti1, status1, solver1 = a1.risolvi(deadline_s=rimanente, num_workers=num_workers, tolleranza_ottimo=0.0,
                                                instrumenta=True, ferma_su_scarto_zero=True)
        if instrumenta:
            soluzioni_per_tentativo.append(list(getattr(a1, 'soluzioni_informazioni', [])))
        if status1 == cp_model.INFEASIBLE:
            return fine('impossibile_dimostrato')
        if status1 not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            return fine('ricerca_inconclusa')
        scarti = a1.scarti_valori(solver1)
        totale = sum(scarti.values())
        if migliore is None or totale < migliore[0]:
            migliore = (totale, scarti)
        if totale > 0:
            return fine('ricerca_inconclusa')
        if _rimanente(scadenza) <= 0.02:
            return fine('ricerca_inconclusa')
        # FASE 2 - scarto provato 0: a2 (rigida, stessi tagli) è garantito
        # FEASIBLE: riparte dalla zona di fase1 per una scelta concreta,
        # con le preferenze di sempre (non_graditi, salute, quote...).
        _hint_fra_modelli(a2, a1, solver1)
        scelti, status2, solver = a2.risolvi(deadline_s=_rimanente(scadenza), num_workers=num_workers)
        if status2 == cp_model.INFEASIBLE:
            # Questo SÌ non dovrebbe succedere (vedi docstring): CP-SAT non
            # dichiara mai INFEASIBLE per scadenza (solo UNKNOWN - vedi
            # risolvi()), quindi è una prova vera, non un prodotto del
            # tempo - e contraddice fase1 (scarto=0 provato raggiungibile
            # con le stesse restrizioni rigide). Un numero che non torna,
            # da fermare e scrivere, non da dichiarare "impossibile" a caso.
            raise RuntimeError('BLOCCO R6 PARTE3: fase2 (rigida) INFEASIBLE dopo fase1 (elastica) scarto=0 - '
                                'incoerenza fra i due modelli, vedi notte.md')
        if status2 not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            # UNKNOWN: non è un'incoerenza, è solo tempo scaduto su questo
            # tentativo (fase1 di questo giro può aver consumato gran parte
            # del budget residuo) - "non concluso" come ogni altra scadenza.
            return fine('ricerca_inconclusa')
        tentativi += 1
        unico_per_pasto = {(g, p): bool(solver.boolean_value(m['unico'])) for (g, p), m in a2.modelli.items()}
        olio_fisso = _olio_fisso_risolto(scelti, solver) if olio_a_livelli else None
        b = LivelloB(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, olio_fisso=olio_fisso)
        out, bstatus = b.risolvi(deadline_s=_rimanente(scadenza))
        if bstatus not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            if _rimanente(scadenza) <= 0.02:
                return fine('ricerca_inconclusa')
            nucleo = _nucleo_da_tagliare(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza)
            if nucleo is not None:
                _taglia_su_chiavi(a1, nucleo)
                _taglia_su_chiavi(a2, nucleo)
            a1.imposta_suggerimento(solver1)
            a2.imposta_suggerimento(solver)
            tagli += 1
            continue
        try:
            from ..formato import piano as formato_piano
            risultato = formato_piano(catalogo, out, seme, protein_g_min, False, None, None, profilo, kcal)
        except ValueError as e:
            log.append({'livello': 'arrotondamento', 'giorno': None, 'errore': str(e)})
            if _rimanente(scadenza) <= 0.02:
                return fine('ricerca_inconclusa')
            nucleo = _nucleo_da_tagliare(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza)
            if nucleo is not None:
                _taglia_su_chiavi(a1, nucleo)
                _taglia_su_chiavi(a2, nucleo)
            a1.imposta_suggerimento(solver1)
            a2.imposta_suggerimento(solver)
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
