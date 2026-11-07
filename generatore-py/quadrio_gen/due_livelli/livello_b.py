"""BLOCCO R, Livello B: grammi dei piatti già scelti dal Livello A.

Programmazione lineare continua (GLOP). Riceve una selezione FISSA di piatti
(con il modello unico/completo/secondo_contorno già deciso dal Livello A) e
decide solo il fattore di porzione di ciascun piatto e l'olio reale di ogni
ricetta che ne contiene. Il risultato viene arrotondato ai grammi interi e
va riverificato con il verificatore esatto esistente (formato.piano), come
richiesto dal brief.

Nota di semplificazione rispetto al modello misto originale (modello.py): lì
il fattore pasta_riso e l'inviluppo "nonhi/z" esistevano perché il modello
non sapeva ancora se il pasto sarebbe stato "unico" quando decideva i
grammi. Qui il Livello A ha già deciso unico/completo/secondo_contorno, cosa
che elimina quell'inviluppo: il tetto pasta_riso si legge direttamente dal
modello risolto. Il codice è più semplice, non per caso (brief, R5).

olio_minimo (criteri.js) richiede sum(olio) >= min(OLIO_MINIMO_G,
proporzionale*fattore): un min() di una costante e una lineare, non
esprimibile come singolo vincolo lineare in generale (LP non ha un
primitivo min-equality come CP-SAT). Lo risolviamo caso per caso usando la
soglia nota fattore* = OLIO_MINIMO_G/proporzionale, costante per ricetta:
se tutto l'intervallo [lo,hi] di quel piatto sta sopra la soglia, basta il
minimo costante; se sta tutto sotto, l'olio è fissato esattamente alla
proporzione (nessuna riduzione possibile); nel caso misto (soglia dentro
l'intervallo, raro) si fissa comunque alla proporzione, scelta sempre
corretta verso il giudice ma che rinuncia a un po' di libertà in quel caso.
"""
import time
from dataclasses import dataclass
from fractions import Fraction as F
from ortools.linear_solver import pywraplp
from .. import regole as R
from ..modello import proteine_minime
from ..catalogo import CAMPI


def _rimanente(scadenza):
    """BLOCCO R4 PARTE1: tempo vero rimasto fino alla scadenza assoluta
    (time.monotonic()), None se nessuna scadenza è stata data (uso diretto
    o nei test, nessun limite come prima di questo blocco)."""
    if scadenza is None:
        return None
    return max(0.01, scadenza - time.monotonic())

# Margini tecnici del Livello B (NON soglie nutrizionali): l'arrotondamento
# del fattore al millesimo (dopo l'LP continuo) sposta ogni nutriente di una
# quantità piccola ma non nulla; questi margini tengono il piano continuo
# comodamente dentro i limiti anche dopo l'arrotondamento, cosa che il
# verificatore esatto (formato.piano) riverifica comunque per intero.
MARGINE_KCAL_B = 5
MARGINE_G_B = F(1)
MARGINE_PANE_B = F(1)
MARGINE_SATURI_B = 2


def _tetto_fattore(catalogo, r, unico):
    """(lo,hi) esatti, ora che "unico" è noto (deciso dal Livello A)."""
    massimo = R.PORZIONE_MAX
    for i in r.ingredienti:
        gr = catalogo.classificazione[i['food_id']]['gruppo']
        if gr is None or gr == 'olio' or i['grams'] == 0:
            continue
        if gr == 'pasta_riso':
            tetto = R.PASTA_RISO['piatto_unico' if unico else 'primo_con_secondo']
        else:
            tetto = R.TETTI[gr]
        massimo = min(massimo, F(str(tetto)) / F(str(i['grams'])))
    return R.PORZIONE_MIN, massimo


@dataclass
class VoceB:
    giorno: int
    pasto: str
    ricetta: object
    avanzo: bool
    fattore: object  # pywraplp.Variable
    oli: dict  # food_id -> pywraplp.Variable
    lo: F
    hi: F


class LivelloB:
    def __init__(self, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, giorni=None, diagnostica=False, olio_fisso=None):
        """giorni=None: settimana intera (giorni 1-7, vincoli di settimana
        compresi). Una lista esplicita (es. [3]) limita i vincoli a SOLI quei
        giorni e NON aggiunge i vincoli di settimana: serve a verificare la
        fattibilità ai grammi di un singolo giorno in isolamento, per
        localizzare un taglio del ciclo invece di escludere l'intera
        settimana (brief blocco-R.md, "se il vincolo che fallisce è solo
        giornaliero, escludi la combinazione di piatti di quel giorno").

        diagnostica=True: non impossibile/fattibile, ma QUALI vincoli sono
        coinvolti (BLOCCO R2, PARTE1 punto 3). pywraplp/GLOP non espone un
        certificato di Farkas a questo livello di API (verificato: nessun
        metodo raggio/infeasibility sulle Variable/Constraint, solo
        DualValue che vale per un LP risolto, non per uno impossibile) —
        quindi i vincoli di aggregato (nutrienti, olio) diventano "<= limite
        + scarto" con uno scarto >=0 per vincolo, da minimizzare in somma:
        gli scarti positivi alla soluzione sono i vincoli coinvolti. I
        vincoli per-piatto (massa, tetti, olio_minimo) restano rigidi: sono
        sempre soddisfacibili da soli per costruzione del Livello A, non
        sono mai la causa di un'infattibilità di giorno/settimana.
        """
        self.catalogo = catalogo
        self.profilo = profilo
        self.kcal = F(str(kcal))
        self.protein_target = F(str(protein_g_min)) if protein_g_min is not None else proteine_minime(profilo)
        self.cucina = set(profilo['giorni_cucina'])
        self.giorni = giorni if giorni is not None else list(range(1, R.GIORNI + 1))
        self.settimana_intera = giorni is None
        self.diagnostica = diagnostica
        self.olio_fisso = olio_fisso  # BLOCCO R3 PARTE3: {(g,pasto,rid):(valore,e_normale)} o None
        self.vincoli_diagnostica = []  # (nome, slack_var) quando diagnostica=True
        self.solver = pywraplp.Solver.CreateSolver('GLOP')
        self.voci = []
        self.obiettivo_termini = []
        for v in scelti:
            self._aggiungi(v, unico_per_pasto)
        self._massa()
        self._olio_tetti()
        self._nutrizione()
        if diagnostica:
            self.solver.Minimize(self.solver.Sum(s for _, s in self.vincoli_diagnostica))
        else:
            self.solver.Minimize(self.solver.Sum(self.obiettivo_termini))

    def _scarto(self, nome, limite_hi=None):
        """Variabile di scarto >=0 per il vincolo `nome`, solo in diagnostica
        (altrimenti 0 fisso: il vincolo resta rigido)."""
        if not self.diagnostica:
            return self.solver.NumVar(0, 0, 'zero_' + nome)
        s = self.solver.NumVar(0, limite_hi if limite_hi is not None else self.solver.infinity(), 'scarto_' + nome)
        self.vincoli_diagnostica.append((nome, s))
        return s

    def _aggiungi(self, v, unico_per_pasto):
        r = v.ricetta
        main = v.pasto in ('pranzo', 'cena')
        unico = unico_per_pasto.get((v.giorno, v.pasto)) if main else None
        lo, hi = _tetto_fattore(self.catalogo, r, unico)
        s = self.solver
        chiave = (v.giorno, v.pasto, r.riga['id'])
        fisso = self.olio_fisso.get(chiave) if self.olio_fisso is not None and r.oli else None
        if fisso is not None:
            valore, e_normale = fisso
            if e_normale:
                # "normale" è fisso al fattore 1 (non scala con la porzione,
                # BLOCCO R3 PARTE3): sotto fattore 1 supererebbe la vera
                # proporzione al fattore scelto (nutrienti.py, l'olio può
                # solo scendere) - si restringe qui, non con un trucco.
                lo = max(lo, F(1))
            # Il recinto porzione (0,5-2x il peso della ricetta) con un olio
            # FISSO (non proporzionale) impone un intervallo di fattore
            # diverso da quello "a olio libero" di _tetto_fattore: massa =
            # nonolio*fattore + valore (costante); 0,5*peso<=massa<=2*peso
            # si risolve per fattore. Senza questo, un fattore basso con
            # l'olio fissato al livello "normale" (più oli di quanto la
            # proporzione a quel fattore richieda) può restare SOPRA il
            # tetto, o uno fissato a "ridotto" può scendere SOTTO il minimo
            # (misurato: P01 con la variante, "Ricontrollo esatto: recinto
            # porzione").
            oli_base = sum((F(str(i['grams'])) for i in r.oli), F(0))
            nonolio = r.peso - oli_base
            lo_massa = (R.PORZIONE_MIN * r.peso - valore) / nonolio
            hi_massa = (R.PORZIONE_MAX * r.peso - valore) / nonolio
            lo = max(lo, lo_massa)
            hi = min(hi, hi_massa)
            if lo > hi:
                # Intervallo vuoto: questo piatto, con questo livello
                # d'olio fisso, non ha NESSUN fattore valido per il recinto
                # porzione. Infattibilità pulita (non bound invertiti su
                # NumVar, che GLOP tratta come ABNORMAL, non INFEASIBLE).
                s.Add(s.NumVar(1, 1, f'impossibile_{v.giorno}_{v.pasto}_{r.riga["id"]}') == 0)
                lo, hi = R.PORZIONE_MIN, R.PORZIONE_MAX
        fattore = s.NumVar(float(lo), float(hi), f'f_{v.giorno}_{v.pasto}_{r.riga["id"]}')
        oli = {}
        if fisso is not None:
            valore, _ = fisso
            proporzionale_base = sum((F(str(i['grams'])) for i in r.oli), F(0))
            for i in r.oli:
                quota = valore * F(str(i['grams'])) / proporzionale_base if proporzionale_base > 0 else F(0)
                oli[i['food_id']] = float(quota)  # costante Python, non una Variable.
        elif r.oli:
            soglia = None
            proporzionale = sum((F(str(i['grams'])) for i in r.oli), F(0))
            if proporzionale > 0:
                soglia = F(R.OLIO_MINIMO_G) / proporzionale  # fattore* : sopra, l'olio può scendere.
            for i in r.oli:
                fid = i['food_id']
                tetto_g = min(float(R.TETTI['olio']), float(F(str(i['grams'])) * hi))
                o = s.NumVar(0, max(0.0, tetto_g), f'o_{v.giorno}_{v.pasto}_{r.riga["id"]}_{fid}')
                s.Add(o <= float(F(str(i['grams']))) * fattore)
                oli[fid] = o
            if soglia is not None:
                if lo >= soglia:
                    # Tutto l'intervallo [lo,hi] sta sopra la soglia: il minimo
                    # aggregato è la costante OLIO_MINIMO_G.
                    s.Add(s.Sum(oli.values()) >= float(R.OLIO_MINIMO_G))
                else:
                    # Sotto soglia per tutto o parte dell'intervallo: fissato alla
                    # proporzione (nessuna riduzione). Nel caso misto rinuncia a
                    # un po' di libertà, ma resta sempre corretto verso il giudice.
                    for i in r.oli:
                        s.Add(oli[i['food_id']] == float(F(str(i['grams']))) * fattore)
        avanzo = v.giorno not in self.cucina and not r.pronto
        self.voci.append(VoceB(v.giorno, v.pasto, r, avanzo, fattore, oli, lo, hi))

    def _massa(self):
        s = self.solver
        for v in self.voci:
            r = v.ricetta
            oli_peso_base = sum((F(str(i['grams'])) for i in r.oli), F(0))
            nonolio = r.peso - oli_peso_base
            massa = float(nonolio) * v.fattore + s.Sum(v.oli.values())
            s.Add(massa >= float(R.PORZIONE_MIN * r.peso))
            s.Add(massa <= float(R.PORZIONE_MAX * r.peso))

    def _olio_tetti(self):
        s = self.solver
        for g in self.giorni:
            tot_giorno = []
            for pasto in ('colazione', 'pranzo', 'cena', 'spuntino_1', 'spuntino_2'):
                tot_pasto = [o for v in self.voci if v.giorno == g and v.pasto == pasto for o in v.oli.values()]
                if tot_pasto:
                    scarto = self._scarto(f'olio_pasto_{g}_{pasto}', R.OLIO_PASTO)
                    s.Add(s.Sum(tot_pasto) <= R.OLIO_PASTO + scarto)
                tot_giorno += tot_pasto
            if tot_giorno:
                scarto = self._scarto(f'olio_giorno_{g}', R.OLIO_GIORNO)
                s.Add(s.Sum(tot_giorno) <= R.OLIO_GIORNO + scarto)
            pane = [(v, i) for v in self.voci if v.giorno == g for i in v.ricetta.ingredienti if self.catalogo.classificazione[i['food_id']]['gruppo'] == 'pane']
            if pane:
                expr = s.Sum(float(F(str(i['grams']))) * v.fattore for v, i in pane)
                scarto = self._scarto(f'pane_{g}', float(R.PANE_GIORNO))
                s.Add(expr <= float(R.PANE_GIORNO - MARGINE_PANE_B) + scarto)

    def _nutrienti_giorno(self, g):
        kcal, prot, sale, sat = [], [], [], []
        for v in self.voci:
            if v.giorno != g:
                continue
            r = v.ricetta
            oli_base = {k: F(0) for k in CAMPI}
            for i in r.oli:
                f = self.catalogo.foods[i['food_id']]
                for k, campo in CAMPI.items():
                    oli_base[k] += F(str(i['grams'])) * F(str(f[campo])) / 100
            for k, lst in (('kcal', kcal), ('proteine_g', prot), ('sale_g', sale), ('saturi_g', sat)):
                base = float(r.nutrienti_base[k] - oli_base[k])
                lst.append(base * v.fattore)
            for i in r.oli:
                f = self.catalogo.foods[i['food_id']]
                o = v.oli[i['food_id']]
                for k, lst in (('kcal', kcal), ('proteine_g', prot), ('sale_g', sale), ('saturi_g', sat)):
                    coeff = float(F(str(f[CAMPI[k]]))) / 100
                    if coeff:
                        lst.append(coeff * o)
        s = self.solver
        return s.Sum(kcal), s.Sum(prot), s.Sum(sale), s.Sum(sat)

    def _nutrizione(self):
        s = self.solver
        kcal_sett, sale_sett, sat_sett = [], [], []
        for g in self.giorni:
            kcal, prot, sale, sat = self._nutrienti_giorno(g)
            kcal_sett.append(kcal); sale_sett.append(sale); sat_sett.append(sat)
            s_kcal_min = self._scarto(f'kcal_min_{g}', float(self.kcal))
            s_kcal_max = self._scarto(f'kcal_max_{g}', float(self.kcal))
            s_prot = self._scarto(f'proteine_{g}', float(self.protein_target) + 1000)
            s_sale = self._scarto(f'sale_{g}', float(R.SALE_GIORNO))
            s.Add(kcal + s_kcal_min >= float(self.kcal * (1 - R.TOLLERANZA_GIORNO) + MARGINE_KCAL_B))
            s.Add(kcal <= float(self.kcal * (1 + R.TOLLERANZA_GIORNO) - MARGINE_KCAL_B) + s_kcal_max)
            s.Add(prot + s_prot >= float(self.protein_target + MARGINE_G_B))
            s.Add(sale <= float(R.SALE_GIORNO - MARGINE_G_B) + s_sale)
            # Nessun tetto giornaliero sui saturi (BLOCCO R3: solo media
            # settimanale, sotto); `sat` entra comunque in sat_sett.
            if not self.diagnostica:
                dev = s.NumVar(0, float(self.kcal), f'devkcal_{g}')
                s.Add(dev >= kcal - float(self.kcal)); s.Add(dev >= float(self.kcal) - kcal)
                self.obiettivo_termini.append(dev)
                devp = s.NumVar(0, 10000, f'devprot_{g}')
                s.Add(devp >= prot - float(self.protein_target)); s.Add(devp >= float(self.protein_target) - prot)
                self.obiettivo_termini.append(1000 * devp)
        if self.settimana_intera:
            s_kcal_min_w = self._scarto('kcal_min_settimana', float(self.kcal) * R.GIORNI)
            s_kcal_max_w = self._scarto('kcal_max_settimana', float(self.kcal) * R.GIORNI)
            s_sale_w = self._scarto('sale_settimana', float(R.SALE_MEDIA) * R.GIORNI)
            s_sat_w = self._scarto('saturi_settimana', 10000 * R.GIORNI)
            s.Add(s.Sum(kcal_sett) + s_kcal_min_w >= float(self.kcal * (1 - R.TOLLERANZA_MEDIA) * R.GIORNI + MARGINE_KCAL_B * R.GIORNI))
            s.Add(s.Sum(kcal_sett) <= float(self.kcal * (1 + R.TOLLERANZA_MEDIA) * R.GIORNI - MARGINE_KCAL_B * R.GIORNI) + s_kcal_max_w)
            s.Add(s.Sum(sale_sett) <= float(R.SALE_MEDIA * R.GIORNI - MARGINE_G_B * R.GIORNI) + s_sale_w)
            s.Add(9 * s.Sum(sat_sett) <= float(R.SATURI_MEDIA) * s.Sum(kcal_sett) - MARGINE_SATURI_B * R.GIORNI + s_sat_w)

    def risolvi(self, deadline_s=None):
        """BLOCCO R4 PARTE1: una scadenza vera, non un budget proprio. Senza
        deadline_s (solo uso diretto/test) nessun limite, come prima."""
        if deadline_s is not None:
            self.solver.SetTimeLimit(max(1, int(deadline_s * 1000)))
        status = self.solver.Solve()
        if status != pywraplp.Solver.OPTIMAL and status != pywraplp.Solver.FEASIBLE:
            return None, status
        return self._estrai(), status

    def vincoli_coinvolti(self, tolleranza=1e-4):
        """Solo con diagnostica=True, dopo risolvi(): i nomi dei vincoli di
        aggregato con scarto positivo alla soluzione (BLOCCO R2, PARTE1
        punto 3), più grande per primo."""
        coinvolti = [(nome, s.solution_value()) for nome, s in self.vincoli_diagnostica if s.solution_value() > tolleranza]
        return sorted(coinvolti, key=lambda x: -x[1])

    def _estrai(self):
        passi = R.FATTORE_SCALA
        out = [[] for _ in range(R.GIORNI)]
        for v in self.voci:
            fattore = F(round(v.fattore.solution_value() * passi), passi)
            fattore = max(v.lo, min(v.hi, fattore))
            grammi_oli = {i['food_id']: F(str(i['grams'])) for i in v.ricetta.oli}
            oli = {}
            for fid, o in v.oli.items():
                grezzo = o.solution_value() if hasattr(o, 'solution_value') else o  # fisso (PARTE3): già un numero.
                val = F(round(grezzo * R.SCALA_OLIO), R.SCALA_OLIO)
                # Mai sopra la proporzione al fattore arrotondato: l'olio può
                # solo scendere (nutrienti.py), e i due arrotondamenti sono
                # indipendenti.
                oli[fid] = max(F(0), min(val, grammi_oli[fid] * fattore))
            out[v.giorno - 1].append((v.pasto, v.ricetta, fattore, oli, v.avanzo))
        return out


def _vincoli(catalogo, profilo, kcal, protein_g_min, voci, unico_per_pasto, giorni, olio_fisso=None, scadenza=None):
    if not voci:
        return set()
    b = LivelloB(catalogo, profilo, kcal, protein_g_min, voci, unico_per_pasto, giorni=giorni, diagnostica=True, olio_fisso=olio_fisso)
    b.risolvi(deadline_s=_rimanente(scadenza))
    return {nome for nome, _ in b.vincoli_coinvolti()}


def nucleo_minimo(catalogo, profilo, kcal, protein_g_min, voci, unico_per_pasto, giorni, olio_fisso=None, scadenza=None):
    """Filtro per rimozione (deletion filter), con un accorgimento contro un
    difetto noto di questo filtro: con vincoli sia di minimo (calorie,
    proteine) sia di massimo (sale, saturi) insieme, togliere piatti a caso
    fa scendere SEMPRE sotto i minimi alla fine (un piatto solo non basta
    mai per una giornata) — un nucleo "minimo" ma banale, che non è la vera
    causa dell'infattibilità originale e porterebbe a tagliare un piatto a
    caso senza motivo reale. Misurato: su P05 il filtro ingenuo trovava
    sempre nuclei di dimensione 1 con causa kcal_min/proteine, qualunque
    fosse il piatto di partenza — un artefatto della rimozione, non la
    causa vera.

    Correzione: si diagnostica la causa ORIGINALE una sola volta (i vincoli
    con scarto positivo sul nucleo di partenza); un piatto si considera "non
    necessario" (si toglie per davvero) solo se, togliendolo, ALMENO UNA
    delle cause originali resta scoperta. Se togliendolo la causa originale
    si risolve ma ne appare una diversa (la deriva misurata sopra), il
    piatto si considera necessario e resta nel nucleo. BLOCCO R2, PARTE1
    punto 1. Assume che `voci` sia già impossibile (chiamare solo dopo un
    risolvi() fallito).
    """
    cause_originali = _vincoli(catalogo, profilo, kcal, protein_g_min, voci, unico_per_pasto, giorni, olio_fisso, scadenza)
    nucleo = list(voci)
    for v in list(nucleo):
        if scadenza is not None and _rimanente(scadenza) <= 0.02:
            break  # BLOCCO R4 PARTE1: scadenza vera, non si continua a riprovare all'infinito.
        prova = [x for x in nucleo if x is not v]
        if not prova:
            continue
        cause_prova = _vincoli(catalogo, profilo, kcal, protein_g_min, prova, unico_per_pasto, giorni, olio_fisso, scadenza)
        if cause_originali & cause_prova:
            nucleo = prova
    return nucleo


def vincoli_del_nucleo(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, giorni, olio_fisso=None, scadenza=None):
    """I vincoli di aggregato coinvolti nel nucleo minimo (diagnostica)."""
    b = LivelloB(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, giorni=giorni, diagnostica=True, olio_fisso=olio_fisso)
    b.risolvi(deadline_s=_rimanente(scadenza))
    return b.vincoli_coinvolti()


# BLOCCO R9 PARTE1 (decisione permanente, vedi decisioni-notte.md): il
# filtro per rimozione (nucleo_minimo) è valido SOLO per cause di TETTO
# (un limite superiore - kcal massime, sale, saturi, olio, pane, porzioni
# massime): aggiungere piatti non può mai farlo rientrare, solo togliere
# piatti può farlo rientrare, quindi "il sottoinsieme minimo che lo
# supera ancora" è un'informazione vera. Per cause di MINIMO (kcal_min,
# proteine) è l'opposto: togliere piatti aggrava sempre un minimo, mai lo
# risolve, quindi il filtro degenera a un nucleo arbitrario di dimensione
# 1 (BLOCCO R8 PUNTO4, difetto confermato) - niente filtro per queste,
# un taglio di copertura (LivelloA.aggiungi_taglio_copertura) invece.
CAUSE_MINIMO = ('kcal_min', 'proteine')


def tipo_causa(nome):
    """'minimo' se il nome del vincolo diagnostico comincia per una delle
    CAUSE_MINIMO (kcal_min_*, kcal_min_settimana, proteine_*), altrimenti
    'tetto' (olio_pasto_*, olio_giorno_*, pane_*, kcal_max_*, sale_*,
    saturi_settimana - tutti limiti superiori)."""
    return 'minimo' if nome.startswith(CAUSE_MINIMO) else 'tetto'


def classifica_causa(cause):
    """(tetti, minimi): i due sottoinsiemi di `cause` per tipo - vuoti se
    assenti. `cause` vuoto (nessun vincolo diagnosticabile con scarto
    positivo, quindi la vera causa è un vincolo RIGIDO mai scarto-avvolto
    - BLOCCO R8 PUNTO4) resta (set(),set()): il chiamante lo tratta come
    MISTA (brief R9 punto1: "se la diagnosi non è sicura, MISTA")."""
    tetti = {c for c in cause if tipo_causa(c) == 'tetto'}
    minimi = {c for c in cause if tipo_causa(c) == 'minimo'}
    return tetti, minimi


def prepara_taglio(catalogo, profilo, kcal, protein_g_min, voci, unico_per_pasto, giorni, olio_fisso=None, scadenza=None):
    """Decide il TIPO di taglio valido in base alla causa diagnosticata
    sull'insieme ORIGINALE `voci` (non dopo nessuna riduzione): ritorna
    {'tipo': 'nucleo'|'copertura'|'combinazione', 'insieme': [...voci...],
    'vincoli': [...nomi...]}. 'nucleo' (filtro per rimozione, solo cause
    di TETTO pure), 'copertura' (solo cause di MINIMO pure - mai un
    sotto-insieme, l'insieme intero `voci`), 'combinazione' (cause MISTE
    o non diagnosticate - la combinazione esatta intera, sempre sicura
    qualunque sia la vera causa, invariata rispetto a prima di questo
    blocco). Assume che `voci` sia già impossibile."""
    cause = _vincoli(catalogo, profilo, kcal, protein_g_min, voci, unico_per_pasto, giorni, olio_fisso, scadenza)
    tetti, minimi = classifica_causa(cause)
    if minimi and not tetti:
        return {'tipo': 'copertura', 'insieme': list(voci), 'vincoli': sorted(minimi)}
    if tetti and not minimi:
        nucleo = nucleo_minimo(catalogo, profilo, kcal, protein_g_min, voci, unico_per_pasto, giorni, olio_fisso, scadenza)
        vincoli = vincoli_del_nucleo(catalogo, profilo, kcal, protein_g_min, nucleo, unico_per_pasto, giorni, olio_fisso, scadenza)
        return {'tipo': 'nucleo', 'insieme': nucleo, 'vincoli': vincoli}
    return {'tipo': 'combinazione', 'insieme': list(voci), 'vincoli': sorted(tetti | minimi)}
