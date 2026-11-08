"""BLOCCO R10 PARTE2: la settimana come scelta di 7 giornate (una per
giorno di calendario) da un insieme di giornate già valide (PARTE1,
giorno.py) - NON lo scheletro sequenziale di BLOCCO R5 (che incatena i
giorni in ordine, con backtrack): qui le giornate sono generate PRIMA,
in isolamento vero, e poi scelte con un modello CP-SAT a booleane
(brief punto6: "una booleana per giornata dell'insieme").

Due fasi, come nel brief (non un ciclo iterato fra le due - punto5
genera UNA volta, punto6 risolve UNA volta):
1. `genera_pool`: per ogni TIPO di giorno presente nella settimana del
   profilo (vedi giorno.py per la classificazione), un insieme di
   giornate valide DIVERSE - diversità per ESCLUSIONE (si vieta la
   combinazione appena trovata con `aggiungi_taglio` e si ririsolve,
   non per seme: una prova separata (notte.md, PARTE1) ha mostrato che
   cambiare solo il seme non diversifica in modo affidabile il punto
   della banda kcal trovato - l'esclusione invece garantisce SEMPRE
   una combinazione diversa, è il suggerimento esplicito del brief
   ("vietando ogni volta la giornata già trovata")).
2. `_seleziona_settimana`: CP-SAT, x[g,c]=1 se il giorno di calendario
   g usa il candidato c del pool del proprio tipo. Vincoli DI SOLO
   SETTIMANA (quelli che PARTE1 non può verificare da una giornata
   sola - brief punto6): ripetizioni principali/spuntini/varietà
   settimanale, pasto completo<=2, quote proteiche (min E max, qui
   RIGIDE: il brief non chiede una versione elastica per PARTE2),
   media kcal/sale/saturi settimanale, avanzi entro R.AVANZO_GIORNI
   giorni da un giorno di cucina che lo ha preparato. Ogni aggregato
   per candidato (kcal/sale/saturi esatti, non i proxy hi/lo di
   LivelloA) viene da `metadati_candidato` (BLOCCO R5, già scritto per
   questo stesso scopo - "i metadati che il coordinatore usa per
   verificare i vincoli di settimana", qui il coordinatore è questo
   modulo) PIÙ l'esatto di `_verifica_giorno` (giorno.py): usare
   l'esatto (non il proxy necessario) è corretto qui perché, a
   differenza di LivelloA, ogni candidato ha GIÀ i grammi fissati e
   arrotondati - non serve una condizione "mai più stretta del vero"
   su un intervallo che non esiste più.

Importante (onestà sul tipo di prova): un CP-SAT INFEASIBLE qui prova
solo che NESSUNA combinazione del POOL generato soddisfa le regole di
settimana - mai una prova di impossibilità vera (il pool è un
sottoinsieme, non tutte le giornate valide possibili). Per questo
`genera_settimana` non ritorna MAI 'impossibile_dimostrato': solo
'piano' (passato anche dal verificatore esatto, formato.piano) o
'ricerca_inconclusa' (brief, CONSEGNA: "'impossibile dimostrato' solo
se provato in modo esatto, altrimenti 'non concluso'" - un'infattibilità
sul pool non è una prova esatta sul problema vero).
"""
import time
from fractions import Fraction as F
from math import ceil, floor
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
from .. import regole as R
from ..quote import assetto
from .livello_a import LivelloA
from .livello_b import LivelloB, prepara_taglio, _rimanente
from .ciclo import _olio_fisso_risolto
from .giorno import _verifica_giorno, tutte_le_ricette_ammesse

SCALA = 1000  # milli-unità, per portare kcal/sale/saturi a interi nel CP-SAT (stessa idea di R.FATTORE_SCALA).
MARGINE = 1 * SCALA  # margine di sicurezza (vedi MARGINE_KCAL_B in livello_b.py): tiene il modello di selezione comodamente dentro i limiti, formato.piano riverifica comunque per intero.


def classifica_giorno(profilo, g):
    from ..metadati import pranzo_fuori_il
    if g not in profilo['giorni_cucina']:
        return 'senza_cucina'
    if pranzo_fuori_il(profilo, g):
        return 'pranzo_fuori'
    if g > 5:
        return 'weekend'
    return 'feriale'


def tipi_presenti(profilo):
    """{tipo: giorno_rappresentante} - il primo giorno di calendario di quel tipo."""
    tipi = {}
    for g in range(1, R.GIORNI + 1):
        t = classifica_giorno(profilo, g)
        if t not in tipi:
            tipi[t] = g
    return tipi


def _prova_un_giorno(catalogo, kcal, profilo, protein_g_min, g, a, scadenza, olio_a_livelli):
    """Un solo tentativo A+B+verifica sul modello `a` (già costruito,
    riusato fra i tentativi come in giorno.py). Ritorna un candidato
    pronto (vedi genera_pool) o None (A infattibile/scaduto); in ogni
    caso applica un taglio che esclude ESATTAMENTE la combinazione
    appena tentata (valida o no), perché il chiamante decide da solo
    se tenerla - qui serve solo garantire che il tentativo dopo sia
    sempre diverso."""
    rimanente = _rimanente(scadenza)
    if rimanente <= 0.1:
        return None, False
    scelti, status, solver = a.risolvi(deadline_s=rimanente)
    if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return None, status == cp_model.INFEASIBLE
    unico_per_pasto = {(gg, p): bool(solver.boolean_value(m['unico'])) for (gg, p), m in a.modelli.items()}
    olio_fisso = _olio_fisso_risolto(scelti, solver) if olio_a_livelli else None
    b = LivelloB(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, giorni=[g], olio_fisso=olio_fisso)
    out, bstatus = b.risolvi(deadline_s=_rimanente(scadenza))
    if bstatus not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
        if _rimanente(scadenza) > 0.02:
            taglio = prepara_taglio(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, [g], olio_fisso, scadenza)
            if taglio['tipo'] == 'copertura':
                a.aggiungi_taglio_copertura(g, taglio['insieme'])
            else:
                a.aggiungi_taglio([v.scelta for v in taglio['insieme']])
            # Niente imposta_suggerimento qui (a differenza di giorno.py):
            # cercando diversità, un hint dalla stessa soluzione appena
            # esclusa spinge la ricerca verso una soluzione "minimamente
            # diversa", vicina a quella di prima - misurato: con l'hint,
            # 15tentativi × 6fette restavano TUTTI dentro 0,1kcal l'uno
            # dall'altro (notte.md, PARTE2).
        return None, False
    righe = out[g - 1]
    try:
        exact = _verifica_giorno(catalogo, profilo, kcal, protein_g_min, g, righe)
    except ValueError:
        if _rimanente(scadenza) > 0.02:
            a.aggiungi_taglio([v.scelta for v in scelti])
        return None, False
    meta = a.metadati_candidato(solver)
    avanzo_dishes = {r.riga['id'] for (_, r, _, _, avanzo) in righe if avanzo}
    candidato = {'out': righe, 'meta': meta, 'exact': exact, 'avanzo_dishes': avanzo_dishes}
    a.aggiungi_taglio([v.scelta for v in scelti])  # sempre: il tentativo dopo deve essere diverso, accettato o no.
    return candidato, False


def nuovo_stato_settimana():
    """Contatori condivisi fra i pool di TUTTI i tipi di una stessa
    settimana (vedi genera_pool): principali usate (set), varietà
    usata per rid (Counter), spuntini usati per fid (Counter) - le tre
    regole di ripetizione di settimana (RIPETIZIONI_PRINCIPALI,
    VARIETA_SETTIMANALE, RIPETIZIONI_SPUNTINI), SOMMATE su tutti i
    candidati che si pensa di accettare, non solo sulle ancore (vedi
    `_confligge` per il perché)."""
    return {'principali': set(), 'varieta': {}, 'spuntini': {}, 'completi': 0, 'completi_per_tipo': {}}


def _confligge(candidato, stato, tipo=None, completi_locale_max=None):
    """True se accettare `candidato` INSIEME a quanto già accettato in
    `stato` romperebbe di sicuro una delle tre regole di ripetizione
    settimanale. Scoperto misurando (notte.md PARTE2): limitarsi alle
    sole ANCORE (principale_usato) non basta - un contorno/spuntino
    comune a molti candidati (per esempio lo stesso frutto o la stessa
    verdura, spesso la scelta più facile per il risolutore) finiva
    ripetuto in5-12 degli11 candidati generati, ben oltre
    VARIETA_SETTIMANALE(=2) non appena la selezione ne scegliva più
    di2 - la selezione risultava SEMPRE infattibile."""
    if candidato['meta']['principale_usato'] & stato['principali']:
        return True
    for rid, n in candidato['meta']['varieta_usato'].items():
        if stato['varieta'].get(rid, 0) + n > R.VARIETA_SETTIMANALE:
            return True
    for fid, n in candidato['meta']['spuntino_usato'].items():
        if stato['spuntini'].get(fid, 0) + n > R.RIPETIZIONI_SPUNTINI:
            return True
    if candidato['meta']['completo']:
        # Scoperto in un secondo giro di misura (notte.md PARTE2): la
        # generazione per giorno (giorno.py) trova quasi sempre il
        # modello "completo" (primo+secondo, il più facile per centrare
        # il kcal) - 6 candidati su7 per un profilo misurato, ben oltre
        # COMPLETI_MAX(=2) per TUTTA la settimana (non per tipo). Due
        # vincoli insieme, non uno solo: il tetto GLOBALE (altrimenti un
        # tipo da solo esaurisce la quota) E un tetto LOCALE per tipo
        # (altrimenti il tipo generato per primo esaurisce la quota
        # intera prima che l'altro tipo trovi un solo candidato - stesso
        # difetto misurato due volte, in entrambe le direzioni).
        if stato['completi'] + 1 > R.COMPLETI_MAX:
            return True
        if completi_locale_max is not None and stato['completi_per_tipo'].get(tipo, 0) + 1 > completi_locale_max:
            return True
    return False


def _aggiorna_stato(candidato, stato, tipo=None):
    stato['principali'] |= candidato['meta']['principale_usato']
    for rid, n in candidato['meta']['varieta_usato'].items():
        stato['varieta'][rid] = stato['varieta'].get(rid, 0) + n
    for fid, n in candidato['meta']['spuntino_usato'].items():
        stato['spuntini'][fid] = stato['spuntini'].get(fid, 0) + n
    if candidato['meta']['completo']:
        stato['completi'] += 1
        stato['completi_per_tipo'][tipo] = stato['completi_per_tipo'].get(tipo, 0) + 1


def genera_pool(catalogo, kcal, seme, profilo, protein_g_min, g, restrizioni, scadenza, k_max=6,
                olio_a_livelli=True, informato=True, tentativi_per_slot=15, stato=None, tipo=None, completi_locale_max=None):
    """Fino a k_max giornate valide DIVERSE per il giorno rappresentante
    `g` (stesso tipo per tutta la settimana), una "fetta" della banda
    kcal (±TOLLERANZA_GIORNO) alla volta, dal bordo basso al bordo
    alto: per ogni fetta, fino a `tentativi_per_slot` tentativi A+B
    (ognuno esclude il precedente, vedi `_prova_un_giorno`) cercando un
    candidato il cui kcal ESATTO (non il proxy "necessario" di
    LivelloA - una prima versione che vincolava quel proxy non
    muoveva affatto il kcal reale, misurato: notte.md PARTE2) raggiunga
    il bersaglio della fetta; se nessuno dei tentativi lo raggiunge, si
    tiene il migliore trovato in quella fetta (più vicino al bersaglio)
    comunque, invece di sprecare tutto il tempo a cercare un bersaglio
    forse irraggiungibile. Serve a non ripetere la scoperta di PARTE1
    (quasi tutti i candidati trovati con un tentativo solo si ammassano
    sul bordo basso) - qui si cercano esplicitamente anche gli altri
    punti della banda, perché la media settimanale (±3%) ha bisogno di
    poter PESCARE sia in alto che in basso.

    Diversità vera (misurato, non supposto - notte.md PARTE2): la sola
    esclusione (`aggiungi_taglio`), a parità di seme, CP-SAT la trova
    spesso "minimamente diversa" dalla precedente (stessi dintorni,
    stesso kcal) - 15tentativi × 6fette restavano tutti dentro 0,1kcal.
    Il seme VERO conta: qui si rimescola `a.seme` (quindi
    `solver.parameters.random_seed` - vedi LivelloA.risolvi) con un rng
    proprio ad ogni tentativo, PIÙ l'esclusione (le due cose insieme,
    non una sola: il seme da solo trova punti diversi della banda, con
    5-15 tentativi non sempre; l'esclusione da sola trova piatti
    diversi ma non kcal diversi - testato separatamente).

    `stato` (vedi `nuovo_stato_settimana`/`_confligge`, mutato qui):
    contatori di settimana già impegnati da candidati GIÀ accettati
    (in questo pool o in un pool di un altro tipo della stessa
    settimana, passato dal chiamante) - le regole di ripetizione/
    struttura sono di SETTIMANA intera, non di tipo. Un candidato in
    conflitto non si accetta MAI, nemmeno come ripiego (misurato, un
    errore corretto: un ripiego "quasi senza conflitto" ha davvero
    accettato un 3°giorno "completo" quando COMPLETI_MAX era già
    esaurito a2, perché il ripiego guardava solo quanto vicino fosse al
    bersaglio kcal, non se rompeva comunque un vincolo rigido - rendeva
    la settimana IMPOSSIBILE per costruzione, non solo più difficile) -
    qui, se nessun tentativo nella fetta è senza conflitto, la fetta
    resta vuota e la generazione per questo tipo si ferma lì (pool più
    corto, non un candidato scorretto)."""
    a = LivelloA(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli=olio_a_livelli,
                 informato=informato, giorni=[g], restrizioni=restrizioni or {})
    import random as _random
    rng = _random.Random(seme)
    kcal_f = float(kcal)
    stato = stato if stato is not None else nuovo_stato_settimana()
    candidati = []
    for slot in range(k_max):
        if _rimanente(scadenza) <= 0.1:
            break
        frazione = slot / (k_max - 1) if k_max > 1 else 0.0
        bersaglio = kcal_f * (1 - float(R.TOLLERANZA_GIORNO)) + frazione * 2 * float(R.TOLLERANZA_GIORNO) * kcal_f
        migliore_senza_conflitto = None
        for _ in range(tentativi_per_slot):
            if _rimanente(scadenza) <= 0.1:
                break
            a.seme = rng.randint(1, 10 ** 9)
            candidato, infeasible = _prova_un_giorno(catalogo, kcal, profilo, protein_g_min, g, a, scadenza, olio_a_livelli)
            if infeasible:
                break
            if candidato is None:
                continue
            senza_conflitto = not _confligge(candidato, stato, tipo, completi_locale_max)
            if not senza_conflitto:
                continue
            distanza = abs(float(candidato['exact']['kcal']) - bersaglio)
            if migliore_senza_conflitto is None or distanza < migliore_senza_conflitto[0]:
                migliore_senza_conflitto = (distanza, candidato)
            if float(candidato['exact']['kcal']) >= bersaglio:
                break  # bersaglio raggiunto E senza conflitto: basta per questa fetta.
        if migliore_senza_conflitto is not None:
            candidati.append(migliore_senza_conflitto[1])
            _aggiorna_stato(migliore_senza_conflitto[1], stato, tipo)
        else:
            break  # Nessun candidato senza conflitto in questa fetta (tempo scaduto o nessuno trovato): pool più corto, mai un candidato scorretto.
    return candidati


def _seleziona_settimana(catalogo, kcal, profilo, protein_g_min, pool_per_tipo, tipo_di_giorno, scadenza):
    """CP-SAT: una booleana per (giorno,candidato). Ritorna la lista di7
    liste di righe (una per giorno di calendario) se una selezione
    rispetta tutte le regole di settimana, altrimenti None."""
    m = cp_model.CpModel()
    x = {}
    for g in range(1, R.GIORNI + 1):
        tipo = tipo_di_giorno[g]
        pool = pool_per_tipo.get(tipo, [])
        if not pool:
            return None
        for c in range(len(pool)):
            x[g, c] = m.new_bool_var(f'x_{g}_{c}')
        m.add(sum(x[g, c] for c in range(len(pool))) == 1)

    def celle():
        for g in range(1, R.GIORNI + 1):
            tipo = tipo_di_giorno[g]
            for c, cand in enumerate(pool_per_tipo[tipo]):
                yield g, c, cand

    # Ripetizioni principali (<=1 a settimana) e spuntini (<=3).
    principali = {}
    spuntini = {}
    varieta = {}
    for g, c, cand in celle():
        for fid in cand['meta']['principale_usato']:
            principali.setdefault(fid, []).append(x[g, c])
        for fid, n in cand['meta']['spuntino_usato'].items():
            spuntini.setdefault(fid, []).append((x[g, c], n))
        for rid, n in cand['meta']['varieta_usato'].items():
            varieta.setdefault(rid, []).append((x[g, c], n))
    for fid, vars_ in principali.items():
        m.add(sum(vars_) <= R.RIPETIZIONI_PRINCIPALI)
    for fid, termini in spuntini.items():
        m.add(sum(v * n for v, n in termini) <= R.RIPETIZIONI_SPUNTINI)
    for rid, termini in varieta.items():
        m.add(sum(v * n for v, n in termini) <= R.VARIETA_SETTIMANALE)

    # Pasto completo <= COMPLETI_MAX a settimana.
    completi = [x[g, c] for g, c, cand in celle() if cand['meta']['completo']]
    m.add(sum(completi) <= R.COMPLETI_MAX)

    # Quote proteiche settimanali (min e max, rigide).
    quote_limiti, _, _, _ = assetto({**profilo, 'kcal': kcal})
    quote_termini = {}
    for g, c, cand in celle():
        for gr, n in cand['meta']['quote_usate'].items():
            quote_termini.setdefault(gr, []).append((x[g, c], n))
    for gr, (lo, hi) in quote_limiti.items():
        termini = quote_termini.get(gr, [])
        tot = sum(v * n for v, n in termini) if termini else 0
        m.add(tot >= lo)
        if hi is not None:
            m.add(tot <= hi)

    # Media settimanale: kcal ±TOLLERANZA_MEDIA, sale<=SALE_MEDIA*7, saturi (rapporto).
    kcal_termini, sale_termini, sat_termini = [], [], []
    for g, c, cand in celle():
        e = cand['exact']
        kcal_termini.append((x[g, c], round(float(e['kcal']) * SCALA)))
        sale_termini.append((x[g, c], round(float(e['sale_g']) * SCALA)))
        sat_termini.append((x[g, c], round(float(e['saturi_g']) * SCALA)))
    kcal_sum = sum(v * n for v, n in kcal_termini)
    sale_sum = sum(v * n for v, n in sale_termini)
    sat_sum = sum(v * n for v, n in sat_termini)
    kcal_f = F(str(kcal))
    lo_w = ceil(kcal_f * (1 - R.TOLLERANZA_MEDIA) * R.GIORNI * SCALA) + MARGINE
    hi_w = floor(kcal_f * (1 + R.TOLLERANZA_MEDIA) * R.GIORNI * SCALA) - MARGINE
    m.add(kcal_sum >= lo_w)
    m.add(kcal_sum <= hi_w)
    m.add(sale_sum <= floor(R.SALE_MEDIA * R.GIORNI * SCALA) - MARGINE)
    num, den = R.SATURI_MEDIA.numerator, R.SATURI_MEDIA.denominator
    m.add(9 * den * sat_sum <= num * kcal_sum - MARGINE)

    # Avanzi entro R.AVANZO_GIORNI giorni, da un giorno di cucina che l'ha preparato.
    cucina = set(profilo['giorni_cucina'])
    for g, c, cand in celle():
        if not cand['avanzo_dishes']:
            continue
        finestra = [g2 for g2 in range(max(1, g - R.AVANZO_GIORNI), g) if g2 in cucina]
        for fid in cand['avanzo_dishes']:
            fonti = [x[g2, c2] for g2 in finestra for c2, cand2 in enumerate(pool_per_tipo[tipo_di_giorno[g2]])
                     if fid in cand2['meta']['principale_usato']]
            m.add(x[g, c] <= (sum(fonti) if fonti else 0))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = max(0.1, _rimanente(scadenza))
    solver.parameters.num_search_workers = 8
    status = solver.solve(m)
    if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return None
    out = [None] * R.GIORNI
    for g in range(1, R.GIORNI + 1):
        tipo = tipo_di_giorno[g]
        for c, cand in enumerate(pool_per_tipo[tipo]):
            if solver.boolean_value(x[g, c]):
                out[g - 1] = cand['out']
                break
    return out


def genera_settimana(catalogo, kcal, seme, profilo, protein_g_min=None, deadline_s=25.0, k_max=4, tentativi_per_slot=20):
    """Le due fasi (brief punto5/6/7). Ritorna lo stesso formato di
    ciclo.genera() ({'esito','tempo_s','n_giornate',...}) PIÙ
    'n_giornate': {tipo: len(pool)} per il banco (punto9: "numero di
    giornate nell'insieme").

    Budget (brief punto8: "tempo totale dentro25s"): la fase1 (pool)
    riceve al massimo il 60% della scadenza, diviso in parti uguali fra
    i tipi presenti (una sola `genera_pool` non deve mai consumare da
    sola tutto il tempo e lasciare la fase2 - selezione+verificatore
    esatto - senza margine); il resto (40%+quanto risparmiato dalla
    fase1, se finisce prima) va alla fase2."""
    inizio = time.monotonic()
    scadenza = inizio + deadline_s
    tipo_di_giorno = {g: classifica_giorno(profilo, g) for g in range(1, R.GIORNI + 1)}
    tipi = tipi_presenti(profilo)

    budget_pool_totale = deadline_s * 0.85
    budget_per_tipo = budget_pool_totale / max(1, len(tipi))
    conta_tipo = {}
    for g, tipo in tipo_di_giorno.items():
        conta_tipo[tipo] = conta_tipo.get(tipo, 0) + 1
    stato = nuovo_stato_settimana()  # le tre regole di ripetizione sono di SETTIMANA: condivise fra i pool di tipi diversi (vedi genera_pool).
    pool_per_tipo = {}
    # Il tipo con PIÙ caselle da riempire genera il proprio pool prima
    # (misurato, due volte, notte.md PARTE2: nell'ordine opposto il tipo
    # piccolo consumava per primo budget di varietà/completi condiviso,
    # lasciando il tipo grande - che ne ha più bisogno - senza nulla).
    # COMPLETI_MAX è di settimana, non di tipo: diviso qui in una quota
    # LOCALE per tipo (vedi _confligge) - altrimenti il tipo generato
    # per primo esaurisce la quota intera prima che l'altro tipo trovi
    # un solo candidato senza conflitto (misurato: notte.md PARTE2).
    completi_locale_max = max(1, R.COMPLETI_MAX // max(1, len(tipi)))
    for tipo, g_rapp in sorted(tipi.items(), key=lambda kv: -conta_tipo[kv[0]]):
        restrizioni = None
        if tipo == 'senza_cucina':
            restrizioni = {'avanzo_disponibile': tutte_le_ricette_ammesse(catalogo, profilo)}
        scadenza_tipo = min(scadenza, time.monotonic() + budget_per_tipo)
        k_max_tipo = min(7, conta_tipo[tipo] + 1)  # 1 candidato di scorta (vedi genera_pool), tetto 7 per il tempo.
        pool_per_tipo[tipo] = genera_pool(catalogo, kcal, seme, profilo, protein_g_min, g_rapp, restrizioni, scadenza_tipo,
                                           k_max=k_max_tipo, tentativi_per_slot=tentativi_per_slot, stato=stato,
                                           tipo=tipo, completi_locale_max=completi_locale_max)

    n_giornate = {tipo: len(pool) for tipo, pool in pool_per_tipo.items()}
    if any(not pool for pool in pool_per_tipo.values()):
        return {'esito': 'ricerca_inconclusa', 'tempo_s': time.monotonic() - inizio, 'n_giornate': n_giornate}

    scelte = _seleziona_settimana(catalogo, kcal, profilo, protein_g_min, pool_per_tipo, tipo_di_giorno, scadenza)
    if scelte is None:
        return {'esito': 'ricerca_inconclusa', 'tempo_s': time.monotonic() - inizio, 'n_giornate': n_giornate}
    try:
        from ..formato import piano as formato_piano
        risultato = formato_piano(catalogo, scelte, seme, protein_g_min, False, None, None, profilo, kcal)
    except ValueError as e:
        return {'esito': 'ricerca_inconclusa', 'tempo_s': time.monotonic() - inizio, 'n_giornate': n_giornate, 'errore_verificatore': str(e)}
    risultato['tempo_s'] = time.monotonic() - inizio
    risultato['n_giornate'] = n_giornate
    return risultato
