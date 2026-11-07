"""BLOCCO R5: settimana divisa in scheletro + Livello A-giorno.

Progetto completo in notte.md (BLOCCO R5, PARTE1), scritto prima di questo
codice. Qui solo un riassunto operativo.

I 7 giorni si risolvono IN ORDINE (1..7): ripetizioni e avanzi legano un
giorno ai precedenti, non simmetricamente a tutta la settimana (vedi
notte.md). Ogni Livello A-giorno (livello_a.py, `giorni=[g]`) riceve, come
`restrizioni`, quanto già usato/disponibile dai giorni precedenti già
risolti, e restituisce un candidato con i metadati che servono a QUESTO
modulo (il coordinatore/"scheletro") per verificare i vincoli che legano
giorni diversi - mai una formula nuova, le stesse condizioni necessarie e
gli stessi conteggi già usati dal Livello A unico.

Quasi tutti i vincoli di settimana si impongono GIÀ nel Livello A-giorno
come limiti residui (completi_max, ripetizioni, quote massime, varietà
settimanale - vedi livello_a.py): quando un giorno è risolto, non può più
violarli. Restano da verificare qui, dopo che tutti e 7 i giorni hanno un
candidato: le quote MINIME (serve vedere tutta la settimana) e le 3
condizioni necessarie di media settimanale (calorie, sale, saturi) - una
somma dei contributi già calcolati da ogni giorno, nessuna approssimazione
nuova.

Se il Livello B fallisce sui grammi, il nucleo minimo (localizzato al
giorno come già oggi) si taglia sul Livello A-giorno di quel giorno
specifico, non su un Livello A unico: si ririsolve solo quel giorno, si
ricostruiscono i giorni successivi con le sue nuove restrizioni (il loro
candidato precedente non è più valido se le restrizioni sono cambiate) e
si riprova.

Sicurezza: "impossibile dimostrato" solo se un giorno è INFEASIBLE anche
SENZA nessuna restrizione da altri giorni (il caso g=1, o un giorno
qualunque risolto con restrizioni vuote) - mai per un giorno che non trova
soluzione nel tempo, e mai perché una sequenza particolare di scelte
precedenti non lascia spazio (si taglia il giorno precedente, non si
dichiara nulla). Vedi FATTO QUANDO del brief, punto6.
"""
import time
from collections import Counter, defaultdict
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
from .. import regole as R
from .livello_a import LivelloA
from .livello_b import LivelloB, nucleo_minimo, vincoli_del_nucleo, _rimanente
from .ciclo import _olio_fisso_risolto

MASSIMO_GIRI = 200


def _costruisci_restrizioni(candidati, g):
    usi_principale, usi_spuntino, usi_varieta, quote_usate = Counter(), Counter(), Counter(), Counter()
    completi_usati = 0
    avanzo_disponibile = set()
    for g2 in range(1, g):
        if g2 not in candidati:
            continue
        meta = candidati[g2][2]
        for fid in meta['principale_usato']:
            usi_principale[fid] += 1
        for fid, n in meta['spuntino_usato'].items():
            usi_spuntino[fid] += n
        for rid, n in meta['varieta_usato'].items():
            usi_varieta[rid] += n
        for gr, n in meta['quote_usate'].items():
            quote_usate[gr] += n
        completi_usati += 1 if meta['completo'] else 0
        if g2 >= g - R.AVANZO_GIORNI:
            avanzo_disponibile |= meta['avanzo_preparato']
    return {
        'usi_principale': dict(usi_principale), 'usi_spuntino': dict(usi_spuntino),
        'usi_varieta': dict(usi_varieta), 'quote_usate': dict(quote_usate),
        'completi_usati': completi_usati, 'avanzo_disponibile': avanzo_disponibile,
    }


def _costruisci_giorno(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli, informato, g, restrizioni, tagli_per_giorno):
    a = LivelloA(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli=olio_a_livelli, informato=informato, giorni=[g], restrizioni=restrizioni)
    indice = {(v.pasto, v.ricetta.riga['id']): v.scelta for v in a.voci}
    for nucleo in tagli_per_giorno.get(g, []):
        variabili = [indice[k] for k in nucleo if k in indice]
        if variabili:
            a.aggiungi_taglio(variabili)
    return a


def _ottieni_giorno(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli, informato, g, restrizioni, tagli_per_giorno, cache):
    """Variante c (suggerimento dal tentativo precedente): se le restrizioni
    di g non sono cambiate da un giro all'altro (cioè nessun giorno PRIMA di
    g è stato ritoccato: le restrizioni dipendono solo da _costruisci_restrizioni
    su range(1,g)), il nuovo taglio è l'unica differenza dal modello già
    costruito per g - si riusa lo stesso oggetto LivelloA, si aggiunge solo
    il taglio nuovo e si parte dalla soluzione precedente come suggerimento,
    invece di ricostruire e risolvere da zero a ogni giro (ciò che causava
    centinaia di giri per via di una ricerca sempre a freddo, vedi notte.md)."""
    tagli_g = tagli_per_giorno.get(g, [])
    voce = cache.get(g)
    if voce is not None and voce['restrizioni'] == restrizioni and len(tagli_g) >= voce['n_tagli']:
        a = voce['a']
        nuovi = tagli_g[voce['n_tagli']:]
        if nuovi:
            indice = {(v.pasto, v.ricetta.riga['id']): v.scelta for v in a.voci}
            for nucleo in nuovi:
                variabili = [indice[k] for k in nucleo if k in indice]
                if variabili:
                    a.aggiungi_taglio(variabili)
            if voce['solver'] is not None:
                a.imposta_suggerimento(voce['solver'])
        voce['n_tagli'] = len(tagli_g)
        return a, voce
    a = _costruisci_giorno(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli, informato, g, restrizioni, tagli_per_giorno)
    voce = {'a': a, 'restrizioni': restrizioni, 'n_tagli': len(tagli_g), 'solver': None}
    cache[g] = voce
    return a, voce


def _verifica_finale(catalogo, kcal, protein_g_min, profilo, candidati):
    """Le sole condizioni di settimana che non si possono imporre un
    giorno alla volta (servono tutti e 7): quote minime, e le 3 condizioni
    necessarie di media settimanale - somma dei contributi già calcolati
    da ogni Livello A-giorno, nessuna formula nuova."""
    from fractions import Fraction as F
    from math import ceil, floor
    kcal_hi_sett = sum(candidati[g][2]['kcal_hi'] for g in range(1, R.GIORNI + 1))
    kcal_lo_sett = sum(candidati[g][2]['kcal_lo'] for g in range(1, R.GIORNI + 1))
    sale_lo_sett = sum(candidati[g][2]['sale_lo'] for g in range(1, R.GIORNI + 1))
    sat_lo_sett = sum(candidati[g][2]['sat_lo'] for g in range(1, R.GIORNI + 1))
    kcal_f = F(str(kcal))
    cause = []
    if kcal_hi_sett < ceil(kcal_f * (1 - R.TOLLERANZA_MEDIA) * R.GIORNI):
        cause.append('calorie_media_minimo')
    if kcal_lo_sett > floor(kcal_f * (1 + R.TOLLERANZA_MEDIA) * R.GIORNI):
        cause.append('calorie_media_massimo')
    if sale_lo_sett > floor(R.SALE_MEDIA * R.GIORNI):
        cause.append('sale_media')
    num, den = R.SATURI_MEDIA.numerator, R.SATURI_MEDIA.denominator
    if 9 * den * sat_lo_sett > num * kcal_hi_sett:
        cause.append('saturi_media')
    quote_tot = Counter()
    for g in range(1, R.GIORNI + 1):
        for gr, n in candidati[g][2]['quote_usate'].items():
            quote_tot[gr] += n
    from ..quote import assetto
    quote_limiti, _, _, _ = assetto({**profilo, 'kcal': kcal})
    for gr, (lo, hi) in quote_limiti.items():
        if quote_tot.get(gr, 0) < lo:
            cause.append('quota_minima_' + gr)
    return cause


def genera(catalogo, kcal, seme, profilo, protein_g_min=None, deadline_s=20.0, olio_a_livelli=False, informato=False):
    """BLOCCO R5: stessa forma di risultato di ciclo.genera(), variante
    attivabile separatamente (non sostituisce ciclo.py). 'giri' conta i
    cicli scheletro<->giornate (non i singoli solve di giorno)."""
    inizio = time.monotonic()
    scadenza = inizio + deadline_s
    tagli_per_giorno = defaultdict(list)
    candidati = {}
    cache_giorno = {}
    giri = 0
    tagli = 0
    log = []
    g = 1
    finale_giorno_taglio = R.GIORNI
    finale_tentativi = 0
    SOGLIA_ESCALATION_FINALE = 25
    while True:
        if _rimanente(scadenza) <= 0.05 or giri >= MASSIMO_GIRI:
            return {'esito': 'ricerca_inconclusa', 'giri': giri, 'tagli': tagli, 'tempo_s': time.monotonic() - inizio, 'log': log}
        if g <= R.GIORNI:
            restrizioni = _costruisci_restrizioni(candidati, g)
            a, voce_cache = _ottieni_giorno(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli, informato, g, restrizioni, tagli_per_giorno, cache_giorno)
            scelti, status, solver = a.risolvi(deadline_s=_rimanente(scadenza))
            if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
                voce_cache['solver'] = solver
            if status == cp_model.INFEASIBLE:
                restrizioni_vuote = (
                    not restrizioni['usi_principale'] and not restrizioni['usi_spuntino']
                    and not restrizioni['usi_varieta'] and not restrizioni['quote_usate']
                    and not restrizioni['avanzo_disponibile'] and restrizioni['completi_usati'] == 0
                )
                if g == 1 or restrizioni_vuote:
                    # Nessuna restrizione attiva da altri giorni: impossibile davvero
                    # (brief punto6: mai per esaurimento tempo, solo per questa prova).
                    return {'esito': 'impossibile_dimostrato', 'giri': giri, 'tagli': tagli, 'tempo_s': time.monotonic() - inizio, 'log': log}
                # Il giorno precedente ha reso g impossibile: si taglia LUI, non si dichiara nulla su g.
                g_prec = g - 1
                nucleo_keys = [(v.pasto, v.ricetta.riga['id']) for v in candidati[g_prec][1]]
                tagli_per_giorno[g_prec].append(nucleo_keys)
                log.append({'livello': 'scheletro_precedente', 'giorno': g_prec, 'causa': f'giorno{g}_infeasible'})
                for g2 in range(g_prec, R.GIORNI + 1):
                    candidati.pop(g2, None)
                g = g_prec
                tagli += 1
                giri += 1
                continue
            if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
                return {'esito': 'ricerca_inconclusa', 'giri': giri, 'tagli': tagli, 'tempo_s': time.monotonic() - inizio, 'log': log}
            meta = a.metadati_candidato(solver)
            candidati[g] = (a, scelti, meta, solver)
            g += 1
            continue
        # Tutti e 7 i giorni hanno un candidato.
        cause = _verifica_finale(catalogo, kcal, protein_g_min, profilo, candidati)
        if cause:
            log.append({'livello': 'scheletro_finale', 'giorno': finale_giorno_taglio, 'causa': cause})
            nucleo_keys = [(v.pasto, v.ricetta.riga['id']) for v in candidati[finale_giorno_taglio][1]]
            tagli_per_giorno[finale_giorno_taglio].append(nucleo_keys)
            for g2 in range(finale_giorno_taglio, R.GIORNI + 1):
                candidati.pop(g2, None)
            g = finale_giorno_taglio
            tagli += 1
            giri += 1
            finale_tentativi += 1
            if finale_tentativi >= SOGLIA_ESCALATION_FINALE and finale_giorno_taglio > 1:
                # Tagliare solo l'ultimo giorno non basta a risolvere questa
                # causa di settimana (media su 7 giorni): il taglio si allarga
                # al giorno precedente, stesso principio del backtrack su
                # giorno infeasible qui sopra e del fallback "nucleo di
                # settimana" di _taglio_livello_b - mai inventato apposta,
                # la stessa idea già accettata altrove in questo file.
                finale_giorno_taglio -= 1
                finale_tentativi = 0
            continue
        scelti_tot = [v for gg in range(1, R.GIORNI + 1) for v in candidati[gg][1]]
        unico_per_pasto = {}
        olio_fisso = {} if olio_a_livelli else None
        for gg in range(1, R.GIORNI + 1):
            a_gg, scelti_gg, meta_gg, solver_gg = candidati[gg]
            for (gp, pp), mm in a_gg.modelli.items():
                unico_per_pasto[gp, pp] = bool(solver_gg.boolean_value(mm['unico']))
            if olio_a_livelli:
                olio_fisso.update(_olio_fisso_risolto(scelti_gg, solver_gg))
        b = LivelloB(catalogo, profilo, kcal, protein_g_min, scelti_tot, unico_per_pasto, olio_fisso=olio_fisso)
        out, bstatus = b.risolvi(deadline_s=_rimanente(scadenza))
        if bstatus not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            g_taglio = _taglio_livello_b(catalogo, profilo, kcal, protein_g_min, scelti_tot, unico_per_pasto, olio_fisso, scadenza, candidati, tagli_per_giorno, log)
            g = g_taglio
            tagli += 1
            giri += 1
            continue
        try:
            from ..formato import piano as formato_piano
            risultato = formato_piano(catalogo, out, seme, protein_g_min, False, None, None, profilo, kcal)
        except ValueError as e:
            log.append({'livello': 'arrotondamento', 'giorno': None, 'errore': str(e)})
            g_taglio = _taglio_livello_b(catalogo, profilo, kcal, protein_g_min, scelti_tot, unico_per_pasto, olio_fisso, scadenza, candidati, tagli_per_giorno, log)
            g = g_taglio
            tagli += 1
            giri += 1
            continue
        risultato['giri'] = giri
        risultato['tagli'] = tagli
        risultato['tempo_s'] = time.monotonic() - inizio
        risultato['log'] = log
        return risultato


def _taglio_livello_b(catalogo, profilo, kcal, protein_g_min, scelti_tot, unico_per_pasto, olio_fisso, scadenza, candidati, tagli_per_giorno, log):
    """Nucleo minimo del Livello B, localizzato al giorno come già in
    ciclo.py: il taglio va sul Livello A-giorno responsabile, e si invalida
    ogni giorno successivo (le sue restrizioni potrebbero essere cambiate).
    Ritorna il giorno da cui ririsolvere."""
    for g in range(1, R.GIORNI + 1):
        voci_g = [v for v in scelti_tot if v.giorno == g]
        if not voci_g:
            continue
        _, status = LivelloB(catalogo, profilo, kcal, protein_g_min, voci_g, unico_per_pasto, giorni=[g], olio_fisso=olio_fisso).risolvi(deadline_s=_rimanente(scadenza))
        if status not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            nucleo = nucleo_minimo(catalogo, profilo, kcal, protein_g_min, voci_g, unico_per_pasto, [g], olio_fisso, scadenza)
            vincoli = vincoli_del_nucleo(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, [g], olio_fisso, scadenza)
            log.append({'livello': 'giorno', 'giorno': g, 'nucleo_dimensione': len(nucleo), 'vincoli': vincoli})
            nucleo_keys = [(v.pasto, v.ricetta.riga['id']) for v in nucleo]
            tagli_per_giorno[g].append(nucleo_keys)
            for g2 in range(g, R.GIORNI + 1):
                candidati.pop(g2, None)
            return g
    # Nucleo di settimana (raro, mai osservato in BLOCCO R3/R4): taglia tutti
    # i giorni coinvolti, ririsolve dal più vecchio.
    nucleo = nucleo_minimo(catalogo, profilo, kcal, protein_g_min, scelti_tot, unico_per_pasto, None, olio_fisso, scadenza)
    vincoli = vincoli_del_nucleo(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, None, olio_fisso, scadenza)
    log.append({'livello': 'settimana', 'giorno': None, 'nucleo_dimensione': len(nucleo), 'vincoli': vincoli})
    giorni_coinvolti = sorted({v.giorno for v in nucleo})
    for g in giorni_coinvolti:
        nucleo_g = [(v.pasto, v.ricetta.riga['id']) for v in nucleo if v.giorno == g]
        tagli_per_giorno[g].append(nucleo_g)
    g_min = min(giorni_coinvolti)
    for g2 in range(g_min, R.GIORNI + 1):
        candidati.pop(g2, None)
    return g_min
