"""Ricerca per chi deve mangiare molto in pochi pasti: si parte da una settimana povera e la si ripara.

Qui quasi ogni pranzo e ogni cena deve stare vicino ai tetti: scegliere a caso non basta. Si trova subito una settimana
che rispetta tutto tranne i minimi di energia, poi si riaprono due giorni alla volta e si riduce l'energia che manca.
Quando non manca più niente il piano rispetta il modello intero. Non trovare un piano non prova che non esista.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import combinations
import random
from threading import Event
import time

from ortools.sat.python import cp_model

from . import obiettivo, regole as R, regole_pasti

# I piatti di pranzo e cena più sostanziosi tenuti accesi: piatti unici, primi senza proteina, secondi, contorni.
# Primi semplici e secondi da soli sono leggeri, ma insieme fanno il pasto completo, che è il più ricco di tutti.
# Il pane sta a parte: da solo ha meno calorie di tante insalate, ma si aggiunge a loro.
ACCESI = {'unico': 30, 'primo': 12, 'secondo': 20, 'contorno': 40, 'pane': 10}
MODELLO_GRANDE = 1500        # con meno voci conviene cercare sul modello intero
DIETA_STRETTA = 2600         # con poche ricette possibili i campioni a caso sbagliano quasi sempre
THREAD = 6                   # chi arriva qui fa smettere presto gli altri gradini: sei zone per giro
FERMI = 2                    # giri senza progressi prima di riaprire tre giorni alla volta
LIMITE_PARTENZA, LIMITE_PASSO, PASSO_MASSIMO_S = 12.0, 1.5, 15
PESO_MANCA, GUSTO_MASSIMO = 20, 500   # il gusto vale al massimo mezza kcal in tutta la zona
LIMITE_PASTI, RIPETI_PASTI = 3.0, 4   # stesso pasto su tutta la settimana
DENSITA_PARTENZA = ((2, 3, 4), (4, 5, 6), (7, 7, 7))   # una per partenza: dalla più svelta alla più larga
PARTENZE = 3                 # per thread
FATTIBILE = (cp_model.OPTIMAL, cp_model.FEASIBLE)
SCALA = R.SCALA_NUTRIENTI // 1000 or 1


def _energie(w):
    """Kcal massime di ogni piatto a pranzo o cena, divise per il posto che ha nel pasto."""
    gruppi = {nome: {} for nome in ACCESI}
    for v in w.voci:
        if v.pasto not in ('pranzo', 'cena'):
            continue
        riga = v.ricetta.riga
        massimo = sum(k * list(w.m.proto.variables[x.index].domain)[-1] for x, k in v.nutrienti['kcal'])
        unico = riga['meal_slot'] == 'primo' and 'proteina_principale' in (riga.get('ruoli_coperti') or [])
        pane = v.ricetta.gruppo_contorno == 'pane'
        gruppo = gruppi['unico' if unico else 'pane' if pane else riga['meal_slot'] if riga['meal_slot'] in gruppi else 'contorno']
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


def _con_scarti(w, fissi):
    """Modello senza obiettivo, con i soli piatti ricchi e una variabile «manca» in ogni minimo di energia."""
    base = w.m.clone()
    obiettivo.togli(w, base)
    base.clear_hints()
    scarti = []
    for i in w.minimi_energia:
        manca = base.new_int_var(0, 10**7, f'manca_{i}')
        lineare = base.proto.constraints[i].linear
        lineare.vars.append(manca.index)
        lineare.coeffs.append(SCALA)
        scarti.append(manca)
    accesi = set()
    for nome, energie in _energie(w).items():
        quanti = ACCESI[nome]
        accesi.update(sorted(energie, key=lambda r: (-energie[r], r))[:quanti])
    for v in w.voci:
        if v.pasto in ('pranzo', 'cena') and v.ricetta.riga['id'] not in accesi and v.scelta.index not in fissi:
            for x in (v.scelta, v.fattore, *v.oli.values()):
                dominio = base.proto.variables[x.index].domain
                dominio.clear()
                dominio.extend([0, 0])
    return base, scarti


def _zone(w, quanti):
    """Le parti di settimana da riaprire: gruppi di giorni e, quando serve di più, lo stesso pasto su tutti i giorni.

    Un primo si usa una volta a settimana: per scambiarlo fra giorni lontani non basta riaprirne due o tre.
    """
    zone = [(lambda v, g=g: v.giorno in g, LIMITE_PASSO * (quanti - 1), set(g)) for g in combinations(range(1, 8), quanti)]
    if quanti == 3:
        pasti = sorted({v.pasto for v in w.voci})
        leggeri = tuple(p for p in pasti if p not in ('pranzo', 'cena'))
        for gruppo in (leggeri, ('pranzo',), ('cena',), ('pranzo', *leggeri), ('cena', *leggeri)):
            zone += [(lambda v, g=gruppo: v.pasto in g, LIMITE_PASTI, set(range(1, 8)))] * RIPETI_PASTI
    return zone


def _giorni_dei_minimi(w):
    """Per ogni minimo di energia, i giorni dei piatti che lo riempiono."""
    di_variabile = {x.index: v.giorno for v in w.voci for x, _ in v.nutrienti['kcal']}
    return [{di_variabile[i] for i in w.m.proto.constraints[c].linear.vars if i in di_variabile} for c in w.minimi_energia]


def _scegli(zone, giorni, quante):
    """Le prime zone che toccano un giorno a cui manca energia; None se non ce ne sono abbastanza."""
    utili = [z for z in zone if z[2] & giorni][:quante]
    if len(utili) < quante:
        return None
    for z in utili:
        zone.remove(z)
    return utili


def cerca(w, seme, scadenza, thread, accetta):
    """Stesso contratto di ricerca_campione.cerca: (esito, stato, traccia)."""
    from .ricerca_campione import _campione, _fissi
    thread = max(thread, THREAD)
    fissi = _fissi(w)
    base, scarti = _con_scarti(w, fissi)
    dei_minimi = _giorni_dei_minimi(w)
    inizio, attivi, fine_partenze = time.monotonic(), [], Event()
    variabili = range(len(base.proto.variables))

    def risolvi(modello, limite, numero):
        solver = cp_model.CpSolver()
        p = solver.parameters
        p.num_workers = 1
        p.random_seed = (seme + 7919 * numero) % 2147483648
        p.cp_model_probing_level = 0
        p.symmetry_level = 0
        p.max_deterministic_time = limite
        p.max_time_in_seconds = max(.01, min(PASSO_MASSIMO_S, scadenza - time.monotonic()))
        attivi.append(solver)
        return solver, solver.solve(modello)

    def valori(solver):
        return [solver.value(base.get_int_var_from_proto_index(i)) for i in variabili]

    def partenza(k):
        if fine_partenze.is_set():
            return None, cp_model.UNKNOWN
        modello = _campione(base, w, DENSITA_PARTENZA[k % len(DENSITA_PARTENZA)], random.Random(f'{seme}/{k}'), set(), fissi)
        return risolvi(modello, LIMITE_PARTENZA, k)

    def prepara(punto):
        """La parte uguale per tutte le zone di un giro: farla una volta sola lascia il tempo al risolutore."""
        modello = base.clone()
        modello.proto.solution_hint.vars.extend(variabili)
        modello.proto.solution_hint.values.extend(punto)
        modello.minimize(sum(modello.get_int_var_from_proto_index(x.index) for x in scarti))
        return modello

    def ripara(pronto, punto, zona, numero, cambia):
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
        return risolvi(modello, limite, numero)

    traccia, caso, gruppi, numero = [], random.Random(seme), {2: [], 3: []}, thread
    migliore, fermi = None, 0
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
                quanti = 3 if fermi >= FERMI else 2
                mancanti = {g for x, giorni in zip(scarti, dei_minimi) if migliore[2].value(x) for g in giorni}
                scelte = _scegli(gruppi[quanti], mancanti, thread)
                if scelte is None:
                    gruppi[quanti] = _zone(w, quanti)
                    caso.shuffle(gruppi[quanti])
                    scelte = _scegli(gruppi[quanti], mancanti, thread)
                pronto = prepara(migliore[1])
                giro = [(pronto, migliore[1], zona, numero + i, fermi and i % 2) for i, zona in enumerate(scelte)]
                numero += thread
                prima = migliore[0]
                for solver, stato in squadra.map(lambda x: ripara(*x), giro):
                    # Anche a pari merito si cambia settimana: restare sempre sulla stessa blocca la ricerca.
                    if stato in FATTIBILE and (manca := sum(solver.value(x) for x in scarti)) <= migliore[0]:
                        migliore = manca, valori(solver), solver, stato
                # Sotto l'1% di progresso il giro conta come fermo.
                fermi = 0 if migliore[0] < .99 * prima and quanti == 2 else fermi + 1 if migliore[0] >= .99 * prima else fermi
        finally:
            for solver in attivi:
                solver.stop_search()
    return None, 'UNKNOWN', traccia
