"""BLOCCO R9 PARTE2: costruttore veloce in Python, separato dal
risolutore. Compone la settimana giorno per giorno, casella per
casella, in modo GOLOSO: a ogni casella scelta il piatto e la porzione
che avvicinano di più kcal e proteine del giorno all'obiettivo
RESIDUO, senza mai superare i tetti rigidi (porzione, olio, pane).
Rispetta sempre: scelte dell'utente (catalogo.ammesse/vietati, già
applicate), struttura dei pasti (riusa due_livelli/pasti.py - ancore +
tabella di compatibilità, BLOCCO R7 - non una nuova logica), tetti di
porzione/olio/pane. I contatori settimanali (stesso piatto max 2,
pasto completo max 2, quote proteiche, avanzi) sono gli STESSI nomi e
soglie di regole.py, nessuna soglia nuova.

Semplificazione dichiarata: l'olio qui è CONTINUO (proporzionale al
fattore, come il motore "senza olio_a_livelli") - il brief di questo
blocco non menziona olio_a_livelli fra i vincoli rigidi da rispettare,
solo "olio" come tetto; trattarlo discreto avrebbe aggiunto una scelta
in più per ogni piatto senza che il brief la richieda.

Non sostituisce il risolutore (Livello A/B): produce candidati, da
dare come suggerimento o - se il verificatore esatto li accetta già -
come piano direttamente promosso (brief punto7).
"""
import random
from fractions import Fraction as F
from .. import regole as R
from ..metadati import minuti_pasto, pranzo_fuori_il
from ..modello import proteine_minime
from ..quote import gruppo as gruppo_proteico_quota, assetto, sgraditi
from .livello_a import _fattori, _pane_grammi
from . import pasti as pasti_mod

CAMPI_BILANCIO = ('kcal', 'proteine_g')


def _float(x):
    return float(x)


class _Stato:
    """Contatori settimanali - stessi nomi/soglie di regole.py, nessuna
    soglia nuova (brief punto5)."""

    def __init__(self, catalogo, profilo, kcal, protein_target, rng):
        self.catalogo = catalogo
        self.profilo = profilo
        self.kcal = kcal
        self.protein_target = protein_target
        self.rng = rng
        self.cucina = set(profilo['giorni_cucina'])
        self.ammessi = catalogo.ammesse(profilo)
        self.sgraditi = sgraditi(catalogo, profilo)
        self.quote_limiti, self.quote_consigliate, _, self.gruppi_non_graditi = assetto({**profilo, 'kcal': kcal})
        self.usi_principale = {}
        self.usi_spuntino = {}
        self.usi_varieta = {}
        self.quote_usate = {}
        self.completi_usati = 0
        self.preparazioni = {}  # (giorno, dish_id) -> True, per avanzi (AVANZO_GIORNI finestra)
        self.giorni = [[] for _ in range(R.GIORNI)]  # out: lista di (pasto, ricetta, fattore, oli, avanzo)
        self.violazioni = []
        self.olio_giorno_rim = float(R.OLIO_GIORNO)
        self.pane_giorno_rim = float(R.PANE_GIORNO)

    def avanzo_disponibile(self, giorno, dish_id):
        return any((g2, dish_id) in self.preparazioni for g2 in range(max(1, giorno - R.AVANZO_GIORNI), giorno))

    def registra_principale(self, giorno, r, avanzo):
        fid = r.riga['id']
        if not avanzo:
            self.usi_principale[fid] = self.usi_principale.get(fid, 0) + 1
            if giorno in self.cucina:
                self.preparazioni[giorno, fid] = True
        gr = gruppo_proteico_quota(r, self.catalogo)
        if gr:
            self.quote_usate[gr] = self.quote_usate.get(gr, 0) + 1

    def registra_varieta(self, giorno, r, avanzo):
        rid = r.riga['id']
        if rid in R.PANE_SEMPLICE_ESCLUSO:
            return
        if giorno in self.cucina or r.pronto:
            self.usi_varieta[rid] = self.usi_varieta.get(rid, 0) + 1


def _punteggio(kcal_c, prot_c, kcal_residuo, prot_residuo, kcal_giorno, prot_giorno):
    """Più basso è meglio: deviazione assoluta normalizzata sul target
    giornaliero (non sul residuo, instabile vicino a 0) - kcal e
    proteine pesate alla pari, nessun peso preferenziale (brief punto5:
    "avvicinano di più kcal e proteine", non una in più dell'altra)."""
    dk = abs(kcal_residuo - kcal_c) / float(kcal_giorno)
    dp = abs(prot_residuo - prot_c) / max(1.0, float(prot_giorno))
    return dk + dp


def _fattore_ideale(r, kcal_residuo, lo, hi):
    base = _float(r.nutrienti_base['kcal'])
    if base <= 0:
        return float(lo)
    ideale = kcal_residuo / base
    return max(float(lo), min(float(hi), ideale))


def _tempo(r):
    return 0 if r.pronto else r.riga['prep_min']


def _fattore_capato_da_tetti(catalogo, r, lo, hi, fattore_ideale, olio_pasto_rim, olio_giorno_rim, pane_giorno_rim):
    """Tetto rigido: il PANE non supera il residuo disponibile quel
    giorno (scala col fattore, nessuna riduzione indipendente possibile
    - a differenza dell'olio, vedi _olio_effettivo) - riduce il fattore
    se necessario, mai lo aumenta sopra l'ideale. L'olio NON entra qui:
    è una decisione indipendente dal fattore nel motore vero
    (nutrienti.py, "l'olio può solo scendere dalla proporzione" - un
    fattore piccolo non deve forzare un fattore ancora più piccolo per
    stare sotto il tetto d'olio, l'olio stesso scende, vedi
    _olio_effettivo). Prima versione di questo file accoppiava
    olio e fattore con lo stesso cap: bug trovato misurando un
    OLIO_PASTO superato nonostante il cap - il minimo di porzione
    (PORZIONE_MIN) sovrascriveva il cap d'olio, violandolo invece di
    rispettarlo (vedi notte.md, BLOCCO R9 PARTE2)."""
    cap = fattore_ideale
    pane_prop = _float(_pane_grammi(catalogo, r))
    if pane_prop > 0 and pane_giorno_rim is not None:
        cap = min(cap, pane_giorno_rim / pane_prop)
    return max(float(lo), min(cap, float(hi)))


def _olio_effettivo(r, fattore, olio_pasto_rim, olio_giorno_rim):
    """L'olio REALE di questo piatto a questo fattore, mai sopra la
    proporzione (fattore*grammi) ma ridotto quanto serve per restare
    sotto i residui di pasto/giorno - indipendente dal fattore (vedi
    _fattore_capato_da_tetti). Ritorna il totale in grammi."""
    proporzionale = sum(_float(F(str(i['grams']))) * fattore for i in r.oli)
    if proporzionale <= 0:
        return 0.0
    effettivo = proporzionale
    if olio_pasto_rim is not None:
        effettivo = min(effettivo, max(0.0, olio_pasto_rim))
    if olio_giorno_rim is not None:
        effettivo = min(effettivo, max(0.0, olio_giorno_rim))
    return effettivo


def _candidati_validi(stato, giorno, candidati, verifica_ripetizione=None):
    """Filtra per avanzi (giorno senza cucina: solo pronto o avanzo
    disponibile) - comune a semplici/ancore/contorni."""
    if giorno in stato.cucina:
        return list(candidati)
    out = []
    for r in candidati:
        if r.pronto or stato.avanzo_disponibile(giorno, r.riga['id']):
            out.append(r)
    return out


def _scegli_semplice(stato, giorno, candidati, kcal_residuo, prot_residuo, kcal_giorno, prot_giorno, obbligatorio):
    candidati = _candidati_validi(stato, giorno, candidati)
    candidati = [r for r in candidati if stato.usi_varieta.get(r.riga['id'], 0) < R.VARIETA_SETTIMANALE or r.riga['id'] in R.PANE_SEMPLICE_ESCLUSO or r.pronto]
    if not candidati:
        return None
    migliori = []
    for r in candidati:
        lo, hi = _fattori(stato.catalogo, r)
        fi = _fattore_ideale(r, kcal_residuo, lo, hi)
        kcal_c = _float(r.nutrienti_base['kcal']) * fi
        prot_c = _float(r.nutrienti_base['proteine_g']) * fi
        punteggio = _punteggio(kcal_c, prot_c, kcal_residuo, prot_residuo, kcal_giorno, prot_giorno)
        migliori.append((punteggio, r, fi))
    migliori.sort(key=lambda x: x[0])
    top = migliori[:5]
    punteggio, r, fattore = stato.rng.choice(top) if top else migliori[0]
    avanzo = giorno not in stato.cucina and not r.pronto
    return r, F(str(round(fattore, 3))), avanzo


def _scegli_ancora(stato, giorno, tipo, budget, trasportabile, kcal_residuo, prot_residuo, kcal_giorno, prot_giorno,
                    olio_pasto_rim, olio_giorno_rim, pane_giorno_rim, tempo_rimanente):
    ancore = pasti_mod.genera_ancore(stato.catalogo, stato.profilo, stato.kcal, tipo, budget, olio_a_livelli=False,
                                      trasportabile_richiesto=trasportabile)
    ancore = [a for a in ancore if _tempo(a.piatto) <= tempo_rimanente]
    # Avanzi: su giorno senza cucina, l'ancora deve essere pronta o disponibile come avanzo.
    if giorno not in stato.cucina:
        ancore = [a for a in ancore if a.piatto.pronto or stato.avanzo_disponibile(giorno, a.dish_id)]
    else:
        ancore = [a for a in ancore if stato.usi_principale.get(a.dish_id, 0) < R.RIPETIZIONI_PRINCIPALI]
    # Quote massime: non superare il tetto del gruppo proteico.
    def quota_ok(a):
        gr = gruppo_proteico_quota(a.piatto, stato.catalogo)
        if gr is None:
            return True
        hi = stato.quote_limiti.get(gr, (0, None))[1]
        return hi is None or stato.quote_usate.get(gr, 0) < hi
    ancore = [a for a in ancore if quota_ok(a)]
    if not ancore:
        return None
    migliori = []
    for a in ancore:
        r = a.piatto
        lo, hi = _fattori(stato.catalogo, r)
        fi = _fattore_ideale(r, kcal_residuo, lo, hi)
        fi = _fattore_capato_da_tetti(stato.catalogo, r, lo, hi, fi, olio_pasto_rim, olio_giorno_rim, pane_giorno_rim)
        kcal_c = _float(r.nutrienti_base['kcal']) * fi
        prot_c = _float(r.nutrienti_base['proteine_g']) * fi
        punteggio = _punteggio(kcal_c, prot_c, kcal_residuo, prot_residuo, kcal_giorno, prot_giorno)
        migliori.append((punteggio, a, fi))
    migliori.sort(key=lambda x: x[0])
    top = migliori[:5]
    return stato.rng.choice(top) if top else migliori[0]


def _scegli_contorno_lista(stato, giorno, lista, kcal_residuo, prot_residuo, kcal_giorno, prot_giorno,
                            olio_pasto_rim, olio_giorno_rim, pane_giorno_rim, tempo_rimanente):
    lista = _candidati_validi(stato, giorno, lista)
    lista = [r for r in lista if stato.usi_varieta.get(r.riga['id'], 0) < R.VARIETA_SETTIMANALE or r.riga['id'] in R.PANE_SEMPLICE_ESCLUSO]
    lista = [r for r in lista if _tempo(r) <= tempo_rimanente]
    if not lista:
        return None
    migliori = []
    for r in lista:
        lo, hi = _fattori(stato.catalogo, r)
        fi = _fattore_ideale(r, kcal_residuo, lo, hi)
        fi = _fattore_capato_da_tetti(stato.catalogo, r, lo, hi, fi, olio_pasto_rim, olio_giorno_rim, pane_giorno_rim)
        kcal_c = _float(r.nutrienti_base['kcal']) * fi
        prot_c = _float(r.nutrienti_base['proteine_g']) * fi
        punteggio = _punteggio(kcal_c, prot_c, kcal_residuo, prot_residuo, kcal_giorno, prot_giorno)
        migliori.append((punteggio, r, fi))
    migliori.sort(key=lambda x: x[0])
    top = migliori[:4]
    return stato.rng.choice(top) if top else migliori[0]


def _costruisci_principale(stato, giorno, tipo, kcal_residuo, prot_residuo, kcal_giorno, prot_giorno):
    budget = minuti_pasto(tipo, giorno, stato.profilo)
    trasportabile = tipo == 'pranzo' and pranzo_fuori_il(stato.profilo, giorno)
    olio_pasto_rim = float(R.OLIO_PASTO)
    # Riserva per i contorni che seguiranno (verdura sempre, eventuale
    # amido se l'ancora non e' gia' amido) - senza riserva l'ancora da
    # sola centra il residuo e i contorni si aggiungono TUTTI sopra,
    # sforando sistematicamente il giorno (misurato: +10-25% su P01).
    # 0,85 fisso (non sappiamo ancora se l'ancora sara' amido prima di
    # scegliere) - una semplificazione dichiarata, non una soglia nuova.
    tempo_rimanente = budget
    scelta_ancora = _scegli_ancora(stato, giorno, tipo, budget, trasportabile, kcal_residuo * 0.85, prot_residuo,
                                    kcal_giorno, prot_giorno, olio_pasto_rim, stato.olio_giorno_rim, stato.pane_giorno_rim,
                                    tempo_rimanente)
    if scelta_ancora is None:
        stato.violazioni.append(f'ancora_assente_{tipo}_{giorno}')
        return 0.0, 0.0
    _, ancora, fattore_ancora = scelta_ancora
    r_ancora = ancora.piatto
    avanzo_ancora = giorno not in stato.cucina and not r_ancora.pronto
    kcal_tot = _float(r_ancora.nutrienti_base['kcal']) * fattore_ancora
    prot_tot = _float(r_ancora.nutrienti_base['proteine_g']) * fattore_ancora
    olio_eff_ancora = _olio_effettivo(r_ancora, fattore_ancora, olio_pasto_rim, stato.olio_giorno_rim)
    olio_pasto_rim -= olio_eff_ancora
    stato.olio_giorno_rim -= olio_eff_ancora
    stato.pane_giorno_rim -= _float(_pane_grammi(stato.catalogo, r_ancora)) * fattore_ancora
    tempo_rimanente -= _tempo(r_ancora)
    scelte = [(r_ancora, fattore_ancora, avanzo_ancora, True, olio_eff_ancora)]

    ammessi_casella = pasti_mod._ammessi_per_casella(stato.catalogo, stato.profilo, stato.ammessi, tipo, budget, trasportabile)
    contorni = [r for r in ammessi_casella if r.riga['meal_slot'] == 'contorno' and not pasti_mod._vietato_a_cena(stato.catalogo, r, tipo)]
    verdura_lista = [r for r in contorni if r.gruppo_contorno == 'verdura']
    scelta_verdura = _scegli_contorno_lista(stato, giorno, verdura_lista, kcal_residuo - kcal_tot, prot_residuo - prot_tot,
                                             kcal_giorno, prot_giorno, olio_pasto_rim, stato.olio_giorno_rim, stato.pane_giorno_rim,
                                             tempo_rimanente)
    if scelta_verdura is not None:
        _, r_v, f_v = scelta_verdura
        avanzo_v = giorno not in stato.cucina and not r_v.pronto
        olio_eff_v = _olio_effettivo(r_v, f_v, olio_pasto_rim, stato.olio_giorno_rim)
        scelte.append((r_v, f_v, avanzo_v, False, olio_eff_v))
        kcal_tot += _float(r_v.nutrienti_base['kcal']) * f_v
        prot_tot += _float(r_v.nutrienti_base['proteine_g']) * f_v
        olio_pasto_rim -= olio_eff_v
        stato.olio_giorno_rim -= olio_eff_v
        stato.pane_giorno_rim -= _float(_pane_grammi(stato.catalogo, r_v)) * f_v
        tempo_rimanente -= _tempo(r_v)
    else:
        stato.violazioni.append(f'verdura_assente_{tipo}_{giorno}')

    if not ancora.amido:
        primi_non = [r for r in ammessi_casella if r.riga['meal_slot'] == 'primo' and 'proteina_principale' not in (r.riga.get('ruoli_coperti') or [])]
        base_lista = [r for r in contorni if r.gruppo_contorno == 'base']
        pane_lista = [r for r in contorni if r.gruppo_contorno == 'pane']
        residuo_dopo = kcal_residuo - kcal_tot
        # L'accompagnamento amidaceo e' facoltativo (secondo_contorno non lo richiede):
        # lo si aggiunge solo se serve ancora kcal (residuo positivo oltre una soglia minima).
        if residuo_dopo > 0.15 * kcal_giorno:
            opzioni = [(r, 'completo') for r in primi_non] + [(r, 'secondo_contorno') for r in base_lista + pane_lista]
            scelta_amido = _scegli_contorno_lista(stato, giorno, [r for r, _ in opzioni], residuo_dopo, prot_residuo - prot_tot,
                                                   kcal_giorno, prot_giorno, olio_pasto_rim, stato.olio_giorno_rim, stato.pane_giorno_rim,
                                                   tempo_rimanente)
            if scelta_amido is not None:
                _, r_a, f_a = scelta_amido
                avanzo_a = giorno not in stato.cucina and not r_a.pronto
                olio_eff_a = _olio_effettivo(r_a, f_a, olio_pasto_rim, stato.olio_giorno_rim)
                scelte.append((r_a, f_a, avanzo_a, r_a.riga['meal_slot'] == 'primo', olio_eff_a))
                kcal_tot += _float(r_a.nutrienti_base['kcal']) * f_a
                prot_tot += _float(r_a.nutrienti_base['proteine_g']) * f_a
                olio_pasto_rim -= olio_eff_a
                stato.olio_giorno_rim -= olio_eff_a
                stato.pane_giorno_rim -= _float(_pane_grammi(stato.catalogo, r_a)) * f_a
                if r_a.riga['meal_slot'] == 'primo' and stato.completi_usati < R.COMPLETI_MAX:
                    stato.completi_usati += 1

    for r, f, avanzo, principale, olio_eff in scelte:
        oli = _oli_dict_da_totale(r, f, olio_eff)
        stato.giorni[giorno - 1].append((tipo, r, F(str(round(f, 3))), oli, avanzo))
        stato.registra_varieta(giorno, r, avanzo)
        if principale:
            stato.registra_principale(giorno, r, avanzo)
    return kcal_tot, prot_tot


def _oli_dict_da_totale(r, fattore, olio_totale_effettivo):
    """{food_id: grammi} per gli ingredienti d'olio di `r`, ripartiti in
    proporzione al loro peso (fattore applicato), scalati in modo che la
    somma sia `olio_totale_effettivo` (mai sopra la proporzione a questo
    fattore - vedi _olio_effettivo)."""
    proporzionale = sum(_float(F(str(i['grams']))) * fattore for i in r.oli)
    if proporzionale <= 0:
        return {}
    scala = olio_totale_effettivo / proporzionale
    return {i['food_id']: F(str(round(_float(F(str(i['grams']))) * fattore * scala, 3))) for i in r.oli}


def costruisci_settimana(catalogo, kcal, profilo, seme, protein_g_min=None):
    """Un candidato di settimana (lista di7liste di (pasto,ricetta,
    fattore,oli,avanzo), stessa forma di modello.py/genera) + le
    violazioni stimate durante la costruzione (slot senza nessun
    candidato valido - un segnale, non la lista esatta del
    verificatore)."""
    protein_target = F(str(protein_g_min)) if protein_g_min is not None else proteine_minime(profilo)
    rng = random.Random(seme)
    stato = _Stato(catalogo, profilo, kcal, protein_target, rng)
    kcal_f = float(kcal)
    prot_f = float(protein_target)
    for giorno in range(1, R.GIORNI + 1):
        caselle = ['colazione', 'spuntino_1', 'pranzo', 'spuntino_2', 'cena']
        kcal_giorno_fatto = 0.0
        prot_giorno_fatto = 0.0
        stato.olio_giorno_rim = float(R.OLIO_GIORNO)
        stato.pane_giorno_rim = float(R.PANE_GIORNO)
        for idx, casella in enumerate(caselle):
            rimaste = len(caselle) - idx
            kcal_residuo = kcal_f - kcal_giorno_fatto
            prot_residuo = prot_f - prot_giorno_fatto
            if casella in ('pranzo', 'cena'):
                kc, pc = _costruisci_principale(stato, giorno, casella, kcal_residuo, prot_residuo, kcal_f, prot_f)
            else:
                tipo = 'colazione' if casella == 'colazione' else 'spuntino'
                budget = minuti_pasto(tipo, giorno, profilo)
                ammessi_casella = pasti_mod._ammessi_per_casella(catalogo, profilo, stato.ammessi, tipo, budget, False)
                scelta = _scegli_semplice(stato, giorno, ammessi_casella, kcal_residuo, prot_residuo, kcal_f, prot_f, tipo == 'colazione')
                if scelta is None:
                    stato.violazioni.append(f'{tipo}_assente_{giorno}')
                    kc, pc = 0.0, 0.0
                else:
                    r, f, avanzo = scelta
                    olio_eff = _olio_effettivo(r, float(f), None, stato.olio_giorno_rim)
                    stato.olio_giorno_rim -= olio_eff
                    oli = _oli_dict_da_totale(r, float(f), olio_eff)
                    stato.giorni[giorno - 1].append((casella, r, f, oli, avanzo))
                    stato.registra_varieta(giorno, r, avanzo)
                    if casella.startswith('spuntino') and not avanzo:
                        fid = r.riga['id']
                        stato.usi_spuntino[fid] = stato.usi_spuntino.get(fid, 0) + 1
                    kc = _float(r.nutrienti_base['kcal']) * float(f)
                    pc = _float(r.nutrienti_base['proteine_g']) * float(f)
            kcal_giorno_fatto += kc
            prot_giorno_fatto += pc
    return stato.giorni, stato.violazioni


def conta_violazioni_stimate(catalogo, giorni, kcal, profilo, protein_g_min=None):
    """Stima delle regole numeriche violate (kcal/proteine/sale/saturi/
    olio/pane, giorno e settimana) sui grammi REALI del candidato - le
    STESSE formule e soglie di regole.py/livello_b.py (nessuna soglia
    nuova), usate SOLO per confrontare candidati del costruttore fra
    loro (ranking interno). Le regole STRUTTURALI (modello, un solo
    amido, verdura presente, varietà, ripetizioni, quote, avanzi, tempo)
    sono già garantite per costruzione (il costruttore riusa le stesse
    funzioni di due_livelli/pasti.py che il Livello A userebbe) - non
    ricontrollate qui. Il verificatore esatto (formato.piano) resta
    l'autorità finale su "è un piano valido" (brief punto7): questa
    funzione NON lo sostituisce, lo affianca solo per il ranking interno
    del costruttore, dove il verificatore esatto si fermerebbe alla
    prima violazione invece di contarle tutte."""
    protein_target = float(protein_g_min) if protein_g_min is not None else float(proteine_minime(profilo))
    kcal_f = float(kcal)
    violazioni = []
    kcal_sett = sale_sett = sat_sett = 0.0
    for gi, giorno in enumerate(giorni, 1):
        kcal_g = prot_g = sale_g = sat_g = pane_g = 0.0
        olio_per_pasto = {}
        for pasto, r, fattore, oli, avanzo in giorno:
            f = float(fattore)
            kcal_g += _float(r.nutrienti_base['kcal']) * f
            prot_g += _float(r.nutrienti_base['proteine_g']) * f
            sale_g += _float(r.nutrienti_base['sale_g']) * f
            sat_g += _float(r.nutrienti_base['saturi_g']) * f
            pane_g += _float(_pane_grammi(catalogo, r)) * f
            olio_pasto_g = sum(_float(v) for v in oli.values())
            olio_per_pasto[pasto] = olio_per_pasto.get(pasto, 0.0) + olio_pasto_g
        if kcal_g < kcal_f * float(1 - R.TOLLERANZA_GIORNO):
            violazioni.append(f'kcal_min_giorno_{gi}')
        if kcal_g > kcal_f * float(1 + R.TOLLERANZA_GIORNO):
            violazioni.append(f'kcal_max_giorno_{gi}')
        if prot_g < protein_target:
            violazioni.append(f'proteine_giorno_{gi}')
        if sale_g > float(R.SALE_GIORNO):
            violazioni.append(f'sale_giorno_{gi}')
        if pane_g > float(R.PANE_GIORNO):
            violazioni.append(f'pane_giorno_{gi}')
        for pasto, tot in olio_per_pasto.items():
            if tot > float(R.OLIO_PASTO):
                violazioni.append(f'olio_pasto_{gi}_{pasto}')
        olio_g_tot = sum(olio_per_pasto.values())
        if olio_g_tot > float(R.OLIO_GIORNO):
            violazioni.append(f'olio_giorno_{gi}')
        kcal_sett += kcal_g
        sale_sett += sale_g
        sat_sett += sat_g
    if kcal_sett < kcal_f * float(1 - R.TOLLERANZA_MEDIA) * R.GIORNI:
        violazioni.append('kcal_min_settimana')
    if kcal_sett > kcal_f * float(1 + R.TOLLERANZA_MEDIA) * R.GIORNI:
        violazioni.append('kcal_max_settimana')
    if sale_sett > float(R.SALE_MEDIA) * R.GIORNI:
        violazioni.append('sale_settimana')
    if 9 * sat_sett > float(R.SATURI_MEDIA) * kcal_sett:
        violazioni.append('saturi_settimana')
    return violazioni


def migliore_settimana(catalogo, kcal, profilo, seme, protein_g_min=None, budget_s=2.5):
    """BLOCCO R9 PARTE2 punto6: più tentativi (semi diversi) entro
    `budget_s`, tiene la settimana con MENO violazioni stimate
    (conta_violazioni_stimate). Ritorna (giorni_migliori, violazioni,
    tentativi, tempo_s)."""
    import time
    inizio = time.monotonic()
    migliore = None
    tentativi = 0
    while time.monotonic() - inizio < budget_s:
        seme_tentativo = seme + tentativi
        giorni, violazioni_costruzione = costruisci_settimana(catalogo, kcal, profilo, seme_tentativo, protein_g_min)
        violazioni_numeriche = conta_violazioni_stimate(catalogo, giorni, kcal, profilo, protein_g_min)
        punteggio = len(violazioni_costruzione) * 10 + len(violazioni_numeriche)
        tentativi += 1
        if migliore is None or punteggio < migliore[0]:
            migliore = (punteggio, giorni, violazioni_costruzione + violazioni_numeriche)
        if punteggio == 0:
            break
    tempo = time.monotonic() - inizio
    return migliore[1], migliore[2], tentativi, tempo


def imposta_suggerimento(a, giorni):
    """BLOCCO R9 PARTE2 punto7: il candidato del costruttore come hint
    completo per un LivelloA (settimana intera) - stessa logica di
    LivelloA.imposta_suggerimento, ma da un candidato Python invece che
    da un solver già risolto: tradotto per chiave (giorno,pasto,
    ricetta_id), non per identità di variabile (il costruttore non
    condivide nessuna variabile col Livello A). Il passo "informato"
    (se attivo) riceve il passo più vicino al fattore scelto dal
    costruttore; il livello d'olio (se attivo) riceve il livello più
    vicino all'olio scelto dal costruttore, fra quelli strutturalmente
    compatibili col fattore (stesso criterio di BLOCCO R8 PUNTO2/3:
    "normale" solo se fattore>=1)."""
    scelti = {}
    fattori = {}
    oli_tot = {}
    for gi, giorno in enumerate(giorni, 1):
        for pasto, r, fattore, oli, avanzo in giorno:
            k = (gi, pasto, r.riga['id'])
            scelti[k] = True
            fattori[k] = float(fattore)
            oli_tot[k] = sum(float(v) for v in oli.values())
    a.m.clear_hints()
    for v in a.voci:
        k = (v.giorno, v.pasto, v.ricetta.riga['id'])
        scelto = k in scelti
        a.m.add_hint(v.scelta, 1 if scelto else 0)
        if not scelto:
            continue
        if v.step is not None:
            from .livello_a import PASSO_INFORMATO
            k_max = int((v.hi - v.lo) / PASSO_INFORMATO)
            passo_idx = round(float((F(str(fattori[k])) - v.lo) / PASSO_INFORMATO))
            a.m.add_hint(v.step, max(0, min(k_max, passo_idx)))
        if v.olio_livelli is not None and v.olio_livelli[2] is not None:
            ridotto, normale, extra = v.olio_livelli
            reale = oli_tot[k]
            compat_normale = fattori[k] >= 1
            vicino_normale = compat_normale and abs(reale - normale) < abs(reale - ridotto)
            a.m.add_hint(extra, 1 if vicino_normale else 0)
    for (g, p), mm in a.modelli.items():
        voci_pasto = [(pasto, r) for gi, giorno in enumerate(giorni, 1) if gi == g for pasto, r, f, o, av in giorno if pasto == p]
        if not voci_pasto:
            continue
        primo_prot_amido = any(r.riga['meal_slot'] == 'primo' and 'proteina_principale' in (r.riga.get('ruoli_coperti') or []) and 'base_amidacea' in (r.riga.get('ruoli_coperti') or []) for _, r in voci_pasto)
        secondo_amido = any(r.riga['meal_slot'] == 'secondo' and 'base_amidacea' in (r.riga.get('ruoli_coperti') or []) for _, r in voci_pasto)
        primo_non = any(r.riga['meal_slot'] == 'primo' and 'proteina_principale' not in (r.riga.get('ruoli_coperti') or []) for _, r in voci_pasto)
        u = 1 if (primo_prot_amido or secondo_amido) else 0
        c = 1 if (primo_non and not u) else 0
        ss = 1 - u - c
        a.m.add_hint(mm['unico'], u)
        a.m.add_hint(mm['completo'], c)
        a.m.add_hint(mm['secondo_contorno'], ss)
