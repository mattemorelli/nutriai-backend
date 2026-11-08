"""BLOCCO R, Livello A: scelta dei piatti, SOLE variabili booleane.

Nessuna variabile di quantità (fattore, olio): tutto ciò che dipende dai
grammi resta nel Livello B (due_livelli/livello_b.py). Le regole booleane
sono la stessa logica di modello.py/vincoli_settimana.py/varieta.py, riscritta
senza le variabili di porzione. Le condizioni necessarie sui nutrienti sono
nuove (brief blocco-R.md): derivate dai limiti di porzione di ogni piatto,
arrotondate in modo da restare necessarie, mai più strette del vero (i
"massimi possibili" per eccesso, i "minimi possibili" per difetto).

Non ancora portato in questo modulo (dichiarato, non simulato): il livello
diagnostico/allentamento (conflitti.py), i tagli validi del Livello B->A
(ciclo.py), e il livello AB con le sue ~15 regole aggiuntive (ab.py).
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil, floor
from ortools.sat.python import cp_model
from .. import regole as R
from ..quote import gruppo as gruppo_proteico_quota, assetto, sgraditi
from ..metadati import minuti_pasto, pranzo_fuori_il
from ..modello import proteine_minime, lin


@dataclass
class VoceA:
    giorno: int
    pasto: str
    ricetta: object
    scelta: object
    lo: F  # fattore minimo ammesso dai tetti (porzione minima, mai sotto 0)
    hi: F  # fattore massimo ammesso dai tetti per ingrediente e dalla porzione massima
    nut_hi: dict  # per k in CAMPI: nutriente massimo possibile (oli compresi), arrotondato per eccesso
    nut_lo: dict  # per k in CAMPI: nutriente minimo possibile (oli esclusi), arrotondato per difetto
    pane_lo: F  # grammi minimi di pane nella ricetta (per difetto)
    olio_livelli: object = None  # BLOCCO R3 PARTE3: None, oppure (ridotto,normale,extra) con extra=BoolVar o None se un solo livello
    step: object = None  # BLOCCO R3 PARTE4: IntVar del fattore a passi grossi, o None se non "informato"


def _livelli_olio(catalogo, r):
    """(ridotto,normale) in grammi INTERI, variante "olio a livelli fissi"
    (BLOCCO R3 PARTE3): normale = olio della ricetta a fattore 1 (fisso, non
    scala con la porzione); ridotto = la stessa regola olio_minimo esistente
    ma presa a fattore 1 (coerente con "normale" fisso allo stesso fattore).
    Se normale<=OLIO_MINIMO_G i due livelli coincidono: un solo livello.
    """
    proporzionale = sum((F(str(i['grams'])) for i in r.oli), F(0))
    if proporzionale == 0:
        return None
    normale = floor(proporzionale)
    ridotto = floor(min(F(R.OLIO_MINIMO_G), proporzionale))
    return ridotto, normale


def _fattori(catalogo, r):
    """(lo,hi) del fattore di porzione ammesso, indipendentemente dal modello del pasto.

    Per pasta_riso usa sempre il tetto più largo (piatto_unico): è l'unica
    scelta sicura quando non sappiamo ancora se il pasto sarà "unico" oppure
    no (quella decisione è booleana e vive in questo stesso livello, ma è
    presa insieme alle altre scelte del pasto, non prima).
    """
    massimo = R.PORZIONE_MAX
    for i in r.ingredienti:
        gr = catalogo.classificazione[i['food_id']]['gruppo']
        if gr is None or gr == 'olio' or i['grams'] == 0:
            continue
        tetto = R.PASTA_RISO['piatto_unico'] if gr == 'pasta_riso' else R.TETTI[gr]
        massimo = min(massimo, F(str(tetto)) / F(str(i['grams'])))
    # Nessun legame fra olio e fattore massimo: l'olio può scendere sotto la
    # proporzione (nutrienti.py), quindi un fattore alto non implica affatto
    # un olio alto. BLOCCO R2 PARTE2: la versione precedente presumeva lo
    # scalasse col fattore (falso) ed escludeva piani veri - vedi notte.md,
    # 53 violazioni su 7 piani veri del motore vecchio. Il vincolo sull'olio
    # per pasto/giorno è altrove, su un olio_minimo_raggiungibile() che non
    # tocca il fattore.
    return min(R.PORZIONE_MIN, massimo), massimo


def olio_minimo_raggiungibile(catalogo, r, lo):
    """Il minimo di olio che QUALUNQUE fattore ammesso [lo,hi] di questo
    piatto può garantire, applicando esattamente la regola esistente
    (olio_minimo.py/criteri.js: minimo(fattore) = min(OLIO_MINIMO_G,
    proporzionale*fattore) - l'olio può solo scendere dalla proporzione).

    minimo(fattore) è non decrescente in fattore (min di una costante e di
    una lineare crescente), quindi il valore più basso possibile su tutto
    l'intervallo è a fattore=lo: un piatto scelto con QUALUNQUE fattore
    reale fornirà sempre ALMENO questo tanto di olio. Regola generale
    (decisioni-notte.md, 6 novembre): ogni condizione necessaria del
    Livello A va ricavata dai limiti che il Livello B può davvero
    raggiungere su tutto l'intervallo, mai da un valore proporzionale.
    """
    proporzionale = sum((F(str(i['grams'])) for i in r.oli), F(0))
    if proporzionale == 0:
        return F(0)
    return min(F(R.OLIO_MINIMO_G), proporzionale * lo)


def _nutrienti_oli(catalogo, r):
    from ..catalogo import CAMPI
    tot = {k: F(0) for k in CAMPI}
    for i in r.oli:
        f = catalogo.foods[i['food_id']]
        for k, campo in CAMPI.items():
            tot[k] += F(str(i['grams'])) * F(str(f[campo])) / 100
    return tot


def _pane_grammi(catalogo, r):
    return sum((F(str(i['grams'])) for i in r.ingredienti if catalogo.classificazione[i['food_id']]['gruppo'] == 'pane'), F(0))


PASSO_INFORMATO = F(1, 4)  # BLOCCO R3 PARTE4: passo del fattore a grana grossa nel Livello A, 0,25.


class LivelloA:
    def __init__(self, catalogo, kcal, profilo, seme, protein_g_min=None, olio_a_livelli=False, informato=False, giorni=None, restrizioni=None, elastica=False, ancora_precomposta=False, quote_minime_morbide=False):
        """BLOCCO R5: giorni=None costruisce la settimana intera (comportamento
        di sempre, invariato). Una lista esplicita di un solo giorno (es. [3])
        costruisce SOLO il Livello A-giorno per quel giorno: nessun vincolo
        che lega giorni diversi (completi_max, ripetizioni, quote, varietà
        settimanale, condizioni necessarie di settimana - vedi notte.md,
        BLOCCO R5 PARTE1 per l'elenco e la dimostrazione di esattezza),
        sostituiti da `restrizioni` (quanto già usato/disponibile dai giorni
        precedenti, già risolti in ordine) applicate come limiti residui.
        `restrizioni` (solo quando giorni ha un solo elemento; dizionario,
        chiavi assenti = nessuna restrizione):
          usi_principale, usi_spuntino, usi_varieta: {food_id/dish_id: int},
          quante volte già usato nei giorni precedenti.
          avanzo_disponibile: set(food_id) preparato nel giorno g-1 o g-2.
          completi_usati: int, quote_usate: {gruppo: int}.

        BLOCCO R6 PARTE3: elastica=True (solo settimana_intera - lo
        scheletro+giornate resta parcheggiato, non supportato qui) rende
        ELASTICI solo gli obiettivi nutrizionali (calorie giorno/settimana,
        proteine giorno, sale giorno/settimana, saturi settimana) e le
        quote proteiche settimanali (min e max): ognuno riceve una
        variabile di scarto >=0 (self.scarti[nome]) al posto del vincolo
        rigido, e l'obiettivo minimizza la somma pesata (R.PESO_ELASTICO,
        normalizzato sulla propria soglia - vedi regole.py). Rimangono
        RIGIDI (mai un vincolo diventa un + scarto): scelte dell'utente,
        struttura dei pasti, tetti di porzione, olio, pane, varietà e
        ripetizioni, tempo - invariati rispetto a elastica=False.

        BLOCCO R7 (riduzione4, "ancora precomposta", vedi notte.md e
        due_livelli/pasti.py): ancora_precomposta=True sostituisce, SOLO
        per pranzo/cena, la vecchia struttura primi_prot/primi_non/
        secondi/u/c/ss (_pasto()) con un'ANCORA (un primo proteico con
        base_amidacea, o un secondo qualunque) scelta esattamente una
        volta; i contorni (primo non proteico incluso) restano variabili
        per-piatto come sempre. Tutto il resto (verdura>=1, un solo
        amido, varietà/ripetizioni, avanzi, quote, olio, tempo, le
        condizioni necessarie) non cambia: sono già generiche su
        self.pasti[g,p] (ogni VoceA, ancora compresa, ci passa dentro
        esattamente come oggi) - nessuna formula duplicata.

        Aggiunge anche il filtro attrezzi (brief R7 punto1, mai presente
        nel motore due_livelli - solo nel livello AB più vecchio, ab.py):
        nessuna ricetta del catalogo ha 'attrezzi' popolato (verificato),
        quindi "nessun requisito dichiarato" vale "sempre ammesso" (vedi
        pasti.py per la stessa scelta, stessa motivazione).

        BLOCCO R12 (decisione di Matteo, 8novembre2026): quote_minime_
        morbide=True rende scarto>=0 (self.scarti_quota_min[gr_nome])
        SOLO il minimo delle quote proteiche (carne_bianca,pesce,uova,
        legumi) - indipendente da `elastica` (che qui resta sempre
        False nel motore base, governa un insieme diverso e più ampio
        di vincoli, BLOCCO R6). Il MASSIMO delle quote resta sempre
        rigido (self._scarto ordinario, mai elastico quando elastica=
        False) - invariato. Nessun termine di questi scarti entra
        nell'obiettivo qui: la priorità ("prima zero scarti sui minimi,
        poi le preferenze") si ottiene a DUE PASSI nel chiamante
        (ciclo.genera_quote_morbide), non con un coefficiente enorme
        nello stesso obiettivo - vedi quel modulo per il perché.
        """
        if elastica and giorni is not None:
            raise ValueError('elastica=True richiede settimana_intera (giorni=None): scheletro+giornate resta parcheggiato, BLOCCO R6.')
        from ..catalogo import CAMPI
        self.CAMPI = CAMPI
        self.elastica = elastica
        self.ancora_precomposta = ancora_precomposta
        self.quote_minime_morbide = quote_minime_morbide
        self.scarti = {}
        self.scarti_quota_min = {}
        self.catalogo = catalogo
        self.profilo = profilo
        self.kcal = F(str(kcal))
        self.seme = seme
        self.olio_a_livelli = olio_a_livelli
        self.informato = informato
        self.giorni = giorni if giorni is not None else list(range(1, R.GIORNI + 1))
        self.settimana_intera = giorni is None
        self.restrizioni = restrizioni or {}
        self.protein_target = F(str(protein_g_min)) if protein_g_min is not None else proteine_minime(profilo)
        self.m = cp_model.CpModel()
        self.voci = []
        self.pasti = {}
        self.modelli = {}
        self.objective = []
        self.cucina = set(profilo['giorni_cucina'])
        self.ammessi = catalogo.ammesse(profilo)
        if ancora_precomposta:
            attrezzi_posseduti = set(profilo.get('attrezzi', []))
            self.ammessi = [r for r in self.ammessi
                             if not isinstance(r.riga.get('attrezzi'), list) or set(r.riga['attrezzi']) <= attrezzi_posseduti]
        self.vietati = catalogo.vietati(profilo)
        self.gruppi_quote = {r.riga['id']: gruppo_proteico_quota(r, catalogo) for r in self.ammessi}
        self.quote_limiti, self.quote_consigliate, _, self.gruppi_non_graditi = assetto({**profilo, 'kcal': kcal})
        self.sgraditi = sgraditi(catalogo, profilo)
        self._cache_fattori = {}
        self._cache_nut = {}
        self._cache_nut_discreto = {}
        self._cache_olio_min = {}
        self.completi = []
        self.frequenze = {}
        import random
        self.rng = random.Random(seme)
        for g in self.giorni:
            self._pasto(g, 'colazione')
            self._pasto(g, 'pranzo')
            self._pasto(g, 'cena')
            self._pasto(g, 'spuntino_1')
            self._pasto(g, 'spuntino_2')
        if self.settimana_intera:
            self.m.add(sum(self.completi) <= R.COMPLETI_MAX)
        else:
            residuo = max(0, R.COMPLETI_MAX - self.restrizioni.get('completi_usati', 0))
            self.m.add(sum(self.completi) <= residuo)
        self._avanzi()
        self._vincoli_settimana()
        self._varieta()
        self._condizioni_necessarie()
        self._obiettivo()
        self.m.minimize(sum(self.objective))
        self.variabili = len(self.m.proto.variables)  # BLOCCO R4 PARTE3.
        self.vincoli = len(self.m.proto.constraints)

    def _info(self, r):
        rid = r.riga['id']
        if rid not in self._cache_fattori:
            self._cache_fattori[rid] = _fattori(self.catalogo, r)
        return self._cache_fattori[rid]

    def _olio_min(self, r):
        rid = r.riga['id']
        if rid not in self._cache_olio_min:
            lo, _ = self._info(r)
            self._cache_olio_min[rid] = floor(olio_minimo_raggiungibile(self.catalogo, r, lo))
        return self._cache_olio_min[rid]

    def _nut_bounds(self, r):
        rid = r.riga['id']
        if rid in self._cache_nut:
            return self._cache_nut[rid]
        lo, hi = self._info(r)
        oli = _nutrienti_oli(self.catalogo, r)
        nut_hi = {k: ceil(r.nutrienti_base[k] * hi) for k in self.CAMPI}
        nut_lo = {k: floor((r.nutrienti_base[k] - oli[k]) * lo) for k in self.CAMPI}
        pane_lo = floor(_pane_grammi(self.catalogo, r) * lo)
        self._cache_nut[rid] = (nut_hi, nut_lo, pane_lo)
        return self._cache_nut[rid]

    def _nut_discreto(self, r):
        """BLOCCO R3 PARTE4: coefficienti del fattore a passi grossi (scelta,
        step) per ogni campo, nei due proxy (hi: sovrastima con olio incluso,
        per i vincoli di minimo; lo: sottostima senza olio, per i vincoli di
        massimo) più l'errore di arrotondamento al passo da sommare come
        margine - sempre arrotondato per eccesso, qualunque sia il proxy,
        perché un margine deve essere sempre grande abbastanza, mai piccolo.
        """
        rid = r.riga['id']
        if rid in self._cache_nut_discreto:
            return self._cache_nut_discreto[rid]
        lo, _ = self._info(r)
        oli = _nutrienti_oli(self.catalogo, r)
        out = {}
        for k in self.CAMPI:
            base_hi = r.nutrienti_base[k]
            base_lo = r.nutrienti_base[k] - oli[k]
            out[k] = {
                'hi_costante': ceil(base_hi * lo), 'hi_passo': ceil(base_hi * PASSO_INFORMATO), 'hi_errore': ceil(base_hi * PASSO_INFORMATO / 2),
                'lo_costante': floor(base_lo * lo), 'lo_passo': floor(base_lo * PASSO_INFORMATO), 'lo_errore': ceil(base_lo * PASSO_INFORMATO / 2),
            }
        self._cache_nut_discreto[rid] = out
        return out

    def _aggiungi(self, g, pasto, r):
        m = self.m
        lo, hi = self._info(r)
        s = m.new_bool_var(f's_{g}_{pasto}_{r.riga["id"]}')
        if hi < R.PORZIONE_MIN:
            m.add(s == 0)
        nut_hi, nut_lo, pane_lo = self._nut_bounds(r)
        olio_livelli = None
        if self.olio_a_livelli:
            livelli = _livelli_olio(self.catalogo, r)
            if livelli is not None:
                ridotto, normale = livelli
                if ridotto == normale:
                    olio_livelli = (ridotto, normale, None)
                else:
                    extra = m.new_bool_var(f'olio_normale_{g}_{pasto}_{r.riga["id"]}')
                    m.add(extra <= s)
                    olio_livelli = (ridotto, normale, extra)
        step = None
        if self.informato:
            k_max = int((hi - lo) / PASSO_INFORMATO)  # troncato: lo+k_max*passo<=hi sempre.
            step = m.new_int_var(0, max(0, k_max), f'step_{g}_{pasto}_{r.riga["id"]}')
            m.add(step <= k_max * s)
        v = VoceA(g, pasto, r, s, lo, hi, nut_hi, nut_lo, pane_lo, olio_livelli, step)
        self.voci.append(v)
        self.objective.append(-self.rng.random() * R.PESO_CASUALE * s)
        return v

    def _olio_termine(self, v):
        """Contributo d'olio di una voce alla somma di un pasto/giorno:
        esatto con la variante a livelli, necessario (_olio_min) altrimenti.
        """
        if self.olio_a_livelli:
            if v.olio_livelli is None:
                return []
            ridotto, normale, extra = v.olio_livelli
            return [(v.scelta, ridotto)] + ([(extra, normale - ridotto)] if extra is not None else [])
        return [(v.scelta, self._olio_min(v.ricetta))]

    def _pasto(self, g, pasto):
        m = self.m
        tipo = 'spuntino' if pasto.startswith('spuntino') else pasto
        main = tipo in ('pranzo', 'cena')
        u = m.new_bool_var(f'unico_{g}_{pasto}') if main else None
        c = m.new_bool_var(f'completo_{g}_{pasto}') if main else None
        ss = m.new_bool_var(f'secondo_contorno_{g}_{pasto}') if main else None
        if main:
            m.add(u + c + ss == 1)
            self.completi.append(c)
            self.modelli[g, pasto] = {'unico': u, 'completo': c, 'secondo_contorno': ss}
        budget = minuti_pasto(tipo, g, self.profilo)
        vv = []
        for r in self.ammessi:
            d = r.riga
            slot = d['meal_slot']
            ruoli = set(d.get('ruoli_coperti') or [])
            if main:
                if slot not in ('primo', 'secondo', 'contorno'):
                    continue
                if slot == 'secondo' and 'proteina_principale' not in ruoli:
                    continue
                if slot == 'primo' and 'proteina_principale' in ruoli and 'base_amidacea' not in ruoli:
                    continue
                if slot == 'contorno' and r.gruppo_contorno is None:
                    continue
            elif slot != tipo:
                continue
            if tipo == 'colazione' and any(self.catalogo.classificazione[i['food_id']]['gruppo'] == 'pane' and i['grams'] > 0 for i in r.ingredienti):
                continue
            if tipo == 'pranzo' and pranzo_fuori_il(self.profilo, g) and d.get('trasportabile') is not True:
                continue
            if (0 if r.pronto else d['prep_min']) > budget:
                continue
            vv.append(self._aggiungi(g, pasto, r))
        self.pasti[g, pasto] = vv
        # Olio per pasto: esatto con la variante a livelli fissi (PARTE3),
        # altrimenti il minimo raggiungibile dai limiti veri del Livello B
        # (olio_minimo_raggiungibile) - vedi nota in _fattori().
        m.add(lin([t for v in vv for t in self._olio_termine(v)]) <= R.OLIO_PASTO)
        if not main:
            if tipo == 'colazione':
                m.add(sum(v.scelta for v in vv) == 1)
            else:
                m.add(sum(v.scelta for v in vv) <= 1)
        else:
            primi = [v for v in vv if v.ricetta.riga['meal_slot'] == 'primo']
            secondi = [v for v in vv if v.ricetta.riga['meal_slot'] == 'secondo']
            primi_prot = [v for v in primi if 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or [])]
            primi_non = [v for v in primi if 'proteina_principale' not in (v.ricetta.riga.get('ruoli_coperti') or [])]
            m.add(sum(v.scelta for v in primi_non) <= 1)
            m.add(sum(v.scelta for v in primi_non) == c)
            if self.ancora_precomposta:
                # BLOCCO R7: un'ancora (primo proteico CON base_amidacea,
                # o un secondo qualunque) scelta esattamente una volta -
                # sostituisce primi_prot<=u/secondi+primi_prot==1/
                # prote_amido. Verdura>=1, amido<=1 (sotto e in
                # _vincoli_settimana) restano generici su self.pasti[g,p]
                # e valgono identici sull'ancora, nessuna duplicazione.
                primi_prot_amido = [v for v in primi_prot if 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or [])]
                secondi_amido = [v for v in secondi if 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or [])]
                for v in primi_prot:
                    if v not in primi_prot_amido:
                        m.add(v.scelta == 0)  # inutilizzabile come ancora (vedi pasti.py, genera_ancore).
                ancora = primi_prot_amido + secondi
                m.add(sum(v.scelta for v in ancora) == 1)
                # "u" (piatto unico) vale anche con un SECONDO amidaceo
                # come ancora (metadati.py/modello(): un principale solo,
                # proteina_principale+base_amidacea insieme, qualunque
                # slot) - non solo un primo.
                m.add(sum(v.scelta for v in primi_prot_amido) + sum(v.scelta for v in secondi_amido) == u)
            else:
                m.add(sum(v.scelta for v in primi_prot) <= u)
                m.add(sum(v.scelta for v in secondi) + sum(v.scelta for v in primi_prot) == 1)
                prote_amido = [v for v in primi_prot + secondi if 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or [])]
                m.add(sum(v.scelta for v in prote_amido) >= u)
                m.add(sum(v.scelta for v in prote_amido) <= u + c)
            for categoria in ('verdura', 'base', 'pane'):
                sc = [v.scelta for v in vv if v.ricetta.riga['meal_slot'] == 'contorno' and v.ricetta.gruppo_contorno == categoria]
                m.add(sum(sc) <= 1)
                if categoria == 'base':
                    m.add(sum(sc) <= ss)
            m.add(sum(v.scelta for v in vv if 'verdura' in (v.ricetta.riga.get('ruoli_coperti') or [])) >= 1)
            m.add(sum(v.scelta for v in vv if 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or [])) >= c)
        m.add(sum((0 if v.ricetta.pronto else v.ricetta.riga['prep_min']) * v.scelta for v in vv) <= budget)

    def _avanzi(self):
        m = self.m
        if self.settimana_intera:
            preparazioni = {}
            for v in self.voci:
                if v.giorno in self.cucina:
                    preparazioni.setdefault((v.giorno, v.ricetta.riga['id']), []).append(v.scelta)
            for v in self.voci:
                if v.giorno in self.cucina or v.ricetta.pronto:
                    continue
                prima = [s for g in range(max(1, v.giorno - R.AVANZO_GIORNI), v.giorno) if g in self.cucina for s in preparazioni.get((g, v.ricetta.riga['id']), [])]
                m.add(v.scelta <= sum(prima))
        else:
            # BLOCCO R5: il giorno g-1/g-2 è già stato risolto; la
            # disponibilità è un dato in ingresso (restrizioni), non più un
            # vincolo fra variabili dello stesso modello.
            disponibile = self.restrizioni.get('avanzo_disponibile', set())
            for v in self.voci:
                if v.giorno in self.cucina or v.ricetta.pronto:
                    continue
                if v.ricetta.riga['id'] not in disponibile:
                    m.add(v.scelta == 0)

    def _vincoli_settimana(self):
        m = self.m
        classi = self.catalogo.classificazione
        principali = defaultdict(list)
        spuntini = defaultdict(list)
        contati = {}
        ingredienti = defaultdict(list)
        esclusi = set(R.INGREDIENTE_FOOD_ESCLUSI)
        for (g, p), vv in self.pasti.items():
            main = p in ('pranzo', 'cena')
            amidacei = []
            u = self.modelli[g, p]['unico'] if main else None
            for v in vv:
                r = v.ricetta
                d = r.riga
                fid = d['id']
                gr = {classi[i['food_id']]['gruppo'] for i in r.ingredienti}
                avanzo = g not in self.cucina and not r.pronto
                if p.startswith('spuntino'):
                    spuntini[fid].append(v.scelta)
                principale = d['meal_slot'] in ('primo', 'secondo')
                conta = None
                if principale:
                    conta = v.scelta
                elif main:
                    conta = m.new_bool_var(f'principale_{g}_{p}_{fid}')
                    m.add(conta <= v.scelta); m.add(conta <= u); m.add(conta >= v.scelta + u - 1)
                if conta is not None:
                    contati[v.scelta.index] = conta
                    if not avanzo:
                        principali[fid].append(conta)
                if main:
                    amido = 'base_amidacea' in (d.get('ruoli_coperti') or []) or bool(gr.intersection(R.GRUPPI_PANE))
                    if amido:
                        amidacei.append(v.scelta)
                        if p == 'cena' and (d['meal_slot'] == 'contorno' or gr.intersection(R.GRUPPI_PANE)):
                            if not gr.intersection(R.GRUPPI_PANE + R.GRUPPI_PATATE) or gr.intersection(R.ALTRI_GRUPPI_AMIDACEI):
                                m.add(v.scelta == 0)
                presenti = {i['food_id'] for i in r.ingredienti if i['food_id'] not in esclusi and classi[i['food_id']]['gruppo'] not in R.INGREDIENTE_GRUPPI_ESCLUSI}
                for food in presenti:
                    ingredienti[g, food].append(v.scelta)
            if main:
                m.add(sum(amidacei) <= R.AMIDO_PORTATE_MAX)
                for gr_nome in R.QUOTE:
                    scelte = [v.scelta for v in vv if v.ricetta.riga['meal_slot'] in ('primo', 'secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []) and self.gruppi_quote[v.ricetta.riga['id']] == gr_nome]
                    usa = m.new_bool_var(f'quota_{g}_{p}_{gr_nome}')
                    if scelte:
                        m.add(usa == sum(scelte))
                    else:
                        m.add(usa == 0)
                    self.frequenze.setdefault(gr_nome, []).append(usa)
        for ss in ingredienti.values():
            m.add(sum(ss) <= R.INGREDIENTE_PORTATE_MAX)  # chiave (g,food): già di un solo giorno, invariato.
        self._principali_conta = principali  # BLOCCO R5: serve dopo il solve per i metadati del candidato.
        self._contati = contati
        if self.settimana_intera:
            for ss in principali.values():
                m.add(sum(ss) <= R.RIPETIZIONI_PRINCIPALI)
            for ss in spuntini.values():
                m.add(sum(ss) <= R.RIPETIZIONI_SPUNTINI)
            precedenti = defaultdict(list)
            for z in self.voci:
                if z.scelta.index in contati and (z.giorno in self.cucina or z.ricetta.pronto):
                    precedenti[z.ricetta.riga['id']].append(z)
            for v in self.voci:
                if v.giorno in self.cucina or v.ricetta.pronto or v.scelta.index not in contati:
                    continue
                prima = [contati[z.scelta.index] for z in precedenti[v.ricetta.riga['id']] if z.giorno < v.giorno]
                m.add(contati[v.scelta.index] <= sum(prima))
            for gr_nome, (lo, hi) in self.quote_limiti.items():
                s_lo = self._scarto_quota_min(gr_nome, lo)
                m.add(sum(self.frequenze[gr_nome]) + s_lo >= lo)
                if hi is not None:
                    s_hi = self._scarto(f'quota_max_{gr_nome}', 'quote_proteiche', max(1, hi))
                    m.add(sum(self.frequenze[gr_nome]) <= hi + s_hi)
        else:
            # BLOCCO R5: limiti RESIDUI rispetto a quanto già usato nei
            # giorni precedenti (già risolti, in ordine) - vedi notte.md,
            # PARTE1, punto3 della tabella di esattezza.
            usi_principale = self.restrizioni.get('usi_principale', {})
            usi_spuntino = self.restrizioni.get('usi_spuntino', {})
            avanzo_disponibile = self.restrizioni.get('avanzo_disponibile', set())
            quote_usate = self.restrizioni.get('quote_usate', {})
            for fid, ss in principali.items():
                residuo = max(0, R.RIPETIZIONI_PRINCIPALI - usi_principale.get(fid, 0))
                m.add(sum(ss) <= residuo)
            for fid, ss in spuntini.items():
                residuo = max(0, R.RIPETIZIONI_SPUNTINI - usi_spuntino.get(fid, 0))
                m.add(sum(ss) <= residuo)
            # Catena "contati" semplificata in modalità giorno: un "conta"
            # fuori cucina richiede la disponibilità come avanzo (stessa
            # fonte di _avanzi) - coerente con RIPETIZIONI_PRINCIPALI=1 (al
            # più una preparazione vera esiste in tutta la settimana).
            for v in self.voci:
                if v.giorno in self.cucina or v.ricetta.pronto or v.scelta.index not in contati:
                    continue
                if v.ricetta.riga['id'] not in avanzo_disponibile:
                    m.add(contati[v.scelta.index] == 0)
            for gr_nome in R.QUOTE:
                hi = self.quote_limiti[gr_nome][1]
                if hi is not None:
                    residuo = max(0, hi - quote_usate.get(gr_nome, 0))
                    m.add(sum(self.frequenze.get(gr_nome, [])) <= residuo)
                # Il minimo (lo) non si verifica un giorno alla volta: serve
                # vedere tutti e 7 i giorni insieme, resta al coordinatore.

    def _varieta(self):
        m = self.m
        settimana = defaultdict(list)
        giorni = defaultdict(list)
        esclusi = set(R.PANE_SEMPLICE_ESCLUSO)
        for v in self.voci:
            rid = v.ricetta.riga['id']
            if rid in esclusi:
                continue
            giorni[v.giorno, rid].append(v.scelta)
            if v.giorno in self.cucina or v.ricetta.pronto:
                settimana[rid].append(v.scelta)
        for vv in giorni.values():
            m.add(sum(vv) <= R.VARIETA_GIORNALIERA)
        self._settimana_varieta = settimana  # BLOCCO R5: serve dopo il solve per i metadati del candidato.
        if self.settimana_intera:
            for vv in settimana.values():
                m.add(sum(vv) <= R.VARIETA_SETTIMANALE)
        else:
            usi_varieta = self.restrizioni.get('usi_varieta', {})
            for rid, vv in settimana.items():
                residuo = max(0, R.VARIETA_SETTIMANALE - usi_varieta.get(rid, 0))
                m.add(sum(vv) <= residuo)

    def _termini(self, v, k, proxy):
        """(costante,passo) per il campo k di una voce, proxy 'hi' (con
        errore d'arrotondamento incluso, sovrastima - per i vincoli di
        minimo) o 'lo' (errore sottratto, sottostima - per i vincoli di
        massimo). Senza "informato": il vecchio (lo,hi) piatto, nessun passo.
        """
        if not self.informato:
            valore = v.nut_hi[k] if proxy == 'hi' else v.nut_lo[k]
            return [(v.scelta, valore)]
        d = self._nut_discreto(v.ricetta)[k]
        if proxy == 'hi':
            return [(v.scelta, d['hi_costante'] + d['hi_errore']), (v.step, d['hi_passo'])]
        return [(v.scelta, d['lo_costante'] - d['lo_errore']), (v.step, d['lo_passo'])]

    def _scarto(self, nome, gruppo_peso, soglia):
        """BLOCCO R6 PARTE3: variabile di scarto >=0 per il vincolo `nome`
        (vedi __init__). Senza elastica: IntVar fissata a0, il vincolo resta
        rigido (nessun cambiamento di comportamento rispetto a prima di
        questo blocco). Con elastica: registrata in self.scarti (per
        leggere dopo il solve quale regola ha lo scarto più grande) e
        aggiunta all'obiettivo con R.PESO_ELASTICO[gruppo_peso], diviso per
        `soglia` (lo stesso vincolo in unità diverse - grammi di sale,
        kcal, conteggio di quota - pesa in proporzione a quanto vale
        rispetto al proprio limite, non al valore assoluto)."""
        if not self.elastica:
            return self.m.new_int_var(0, 0, 'zero_' + nome)
        v = self.m.new_int_var(0, 10 ** 7, 'scarto_' + nome)
        self.scarti[nome] = v
        # Coefficiente FLOAT, come il resto di self.objective (PESI_PREFERENZE
        # e PESO_CASUALE sono già float): l'obiettivo è già "a virgola
        # mobile" per via del termine casuale, lo stesso regime numerico
        # vale qui, solo con un intervallo più ampio.
        peso = R.PESO_ELASTICO[gruppo_peso] * R.ELASTICA_SCALA / float(soglia)
        self.objective.append(peso * v)
        return v

    def _scarto_quota_min(self, gr_nome, lo):
        """BLOCCO R12: variabile di scarto>=0 per il MINIMO di una quota
        proteica (carne_bianca,pesce,uova,legumi) - indipendente da
        `elastica` (governa un insieme diverso, BLOCCO R6), governata
        da `self.quote_minime_morbide`. Senza: IntVar fissata a0 (il
        vincolo resta rigido, comportamento di R9/R10/R11 invariato).
        Con: una IntVar libera (0..lo, mai più di quanto manchi tutto),
        registrata in self.scarti_quota_min - NESSUN termine qui
        nell'obiettivo (la priorità si impone a due passi nel
        chiamante, non con un peso)."""
        if not self.quote_minime_morbide:
            return self.m.new_int_var(0, 0, 'zero_quota_min_' + gr_nome)
        v = self.m.new_int_var(0, lo, 'scarto_quota_min_' + gr_nome)
        self.scarti_quota_min[gr_nome] = v
        return v

    def _condizioni_necessarie(self):
        """Vincoli lineari sui nutrienti, mai più stretti del vero (brief
        blocco-R.md). "Informato" (BLOCCO R3 PARTE4): il fattore di ogni
        piatto scelto è una variabile intera a passi di PASSO_INFORMATO
        dentro [lo,hi], non i due estremi piatti; ogni limite è allargato
        dell'errore massimo che l'arrotondamento al passo può introdurre,
        così resta una condizione necessaria valida per il fattore
        continuo vero del Livello B (dimostrazione in decisioni-notte.md).
        """
        m = self.m
        kcal_hi_sett, kcal_lo_sett, sale_lo_sett, sat_lo_sett = [], [], [], []
        self._termini_giorno = {}  # BLOCCO R5: (kcal_hi,kcal_lo,sale_lo,sat_lo) per giorno, per i metadati del candidato.
        for g in self.giorni:
            vs = [v for v in self.voci if v.giorno == g]
            kcal_hi = [t for v in vs for t in self._termini(v, 'kcal', 'hi')]
            kcal_lo = [t for v in vs for t in self._termini(v, 'kcal', 'lo')]
            prot_hi = [t for v in vs for t in self._termini(v, 'proteine_g', 'hi')]
            sale_lo = [t for v in vs for t in self._termini(v, 'sale_g', 'lo')]
            sat_lo = [t for v in vs for t in self._termini(v, 'saturi_g', 'lo')]
            pane_lo = [(v.scelta, floor(v.pane_lo)) for v in vs]
            olio_min_giorno = [t for v in vs for t in self._olio_termine(v)]
            s_kcal_min_g = self._scarto(f'calorie_min_giorno_{g}', 'calorie', self.kcal)
            s_kcal_max_g = self._scarto(f'calorie_max_giorno_{g}', 'calorie', self.kcal)
            s_prot_g = self._scarto(f'proteine_giorno_{g}', 'proteine_minime', max(F(1), self.protein_target))
            s_sale_g = self._scarto(f'sale_giorno_{g}', 'sale', R.SALE_GIORNO)
            m.add(lin(kcal_hi) + s_kcal_min_g >= ceil(self.kcal * (1 - R.TOLLERANZA_GIORNO)))
            m.add(lin(kcal_lo) <= floor(self.kcal * (1 + R.TOLLERANZA_GIORNO)) + s_kcal_max_g)
            m.add(lin(prot_hi) + s_prot_g >= ceil(self.protein_target))
            m.add(lin(sale_lo) <= floor(R.SALE_GIORNO) + s_sale_g)
            # Nessun tetto giornaliero sui saturi: la regola decisa (BLOCCO
            # R3, 6 novembre 2026) è solo sulla media settimanale, sotto.
            # Pane e olio: RIGIDI anche con elastica=True (brief PARTE3,
            # punto6 - restano fra i vincoli che l'utente/le fonti fissano).
            m.add(lin(pane_lo) <= R.PANE_GIORNO)
            m.add(lin(olio_min_giorno) <= R.OLIO_GIORNO)
            self._termini_giorno[g] = (kcal_hi, kcal_lo, sale_lo, sat_lo)
            kcal_hi_sett.extend(kcal_hi); kcal_lo_sett.extend(kcal_lo); sale_lo_sett.extend(sale_lo); sat_lo_sett.extend(sat_lo)
        if self.settimana_intera:
            s_kcal_min_w = self._scarto('calorie_min_settimana', 'calorie', self.kcal * R.GIORNI)
            s_kcal_max_w = self._scarto('calorie_max_settimana', 'calorie', self.kcal * R.GIORNI)
            s_sale_w = self._scarto('sale_settimana', 'sale', R.SALE_MEDIA * R.GIORNI)
            num, den = R.SATURI_MEDIA.numerator, R.SATURI_MEDIA.denominator
            s_sat_w = self._scarto('saturi_settimana', 'saturi', num * self.kcal * R.GIORNI / den)
            m.add(lin(kcal_hi_sett) + s_kcal_min_w >= ceil(self.kcal * (1 - R.TOLLERANZA_MEDIA) * R.GIORNI))
            m.add(lin(kcal_lo_sett) <= floor(self.kcal * (1 + R.TOLLERANZA_MEDIA) * R.GIORNI) + s_kcal_max_w)
            m.add(lin(sale_lo_sett) <= floor(R.SALE_MEDIA * R.GIORNI) + s_sale_w)
            m.add(9 * den * lin(sat_lo_sett) <= num * lin(kcal_hi_sett) + s_sat_w)
        # In modalità giorno: le 3 condizioni di media settimanale non si
        # verificano qui (richiedono tutti e 7 i giorni insieme) - restano
        # al coordinatore, sommando self._termini_giorno di ogni candidato
        # già risolto (stesse formule, nessuna approssimazione nuova).

    def _obiettivo(self):
        """Preferenze booleane del blocco 3 (obiettivo.py): non graditi, voto
        salute, quote consigliate, alternanza dei modelli. L'obiettivo
        proteico/fibra, continuo, resta nel Livello B.

        BLOCCO R6 PARTE3: con elastica=True, SALTATE - l'obiettivo diventa
        SOLO la somma pesata degli scarti (brief, punto6: "l'obiettivo del
        Livello A è minimizzare la somma pesata degli scarti", non quella
        somma PIÙ queste preferenze). Non per pigrizia: il tentativo di farle
        coesistere (preferenze a1e12 insieme a scarti pesati per dominarle)
        ha prodotto coefficienti sopra 1e20, il tetto rigido di CP-SAT
        (mip_max_valid_magnitude) - MODEL_INVALID su tutti i7 piani veri del
        test permanente, scritto e trovato subito (vedi notte.md, BLOCCO R6
        PARTE3). Scartare le preferenze invece di inseguire una scala che le
        faccia coesistere è la scelta più semplice che risolve: una volta
        raggiunto scarto=0 un piano è "promosso" comunque dal verificatore
        esatto, quali piatti specifici lo compongano fra i tanti a scarto=0
        non cambia l'esito - non serve un'ulteriore priorità qui.
        """
        if self.elastica:
            return
        P = R.PESI_PREFERENZE
        for v in self.voci:
            if any(i['food_id'] in self.sgraditi for i in v.ricetta.ingredienti) or self.gruppi_quote[v.ricetta.riga['id']] in self.gruppi_non_graditi:
                self.objective.append(P['non_graditi'] * v.scelta)
            self.objective.append(-P['salute'] * float(v.ricetta.riga['health_score']) * v.scelta)
        for gr_nome, cons in self.quote_consigliate.items():
            d = self.m.new_int_var(0, 28 + round(2 * cons), f'quota_obiettivo_{gr_nome}')
            self.m.add_abs_equality(d, 2 * sum(self.frequenze[gr_nome]) - round(2 * cons))
            self.objective.append((P['quote'] / 2) * d)
        for c in self.completi:
            self.objective.append(P['modelli'] * c)
        if self.settimana_intera:
            # Preferenza (non un vincolo): alternanza dei modelli fra un
            # giorno e il successivo. In modalità giorno il giorno g-1 non
            # fa parte di questo modello - nessuna perdita di correttezza
            # (è solo un termine morbido dell'obiettivo), solo non replicata.
            for g in range(2, R.GIORNI + 1):
                for p in ('pranzo', 'cena'):
                    for kind in ('unico', 'completo', 'secondo_contorno'):
                        z = self.m.new_bool_var(f'rip_modello_{g}_{p}_{kind}')
                        a = self.modelli[g - 1, p][kind]
                        b = self.modelli[g, p][kind]
                        self.m.add_min_equality(z, [a, b])
                        self.objective.append(P['modelli'] * z)

    def scarti_valori(self, solver):
        """BLOCCO R6 PARTE3: dopo risolvi() con elastica=True, {nome:valore}
        per ogni scarto >0 (vincolo non soddisfatto rigidamente), più
        grande per primo - per riportare "quale regola resta scoperta e di
        quanto" (brief, PARTE3 punto7). Dizionario vuoto se non elastica o
        se tutti gli scarti sono a0 (il piano è ammissibile anche rigido)."""
        valori = {nome: solver.value(v) for nome, v in self.scarti.items()}
        return dict(sorted(((n, v) for n, v in valori.items() if v > 0), key=lambda x: -x[1]))

    def imposta_suggerimento(self, solver):
        """BLOCCO R4 PARTE4 punto (c): punto di partenza per il prossimo
        solve dallo stesso tentativo precedente (stesso profilo, un taglio
        in più) - il taglio cambia solo il nucleo appena escluso, il resto
        della settimana trovata resta un punto di partenza ragionevole, più
        vicino a una soluzione vera di una ricerca da zero. self.m è lo
        stesso modello riusato fra i tentativi (i tagli si accumulano),
        quindi i suggerimenti vanno svuotati a ogni chiamata (un nuovo
        taglio non deve duplicare gli indici del punto precedente, come in
        ab.py/risolvi_ab).
        """
        self.m.clear_hints()
        for v in self.voci:
            self.m.add_hint(v.scelta, int(solver.boolean_value(v.scelta)))
            if v.step is not None:
                self.m.add_hint(v.step, solver.value(v.step))
            if v.olio_livelli is not None and v.olio_livelli[2] is not None:
                self.m.add_hint(v.olio_livelli[2], int(solver.boolean_value(v.olio_livelli[2])))
        for mm in self.modelli.values():
            for k in ('unico', 'completo', 'secondo_contorno'):
                self.m.add_hint(mm[k], int(solver.boolean_value(mm[k])))

    def _valore(self, termini, solver):
        return sum(coef * solver.value(var) for var, coef in termini)

    def metadati_candidato(self, solver):
        """BLOCCO R5: dopo risolvi() in modalità giorno (self.giorni ha un
        solo elemento), i metadati che il coordinatore (scheletro.py) usa
        per verificare i vincoli di settimana su questo candidato - nessuna
        formula nuova, le stesse già usate per costruire il modello (vedi
        notte.md, BLOCCO R5 PARTE1).
        """
        assert not self.settimana_intera and len(self.giorni) == 1
        g = self.giorni[0]
        principale_usato = {fid for fid, ss in self._principali_conta.items() if any(solver.value(v) for v in ss)}
        spuntino_usato = Counter()
        for v in self.voci:
            if v.pasto.startswith('spuntino') and solver.value(v.scelta):
                spuntino_usato[v.ricetta.riga['id']] += 1
        varieta_usato = {rid: n for rid, vv in self._settimana_varieta.items() if (n := sum(solver.value(v) for v in vv))}
        quote_usate = {gr: n for gr, vv in self.frequenze.items() if (n := sum(solver.value(v) for v in vv))}
        completo = any(solver.value(c) for c in self.completi)
        kcal_hi, kcal_lo, sale_lo, sat_lo = self._termini_giorno[g]
        return {
            'giorno': g,
            'completo': completo,
            'principale_usato': principale_usato,
            'spuntino_usato': dict(spuntino_usato),
            'varieta_usato': varieta_usato,
            'quote_usate': quote_usate,
            'avanzo_preparato': principale_usato if g in self.cucina else set(),
            'kcal_hi': self._valore(kcal_hi, solver), 'kcal_lo': self._valore(kcal_lo, solver),
            'sale_lo': self._valore(sale_lo, solver), 'sat_lo': self._valore(sat_lo, solver),
        }

    def aggiungi_taglio(self, scelte_vietate):
        """Un taglio valido: esclude la combinazione esatta di scelte (vere)
        passata come lista di variabili booleane scelte=1 nella soluzione da
        escludere. Mai più stretto del vero: esclude solo quella combinazione
        precisa, non un sovrainsieme di piani diversi.
        """
        self.m.add(sum(scelte_vietate) <= len(scelte_vietate) - 1)

    def aggiungi_taglio_copertura(self, giorno, voci_scelte):
        """BLOCCO R9 PARTE1: taglio di copertura, valido SOLO per cause di
        MINIMO (kcal_min, proteine - mai per TETTI o cause MISTE/non
        diagnosticate, vedi livello_b.py/prepara_taglio e decisioni-
        notte.md). `voci_scelte` è l'insieme S proposto per `giorno` (le
        VoceA scelte quel giorno nel tentativo appena fallito): un minimo
        non soddisfatto da S non può mai essere risolto togliendo piatti
        (un filtro per rimozione degenera, BLOCCO R8 PUNTO4) - qui invece
        si impone che ALMENO UN piatto scelto quel giorno sia fuori da S,
        senza decidere quale: in quel giorno deve cambiare qualcosa, ma
        quale piatto aggiungere/sostituire resta alla ricerca successiva.
        Mai più stretto del vero: non esclude S stesso né nessun piatto
        specifico, solo "S intero, senza nessuna variazione" come esito.
        """
        ids_scelte = {id(v) for v in voci_scelte}
        fuori = [v.scelta for v in self.voci if v.giorno == giorno and id(v) not in ids_scelte]
        self.m.add(sum(fuori) >= 1)

    def risolvi(self, deadline_s=20.0, num_workers=None, tolleranza_ottimo=None, instrumenta=False, ferma_su_scarto_zero=False):
        """BLOCCO R4 PARTE3/4: num_workers (None = R.WORKERS_RICERCA_PRINCIPALE,
        misura (b)); tolleranza_ottimo (None = stop_after_first_solution come
        oggi; altrimenti relative_gap_limit, misura (a)); instrumenta=True
        registra in self.soluzioni_informazioni = [(tempo_wall_s, tempo_deterministico_s, valore_obiettivo), ...]
        una riga per ogni soluzione trovata (callback), per rispondere a
        "quanto tempo va a trovare la prima soluzione contro a migliorarla".

        BLOCCO R6 PARTE3: ferma_su_scarto_zero=True (solo con elastica=True)
        ferma la ricerca appena una soluzione ha la somma degli scarti=0,
        invece di continuare a provarne l'ottimalità (stessa ragione del
        commento sopra su stop_after_first_solution, qui applicata a "la
        prima soluzione rigidamente ammissibile basta" invece che "la
        prima soluzione qualunque basta" - con tolleranza_ottimo=None la
        ricerca si fermerebbe alla primissima soluzione, spesso con scarto
        >0; senza fermata, proverebbe l'ottimo fino alla scadenza anche
        dopo aver già trovato scarto=0).
        """
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = num_workers if num_workers is not None else R.WORKERS_RICERCA_PRINCIPALE
        solver.parameters.random_seed = self.seme % 2147483648
        solver.parameters.interleave_search = True
        solver.parameters.share_binary_clauses = False
        solver.parameters.max_time_in_seconds = deadline_s
        solver.parameters.log_to_stdout = False
        # Come ab.py (risolvi_ab): la prima soluzione ammissibile basta, le
        # preferenze dell'obiettivo sono priorità morbide da guidare la
        # ricerca, non un optimum da dimostrare. Senza questo, il solver
        # spende l'intero budget a provare l'ottimalità anche quando una
        # buona soluzione è già trovata in pochi secondi (misurato: BLOCCO
        # R2, PARTE1 — un profilo che restava FEASIBLE per 59s su 60).
        if tolleranza_ottimo is None:
            solver.parameters.stop_after_first_solution = True
        else:
            solver.parameters.relative_gap_limit = tolleranza_ottimo
        callback = None
        if instrumenta or ferma_su_scarto_zero:
            import time as _time
            scarti_vars = list(self.scarti.values())

            class _Callback(cp_model.CpSolverSolutionCallback):
                def __init__(self):
                    super().__init__()
                    self.righe = []
                    self._t0 = _time.monotonic()

                def on_solution_callback(self):
                    if instrumenta:
                        self.righe.append((_time.monotonic() - self._t0, self.WallTime(), self.ObjectiveValue()))
                    if ferma_su_scarto_zero and all(self.value(v) == 0 for v in scarti_vars):
                        self.stop_search()

            callback = _Callback()
        status = solver.solve(self.m, callback) if callback is not None else solver.solve(self.m)
        if instrumenta:
            self.soluzioni_informazioni = callback.righe
        if status == cp_model.MODEL_INVALID:
            raise ValueError('Livello A MODEL_INVALID: ' + solver.solution_info())
        if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL, cp_model.INFEASIBLE):
            return None, status, solver
        if status == cp_model.INFEASIBLE:
            return None, status, solver
        scelti = [v for v in self.voci if solver.boolean_value(v.scelta)]
        return scelti, status, solver
