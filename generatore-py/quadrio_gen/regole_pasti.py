"""Regole dei pasti approvate da Matteo il 24/12/2026 (dati/notte/REGOLE-PASTI.md), dentro il modello.

Numeri in dati/regole-pasti.json: «ufficiale» è CREA o SINU, «adattamento» è una scelta nostra.
Percentuali per pasto, quantità sommate su tutto il pasto, stagione della frutta, alimenti senza glutine.
"""
from collections import defaultdict
from datetime import date, timedelta
from fractions import Fraction as F
import json
from math import ceil, floor, lcm
from pathlib import Path
import re

from . import piatto_normale, regole as R
from .cibo_vero import KCAL_MINIME

_DATI = Path(__file__).parents[1] / 'dati'
REGOLE = json.loads((_DATI / 'regole-pasti.json').read_text())
_PERCENTUALI = REGOLE['percentuali']
_QUANTITA = REGOLE['quantita_pasto_g']
_CONVERSIONI = {fid: F(str(x)) for fid, x in REGOLE['conversioni_in_pronto_o_crudo'].items()}
MESI_FRUTTA = {}
for _riga in json.loads((_DATI / 'stagionalita-approvata.json').read_text()).values():
    for _fid in _riga['food_id']:
        MESI_FRUTTA.setdefault(_fid, set()).update(_riga['mesi'])
PRINCIPALI = ('pranzo', 'cena')
# Tetti di gruppo già decisi, qui sommati su tutte le portate del pasto. L'olio ha già il suo tetto di pasto.
SOMMATI = ('carne_rossa', 'carne_bianca', 'pesce_fresco', 'pesce_conservato', 'crostacei_molluschi', 'uova',
           'formaggio_leggero', 'formaggio_grasso', 'pane', 'patate')
# Il giudice mette la pasta sfoglia fra le uova e somma il pangrattato di tutto il pasto: qui si conta allo stesso modo.
SFOGLIA, PANGRATTATO, PANGRATTATO_MAX_G = '172738', 'pangrattato_it', 50
KCAL_MASSIME = 5000
PESCE = frozenset(('pesce_fresco', 'pesce_conservato', 'crostacei_molluschi'))
POLENTA = frozenset(REGOLE['polenta'])
SENZA_GLUTINE = re.compile(r'\s*\(?\bsenza glutine\b\)?(?:\s+e(?=\s+senza\b))?', re.I)


def evita_glutine(profilo):
    return any(v.get('categoria') == 'glutine' and (v.get('tipo'), v.get('severita')) != ('non_gradito', 'preferibile')
               for v in profilo.get('vincoli', []))


def senza_lattosio(profilo):
    """Intolleranza al lattosio. Con «allergia» si resta prudenti: può voler dire allergia al latte."""
    vincoli = [v for v in profilo.get('vincoli', []) if v.get('categoria') == 'lattosio']
    return any(v.get('tipo') == 'intolleranza' for v in vincoli) and not any(v.get('tipo') == 'allergia' for v in vincoli)


def alimenti_esclusi(foods, classificazione, profilo):
    """Frutta senza mesi approvati per tutti; soia, tofu, mandorla e versioni speciali solo a chi ne ha bisogno."""
    esclusi = piatto_normale.alimenti_riservati(profilo) & set(foods)
    esclusi |= {fid for fid in foods if classificazione.get(fid, {}).get('gruppo') == 'frutta_fresca'
               and not MESI_FRUTTA.get(fid)}
    if not senza_lattosio(profilo):
        esclusi |= set(REGOLE['solo_senza_lattosio'])
    return esclusi if evita_glutine(profilo) else esclusi | set(REGOLE['solo_senza_glutine'])


def pesce_con_patate(catalogo, ricetta):
    gruppi = {catalogo.classificazione[i['food_id']]['gruppo'] for i in ricetta.ingredienti if i['grams']}
    return 'patate' in gruppi and bool(gruppi & PESCE)


def con_cereali(catalogo, ricetta):
    """Pasta, riso e altri cereali in chicco, couscous, polenta. Pane, farina e pangrattato non contano."""
    return any(i['grams'] and (i['food_id'] in POLENTA or catalogo.classificazione[i['food_id']]['gruppo'] == 'pasta_riso')
               for i in ricetta.ingredienti)


def in_stagione(catalogo, ricetta, mese):
    return all(mese in MESI_FRUTTA.get(i['food_id'], ()) for i in ricetta.ingredienti
               if i['grams'] and catalogo.classificazione[i['food_id']]['gruppo'] == 'frutta_fresca')


def tipo_pasto(pasto):
    return 'spuntino' if pasto.startswith('spuntino') else pasto


def divisore(spuntini):
    return _PERCENTUALI['divisore_spuntini'].get(str(spuntini), 100)


def limiti(tipo, kcal, spuntini=2):
    """Kcal minime e massime di un pasto con quel numero di spuntini nel giorno."""
    kcal = min(F(str(kcal)), KCAL_MASSIME)
    basso, alto = _PERCENTUALI['adattamento'][tipo]
    if tipo == 'spuntino':
        if kcal >= _PERCENTUALI['spuntino_alto_da_kcal']:
            alto = _PERCENTUALI['spuntino_max_alto']
        return kcal*basso/100, kcal*alto/100
    d = divisore(spuntini)
    return max(kcal*basso/d, F(KCAL_MINIME[tipo])), kcal*alto/d


def spuntini_possibili(cal, profilo):
    """Quanti spuntini può avere un giorno. Con i pasti scelti li mangia la persona: limiti normali."""
    if cal.scelta != 'tutti':
        return (2,)
    numero = profilo.get('numero_spuntini')
    if profilo['kcal'] >= 3300:
        return (2, 3) if numero is None else (max(2, numero),)
    return (0, 1, 2, 3) if numero is None else (numero,)


def limiti_larghi(tipo, cal, profilo):
    """L'intervallo che vale comunque, prima di sapere quanti spuntini avrà il giorno."""
    casi = [limiti(tipo, profilo['kcal'], n) for n in spuntini_possibili(cal, profilo)]
    return min(lo for lo, _ in casi), max(hi for _, hi in casi)


def peso_massimo(kcal, zuppa=False):
    fascia = next(f for f in REGOLE['peso_pasto_g']['adattamento']
                  if kcal < f.get('kcal_sotto', kcal + 1) and kcal <= f.get('kcal_fino_a', kcal))
    return fascia['g'] + (REGOLE['peso_pasto_g']['zuppa_in_piu'] if zuppa else 0)


def tetto_quantita(nome, kcal):
    for soglia, voce in ((4000, 'da_4000'), (3300, 'da_3300')):
        if kcal >= soglia and nome in _QUANTITA[voce]:
            return _QUANTITA[voce][nome]
    return _QUANTITA['adattamento'][nome]


def somme_ricetta(catalogo, ricetta):
    """Grammi della ricetta per ogni gruppo che ha un tetto di pasto (senza l'olio)."""
    out = defaultdict(F)
    for i in ricetta.ingredienti:
        fid, g = i['food_id'], F(str(i['grams']))
        gruppo = catalogo.classificazione[fid]['gruppo']
        if gruppo == 'verdura':
            out['verdura'] += g
        if fid in REGOLE['insalate_foglia']:
            out['insalata_foglia'] += g
        if gruppo in ('pasta_riso', 'farine_cereali'):
            out['cereali_crudi'] += g*_CONVERSIONI.get(fid, 1)
        if gruppo in ('legumi', 'tofu_tempeh') and fid not in REGOLE['non_legumi_pronti']:
            out['legumi_pronti'] += g*_CONVERSIONI.get(fid, 1)
        if gruppo == 'frutta_fresca':
            out['frutta_fresca'] += g
        if gruppo == 'frutta_secca':
            out['frutta_secca'] += g
        if gruppo in SOMMATI:
            out[gruppo] += g
        if fid == SFOGLIA:
            out['uova'] += g
        if fid == PANGRATTATO:
            out['pangrattato'] += g
    return {k: v for k, v in out.items() if v}


def tetto(nome, kcal):
    if nome == 'pangrattato':
        return PANGRATTATO_MAX_G
    return R.TETTI[nome] if nome in SOMMATI else tetto_quantita(nome, kcal)


SOIA_COME_LATTE = ('latte_soia_it', 'yogurt_soia_it')


def limiti_fattore(w, ricetta, tipo):
    """Porzioni (in millesimi) compatibili con le kcal del pasto; None se il piatto lì non può stare."""
    chiave = ricetta.riga['id'], tipo
    if chiave not in w._porzioni_pasto:
        basso, alto = limiti_larghi(tipo, w.calendario, w.profilo)
        if getattr(w, 'anche_piatti_piccoli', False):
            basso = 0   # solo per spiegare un'impossibilità: quante kcal si possono dare davvero (colazione_corta)
        olio = sum((F(str(i['grams'])) for i in ricetta.oli), F(0))
        kcal_olio = sum((F(str(i['grams']))*F(str(w.catalogo.foods[i['food_id']]['kcal_100g']))/100 for i in ricetta.oli), F(0))
        base = ricetta.nutrienti_base['kcal'] - kcal_olio
        massimo = R.PORZIONE_MAX*R.FATTORE_SCALA
        if base > 0:
            massimo = min(massimo, floor(alto*R.FATTORE_SCALA/base))
        kcal = min(F(str(w.profilo['kcal'])), KCAL_MASSIME)
        for nome, g in somme_ricetta(w.catalogo, ricetta).items():
            limite = _QUANTITA['frutta_secca_giorno'] if nome == 'frutta_secca' else tetto(nome, kcal)
            massimo = min(massimo, floor(limite*R.FATTORE_SCALA/g))
        if tipo != 'colazione':
            # Il giudice conta soia da bere e yogurt di soia come latte solo a colazione: negli altri pasti sono soia.
            for i in ricetta.ingredienti:
                if i['food_id'] in SOIA_COME_LATTE and i['grams']:
                    massimo = min(massimo, floor(R.TETTI['tofu_tempeh']*R.FATTORE_SCALA/F(str(i['grams']))))
        minimo = ceil(R.PORZIONE_MIN*R.FATTORE_SCALA)
        intero = tipo == 'spuntino' or tipo == 'colazione' and not ricetta.riga.get('_ab_componente')
        if intero and olio == 0 and base > 0:
            minimo = max(minimo, ceil(basso*R.FATTORE_SCALA/base))
        w._porzioni_pasto[chiave] = (minimo, int(massimo)) if minimo <= massimo else None
    return w._porzioni_pasto[chiave]


def aggiungi(w):
    from .modello import lin, proteine_minime
    S = R.SCALA_NUTRIENTI
    kcal = min(F(str(w.profilo['kcal'])), KCAL_MASSIME)
    somme = {}

    def tetto_somma(righe, limite, extra=()):
        """Somma dei grammi (fattore per grammi di ricetta) entro il limite."""
        den = lcm(*(g.denominator for _, g in righe), F(limite).denominator)
        w.regola('porzioni', lin([(v.fattore, int(g*den)) for v, g in righe]) + sum(extra)*den
                 <= int(F(limite)*den)*R.FATTORE_SCALA)

    minimo_proteine = proteine_minime(w.profilo)*F(str(REGOLE['proteine_pranzo_cena_quota_minimo']))
    casi = spuntini_possibili(w.calendario, w.profilo)
    colazioni, colazione_min, colazione_max = [], [], []
    for g in w.giorni_attivi:
        pasti = [p for giorno, p in w.pasti if giorno == g]
        # Con meno di due spuntini la parte che manca si divide fra gli altri pasti.
        meno = {}
        for soglia in (1, 0):
            if min(casi) > soglia:
                meno[soglia] = 0
            elif max(casi) <= soglia:
                meno[soglia] = 1
            else:
                b = w.m.new_bool_var(f'spuntini_al_massimo_{soglia}_{g}')
                scelti = sum(v.scelta for v in w.voci if v.giorno == g and v.pasto.startswith('spuntino'))
                w.m.add(scelti <= soglia).only_enforce_if(b)
                w.m.add(scelti >= soglia + 1).only_enforce_if(b.Not())
                meno[soglia] = b

        def scala(percento):
            """percento × kcal diviso 100, 95 o 90 secondo gli spuntini, in unità del modello."""
            x = [percento*kcal/divisore(n)*S for n in (2, 1, 0)]
            return x[0], x[1]-x[0], x[2]-x[1]

        def limite(percento, margine, arrotonda):
            a, b, c = scala(percento)
            return arrotonda(a + margine*S) + arrotonda(b)*meno[1] + arrotonda(c)*meno[0]

        energia = {p: lin([t for v in w.pasti[g, p] for t in v.nutrienti['kcal']]) for p in pasti}
        secca = []
        for p in pasti:
            tipo, voci = tipo_pasto(p), w.pasti[g, p]
            basso, alto = _PERCENTUALI['adattamento'][tipo]
            if tipo == 'spuntino':
                lo, hi = limiti(tipo, kcal)
                usato = sum(v.scelta for v in voci)
                w.regola('calorie', energia[p] >= ceil((lo + R.MARGINE_KCAL)*S)*usato)
                w.regola('calorie', energia[p] <= floor((hi - R.MARGINE_KCAL)*S)*usato)
                if 'colazione' in pasti:
                    w.regola('calorie', energia[p] <= energia['colazione'] - ceil(R.MARGINE_KCAL*S))
            else:
                w.regola('calorie', energia[p] >= limite(basso, R.MARGINE_KCAL, ceil))
                w.regola('calorie', energia[p] <= limite(alto, -R.MARGINE_KCAL, floor))
            if tipo == 'colazione':
                a, b = _PERCENTUALI['colazione_media_settimana']
                colazioni.append(energia[p])
                colazione_min.append(limite(a, R.MARGINE_KCAL, ceil))
                colazione_max.append(limite(b, -R.MARGINE_KCAL, floor))
            # Due piatti col pangrattato nello stesso pasto non si mangiano mai.
            impanati = [v.scelta for v in voci if any(i['food_id'] == PANGRATTATO and i['grams'] for i in v.ricetta.ingredienti)]
            if len(impanati) > 1:
                w.regola('modelli', sum(impanati) <= 1)
            gruppi = defaultdict(list)
            for v in voci:
                rid = v.ricetta.riga['id']
                if rid not in somme:
                    somme[rid] = somme_ricetta(w.catalogo, v.ricetta)
                for nome, grammi in somme[rid].items():
                    (secca if nome == 'frutta_secca' else gruppi[nome]).append((v, grammi))
            for nome, righe in gruppi.items():
                if tipo in PRINCIPALI or tipo == 'colazione' and nome == 'frutta_fresca':
                    tetto_somma(righe, tetto(nome, kcal))
            if tipo in PRINCIPALI:
                # Decisione di Matteo del 25/12/2026: accanto al pesce con patate una verdura, mai pasta, riso o altri cereali.
                pesce = [v.scelta for v in voci if pesce_con_patate(w.catalogo, v.ricetta)]
                cereali = defaultdict(list)
                for v in voci:
                    if con_cereali(w.catalogo, v.ricetta):
                        portata = v.ricetta.riga['meal_slot']   # un solo primo e un solo secondo per pasto: vincolo unico
                        cereali[portata if portata in ('primo', 'secondo') else v.scelta.index].append(v.scelta)
                if pesce:
                    for scelte in cereali.values():
                        for s in pesce:
                            w.regola('modelli', sum(scelte) + s <= 1)
                olio = sum(o for v in voci for o in v.oli.values())
                righe = [(v, w._massa_cache[v.ricetta.riga['id']][0]) for v in voci]
                den = lcm(*(m.denominator for _, m in righe))
                zuppe = sum(v.scelta for v in voci if v.ricetta.riga['id'] in REGOLE['zuppe'])
                w.regola('porzioni', lin([(v.fattore, int(m*den)) for v, m in righe]) + olio*den
                         <= (peso_massimo(kcal) + REGOLE['peso_pasto_g']['zuppa_in_piu']*zuppe)*R.SCALA_OLIO*den)
                w.regola('modelli', lin([t for v in voci for t in v.nutrienti['proteine_g']])
                         >= ceil((minimo_proteine + R.MARGINE_G)*S))
        if secca:
            tetto_somma(secca, _QUANTITA['frutta_secca_giorno'])
    pancake = [v.scelta for v in w.voci if v.ricetta.riga['id'] in piatto_normale.PANCAKE]
    if len(pancake) > piatto_normale.PANCAKE_MAX:
        w.regola('varieta_settimanale', sum(pancake) <= piatto_normale.PANCAKE_MAX)
    # Dopo un cambio i giorni rimasti possono avere una media diversa: lì valgono i limiti di ogni giorno.
    if colazioni and getattr(w, 'calorie_modificabili', None) is None:
        w.regola('calorie', sum(colazioni) >= sum(colazione_min))
        w.regola('calorie', sum(colazioni) <= sum(colazione_max))


def pulisci_nomi(out, profilo):
    """A chi non evita il glutine non si mostra la dicitura «senza glutine»."""
    if evita_glutine(profilo):
        return
    for giorno in out['giorni']:
        for pasto in giorno['pasti']:
            for piatto in pasto['piatti']:
                piatto['nome'] = SENZA_GLUTINE.sub('', piatto['nome'])
                for i in piatto['ingredienti']:
                    i['nome'] = SENZA_GLUTINE.sub('', i['nome'])


def verifica(out, catalogo, profilo, cal, *, media_colazione=True):
    """Ricontrollo sui grammi del piano già formattato."""
    from .modello import proteine_minime

    def no(cosa):
        raise ValueError('Ricontrollo esatto: ' + cosa)

    e = 1e-6
    kcal = min(profilo['kcal'], KCAL_MASSIME)
    inizio = date.fromisoformat(out['inizio_settimana']) if out.get('inizio_settimana') else None
    esclusi = alimenti_esclusi(catalogo.foods, catalogo.classificazione, profilo)
    minimo_proteine = float(proteine_minime(profilo))*REGOLE['proteine_pranzo_cena_quota_minimo']
    totale = media_min = media_max = 0
    riservati = piatto_normale.piatti_riservati(profilo)
    piatti = [d['dish_id'] for giorno in out['giorni'] for m in giorno['pasti'] for d in m['piatti']]
    if riservati & set(piatti):
        no('piatto speciale a chi non ne ha bisogno')
    if sum(x in piatto_normale.PANCAKE for x in piatti) > piatto_normale.PANCAKE_MAX:
        no('troppi pancake nella settimana')
    for giorno in out['giorni']:
        spuntini = sum(m['tipo'] == 'spuntino' for m in giorno['pasti']) if cal.scelta == 'tutti' else 2
        energie, secca = {}, 0
        for m in giorno['pasti']:
            tipo, somme = m['tipo'], defaultdict(float)
            energia = proteine = massa = 0
            if sum(any(i['food_id'] == PANGRATTATO and i['grammi'] for i in d['ingredienti']) for d in m['piatti']) > 1:
                no('due piatti col pangrattato')
            finti = [type('R', (), {'ingredienti': [{'food_id': i['food_id'], 'grams': i['grammi']} for i in d['ingredienti']]})
                     for d in m['piatti']]
            if tipo in PRINCIPALI and any(pesce_con_patate(catalogo, r) for r in finti) and any(con_cereali(catalogo, r) for r in finti):
                no('pesce con patate insieme a pasta, riso o altri cereali')
            for d in m['piatti']:
                for i in d['ingredienti']:
                    fid, g = i['food_id'], i['grammi']
                    if not g:
                        continue
                    if fid in esclusi:
                        no('alimento riservato o senza mesi approvati')
                    f, gruppo = catalogo.foods[fid], catalogo.classificazione[fid]['gruppo']
                    energia += g*f['kcal_100g']/100
                    proteine += g*f['protein_100g']/100
                    massa += g
                    finta = type('R', (), {'ingredienti': ({'food_id': fid, 'grams': 1},)})
                    for nome, x in somme_ricetta(catalogo, finta).items():
                        somme[nome] += g*float(x)
                    if gruppo == 'frutta_fresca' and inizio and (
                            inizio + timedelta(days=giorno['giorno'] - 1)).month not in MESI_FRUTTA[fid]:
                        no('frutta fuori stagione')
            secca += somme.pop('frutta_secca', 0)
            energie[m['id']] = energia
            lo, hi = map(float, limiti(tipo, kcal, spuntini))
            if not lo - e <= energia <= hi + e:
                no('percentuale di ' + tipo)
            if tipo in PRINCIPALI or tipo == 'colazione':
                for nome, x in somme.items():
                    if x > tetto(nome, kcal) + e:
                        no('troppo ' + nome + ' nel pasto')
            if tipo in PRINCIPALI:
                if massa > peso_massimo(kcal, any(d['dish_id'] in REGOLE['zuppe'] for d in m['piatti'])) + e:
                    no('pasto troppo pesante')
                if proteine < minimo_proteine - e:
                    no('poche proteine a ' + tipo)
        if secca > _QUANTITA['frutta_secca_giorno'] + e:
            no('troppa frutta secca')
        if 'colazione' in energie:
            if any(x > energie['colazione'] + e for p, x in energie.items() if p.startswith('spuntino')):
                no('spuntino più grande della colazione')
            a, b = _PERCENTUALI['colazione_media_settimana']
            totale += energie['colazione']
            media_min += a*kcal/divisore(spuntini)
            media_max += b*kcal/divisore(spuntini)
    if media_colazione and not media_min - e <= totale <= media_max + e:
        no('media delle colazioni')
