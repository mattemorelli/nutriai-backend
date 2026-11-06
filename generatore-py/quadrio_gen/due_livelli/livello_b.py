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
from dataclasses import dataclass
from fractions import Fraction as F
from ortools.linear_solver import pywraplp
from .. import regole as R
from ..modello import proteine_minime
from ..catalogo import CAMPI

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
    def __init__(self, catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, giorni=None):
        """giorni=None: settimana intera (giorni 1-7, vincoli di settimana
        compresi). Una lista esplicita (es. [3]) limita i vincoli a SOLI quei
        giorni e NON aggiunge i vincoli di settimana: serve a verificare la
        fattibilità ai grammi di un singolo giorno in isolamento, per
        localizzare un taglio del ciclo invece di escludere l'intera
        settimana (brief blocco-R.md, "se il vincolo che fallisce è solo
        giornaliero, escludi la combinazione di piatti di quel giorno").
        """
        self.catalogo = catalogo
        self.profilo = profilo
        self.kcal = F(str(kcal))
        self.protein_target = F(str(protein_g_min)) if protein_g_min is not None else proteine_minime(profilo)
        self.cucina = set(profilo['giorni_cucina'])
        self.giorni = giorni if giorni is not None else list(range(1, R.GIORNI + 1))
        self.settimana_intera = giorni is None
        self.solver = pywraplp.Solver.CreateSolver('GLOP')
        self.voci = []
        self.obiettivo_termini = []
        for v in scelti:
            self._aggiungi(v, unico_per_pasto)
        self._massa()
        self._olio_tetti()
        self._nutrizione()
        self.solver.Minimize(self.solver.Sum(self.obiettivo_termini))

    def _aggiungi(self, v, unico_per_pasto):
        r = v.ricetta
        main = v.pasto in ('pranzo', 'cena')
        unico = unico_per_pasto.get((v.giorno, v.pasto)) if main else None
        lo, hi = _tetto_fattore(self.catalogo, r, unico)
        s = self.solver
        fattore = s.NumVar(float(lo), float(hi), f'f_{v.giorno}_{v.pasto}_{r.riga["id"]}')
        oli = {}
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
                    s.Add(s.Sum(tot_pasto) <= R.OLIO_PASTO)
                tot_giorno += tot_pasto
            if tot_giorno:
                s.Add(s.Sum(tot_giorno) <= R.OLIO_GIORNO)
            pane = [(v, i) for v in self.voci if v.giorno == g for i in v.ricetta.ingredienti if self.catalogo.classificazione[i['food_id']]['gruppo'] == 'pane']
            if pane:
                expr = s.Sum(float(F(str(i['grams']))) * v.fattore for v, i in pane)
                s.Add(expr <= float(R.PANE_GIORNO - MARGINE_PANE_B))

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
            s.Add(kcal >= float(self.kcal * (1 - R.TOLLERANZA_GIORNO) + MARGINE_KCAL_B))
            s.Add(kcal <= float(self.kcal * (1 + R.TOLLERANZA_GIORNO) - MARGINE_KCAL_B))
            s.Add(prot >= float(self.protein_target + MARGINE_G_B))
            s.Add(sale <= float(R.SALE_GIORNO - MARGINE_G_B))
            s.Add(9 * sat <= float(R.SATURI_GIORNO) * kcal - MARGINE_SATURI_B)
            dev = s.NumVar(0, float(self.kcal), f'devkcal_{g}')
            s.Add(dev >= kcal - float(self.kcal)); s.Add(dev >= float(self.kcal) - kcal)
            self.obiettivo_termini.append(dev)
            devp = s.NumVar(0, 10000, f'devprot_{g}')
            s.Add(devp >= prot - float(self.protein_target)); s.Add(devp >= float(self.protein_target) - prot)
            self.obiettivo_termini.append(1000 * devp)
        if self.settimana_intera:
            s.Add(s.Sum(kcal_sett) >= float(self.kcal * (1 - R.TOLLERANZA_MEDIA) * R.GIORNI + MARGINE_KCAL_B * R.GIORNI))
            s.Add(s.Sum(kcal_sett) <= float(self.kcal * (1 + R.TOLLERANZA_MEDIA) * R.GIORNI - MARGINE_KCAL_B * R.GIORNI))
            s.Add(s.Sum(sale_sett) <= float(R.SALE_MEDIA * R.GIORNI - MARGINE_G_B * R.GIORNI))
            s.Add(9 * s.Sum(sat_sett) <= float(R.SATURI_MEDIA) * s.Sum(kcal_sett) - MARGINE_SATURI_B * R.GIORNI)

    def risolvi(self):
        status = self.solver.Solve()
        if status != pywraplp.Solver.OPTIMAL and status != pywraplp.Solver.FEASIBLE:
            return None, status
        return self._estrai(), status

    def _estrai(self):
        passi = R.FATTORE_SCALA
        out = [[] for _ in range(R.GIORNI)]
        for v in self.voci:
            fattore = F(round(v.fattore.solution_value() * passi), passi)
            fattore = max(v.lo, min(v.hi, fattore))
            grammi_oli = {i['food_id']: F(str(i['grams'])) for i in v.ricetta.oli}
            oli = {}
            for fid, o in v.oli.items():
                val = F(round(o.solution_value() * R.SCALA_OLIO), R.SCALA_OLIO)
                # Mai sopra la proporzione al fattore arrotondato: l'olio può
                # solo scendere (nutrienti.py), e i due arrotondamenti sono
                # indipendenti.
                oli[fid] = max(F(0), min(val, grammi_oli[fid] * fattore))
            out[v.giorno - 1].append((v.pasto, v.ricetta, fattore, oli, v.avanzo))
        return out
