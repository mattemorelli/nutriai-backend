"""BLOCCO R10 PARTE1: una giornata isolata, NESSUNA regola di settimana.

Stesso motore A+B di ciclo.genera() (LivelloA/LivelloB con `giorni=[g]`,
tagli corretti di BLOCCO R9 PARTE1), ma senza `restrizioni` da altri
giorni (a differenza di scheletro.py/BLOCCO R5, che incatena i giorni
IN ORDINE con lo stato dei precedenti - qui il giorno è isolato per
davvero, `restrizioni={}` di default: nessun avanzo disponibile, nessun
uso residuo). Serve a misurare se il MURO è nel giorno o nella
settimana (brief R10): un giorno isolato con le sole regole che lo
riguardano (scelte utente, struttura pasti, tetti, olio/pane giorno,
ingrediente max2 portate, kcal giorno ENTRO ±10% - TOLLERANZA_GIORNO,
la vera regola di giorno del motore, non il ±3% di TOLLERANZA_MEDIA
che è di settimana - correzione di Matteo, 8novembre2026, vedi
notte.md; proteine minime, spuntini max2).

Per un giorno "senza cucina", l'assunzione esplicita del brief
("con avanzi disponibili") si traduce in `restrizioni['avanzo_disponibile']`
= TUTTE le ricette ammesse per il profilo (vedi `giorno_senza_cucina`):
non è una verifica che l'avanzo esista davvero (quella è una domanda di
settimana, PARTE2), solo che SE un avanzo qualunque fosse disponibile,
le regole del giorno da sole bastino a costruire il pasto.

`_verifica_giorno`: un riscontro sui grammi reali (dopo l'arrotondamento
del Livello B) ristretto a cio' che il modello A+B-giorno impone davvero
- stessa aritmetica di formato.piano ma SOLO le regole di giorno (niente
settimana: completi_max, kcal/sale media settimana, quote minime, niente
R.SATURI_GIORNO - un residuo del motore vecchio che piano.py applica per
retrocompatibilità ma che il Livello A/B-giorno non modella, vedi
livello_a.py riga617 - includerlo qui verificherebbe una regola che
A+B-giorno non ha mai promesso di soddisfare, non una vera regola di
giorno di questo motore). Non modifica né richiama formato.piano (resta
frozen, intatto) - una verifica NUOVA, più piccola, per un oggetto
(un giorno solo) che formato.piano non sa validare da solo (richiede
sempre 7 giorni, vedi notte.md).
"""
import time
from fractions import Fraction as F
from math import floor
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
from .. import regole as R
from ..catalogo import CAMPI
from ..metadati import modello as _modello_pasto, minuti_pasto, pranzo_fuori_il
from ..modello import proteine_minime
from ..nutrienti import ricostruisci
from .livello_a import LivelloA
from .livello_b import LivelloB, prepara_taglio, _rimanente
from .ciclo import _olio_fisso_risolto

MASSIMO_TENTATIVI = 200


def _verifica_giorno(catalogo, profilo, kcal, protein_g_min, g, righe):
    """Solleva ValueError (stesso stile di formato.piano) se un vincolo di
    SOLO giorno non è soddisfatto sui grammi reali arrotondati. Vedi
    docstring del modulo per il perché SATURI_GIORNO e i vincoli di
    settimana restano fuori."""
    vietati = catalogo.vietati(profilo)
    cucina = {g} if g in profilo['giorni_cucina'] else set()
    pasti = {}
    exact = {k: F(0) for k in CAMPI}
    olio_g = F(0)
    pane_g = F(0)
    for id_pasto, r, fattore, oli, avanzo in righe:
        tipo = 'spuntino' if id_pasto.startswith('spuntino_') else id_pasto
        m = pasti.setdefault(id_pasto, {'tipo': tipo, 'piatti': []})
        d, ns = ricostruisci(r, r.peso * fattore, catalogo, oli, avanzo)
        massa = F(0)
        for i, originale in zip(d['ingredienti'], r.ingredienti):
            gr_val = oli[i['food_id']] if i['gruppo'] == 'olio' else F(str(originale['grams'])) * fattore
            massa += gr_val
            if i['food_id'] in vietati:
                raise ValueError('Ricontrollo giorno: ingrediente escluso')
            if i['gruppo'] == 'olio':
                olio_g += gr_val
            if i['gruppo'] == 'pane':
                pane_g += gr_val
        if not R.PORZIONE_MIN * r.peso <= massa <= R.PORZIONE_MAX * r.peso:
            raise ValueError('Ricontrollo giorno: recinto porzione')
        if tipo == 'pranzo' and pranzo_fuori_il(profilo, g) and r.riga['trasportabile'] is not True:
            raise ValueError('Ricontrollo giorno: pranzo non trasportabile')
        for k in CAMPI:
            exact[k] += ns[k]
        d['fattore_scala'] = fattore
        pasti[id_pasto]['piatti'].append((d, r))
    for m in pasti.values():
        piatti_dish = [dd for dd, _ in m['piatti']]
        if m['tipo'] in ('pranzo', 'cena'):
            mod = _modello_pasto(piatti_dish)
            if mod not in ('piatto_unico', 'completo', 'secondo_contorno'):
                raise ValueError('Ricontrollo giorno: modello')
        if sum(dd['minuti'] for dd in piatti_dish) > minuti_pasto(m['tipo'], g, profilo):
            raise ValueError('Ricontrollo giorno: minuti')
        olio_p = F(0)
        for dd, r in m['piatti']:
            fattore = dd['fattore_scala']
            for i, originale in zip(dd['ingredienti'], r.ingredienti):
                gval = F(str(i['grammi'])) if i['gruppo'] == 'olio' else F(str(originale['grams'])) * fattore
                gr_nome = i['gruppo']
                if gr_nome is not None:
                    tetto = R.PASTA_RISO['piatto_unico' if (m['tipo'] in ('pranzo', 'cena') and _modello_pasto(piatti_dish) == 'piatto_unico') else 'primo_con_secondo'] if gr_nome == 'pasta_riso' else R.TETTI[gr_nome]
                    if gval > tetto:
                        raise ValueError('Ricontrollo giorno: tetto ' + gr_nome)
                if gr_nome == 'olio':
                    olio_p += gval
                if gr_nome == 'pane' and m['tipo'] == 'colazione' and gval > 0:
                    raise ValueError('Ricontrollo giorno: pane colazione')
        if olio_p > R.OLIO_PASTO:
            raise ValueError('Ricontrollo giorno: olio pasto')
    if olio_g > R.OLIO_GIORNO or pane_g > R.PANE_GIORNO:
        raise ValueError('Ricontrollo giorno: olio/pane giorno')
    target = F(str(kcal))
    if not target * (1 - R.TOLLERANZA_GIORNO) <= exact['kcal'] <= target * (1 + R.TOLLERANZA_GIORNO):
        raise ValueError('Ricontrollo giorno: calorie giorno')
    protein_target = F(str(protein_g_min)) if protein_g_min is not None else proteine_minime(profilo)
    if exact['proteine_g'] < protein_target or exact['sale_g'] > R.SALE_GIORNO:
        raise ValueError('Ricontrollo giorno: proteine/sale')
    if sum(m['tipo'] == 'spuntino' for m in pasti.values()) > R.SPUNTINI_MAX:
        raise ValueError('Ricontrollo giorno: spuntini')
    if not all(any(m['tipo'] == t for m in pasti.values()) for t in ('colazione', 'pranzo', 'cena')):
        raise ValueError('Ricontrollo giorno: pasto assente')
    return exact


def genera_giorno(catalogo, kcal, seme, profilo, g, protein_g_min=None, deadline_s=10.0,
                   restrizioni=None, olio_a_livelli=True, informato=True):
    """Risolve UN giorno isolato (nessun legame con altri giorni). Ritorna
    {'esito': 'giorno_trovato'|'impossibile_dimostrato'|'ricerca_inconclusa',
    'giorno': g, 'tentativi', 'tagli', 'tempo_s', 'log', e se trovato anche
    'kcal_esatte' e 'scarto_kcal_pct' (scarto % con segno rispetto a kcal,
    per capire in PARTE2 se le giornate permettono di centrare la media
    settimanale ±3% - richiesto da Matteo, 8novembre2026)."""
    inizio = time.monotonic()
    scadenza = inizio + deadline_s
    a = LivelloA(catalogo, kcal, profilo, seme, protein_g_min, olio_a_livelli=olio_a_livelli,
                 informato=informato, giorni=[g], restrizioni=restrizioni or {})
    tentativi = 0
    tagli = 0
    log = []

    def fine(esito):
        return {'esito': esito, 'giorno': g, 'tentativi': tentativi, 'tagli': tagli,
                'tempo_s': time.monotonic() - inizio, 'log': log}

    while True:
        rimanente = _rimanente(scadenza)
        if rimanente <= 0.05 or tentativi >= MASSIMO_TENTATIVI:
            return fine('ricerca_inconclusa')
        scelti, status, solver = a.risolvi(deadline_s=rimanente)
        if status == cp_model.INFEASIBLE:
            return fine('impossibile_dimostrato')
        if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            return fine('ricerca_inconclusa')
        if _rimanente(scadenza) <= 0.02:
            return fine('ricerca_inconclusa')
        tentativi += 1
        unico_per_pasto = {(gg, p): bool(solver.boolean_value(m['unico'])) for (gg, p), m in a.modelli.items()}
        olio_fisso = _olio_fisso_risolto(scelti, solver) if olio_a_livelli else None
        b = LivelloB(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, giorni=[g], olio_fisso=olio_fisso)
        out, bstatus = b.risolvi(deadline_s=_rimanente(scadenza))

        def taglia_e_riprova():
            nonlocal tagli
            taglio = prepara_taglio(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, [g], olio_fisso, scadenza)
            log.append({'tipo_taglio': taglio['tipo'], 'nucleo_dimensione': len(taglio['insieme']), 'vincoli': taglio['vincoli']})
            if taglio['tipo'] == 'copertura':
                a.aggiungi_taglio_copertura(g, taglio['insieme'])
            else:
                a.aggiungi_taglio([v.scelta for v in taglio['insieme']])
            a.imposta_suggerimento(solver)
            tagli += 1

        if bstatus not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            if _rimanente(scadenza) <= 0.02:
                return fine('ricerca_inconclusa')
            taglia_e_riprova()
            continue
        righe = out[g - 1]
        try:
            exact = _verifica_giorno(catalogo, profilo, kcal, protein_g_min, g, righe)
        except ValueError as e:
            log.append({'livello': 'arrotondamento', 'errore': str(e)})
            if _rimanente(scadenza) <= 0.02:
                return fine('ricerca_inconclusa')
            taglia_e_riprova()
            continue
        risultato = fine('giorno_trovato')
        risultato['kcal_esatte'] = float(exact['kcal'])
        risultato['scarto_kcal_pct'] = float((exact['kcal'] - F(str(kcal))) / F(str(kcal)) * 100)
        return risultato


def tutte_le_ricette_ammesse(catalogo, profilo):
    """Per `restrizioni['avanzo_disponibile']` di un giorno "senza cucina"
    isolato (vedi docstring del modulo): assume che OGNI ricetta ammessa
    per il profilo sia potenzialmente già disponibile come avanzo - non è
    una prova che lo sia davvero (questione di settimana, PARTE2), solo
    l'ipotesi esplicita del brief ("con avanzi disponibili") tradotta in
    un dato per LivelloA-giorno."""
    return {r.riga['id'] for r in catalogo.ammesse(profilo)}
