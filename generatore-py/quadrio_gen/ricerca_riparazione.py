"""Ricerca per chi deve mangiare molto in pochi pasti: si parte da una settimana povera e la si ripara.

Qui quasi ogni pranzo e ogni cena deve stare vicino ai tetti: scegliere a caso non basta. Si trova subito una settimana
che rispetta tutto tranne i minimi di energia, poi si riaprono uno o due giorni alla volta e si riduce l'energia che manca.
Quando non manca più niente il piano rispetta il modello intero. Non trovare un piano non prova che non esista.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import combinations
import random
from threading import Event
import time

from ortools.sat.python import cp_model

from . import obiettivo, piatto_normale, regole as R, regole_pasti
from .ricerca_campione import solo_pronti

# I piatti di pranzo e cena più sostanziosi tenuti accesi: piatti unici, primi senza proteina, secondi, contorni.
# Primi semplici e secondi da soli sono leggeri, ma insieme fanno il pasto completo, che è il più ricco di tutti.
# Il pane sta a parte: da solo ha meno calorie di tante insalate, ma si aggiunge a loro.
ACCESI = {'unico': 30, 'primo': 12, 'secondo': 20, 'contorno': 40, 'pane': 10}
# Con tante ricette possibili ogni zona costa di più: si accendono meno piatti, e anche a colazione e spuntino solo i ricchi.
SCELTA_AMPIA = 4000
ACCESI_SCELTA_AMPIA = {'unico': 24, 'primo': 8, 'secondo': 14, 'contorno': 24, 'pane': 6, 'spuntino': 20,
                       'pancake': 6, 'colazione': 8, 'sfuso': 12}
# I pancake sono i più ricchi ma al massimo 3 a settimana: contati con le altre colazioni prendevano quasi tutti i posti
# e gli altri quattro giorni restavano senza scelta. Anche gli sfusi stanno a parte: da soli pesano poco, insieme molto.
MODELLO_GRANDE = 1500        # con meno voci conviene cercare sul modello intero
DIETA_STRETTA = 2600         # con poche ricette possibili i campioni a caso sbagliano quasi sempre
THREAD = 6                   # chi arriva qui fa smettere presto gli altri gradini: sei zone per giro
FERMI = 2                    # giri senza progressi prima di riaprire tre giorni alla volta
LIMITE_PARTENZA, LIMITE_PASSO, PASSO_MASSIMO_S = 12.0, 1.0, 15
FINALE, PAZIENZA_FINALE = 400, 2     # sotto queste kcal mancanti ogni zona ha più tempo: i passi brevi non chiudono
# Alla fine servono piatti con le calorie giuste, non solo i più ricchi: metà delle zone può usare tutti i piatti.
# Su BR-E16 fermo a 39 kcal, con i soli piatti ricchi le coppie di giorni erano dimostrate chiuse; con tutti no.
PESO_MANCA, GUSTO_MASSIMO = 20, 500   # il gusto vale al massimo mezza kcal in tutta la zona
LIMITE_UNIONE = .4
# Una zona non finisce mai nel suo limite: conta quanto migliora prima. Provate a parità di tempo su 18 zone vere di
# BR-C11 e BR-C13, queste due togliono circa il doppio dell'energia mancante; tutte e due insieme non tolgono niente.
MODI_ZONA = ({'cp_model_presolve': False}, {'linearization_level': 2})
# Un giorno solo con tutti i piatti si risolve quasi fino in fondo, e i giorni migliorati si sommano. Su una corsa vera di
# BR-A17, a 1.369 kcal mancanti, i sette giorni ne toglievano 2.512 in tutto e sette coppie 356. Poi servono le coppie.
MODO_UN_GIORNO = MODI_ZONA[0]
PESO_PROTEINE = 10           # un grammo di proteine che manca conta come 10 kcal
LIMITE_PASTI, RIPETI_PASTI = 3.0, 4   # stesso pasto su tutta la settimana
DENSITA_PARTENZA = ((2, 3, 4), (4, 5, 6), (7, 7, 7))   # una per partenza: dalla più svelta alla più larga
PARTENZE = 3                 # per thread
FATTIBILE = (cp_model.OPTIMAL, cp_model.FEASIBLE)
SCALA = R.SCALA_NUTRIENTI // 1000 or 1


def _energie(w):
    """Kcal massime di ogni piatto, divise per il posto che ha nel pasto."""
    gruppi = {nome: {} for nome in ACCESI_SCELTA_AMPIA}
    for v in w.voci:
        riga = v.ricetta.riga
        massimo = sum(k * list(w.m.proto.variables[x.index].domain)[-1] for x, k in v.nutrienti['kcal'])
        unico = riga['meal_slot'] == 'primo' and 'proteina_principale' in (riga.get('ruoli_coperti') or [])
        pane = v.ricetta.gruppo_contorno == 'pane'
        colazione = riga['meal_slot'] == 'colazione' and (
            'pancake' if riga['id'] in piatto_normale.PANCAKE else 'sfuso' if riga['id'].startswith('componente:') else 'colazione')
        gruppo = gruppi['unico' if unico else 'pane' if pane else colazione or riga['meal_slot'] if riga['meal_slot'] in gruppi else 'contorno']
        gruppo[riga['id']] = max(gruppo.get(riga['id'], 0), massimo)
    return gruppi


def serve(w):
    """Vero con una dieta stretta, o se i 14 piatti più ricchi arrivano appena al centro delle fasce di pranzo e cena."""
    if len(w.voci) < MODELLO_GRANDE or w.parziale:
        return False
    if len(w.voci) < DIETA_STRETTA:
        return True
    energie = _energie(w)
    migliori = sorted((k for g in ('unico', 'primo', 'secondo') for k in energie[g].values()), reverse=True)[:14]
    spuntini = w.profilo.get('numero_spuntini')
    spuntini = 2 if spuntini is None else spuntini
    fasce = [x for p in ('pranzo', 'cena') for x in regole_pasti.limiti(p, w.profilo['kcal'], spuntini)]
    return sum(migliori) / len(migliori) <= float(sum(fasce) / 4) * R.SCALA_NUTRIENTI


def _minimi(w):
    """I minimi che la settimana di partenza può mancare: energia e proteine del giorno (per una dieta vegana pesano di più)."""
    return [*w.minimi_energia, *w.minimi_proteine]


def _con_scarti(w, fissi, tutti=False):
    """Modello senza obiettivo, con i soli piatti ricchi (o `tutti`) e una variabile «manca» in ogni minimo di energia o proteine."""
    base = w.m.clone()
    obiettivo.togli(w, base)
    base.clear_hints()
    scarti = []
    for i in _minimi(w):
        manca = base.new_int_var(0, 10**7, f'manca_{i}')
        lineare = base.proto.constraints[i].linear
        lineare.vars.append(manca.index)
        lineare.coeffs.append(SCALA if i in w.minimi_energia else SCALA // PESO_PROTEINE)
        scarti.append(manca)
    if tutti:
        return base, scarti
    accesi, quanti_accesi = set(), ACCESI_SCELTA_AMPIA if len(w.voci) >= SCELTA_AMPIA else ACCESI
    for nome, energie in _energie(w).items():
        quanti = quanti_accesi.get(nome, len(energie))
        accesi.update(sorted(energie, key=lambda r: (-energie[r], r))[:quanti])
    sempre = solo_pronti(w)
    for v in w.voci:
        if v.ricetta.pronto and v.giorno in sempre:
            continue
        if v.ricetta.riga['id'] not in accesi and v.scelta.index not in fissi:
            for x in (v.scelta, v.fattore, *v.oli.values()):
                dominio = base.proto.variables[x.index].domain
                dominio.clear()
                dominio.extend([0, 0])
    return base, scarti


def _riaccendi_scelti(w, modello, punto):
    """Riaccende i piatti della settimana di partenza: un modello con i soli piatti ricchi non può averne uno spento.

    Le zone finali usano tutti i piatti. Se ne entrava uno non ricco, al giro dopo le altre zone lo trovavano spento
    e finivano subito come impossibili: su BR-A17, seme 404, erano quattro zone su sei.
    """
    scelti = {v.ricetta.riga['id'] for v in w.voci if punto[v.scelta.index]}
    for v in w.voci:
        if v.ricetta.riga['id'] in scelti:
            for x in (v.scelta, v.fattore, *v.oli.values()):
                dominio = modello.proto.variables[x.index].domain
                dominio.clear()
                dominio.extend(list(w.m.proto.variables[x.index].domain))


def _zone(w, quanti):
    """Le parti di settimana da riaprire: gruppi di giorni e, quando serve di più, lo stesso pasto su tutti i giorni.

    Un primo si usa una volta a settimana: per scambiarlo fra giorni lontani non basta riaprirne due o tre.
    """
    zone = [(lambda v, g=g: v.giorno in g, LIMITE_PASSO * max(1, quanti - 1), set(g)) for g in combinations(range(1, 8), quanti)]
    if quanti == 3:
        pasti = sorted({v.pasto for v in w.voci})
        leggeri = tuple(p for p in pasti if p not in ('pranzo', 'cena'))
        for gruppo in (leggeri, ('pranzo',), ('cena',), ('pranzo', *leggeri), ('cena', *leggeri)):
            zone += [(lambda v, g=gruppo: v.pasto in g, LIMITE_PASTI, set(range(1, 8)))] * RIPETI_PASTI
    return zone


def _giorni_dei_minimi(w):
    """Per ogni minimo di energia, i giorni dei piatti che lo riempiono."""
    di_variabile = {x.index: v.giorno for v in w.voci for x, _ in v.nutrienti['kcal']}
    return [{di_variabile[i] for i in w.m.proto.constraints[c].linear.vars if i in di_variabile} for c in _minimi(w)]


def _scegli(zone, giorni, quante, completa=False):
    """Le prime zone che toccano un giorno a cui manca energia; se sono poche None, o con `completa` anche le altre.

    Un giorno solo sta in sei coppie: con più di sei processi il resto riapre altri giorni, che possono cedere un piatto.
    """
    utili = [z for z in zone if z[2] & giorni][:quante]
    if len(utili) < quante:
        if not completa:
            return None
        utili += [z for z in zone if not z[2] & giorni][:quante - len(utili)]
    for z in utili:
        zone.remove(z)
    return utili


def _da_unire(esiti, prima):
    """Gruppi di miglioramenti fatti su giorni diversi, dal più ricco: `esiti` sono (manca, giorni), dal migliore."""
    buoni = [i for i, (manca, _) in enumerate(esiti) if manca < prima]
    gruppi = [g for n in range(min(len(buoni), 7), 1, -1) for g in combinations(buoni, n)
              if len(set().union(*(esiti[i][1] for i in g))) == sum(len(esiti[i][1]) for i in g)]
    return sorted(gruppi, key=lambda g: -sum(prima - esiti[i][0] for i in g))


def _unisci(w, esiti):
    """Le scelte accese prendendo ogni giorno dalla zona che l'ha migliorato, gli altri dal primo."""
    di_giorno = {g: e[1] for e in esiti for g in e[4]}
    return {v.scelta.index for v in w.voci if di_giorno.get(v.giorno, esiti[0][1])[v.scelta.index]}


def cerca(w, seme, scadenza, thread, accetta):
    """Stesso contratto di ricerca_campione.cerca: (esito, stato, traccia)."""
    from .ricerca_campione import _campione, _fissi
    thread = max(thread, THREAD)
    fissi = _fissi(w)
    base, scarti = _con_scarti(w, fissi)
    intera = None                # stesse variabili di `base`, con tutti i piatti accesi: si fa solo quando serve
    dei_minimi = _giorni_dei_minimi(w)
    inizio, attivi, fine_partenze = time.monotonic(), [], Event()
    variabili = range(len(base.proto.variables))

    def risolvi(modello, limite, numero, modo=()):
        solver = cp_model.CpSolver()
        p = solver.parameters
        p.num_workers = 1
        p.random_seed = (seme + 7919 * numero) % 2147483648
        p.cp_model_probing_level = 0
        p.symmetry_level = 0
        for nome in modo:
            setattr(p, nome, modo[nome])
        p.max_deterministic_time = limite
        p.max_time_in_seconds = max(.01, min(PASSO_MASSIMO_S, scadenza - time.monotonic()))
        attivi.append(solver)
        return solver, solver.solve(modello)

    def valori(solver):
        # Uno alla volta sono 44 ms, sei volte per giro: per BR-A17 un sesto di tutto il tempo.
        return list(solver.response_proto.solution)

    def partenza(k):
        if fine_partenze.is_set():
            return None, cp_model.UNKNOWN
        modello = _campione(base, w, DENSITA_PARTENZA[k % len(DENSITA_PARTENZA)], random.Random(f'{seme}/{k}'), set(), fissi)
        return risolvi(modello, LIMITE_PARTENZA, k)

    def prepara(punto, base):
        """La parte uguale per tutte le zone di un giro: farla una volta sola lascia il tempo al risolutore."""
        modello = base.clone()
        _riaccendi_scelti(w, modello, punto)
        modello.proto.solution_hint.vars.extend(variabili)
        modello.proto.solution_hint.values.extend(punto)
        modello.minimize(sum(modello.get_int_var_from_proto_index(x.index) for x in scarti))
        return modello

    def ripara(pronto, punto, zona, numero, cambia, pazienza, modo):
        libera, limite, _ = zona
        modello = pronto.clone()
        if cambia:
            # A pari energia il risolutore ridà il suggerimento: un gusto a caso per i piatti fa cambiare settimana davvero.
            gusti = random.Random(f'{seme}/{numero}')
            modello.minimize(PESO_MANCA * sum(modello.get_int_var_from_proto_index(x.index) for x in scarti)
                             + sum(gusti.randrange(GUSTO_MASSIMO) * modello.get_bool_var_from_proto_index(v.scelta.index)
                                   for v in w.voci if libera(v)))
        for v in w.voci:
            if not libera(v):
                # Fissare il dominio costa meno di un vincolo in più. Le porzioni dei piatti già scelti restano libere.
                dominio = modello.proto.variables[v.scelta.index].domain
                dominio.clear()
                dominio.extend([punto[v.scelta.index]] * 2)
        return risolvi(modello, limite * pazienza, numero, modo)

    def porzioni(pronto, accese, numero):
        """Piatti già decisi, solo le porzioni da trovare: dice se due miglioramenti stanno insieme."""
        modello = pronto.clone()
        for v in w.voci:
            dominio = modello.proto.variables[v.scelta.index].domain
            dominio.clear()
            dominio.extend([v.scelta.index in accese] * 2)
        return risolvi(modello, LIMITE_UNIONE, numero)

    traccia, caso, gruppi, numero = [], random.Random(seme), {2: [], 3: []}, thread
    migliore, fermi, un_giorno = None, 0, True
    with ThreadPoolExecutor(thread) as squadra:
        try:
            # Vince la prima partenza che arriva: i secondi servono a riparare, non a scegliere da dove iniziare.
            for fatto in as_completed([squadra.submit(partenza, k) for k in range(PARTENZE * thread)]):
                solver, stato = fatto.result()
                if migliore is None and stato in FATTIBILE:
                    migliore = sum(solver.value(x) for x in scarti), valori(solver), solver, stato
                    fine_partenze.set()
                    for altro in list(attivi):
                        altro.stop_search()
            while migliore is not None and time.monotonic() < scadenza:
                traccia.append({'tentativo': numero, 'stato': 'riparazione', 'manca_kcal': round(migliore[0] / 1000),
                                'secondi': round(time.monotonic() - inizio, 2)})
                if migliore[0] == 0:
                    out = accetta((migliore[2], migliore[3]))
                    if out is not None:
                        return out, 'piano', traccia
                    traccia[-1]['ricontrollo'] = 'non superato'
                    break
                quanti = 1 if un_giorno else 3 if fermi >= FERMI else 2
                mancanti = {g for x, giorni in zip(scarti, dei_minimi) if migliore[2].value(x) for g in giorni}
                if un_giorno:
                    scelte = [z for z in _zone(w, 1) if z[2] & mancanti]
                    caso.shuffle(scelte)
                    scelte = scelte[:thread]
                else:
                    scelte = _scegli(gruppi[quanti], mancanti, thread)
                if scelte is None:
                    gruppi[quanti] = _zone(w, quanti)
                    caso.shuffle(gruppi[quanti])
                    scelte = _scegli(gruppi[quanti], mancanti, thread, completa=True)
                finale = migliore[0] < FINALE * 1000
                if (finale or un_giorno) and intera is None:
                    intera = _con_scarti(w, fissi, tutti=True)[0]
                pronto = None if un_giorno else prepara(migliore[1], base)
                largo = prepara(migliore[1], intera) if finale or un_giorno else pronto
                pazienza = PAZIENZA_FINALE if quanti == 2 and finale else 1
                giro = [(largo, migliore[1], zona, numero + i, False, 1, MODO_UN_GIORNO) if un_giorno else
                        (largo if i // 2 % 2 else pronto, migliore[1], zona, numero + i, fermi and i % 2, pazienza,
                         MODI_ZONA[(numero + i) % len(MODI_ZONA)]) for i, zona in enumerate(scelte)]
                numero += thread
                prima = migliore[0]
                esiti = []
                for zona, (solver, stato) in zip(scelte, squadra.map(lambda x: ripara(*x), giro)):
                    # Anche a pari merito si cambia settimana: restare sempre sulla stessa blocca la ricerca.
                    if stato in FATTIBILE and (manca := sum(solver.value(x) for x in scarti)) <= prima:
                        esiti.append((manca, valori(solver), solver, stato, zona[2]))
                if esiti:
                    esiti.sort(key=lambda e: e[0])
                    migliore = esiti[0][:4]
                    insiemi = _da_unire([(e[0], e[4]) for e in esiti], prima)[:thread]
                    unioni = [(largo, _unisci(w, [esiti[i] for i in gruppo]), numero + n) for n, gruppo in enumerate(insiemi)]
                    for solver, stato in squadra.map(lambda x: porzioni(*x), unioni):
                        if stato in FATTIBILE and (manca := sum(solver.value(x) for x in scarti)) < migliore[0]:
                            migliore = manca, valori(solver), solver, stato
                # Sotto l'1% di progresso il giro conta come fermo.
                meglio = migliore[0] < .99 * prima
                if not un_giorno:
                    fermi = 0 if meglio and quanti == 2 else fermi if meglio else fermi + 1
                un_giorno = meglio     # finché si migliora si torna ai giorni da soli, se no si passa alle coppie
        finally:
            for solver in attivi:
                solver.stop_search()
    return None, 'UNKNOWN', traccia
