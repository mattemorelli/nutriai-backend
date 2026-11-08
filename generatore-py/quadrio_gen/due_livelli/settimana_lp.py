"""BLOCCO R11: settimana da giorni "solo piatti", grammi decisi alla
fine su un unico LP di settimana.

Idea (brief): il difetto di BLOCCO R10 era che ogni giornata entrava
nell'insieme con i grammi già fissati (decisi un giorno alla volta, da
LivelloB-giorno) - la media settimanale non si poteva più aggiustare
dopo, perché i grammi erano già congelati. Qui l'insieme contiene SOLO
i piatti (più il livello d'olio) di ogni giornata; i grammi si
decidono una volta sola, con un LP UNICO su tutta la settimana insieme
(LivelloB con `giorni=None`, le stesse regole già esistenti - nessuna
formula nuova), dopo aver scelto quali7giornate usare.

Riusa quasi tutto BLOCCO R10 (`settimana_da_giorni.py`): stessa
classificazione dei tipi di giorno, stesso `genera_pool` (stessi tre
meccanismi di diversità corretti in quel blocco - esclusione+seme,
stato condiviso contro i conflitti di ripetizione/varietà/spuntini,
quota "completo" locale per tipo), stesso `metadati_candidato` (BLOCCO
R5) per i vincoli di ripetizione/quote/avanzi. La differenza è SOLO in
cosa si tiene di ogni candidato (i piatti e gli intervalli min-max dei
nutrienti, non i grammi) e in come si decide la settimana finale (un
LP unico dopo la scelta, non grammi già scelti giorno per giorno).

**Due correzioni trovate in PARTE1 (notte.md), applicate qui con una
sottoclasse LOCALE di LivelloB - mai nel file condiviso livello_b.py,
usato anche da R9/R10/i test permanenti di quei blocchi:**
1. **Riparazione del recinto di porzione dopo l'arrotondamento**
   (vedi `LivelloBMargineSaturi._estrai`) - NON un margine sul vincolo
   continuo: un margine è stato provato per primo e SCARTATO (rompeva
   i piani veri di P01/P02, già validi, anche con un margine
   minuscolo - vedi il docstring della classe per il perché: molte
   voci stanno LEGITTIMAMENTE al minimo di porzione per costruzione
   dell'obiettivo, non per un caso raro vicino al limite). La vera
   causa (misurata) è che fattore e olio si arrotondano ciascuno alla
   propria griglia indipendentemente - corretto spostando la
   differenza sull'olio (ha più margine) in aritmetica esatta, senza
   introdurre nessun nuovo arrotondamento.
2. **SATURI_GIORNO per davvero** (non solo sulla media settimanale):
   formato.piano applica questo tetto PER GIORNO per retrocompatibilità
   col motore vecchio (regole.py riga30), ma LivelloA/B di oggi lo
   modellano SOLO sulla media settimanale (BLOCCO R3) - scegliendo i
   piatti di una giornata senza mai controllare il suo picco di saturi,
   si può costruire una giornata che il verificatore esatto rifiuta
   (misurato in PARTE1: P01 giorno3, P02 giorno6). Qui si aggiunge il
   vincolo per ogni giorno, sia nella verifica di fattibilità della
   singola giornata (PARTE2) sia nell'LP finale di settimana (PARTE3) -
   così un candidato accettato ha SEMPRE almeno un punto di grammi
   valido anche per questo vincolo, non solo per gli altri.
"""
import time
from fractions import Fraction as F
from math import ceil, floor
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
from .. import regole as R
from ..quote import assetto
from ..metadati import modello as modello_pasto
from . import settimana_da_giorni as S
from .livello_b import LivelloB as _LivelloBOriginale
from .livello_a import _nutrienti_oli
from .livello_b import _tetto_fattore
from .giorno import _verifica_giorno
from ..catalogo import CAMPI


class LivelloBMargineSaturi(_LivelloBOriginale):
    """LivelloB + riparazione del recinto di porzione dopo
    l'arrotondamento + SATURI_GIORNO per ogni giorno (vedi docstring
    del modulo). Usata SOLO da questo modulo (R11): mai assegnata al
    LivelloB condiviso, mai importata da R9/R10/ciclo.py/giorno.py/
    scheletro.py.

    **Un margine sul vincolo CONTINUO (`_massa`) è stato provato e
    SCARTATO** (misurato: notte.md, BLOCCO R11 PARTE1/2 - rompeva i
    piani veri già validi di P01/P02, anche con un margine minuscolo,
    0,05g): il vero motivo per cui "Ricontrollo esatto: recinto
    porzione" scattava non era un punto ottimo vicino al limite in
    generale - è NORMALE e CORRETTO che molte voci (i contorni/spuntini
    "secondari", non l'ancora del pasto) stiano esattamente al minimo
    di porzione (fattore=PORZIONE_MIN) per costruzione dell'obiettivo
    (minimizzare la deviazione dal target spendendo quanto meno
    possibile sulle voci secondarie) - un margine sul vincolo rompe
    PROPRIO queste voci, la maggioranza, non un caso raro. La vera
    causa è che fattore e olio si arrotondano CIASCUNO alla propria
    griglia (FATTORE_SCALA, SCALA_OLIO) INDIPENDENTEMENTE (vedi
    `_estrai`, livello_b.py) - se l'olio arrotonda per difetto mentre
    il fattore è già al proprio minimo, la MASSA combinata (che dipende
    da entrambi) può cadere sotto il minimo anche se il fattore da
    solo è esattamente al limite giusto. Corretto qui RIPARANDO
    `_estrai()`: se la massa risultante cade appena fuori dal recinto,
    si sposta la differenza SULL'OLIO (ha più margine, può solo
    scendere dalla proporzione - nutrienti.py) prima di toccare il
    fattore, e solo in esatta aritmetica (nessun nuovo arrotondamento,
    nessun nuovo errore introdotto)."""

    def _estrai(self):
        out = super()._estrai()
        for giorno_righe in out:
            # Margine residuo di OLIO_PASTO/OLIO_GIORNO ancora disponibile
            # (dopo l'arrotondamento originale) - la riparazione può
            # spostare la carenza sull'olio SOLO dentro questo margine,
            # altrimenti risolverebbe il recinto di porzione rompendo il
            # tetto di olio (misurato: P05, "Ricontrollo esatto: olio
            # pasto" - la prima versione di questa riparazione non
            # controllava i tetti di olio, solo il tetto proprio del
            # singolo piatto).
            margine_pasto = {}
            margine_giorno = R.OLIO_GIORNO - sum(sum(o.values()) for (_, _, _, o, _) in giorno_righe)
            for pasto_nome, _, _, o, _ in giorno_righe:
                margine_pasto[pasto_nome] = margine_pasto.get(pasto_nome, R.OLIO_PASTO) - sum(o.values())
            for idx, (pasto, r, fattore, oli, avanzo) in enumerate(giorno_righe):
                oli_peso_base = sum((F(str(i['grams'])) for i in r.oli), F(0))
                nonolio = r.peso - oli_peso_base
                massa = nonolio * fattore + sum(oli.values(), F(0))
                lo_m = R.PORZIONE_MIN * r.peso
                hi_m = R.PORZIONE_MAX * r.peso
                if massa < lo_m:
                    carenza = lo_m - massa
                    grammi_oli = {i['food_id']: F(str(i['grams'])) for i in r.oli}
                    for fid in oli:
                        tetto_oli = grammi_oli[fid] * fattore
                        spazio = min(tetto_oli - oli[fid], margine_pasto[pasto], margine_giorno)
                        if spazio > 0:
                            spostato = min(spazio, carenza)
                            oli[fid] += spostato
                            carenza -= spostato
                            margine_pasto[pasto] -= spostato
                            margine_giorno -= spostato
                        if carenza <= 0:
                            break
                    if carenza > 0 and nonolio > 0:
                        fattore += carenza / nonolio
                elif massa > hi_m:
                    eccesso = massa - hi_m
                    for fid in oli:
                        spostato = min(oli[fid], eccesso)
                        oli[fid] -= spostato
                        eccesso -= spostato
                        margine_pasto[pasto] += spostato
                        margine_giorno += spostato
                        if eccesso <= 0:
                            break
                    if eccesso > 0 and nonolio > 0:
                        fattore -= eccesso / nonolio
                giorno_righe[idx] = (pasto, r, fattore, oli, avanzo)
        return out

    def _nutrizione(self):
        super()._nutrizione()
        s = self.solver
        for g in self.giorni:
            kcal, prot, sale, sat = self._nutrienti_giorno(g)
            s.Add(9 * sat <= float(R.SATURI_GIORNO) * kcal)


def _unico_per_pasto_da_righe(righe_per_pasto):
    """{(giorno,pasto): bool} - True se 'piatto_unico' (metadati.modello,
    nessuna formula nuova), per i soli pasti principali (pranzo/cena)."""
    out = {}
    for (g, pasto), ricette in righe_per_pasto.items():
        if pasto not in ('pranzo', 'cena'):
            continue
        piatti_dict = [{'slot': r.riga['meal_slot'], 'ruoli_coperti': r.riga.get('ruoli_coperti') or []} for r in ricette]
        out[g, pasto] = modello_pasto(piatti_dict) == 'piatto_unico'
    return out


def _intervalli_giorno(catalogo, righe_per_pasto, unico_per_pasto):
    """Intervalli min-max di kcal/proteine/sale/saturi di un giorno, su
    TUTTI i fattori ammessi di ogni piatto (brief PARTE2 punto2) - STESSA
    aritmetica di LivelloA._nut_bounds (ceil/floor, oli sottratti per il
    minimo perché possono scendere indipendentemente dal fattore -
    nutrienti.py), ma con il tetto VERO (livello_b._tetto_fattore, ora
    che `unico` è noto PER PASTO) invece del tetto largo "per sicurezza"
    che LivelloA usa perché non lo sa ancora in quella fase. NON
    l'equivalente "informato" di metadati_candidato (quello è legato a
    un passo/variabile di ricerca di Livello A, non al vero intervallo
    pieno - misurato: notte.md, BLOCCO R11 PARTE2, kcal_hi risultava
    inferiore al kcal REALE poi trovato da Livello B)."""
    kcal_hi = kcal_lo = sale_lo = sat_lo = F(0)
    prot_hi = F(0)
    for (g, pasto), ricette in righe_per_pasto.items():
        unico = unico_per_pasto.get((g, pasto), False)
        for r in ricette:
            lo, hi = _tetto_fattore(catalogo, r, unico)
            oli = _nutrienti_oli(catalogo, r)
            kcal_hi += r.nutrienti_base['kcal'] * hi
            kcal_lo += (r.nutrienti_base['kcal'] - oli['kcal']) * lo
            sale_lo += (r.nutrienti_base['sale_g'] - oli['sale_g']) * lo
            sat_lo += (r.nutrienti_base['saturi_g'] - oli['saturi_g']) * lo
            prot_hi += r.nutrienti_base['proteine_g'] * hi
    return {
        'kcal_hi': ceil(kcal_hi), 'kcal_lo': floor(kcal_lo),
        'sale_lo': floor(sale_lo), 'sat_lo': floor(sat_lo),
        'prot_hi': ceil(prot_hi),
    }


def genera_pool_r11(catalogo, kcal, seme, profilo, protein_g_min, g, restrizioni, scadenza, k_max=6,
                     olio_a_livelli=True, informato=True, tentativi_per_slot=15, stato=None, tipo=None,
                     completi_locale_max=None):
    """Come settimana_da_giorni.genera_pool, ma con LivelloB sostituito
    dalla variante con margine+SATURI_GIORNO (vedi sopra) PER LA DURATA
    di questa chiamata - un override scoping-locale (si ripristina
    sempre, anche in caso di eccezione), non un cambiamento permanente
    del modulo R10. Ogni candidato riceve in più 'dishes' ({(giorno,
    pasto): [Ricetta,...]}) e 'prot_hi' (massimo proteine del giorno)."""
    originale = S.LivelloB
    S.LivelloB = LivelloBMargineSaturi
    try:
        pool = S.genera_pool(catalogo, kcal, seme, profilo, protein_g_min, g, restrizioni, scadenza,
                              k_max=k_max, olio_a_livelli=olio_a_livelli, informato=informato,
                              tentativi_per_slot=tentativi_per_slot, stato=stato, tipo=tipo,
                              completi_locale_max=completi_locale_max)
    finally:
        S.LivelloB = originale
    for cand in pool:
        righe_per_pasto = {}
        for pasto, r, fattore, oli, avanzo in cand['out']:
            righe_per_pasto.setdefault((g, pasto), []).append(r)
        unico_per_pasto = _unico_per_pasto_da_righe(righe_per_pasto)
        cand['dishes'] = righe_per_pasto
        cand['unico_per_pasto'] = unico_per_pasto
        cand['intervalli'] = _intervalli_giorno(catalogo, righe_per_pasto, unico_per_pasto)
    return pool


def _costruisci_modello(kcal, profilo, pool_per_tipo, tipo_di_giorno):
    """Come settimana_da_giorni._seleziona_settimana, STESSI vincoli di
    ripetizione/completi/quote/avanzi (nessuna formula nuova, riusati
    verbatim) - SOLO la media settimanale cambia: qui i grammi non sono
    ancora decisi, quindi si usa la condizione NECESSARIA sugli
    intervalli min-max di ogni giornata (kcal_hi/kcal_lo/sale_lo/sat_lo,
    già calcolati da metadati_candidato - BLOCCO R5 - le stesse formule
    di LivelloA._condizioni_necessarie per la settimana intera, qui
    valutate su candidati fissi invece che su variabili simboliche)."""
    m = cp_model.CpModel()
    x = {}
    for g in range(1, R.GIORNI + 1):
        tipo = tipo_di_giorno[g]
        pool = pool_per_tipo.get(tipo, [])
        if not pool:
            return None, None
        for c in range(len(pool)):
            x[g, c] = m.new_bool_var(f'x_{g}_{c}')
        m.add(sum(x[g, c] for c in range(len(pool))) == 1)

    def celle():
        for g in range(1, R.GIORNI + 1):
            tipo = tipo_di_giorno[g]
            for c, cand in enumerate(pool_per_tipo[tipo]):
                yield g, c, cand

    principali, spuntini, varieta = {}, {}, {}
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

    completi = [x[g, c] for g, c, cand in celle() if cand['meta']['completo']]
    m.add(sum(completi) <= R.COMPLETI_MAX)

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

    # Media settimanale, condizione NECESSARIA sugli intervalli (brief punto4) -
    # stessa formula di LivelloA._condizioni_necessarie/settimana_intera.
    kcal_hi_t, kcal_lo_t, sale_lo_t, sat_lo_t = [], [], [], []
    for g, c, cand in celle():
        e = cand['intervalli']
        kcal_hi_t.append((x[g, c], round(float(e['kcal_hi']) * S.SCALA)))
        kcal_lo_t.append((x[g, c], round(float(e['kcal_lo']) * S.SCALA)))
        sale_lo_t.append((x[g, c], round(float(e['sale_lo']) * S.SCALA)))
        sat_lo_t.append((x[g, c], round(float(e['sat_lo']) * S.SCALA)))
    kcal_hi_sum = sum(v * n for v, n in kcal_hi_t)
    kcal_lo_sum = sum(v * n for v, n in kcal_lo_t)
    sale_lo_sum = sum(v * n for v, n in sale_lo_t)
    sat_lo_sum = sum(v * n for v, n in sat_lo_t)
    kcal_f = F(str(kcal))
    m.add(kcal_hi_sum >= ceil(kcal_f * (1 - R.TOLLERANZA_MEDIA) * R.GIORNI * S.SCALA))
    m.add(kcal_lo_sum <= floor(kcal_f * (1 + R.TOLLERANZA_MEDIA) * R.GIORNI * S.SCALA))
    m.add(sale_lo_sum <= floor(R.SALE_MEDIA * R.GIORNI * S.SCALA))
    num, den = R.SATURI_MEDIA.numerator, R.SATURI_MEDIA.denominator
    m.add(9 * den * sat_lo_sum <= num * kcal_hi_sum)

    cucina = set(profilo['giorni_cucina'])
    for g, c, cand in celle():
        if not cand['avanzo_dishes']:
            continue
        finestra = [g2 for g2 in range(max(1, g - R.AVANZO_GIORNI), g) if g2 in cucina]
        for fid in cand['avanzo_dishes']:
            fonti = [x[g2, c2] for g2 in finestra for c2, cand2 in enumerate(pool_per_tipo[tipo_di_giorno[g2]])
                     if fid in cand2['meta']['principale_usato']]
            m.add(x[g, c] <= (sum(fonti) if fonti else 0))

    return m, x


def _risolvi_selezione(m, x, scadenza):
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = max(0.1, S._rimanente(scadenza))
    solver.parameters.num_search_workers = 8
    status = solver.solve(m)
    if status == cp_model.INFEASIBLE:
        return None, True
    if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return None, False
    return solver, False


def _voci_e_unico_settimana(pool_per_tipo, tipo_di_giorno, scelta):
    """Da {giorno: candidato}, la lista di VoceDummy e {(giorno,pasto):
    unico} per TUTTA la settimana - per il LP unico di PARTE3 punto5."""
    class VoceDummy:
        __slots__ = ('giorno', 'pasto', 'ricetta')

        def __init__(self, giorno, pasto, ricetta):
            self.giorno = giorno
            self.pasto = pasto
            self.ricetta = ricetta

    voci = []
    unico_per_pasto = {}
    for g, cand in scelta.items():
        for (gg, pasto), ricette in cand['dishes'].items():
            for r in ricette:
                voci.append(VoceDummy(gg, pasto, r))
        unico_per_pasto.update(cand['unico_per_pasto'])
    return voci, unico_per_pasto


def _taglio_settimana(catalogo, profilo, kcal, protein_g_min, voci_tot, unico_per_pasto, scelta_gc, scadenza):
    """Diagnosi+taglio sulla SCELTA DELLE GIORNATE (non sui singoli
    piatti) - generalizzazione di ciclo._decidi_taglio/prepara_taglio
    alla granularità "giorno intero" richiesta dal brief (punto6):
    stessa regola permanente (decisioni-notte.md, BLOCCO R9 PARTE1) -
    solo tetti→nucleo minimo (qui: di GIORNI, non di piatti), solo
    minimi→copertura (almeno un giorno diverso dalla scelta attuale),
    mista/incerta→combinazione intera (vieta esattamente questa scelta
    di7giorni). `scelta_gc` = {giorno: indice_candidato} della scelta
    appena fallita. Ritorna {'tipo','giorni_coinvolti'}."""
    from .livello_b import prepara_taglio
    taglio = prepara_taglio(catalogo, profilo, kcal, protein_g_min, voci_tot, unico_per_pasto, None, None, scadenza)
    if taglio['tipo'] == 'copertura':
        return {'tipo': 'copertura', 'giorni_coinvolti': list(range(1, R.GIORNI + 1))}
    giorni_coinvolti = sorted({v.giorno for v in taglio['insieme']})
    return {'tipo': taglio['tipo'], 'giorni_coinvolti': giorni_coinvolti}


def genera_settimana_lp(catalogo, kcal, seme, profilo, protein_g_min=None, deadline_s=25.0, k_max=4, tentativi_per_slot=20):
    """Le quattro fasi di BLOCCO R11 (PARTE2+3): pool "solo piatti" (con
    margine+SATURI_GIORNO), selezione CP-SAT (condizione necessaria
    sugli intervalli), LP unico di settimana, taglio+ritentativo sulla
    scelta delle giornate se l'LP fallisce. Mai 'impossibile_dimostrato'
    (brief punto7 - un'infeasibilità della selezione o dell'LP è
    sempre relativa al POOL generato, mai una prova vera)."""
    inizio = time.monotonic()
    scadenza = inizio + deadline_s
    tipo_di_giorno = {g: S.classifica_giorno(profilo, g) for g in range(1, R.GIORNI + 1)}
    tipi = S.tipi_presenti(profilo)
    conta_tipo = {}
    for g, t in tipo_di_giorno.items():
        conta_tipo[t] = conta_tipo.get(t, 0) + 1

    budget_pool_totale = deadline_s * 0.85
    peso_tot = sum(conta_tipo.values())
    stato = S.nuovo_stato_settimana()
    completi_locale_max = max(1, R.COMPLETI_MAX // max(1, len(tipi)))
    pool_per_tipo = {}
    for tipo, g_rapp in sorted(tipi.items(), key=lambda kv: -conta_tipo[kv[0]]):
        restrizioni = None
        if tipo == 'senza_cucina':
            restrizioni = {'avanzo_disponibile': S.tutte_le_ricette_ammesse(catalogo, profilo)}
        budget_tipo = budget_pool_totale * conta_tipo[tipo] / peso_tot  # proporzionale alle caselle, non equo - il tipo grande ne ha più bisogno (vedi R10).
        scadenza_tipo = min(scadenza, time.monotonic() + budget_tipo)
        k_max_tipo = min(7, conta_tipo[tipo] + 2)
        pool_per_tipo[tipo] = genera_pool_r11(catalogo, kcal, seme, profilo, protein_g_min, g_rapp, restrizioni, scadenza_tipo,
                                               k_max=k_max_tipo, tentativi_per_slot=tentativi_per_slot, stato=stato,
                                               tipo=tipo, completi_locale_max=completi_locale_max)
    n_giornate = {tipo: len(pool) for tipo, pool in pool_per_tipo.items()}
    if any(n_giornate[t] < conta_tipo[t] for t in tipi):
        return {'esito': 'ricerca_inconclusa', 'tempo_s': time.monotonic() - inizio, 'n_giornate': n_giornate, 'tentativi': 0}

    m, x = _costruisci_modello(kcal, profilo, pool_per_tipo, tipo_di_giorno)
    tentativi = 0
    MASSIMO_TENTATIVI = 50
    while True:
        if S._rimanente(scadenza) <= 0.1 or tentativi >= MASSIMO_TENTATIVI:
            return {'esito': 'ricerca_inconclusa', 'tempo_s': time.monotonic() - inizio, 'n_giornate': n_giornate, 'tentativi': tentativi}
        solver, infeasible = _risolvi_selezione(m, x, scadenza)
        if infeasible or solver is None:
            return {'esito': 'ricerca_inconclusa', 'tempo_s': time.monotonic() - inizio, 'n_giornate': n_giornate, 'tentativi': tentativi}
        tentativi += 1
        scelta_gc = {}
        scelta = {}
        for g in range(1, R.GIORNI + 1):
            tipo = tipo_di_giorno[g]
            for c, cand in enumerate(pool_per_tipo[tipo]):
                if solver.boolean_value(x[g, c]):
                    scelta_gc[g] = c
                    scelta[g] = cand
                    break
        voci_tot, unico_per_pasto = _voci_e_unico_settimana(pool_per_tipo, tipo_di_giorno, scelta)
        b = LivelloBMargineSaturi(catalogo, profilo, kcal, protein_g_min, voci_tot, unico_per_pasto, giorni=None, olio_fisso=None)
        out, bstatus = b.risolvi(deadline_s=S._rimanente(scadenza))

        def applica_taglio():
            info = _taglio_settimana(catalogo, profilo, kcal, protein_g_min, voci_tot, unico_per_pasto, scelta_gc, scadenza)
            if info['tipo'] == 'copertura':
                fuori = [x[g, c] for g in range(1, R.GIORNI + 1) for c in range(len(pool_per_tipo[tipo_di_giorno[g]])) if c != scelta_gc[g]]
                m.add(sum(fuori) >= 1)
            else:
                m.add(sum(x[g, scelta_gc[g]] for g in info['giorni_coinvolti']) <= len(info['giorni_coinvolti']) - 1)

        if bstatus not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            if S._rimanente(scadenza) <= 0.02:
                return {'esito': 'ricerca_inconclusa', 'tempo_s': time.monotonic() - inizio, 'n_giornate': n_giornate, 'tentativi': tentativi}
            applica_taglio()
            continue
        try:
            from ..formato import piano as formato_piano
            risultato = formato_piano(catalogo, out, seme, protein_g_min, False, None, None, profilo, kcal)
        except ValueError:
            if S._rimanente(scadenza) <= 0.02:
                return {'esito': 'ricerca_inconclusa', 'tempo_s': time.monotonic() - inizio, 'n_giornate': n_giornate, 'tentativi': tentativi}
            applica_taglio()
            continue
        risultato['tempo_s'] = time.monotonic() - inizio
        risultato['n_giornate'] = n_giornate
        risultato['tentativi'] = tentativi
        return risultato
