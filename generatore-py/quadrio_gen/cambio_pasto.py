"""Cambi al calendario di una settimana A-B già pianificata, in locale."""
import copy
import json
import sys
import time
from collections import Counter
from fractions import Fraction
from math import ceil, floor

from ortools.sat.python import cp_model

from . import ab, blocchi_ab, budget_ab, calcio, obiettivo, regole as R, servizio_ab
from .calendario import (
    Calendario, FLAG_SPUNTINI_PASTI_SCELTI, GIORNI, PASTI, STATI, con_quota_del_piano,
    da_profilo, genera_piatti,
)
from .catalogo import carica
from .modello import lin
from .quote import assetto, gruppo as gruppo_quota
from .regole_pasti import limiti, spuntini_possibili
from .solve_scadenza import entro, nuovo_solver
from .storico_ab import colazioni_storiche

ORDINE = ('colazione', 'spuntino_1', 'pranzo', 'spuntino_2', 'cena', 'spuntino_3')
TOLLERANZA = Fraction(3, 100)
FATTIBILE = (cp_model.FEASIBLE, cp_model.OPTIMAL)


class Incompatibile(ValueError):
    pass


class RicercaNonConclusa(Exception):
    def __init__(self, status, dettaglio=None):
        self.status = status
        self.dettaglio = dettaglio


def _giorno_valido(giorno):
    return type(giorno) is int and 0 <= giorno <= 6


def _oggi(oggi):
    if _giorno_valido(oggi):
        return oggi + 1, len(ORDINE)
    if (isinstance(oggi, dict) and set(oggi) <= {'giorno', 'pasto'}
            and _giorno_valido(oggi.get('giorno'))
            and (oggi.get('pasto') is None or oggi['pasto'] in ORDINE)):
        pasto = oggi.get('pasto')
        return oggi['giorno'] + 1, len(ORDINE) if pasto is None else ORDINE.index(pasto)
    raise ValueError('Oggi richiede un indice da 0 a 6 e un eventuale pasto in corso valido.')


def _leggi_piano(piano):
    if piano['esito'] != 'piano':
        raise ValueError('Serve un piano settimanale.')
    giorni = {d['giorno']: d for d in piano['giorni']}
    if list(giorni) != list(GIORNI) or len(piano['giorni']) != 7:
        raise ValueError('Servono sette giorni di piano in ordine.')
    copertura = piano['copertura']
    stati = {}
    pasti = {}
    for riga in copertura['giorni']:
        g = riga['giorno']
        stati[g] = {}
        for p in PASTI:
            stato, = [s for s in ('da_portare', 'fuori', 'non_richiesto') if p in riga[s]] + (
                ['libero'] if p in riga.get('libero', ()) else []) or ['a_casa']
            if (p in riga['richiesti']) != genera_piatti(stato):
                raise ValueError('Stato del piano incoerente con il calendario.')
            stati[g][p] = stato
    if set(stati) != set(GIORNI) or len(copertura['giorni']) != 7:
        raise ValueError('Servono sette giorni di calendario.')
    for g, d in giorni.items():
        nomi = [m['id'] for m in d['pasti']]
        if (len(nomi) != len(set(nomi)) or any(p not in ORDINE for p in nomi)
                or set(nomi).intersection(PASTI) != {p for p, s in stati[g].items() if genera_piatti(s)}):
            raise ValueError('Pasti del piano incoerenti con il calendario.')
        pasti.update({(g, m['id']): m for m in d['pasti']})
    return copertura['scelta'], stati, pasti


def _spesa(pasti):
    spesa = Counter()
    for pasto in pasti.values():
        for piatto in pasto['piatti']:
            spesa.update(blocchi_ab.ingredienti(piatto))
    return spesa


def _differenza(prima, dopo):
    return {
        chiave: [{'food_id': fid, 'grammi': float(grammi)} for fid, grammi in sorted(delta.items())
                 if grammi > Fraction(1, 100_000_000)]
        for chiave, delta in [('tolti', prima - dopo), ('aggiunti', dopo - prima)]
    }


class CalorieModificabili:
    def __init__(self, cal, kcal, limite, gia_parziale, fatti=None, numero_spuntini=None):
        def futuro(g, p):
            return (g, ORDINE.index(p)) > limite

        self.cal = cal
        self.kcal = Fraction(str(kcal))
        self.giorni_interi = set(GIORNI) if not gia_parziale else set()
        self.pasti = {}
        self.principali = {}
        for g in GIORNI:
            principali = tuple(p for p in cal.pasti_richiesti(g) if futuro(g, p))
            self.principali[g] = principali
            self.pasti[g] = tuple(p for p in ORDINE if futuro(g, p) and (
                p in principali or p.startswith('spuntino_') and (principali or not cal.quota(g))))
        # Un pasto grande già fatto è ammesso solo con un certo numero di spuntini nel giorno: oltre non se ne pretendono.
        # Lo stesso vale per il numero di spuntini chiesto dalla persona.
        self.spuntini = {}
        chiesti = min(2, max(spuntini_possibili(cal, {'kcal': kcal, 'numero_spuntini': numero_spuntini})))
        for (g, p), energia in (fatti or {}).items():
            ammessi, gia = self.spuntini.get(g, (chiesti, 0))
            if p.startswith('spuntino_'):
                gia += 1
            else:
                while ammessi and Fraction(str(energia)) > limiti(p, kcal, ammessi)[1] - R.MARGINE_KCAL:
                    ammessi -= 1
            self.spuntini[g] = ammessi, gia

    def obiettivo(self, g):
        if not self.principali[g]:
            return Fraction(0)
        quota = sum(self.cal.quota_pasto(p) for p in self.principali[g])
        if self.cal.scelta == 'tutti':
            # A giornata iniziata conta solo la parte degli spuntini ancora da mangiare. Quella degli spuntini
            # che non ci stanno più passa ai pasti principali, in proporzione.
            ammessi, gia = self.spuntini.get(g, (2, 0))
            spuntino = self.cal.quota_pasto('spuntini') / 2
            quota *= 1 + spuntino * (2 - ammessi) / sum(self.cal.quota_pasto(p) for p in PASTI)
            restano = sum(p in self.pasti[g] for p in ('spuntino_1', 'spuntino_2'))
            quota += spuntino * max(0, min(restano, ammessi - gia))
        return self.kcal * quota

    def verifica(self, g, energie):
        atteso = self.obiettivo(g)
        effettivo = sum(energie[p] for p in self.pasti[g])
        if not atteso*(1-TOLLERANZA) <= effettivo <= atteso*(1+TOLLERANZA):
            raise ValueError('Ricontrollo esatto: calorie dei pasti modificabili.')


class ModelloCambio(ab.ModelloAB):
    def __init__(self, *argomenti, calorie, **opzioni):
        self.calorie_modificabili = calorie
        super().__init__(*argomenti, **opzioni)

    def giorno_intero(self, g):
        return g in self.calorie_modificabili.giorni_interi

    def calorie_giorno(self, g, kcal):
        ambito = self.calorie_modificabili
        target = ambito.obiettivo(g)
        if not target:
            return
        energia = lin([t for p in ambito.pasti[g] for v in self.pasti.get((g, p), ())
                       for t in v.nutrienti['kcal']])
        self.regola('calorie', energia >= ceil((target*(1-TOLLERANZA) + R.MARGINE_KCAL)*R.SCALA_NUTRIENTI))
        self.regola('calorie', energia <= floor((target*(1+TOLLERANZA) - R.MARGINE_KCAL)*R.SCALA_NUTRIENTI))

    def calorie_media(self, kcal):
        # I limiti dei singoli giorni implicano quello totale sulla stessa parte modificabile.
        return ()


def _vincola_pasti(w, pasti, fissi):
    rifiutati = {e['dish_id'] for e in w.profilo.get('storico_esiti', []) if e['esito'] == 'cambiato'}
    for _, giorni in colazioni_storiche(w, rifiutati):
        for g, componenti in giorni:
            if (g, 'colazione') not in fissi:
                w.m.add(sum(componenti) <= len(componenti) - 1)

    preferiti = []
    hints = dict(w.hint_blocchi)
    for (g, p), voci in w.pasti.items():
        fisso = (g, p) in fissi
        piatti = pasti.get((g, p), {}).get('piatti', [])
        per_id = {v.ricetta.riga['id']: v for v in voci}
        selezionati = set()
        for posizione, piatto in enumerate(piatti):
            componenti = piatto.get('componenti_colazione')
            ids = ['componente:' + fid for fid in componenti] if componenti else [piatto['dish_id']]
            if fisso:
                try:
                    selezionati.update(blocchi_ab.fissa(w, {
                        'giorno': g, 'pasto': p, 'posizione': posizione, 'piatto': piatto,
                    }))
                except ValueError as exc:
                    raise Incompatibile(str(exc)) from exc
            elif piatto['dish_id'] not in rifiutati and all(rid in per_id and rid not in rifiutati for rid in ids):
                variabili = [per_id[rid].scelta for rid in ids]
                preservato = variabili[0]
                if componenti:
                    preservato = w.m.new_bool_var(f'colazione_preferita_{g}')
                    w.m.add_min_equality(preservato, variabili)
                preferiti.append((g, preservato))
                selezionati.update(ids)
        for rid, v in per_id.items():
            hints.setdefault(v.scelta.index, int(rid in selezionati))
            if fisso and rid not in selezionati:
                w.m.add(v.scelta == 0)
            if (p in PASTI and w.calendario.stati[g][p] == 'da_portare'
                    and v.ricetta.riga.get('trasportabile') is not True
                    and not v.ricetta.riga.get('_ab_componente')):
                w.m.add(v.scelta == 0)
            if not fisso and (rid in rifiutati or any(i['food_id'] in w.sgraditi for i in v.ricetta.ingredienti)):
                w.m.add(v.scelta == 0)
    if any(k not in w.pasti for k in fissi.intersection(pasti)):
        raise Incompatibile('Un pasto già fissato non è disponibile con questo calendario.')
    w.m.clear_hints()
    for idx, valore in (hints | w.hint_blocchi).items():
        w.m.add_hint(w.m.get_int_var_from_proto_index(idx), valore)
    return preferiti


def _solver(w, scadenza, massimo_s, prima):
    s = nuovo_solver()
    s.parameters.max_time_in_seconds = min(massimo_s, scadenza - time.monotonic())
    s.parameters.random_seed = w.seme % 2147483648
    s.parameters.stop_after_first_solution = prima
    # Con quasi tutti i pasti fissi l'analisi iniziale non serve.
    s.parameters.cp_model_probing_level = 0
    s.parameters.symmetry_level = 0
    return s


def _settimana_vicina(w, preferiti, cambiati, scadenza):
    """Prima soluzione che tiene i piatti di tutti i giorni, tranne quelli cambiati e al massimo un altro.
    Serve da partenza, e da risposta se la ricerca larga non trova di meglio.

    Su tutta la settimana insieme la ricerca può non finire; qui ogni prova dura pochi decimi di secondo.
    """
    giorni = sorted({g for g, _ in preferiti} - cambiati, key=lambda g: (min(abs(g - c) for c in cambiati), g))
    for liberi in [cambiati, *(cambiati | {g} for g in giorni)]:
        if scadenza - time.monotonic() <= .15:
            break
        m = w.m.clone()
        m.clear_objective()
        for g, v in preferiti:
            if g not in liberi:
                m.add(v == 1)
        with entro(scadenza):
            s = _solver(w, scadenza, 3, True)
            try:
                stato = s.solve(m)
            except RuntimeError as exc:
                # È solo una partenza: se OR-Tools cade si passa alla ricerca normale, che sa ripartire.
                if not str(exc).startswith('Processo CP-SAT terminato'):
                    raise
                break
        if stato in FATTIBILE:
            scelte = ab.scelte_risolte(w, s)
            if not servizio_ab.duplicati_colazioni(w, scelte, aggiungi_tagli=False):
                return stato, scelte, s
    return None


def _risolvi(w, preferiti, cambiati, scadenza, massimo=None):
    # Prova prima a conservare tutti gli ID. Con quell'esito l'obiettivo è già ottimo.
    # Se serve cambiare ricette, il secondo solve massimizza lo stesso conteggio, partendo da una settimana vicina.
    obiettivo.togli(w, w.m)
    tenuti = [v for _, v in preferiti]
    w.m.maximize(sum(tenuti) if massimo is None else massimo)
    suggerimenti = True
    vicina = None
    for tutti in (True, False) if preferiti and massimo is None else (False,):
        fine = min(scadenza, time.monotonic() + 5) if tutti else scadenza
        if not tutti and preferiti:
            vicina = _settimana_vicina(w, preferiti, cambiati, min(scadenza, time.monotonic() + 10))
            if vicina is not None:
                w.m.clear_hints()
                for idx, valore in enumerate(vicina[2].response_proto.solution):
                    w.m.add_hint(w.m.get_int_var_from_proto_index(idx), valore)
                if massimo is None:   # il piano c'è già: resta solo da conservare qualche piatto in più
                    fine = min(scadenza, time.monotonic() + 10)
        while fine - time.monotonic() > .15:
            m = w.m
            if tutti:
                m = m.clone()
                m.clear_objective()
                m.add(sum(tenuti) == len(tenuti))
            if fine - time.monotonic() <= .15:
                break
            with entro(fine):
                s = _solver(w, fine, 29, tutti)
                try:
                    stato = s.solve(m)
                except RuntimeError as exc:
                    # Su modelli quasi vuoti OR-Tools può cadere mentre prova i suggerimenti: si riparte senza.
                    if not suggerimenti or not str(exc).startswith('Processo CP-SAT terminato'):
                        raise
                    suggerimenti = False
                    w.m.clear_hints()
                    continue
            if stato not in FATTIBILE:
                if not tutti:
                    return vicina or (stato, None, None)
                break
            scelte = ab.scelte_risolte(w, s)
            if not servizio_ab.duplicati_colazioni(w, scelte):
                return stato, scelte, s
    return vicina or (cp_model.UNKNOWN, None, None)


def _minimi_persi(cat, profilo, pasti, fissi, restano):
    """Porzioni minime che i pasti ancora da preparare non possono più contenere, uno per pasto."""
    ricette = {r.riga['id']: r for r in cat.ricette}
    fatte = Counter(gruppo_quota(ricette[d['dish_id']], cat) for (g, p), m in pasti.items()
                    if (g, p) in fissi and p in ('pranzo', 'cena') for d in m['piatti'] if d['dish_id'] in ricette
                    and ricette[d['dish_id']].riga['meal_slot'] in ('primo', 'secondo'))
    servono = {gr: max(0, minimo - fatte[gr]) for gr, (minimo, _) in assetto(profilo)[0].items()}
    perse = Counter()
    while sum(servono.values()) > restano:
        gr = max(servono, key=servono.get)
        servono[gr] -= 1
        perse[gr] += 1
    return dict(perse)


def _copia_fissi(piano, nuovo, fissi, pasti):
    for idx, d in enumerate(nuovo['giorni']):
        g = d['giorno']
        vecchio = piano['giorni'][idx]
        if all((g, m['id']) in fissi for m in vecchio['pasti'] + d['pasti']):
            nuovo['giorni'][idx] = copy.deepcopy(vecchio)
            continue
        d['pasti'] = [copy.deepcopy(pasti[g, m['id']]) if (g, m['id']) in fissi else m for m in d['pasti']]


def _rigenera(piano, giorni, pasto, nuovo_stato, limite, scelta, stati, pasti, inizio, *,
              profilo=None, kcal=None, catalogo=None, fotografia=None, fotografia_sha256=None,
              bloccati=None, storico_esiti=None, avviso_calcio=False):
    if not isinstance(profilo, dict) or type(kcal) not in (int, float):
        raise ValueError('Per cambiare i pasti futuri servono profilo e kcal originali.')
    if type(piano['seme']) is not int or not 0 <= piano['seme'] <= 0xffffffff:
        raise ValueError('Seme del piano non valido.')
    profilo = copy.deepcopy(profilo)
    if profilo.get('testo_other') or profilo.get('vincoli'):
        # Stessi vincoli della generazione: testo Other e nomi alternativi diventano esclusioni prima di rigenerare.
        from . import testo_other
        indice = testo_other.Indice(catalogo.fotografia['tabelle']) if catalogo is not None else None
        profilo = copy.deepcopy(testo_other.espandi_profilo(
            {'profilo': profilo, 'fotografia': fotografia, 'fotografia_sha256': fotografia_sha256}, indice)[0]['profilo'])
    profilo = {**con_quota_del_piano(profilo, piano), 'inizio_settimana': piano['inizio_settimana'], 'kcal': kcal}
    cal_orig = da_profilo(profilo)
    if cal_orig.scelta != scelta:
        raise ValueError('La scelta dei pasti del profilo non corrisponde al piano.')
    quote = {'kcal': kcal, 'quota_minima': cal_orig.quota_minima, 'senza_spuntini': cal_orig.senza_spuntini}
    cal_prima = Calendario(stati, cal_orig.giorni_cucina, scelta, **quote)
    if cal_prima.copertura(kcal) != piano['copertura']:
        raise ValueError('Le calorie originali non corrispondono alla copertura del piano.')
    gradini = {f'AB_{i}': i for i in range(ab.ultimo_passo({'kcal': kcal}) + 1)}
    step = gradini.get(piano['gradino']['id'])
    if step is None:
        raise ValueError('Gradino originale del piano non riconosciuto.')
    budget_ab.verifica_originale(piano, profilo, cal_prima, kcal)
    dichiarate = piano.get('concessioni', [])
    concesse = frozenset(c['regola'] for c in dichiarate if c['regola'] in ab.RELAX)
    if not concesse <= ab.concessioni_attive({**profilo, 'kcal': kcal, 'calendario': cal_prima.come_dict()}, step):
        raise ValueError('Concessioni originali incompatibili con il profilo.')
    quote_concesse = {c['gruppo']: c['porzioni_mancanti'] for c in dichiarate if c['regola'] == 'quota_minima'}
    gia_perse = ab.quote_perse(dichiarate)
    if any(type(n) is not int or not 0 < n <= max(gia_perse.get(gr, 0), ab.scarto_quota_minima(step))
           for gr, n in quote_concesse.items()):
        raise ValueError('Concessione originale sulle quote non valida.')
    blocchi = profilo.get('bloccati', []) if bloccati is None else bloccati
    righe, giorni_bloccati = blocchi_ab.normalizza(blocchi, {g: cal_prima.pasti_richiesti(g) for g in GIORNI})
    posizioni = {(r['giorno'], r['pasto'], r['posizione'], r['piatto']['dish_id']) for r in righe}
    for r in piano.get('diagnostica', {}).get('blocchi', []):
        if (r['giorno'], r['pasto'], r['posizione'], r['dish_id']) not in posizioni:
            raise ValueError('Mancano i blocchi originali del piano.')
    for giorno in giorni:
        if (giorno in giorni_bloccati and nuovo_stato != stati[giorno][pasto]
                or not genera_piatti(nuovo_stato)
                and any((r['giorno'], r['pasto']) == (giorno, pasto) for r in righe)):
            raise Incompatibile('Il cambio riguarda un pasto bloccato.')
        stati[giorno][pasto] = nuovo_stato
    cal = Calendario(stati, cal_orig.giorni_cucina, scelta, **quote)
    ambito = CalorieModificabili(cal, kcal, limite, cal_orig.parziale, {
        (g, p): sum(d['totali']['kcal'] for d in m['piatti']) for (g, p), m in pasti.items()
        if (g, ORDINE.index(p)) <= limite}, profilo.get('numero_spuntini'))
    fissi = {(g, p) for g in GIORNI for i, p in enumerate(ORDINE) if (g, i) <= limite
             or p.startswith('spuntino_') and p not in ambito.pasti[g]}
    profilo['calendario'] = cal.come_dict()
    profilo[FLAG_SPUNTINI_PASTI_SCELTI] = scelta != 'tutti' and any(
        p.startswith('spuntino_') for _, p in pasti)
    # I pasti già passati restano com'erano anche se il piatto è stato poi rifiutato.
    profilo['_piatti_presenti'] = [(g, p, d['dish_id']) for g, p in fissi & set(pasti)
                                   for d in pasti[g, p]['piatti']]
    req = {'profilo': profilo, 'kcal': kcal, 'seme': piano['seme'], 'protein_g_min': piano['protein_g_min'],
           'bloccati': blocchi}
    if storico_esiti is not None:
        req['storico_esiti'] = storico_esiti
    if catalogo is None:
        if not isinstance(fotografia, str) or not isinstance(fotografia_sha256, str):
            raise ValueError('Serve la fotografia locale con il suo SHA-256.')
        catalogo = carica(fotografia, fotografia_sha256)
    if 'sostenibili' in piano:
        req['sostenibili'] = True
    cat, profilo, componenti = servizio_ab.prepara_richiesta(req, catalogo)
    concesse -= {'calorie_media'}
    perse = _minimi_persi(cat, profilo, pasti, fissi, sum(
        (g, p) not in fissi for g in GIORNI for p in cal.pasti_richiesti(g) if p in ('pranzo', 'cena')))
    quote_concesse = {gr: max(quote_concesse.get(gr, 0), perse.get(gr, 0)) for gr in quote_concesse | perse}
    profilo['_quote_perse'] = gia_perse | {gr: n for gr, n in quote_concesse.items() if gr in perse}
    with ab.contesto(profilo, step, componenti, concesse=concesse):
        try:
            w = ModelloCambio(cat, profilo, req['seme'], req['protein_g_min'], step=step,
                              concesse=concesse, calorie=ambito)
        except ValueError as exc:
            if blocchi:
                raise Incompatibile(str(exc)) from exc
            raise
        for gr, (minimo, _) in assetto(profilo)[0].items():
            w.m.add(sum(w.frequenze[gr]) >= minimo - quote_concesse.get(gr, 0))
        preferiti = _vincola_pasti(w, pasti, fissi)
        budget_ab.applica(w)
        avviso_calcio = avviso_calcio and w.vincolo_ar_calcio is not None
        cambiati = set(giorni)
        stato, scelte, solver = _risolvi(w, preferiti, cambiati, inizio + (35 if avviso_calcio else 53))
        if avviso_calcio and stato not in FATTIBILE:
            # Con i pasti rimasti non si arriva al calcio: si tiene la settimana che ne ha di più fra quelle trovate.
            riga = w.m.proto.constraints[w.vincolo_ar_calcio].linear
            quantita = sum(c * w.m.get_int_var_from_proto_index(i) for i, c in zip(riga.vars, riga.coeffs))
            calcio.togli_vincolo(w.m, w)
            w.calcio_tollerato = True
            stato, scelte, solver = _risolvi(
                w, preferiti, cambiati, min(inizio + 53, time.monotonic() + 18), quantita)
        if stato == cp_model.INFEASIBLE:
            raise Incompatibile('I vincoli dei pasti rimanenti sono incompatibili (INFEASIBLE).')
        if stato not in FATTIBILE:
            raise RicercaNonConclusa(stato.name)
        try:
            nuovo = servizio_ab.verifica_e_formatta(
                req, w, inizio, [], scelte, solver, stato, calorie_modificabili=ambito)
        except ValueError as exc:
            raise RicercaNonConclusa('RICONTROLLO_NON_SUPERATO', str(exc)) from exc
    _copia_fissi(piano, nuovo, fissi, pasti)
    if avviso_calcio:
        calcio.con_avviso(nuovo, cat.foods, profilo)
    if req.get('sostenibili'):
        from . import sostenibili
        nuovo['sostenibili'] = sostenibili.riepilogo(cat)
        if sostenibili.contiene_esclusi(nuovo, nuovo['sostenibili']):
            raise Incompatibile('Il piano contiene alimenti esclusi dalla scelta sostenibile.')
    try:
        budget_ab.annota_modello(nuovo, w)
    except ValueError as exc:
        raise RicercaNonConclusa('RICONTROLLO_NON_SUPERATO', str(exc)) from exc
    dopo = {(d['giorno'], m['id']): m for d in nuovo['giorni'] for m in d['pasti']}
    prima_ids = Counter((g, p, d['dish_id']) for (g, p), m in pasti.items() if p in ambito.pasti[g]
                        for d in m['piatti'])
    dopo_ids = Counter((g, p, d['dish_id']) for (g, p), m in dopo.items() if p in ambito.pasti[g]
                       for d in m['piatti'])
    return {'piano': nuovo, 'registrato': None,
            'piatti_invariati': (prima_ids & dopo_ids).total(),
            'piatti_totali_modificabili': prima_ids.total(),
            'differenza_spesa': _differenza(_spesa(pasti), _spesa(dopo))}


def cambia_pasto(piano_corrente, giorno, pasto, nuovo_stato='fuori', *, oggi, profilo=None,
                kcal=None, catalogo=None, fotografia=None, fotografia_sha256=None,
                bloccati=None, storico_esiti=None):
    """Giorni API da 0 a 6. Il piano interno conserva la numerazione da 1 a 7."""
    # Il calcio può restare basso solo se è la persona a togliere il pasto. Lo sgarro non è ancora deciso.
    return _cambia_pasti(piano_corrente, [giorno], pasto, nuovo_stato, oggi=oggi, profilo=profilo,
                        avviso_calcio=nuovo_stato in ('fuori', 'non_richiesto'),
                        kcal=kcal, catalogo=catalogo, fotografia=fotografia,
                        fotografia_sha256=fotografia_sha256, bloccati=bloccati, storico_esiti=storico_esiti)


_ERRORI_STATO = {
    'fuori': ('PASTO_GIA_FUORI', 'Il pasto è già segnato fuori casa.',
              'This meal is already marked as eating out.'),
    'non_richiesto': ('PASTO_NON_RICHIESTO', 'Il pasto non fa parte dei pasti scelti.',
                      'This meal is outside your selected meals.'),
    'libero': ('PASTO_GIA_LIBERO', 'Il pasto è già segnato come libero.',
               'This meal is already marked as unplanned.'),
}


def _errore_input(codice, frase, frase_en, **dati):
    return {'esito': 'errore_input', 'motivo': {
        'codice': codice, 'frase': frase, 'frase_en': frase_en, **dati,
    }}


def _input_non_valido(exc):
    return _errore_input('INPUT_NON_VALIDO', 'Controlla i dati del pasto e del piano.',
                         'Check the meal and plan details.', dettaglio=str(exc))


def _cambia_pasti(piano_corrente, giorni, pasto, nuovo_stato, *, oggi, multiplo=False, **opzioni):
    inizio = time.monotonic()

    def risposta(esito, **campi):
        return {'esito': esito, **campi, 'tempo_ms': (time.monotonic() - inizio)*1000}

    def con_tempo(out):
        return risposta(**out)

    try:
        if any(not _giorno_valido(g) for g in giorni) or pasto not in PASTI or nuovo_stato not in STATI:
            raise ValueError('Giorno, pasto o stato non ammesso.')
        limite = _oggi(oggi)
        scelta, stati, pasti = _leggi_piano(piano_corrente)
        for giorno in giorni:
            stato = stati[giorno + 1][pasto]
            if stato in _ERRORI_STATO:
                return con_tempo(_errore_input(*_ERRORI_STATO[stato]))

        registrati = []
        futuri = []
        for giorno in giorni:
            if (giorno + 1, ORDINE.index(pasto)) <= limite:
                registrati.append({'giorno': giorno, 'pasto': pasto, 'stato': nuovo_stato})
            else:
                futuri.append(giorno)
        if futuri:
            giorno = futuri[0]
            rigenerato = _rigenera(piano_corrente, [g + 1 for g in futuri], pasto, nuovo_stato, limite,
                                   scelta, stati, pasti, inizio, **opzioni)
            nuovo = {'motivo': None, **rigenerato}
        else:
            nuovo = {'piano': copy.deepcopy(piano_corrente), 'motivo': None, 'registrato': registrati[0],
                     'piatti_invariati': 0, 'piatti_totali_modificabili': 0,
                     'differenza_spesa': {'tolti': [], 'aggiunti': []}}
        if multiplo:
            del nuovo['registrato']
            nuovo['registrati'] = registrati
    except Incompatibile as exc:
        return risposta('nessun_piano', motivo={
            'codice': 'VINCOLI_INCOMPATIBILI', 'giorno': giorno, 'pasto': pasto, 'stato': nuovo_stato,
            'frase': 'Con questo cambio e le tue scelte non possiamo organizzare i pasti rimanenti.',
            'frase_en': 'With this change and your choices, we cannot plan the remaining meals.',
            'status': 'INFEASIBLE', 'dettaglio': str(exc),
        })
    except RicercaNonConclusa as exc:
        return risposta('nessun_piano', motivo={
            'codice': 'ricerca_non_conclusa', 'giorno': giorno, 'pasto': pasto, 'stato': nuovo_stato,
            'frase': 'Non siamo riusciti a confermare un piano per i pasti rimanenti.',
            'frase_en': 'We could not confirm a plan for the remaining meals.',
            'status': exc.status, 'dettaglio': exc.dettaglio,
        })
    except (ValueError, KeyError, TypeError, OSError) as exc:
        return con_tempo(_input_non_valido(exc))
    return risposta('piano', **nuovo)


def _main(funzione):
    from .main import blocca_rete
    blocca_rete()
    try:
        out = funzione(**json.load(sys.stdin))
    except (TypeError, ValueError):
        out = {'esito': 'errore_input', 'tempo_ms': 0, 'motivo': {
            'codice': 'INPUT_NON_VALIDO', 'frase': 'La richiesta del cambio pasto è incompleta o non valida.',
            'frase_en': 'The meal change request is incomplete or invalid.',
        }}
    print(json.dumps(out, ensure_ascii=False, allow_nan=False, separators=(',', ':')))


def main():
    _main(cambia_pasto)


if __name__ == '__main__':
    main()
