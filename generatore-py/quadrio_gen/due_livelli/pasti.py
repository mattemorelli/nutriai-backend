"""BLOCCO R7 PARTE1: pasti validi precomposti, per casella.

Idea del blocco (notte.md): invece di dare al Livello A i piatti sciolti,
gli diamo l'elenco dei pasti GIA' validi per quella casella (colazione,
spuntino, pranzo, pranzo portato da casa, cena, giorno senza cucina) -
le regole di un SOLO pasto (struttura del modello, un solo amido, pane
solo accanto a secondo/contorno, olio <=15g/pasto, tempo, attrezzi,
trasportabilita', esclusioni/allergie, solo piatti italiani) si
rispettano per costruzione, qui, UNA VOLTA per profilo - non ad ogni
tentativo del solver.

Replica ESATTA delle regole di _pasto() (livello_a.py), non una versione
nuova: stessa definizione di "ammessi" (catalogo.ammesse, gia' filtra
dieta/allergie/solo Italia), stessi filtri di slot/tempo/trasportabilita',
stessa struttura unico/completo/secondo_contorno (vedi metadati.py,
modello()). L'unica regola ASSENTE da _pasto() e aggiunta qui perche' il
brief la chiede esplicitamente per questo blocco: gli ATTREZZI (mai
filtrati nel motore due_livelli di oggi, solo nel livello AB piu' vecchio,
ab.py - stessa formula, set(d['attrezzi'])<=set(profilo['attrezzi'])).
"""
from dataclasses import dataclass, field
from fractions import Fraction as F
from math import ceil, floor
from .. import regole as R
from ..catalogo import CAMPI
from ..metadati import minuti_pasto, pranzo_fuori_il
from .livello_a import _fattori, _nutrienti_oli, _pane_grammi, olio_minimo_raggiungibile, _livelli_olio

LIMITE_PASTI_CASELLA = 50_000


@dataclass(frozen=True)
class Pasto:
    """Un pasto valido e completo: le voci (ricette) scelte, il modello
    (None per colazione/spuntino), il livello d'olio (se olio_a_livelli -
    "il livello fa parte del pasto", brief punto1), e l'intervallo
    necessario di ogni nutriente SU TUTTO l'intervallo di fattori ammessi
    di ciascuna ricetta (mai piu' stretto del vero - stessa garanzia di
    _nut_bounds/_termini in livello_a.py, nessuna formula nuova)."""
    tipo: str
    modello: object  # 'unico'|'completo'|'secondo_contorno'|None
    piatti: tuple  # tuple di Ricetta
    olio_livello: tuple  # ((food_id, valore_intero, e_normale), ...) se olio_a_livelli, altrimenti ()
    nut_hi: dict
    nut_lo: dict
    pane_lo: F
    tempo_min: int
    dish_ids: frozenset  # per il controllo "stesso piatto max 2 a settimana" - id delle ricette (non ingredienti)
    ingredienti: frozenset  # per "stesso ingrediente max 2 portate al giorno"
    verdura: bool  # se contiene almeno un piatto/ingrediente con ruolo verdura (per il controllo gia' soddisfatto)
    amido: bool


def _ingredienti_contati(catalogo, piatti):
    esclusi = set(R.INGREDIENTE_FOOD_ESCLUSI)
    out = set()
    for r in piatti:
        for i in r.ingredienti:
            if i['food_id'] in esclusi or catalogo.classificazione[i['food_id']]['gruppo'] in R.INGREDIENTE_GRUPPI_ESCLUSI:
                continue
            out.add(i['food_id'])
    return out


def _olio_termine_pasto(catalogo, r, olio_a_livelli):
    """Stesso calcolo di LivelloA._olio_termine, ma su una Ricetta sola
    (non una VoceA): (costante, coefficiente_lo) per il contributo minimo
    raggiungibile d'olio - qui serve solo il MASSIMO (vincolo <=15g/pasto
    a livello di pasto intero), quindi il minimo necessario a Livello B
    (vedi olio_minimo_raggiungibile) non e' pertinente qui; usiamo invece
    il massimo possibile (proporzionale*hi, o il livello "normale" se
    olio_a_livelli) per garantire che il tetto sia rispettato SEMPRE,
    qualunque fattore scelga poi il Livello B."""
    lo, hi = _fattori(catalogo, r)
    if not r.oli:
        return F(0)
    if olio_a_livelli:
        livelli = _livelli_olio(catalogo, r)
        if livelli is None:
            return F(0)
        _, normale = livelli
        return F(normale)
    proporzionale = sum((F(str(i['grams'])) for i in r.oli), F(0))
    return proporzionale * hi


def _nut_bounds_pasto(catalogo, r):
    lo, hi = _fattori(catalogo, r)
    oli = _nutrienti_oli(catalogo, r)
    nut_hi = {k: ceil(r.nutrienti_base[k] * hi) for k in CAMPI}
    nut_lo = {k: floor((r.nutrienti_base[k] - oli[k]) * lo) for k in CAMPI}
    pane_lo = floor(_pane_grammi(catalogo, r) * lo)
    return nut_hi, nut_lo, pane_lo


def _ammessi_per_casella(catalogo, profilo, ammessi, tipo, budget, trasportabile_richiesto):
    """Stessi filtri di _pasto() (livello_a.py) PIU' gli attrezzi (brief
    punto1, non presenti nel motore due_livelli di oggi - vedi ab.py)."""
    main = tipo in ('pranzo', 'cena')
    out = []
    attrezzi_posseduti = set(profilo.get('attrezzi', []))
    for r in ammessi:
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
        if tipo == 'colazione' and any(catalogo.classificazione[i['food_id']]['gruppo'] == 'pane' and i['grams'] > 0 for i in r.ingredienti):
            continue
        if trasportabile_richiesto and d.get('trasportabile') is not True:
            continue
        if (0 if r.pronto else d['prep_min']) > budget:
            continue
        # BLOCCO R7: nessuna ricetta del catalogo ha 'attrezzi' popolato
        # (verificato: 0/tutte le ricette, campo sempre None) - un
        # requisito mai dichiarato non puo' escludere un piatto (ab.py,
        # il livello legacy con questa stessa regola, la tratterebbe come
        # "vietato sempre": su questo catalogo azzererebbe ogni casella,
        # quindi non e' il comportamento inteso qui). "Nessun requisito
        # dichiarato" = sempre ammesso; un requisito dichiarato (lista non
        # vuota) deve restare dentro cio' che il profilo possiede.
        attrezzi_richiesti = d.get('attrezzi')
        if isinstance(attrezzi_richiesti, list) and not set(attrezzi_richiesti) <= attrezzi_posseduti:
            continue
        out.append(r)
    return out


class _LimiteSuperato(Exception):
    """Segnala solo che la casella ha superato LIMITE_PASTI_CASELLA - non
    trasporta il conteggio esatto (brief punto3: fermarsi, non contare
    fino alla fine, una casella sopra il limite non si implementa)."""


def _e_amido(catalogo, r):
    gr = {catalogo.classificazione[i['food_id']]['gruppo'] for i in r.ingredienti}
    return 'base_amidacea' in (r.riga.get('ruoli_coperti') or []) or bool(gr.intersection(R.GRUPPI_PANE))


def _e_verdura(r):
    return 'verdura' in (r.riga.get('ruoli_coperti') or [])


def _vietato_a_cena(catalogo, r, tipo):
    """Stessa regola di _vincoli_settimana (livello_a.py): a cena, un
    contorno (o un primo/secondo che contiene pane) "amido" e' ammesso
    SOLO se e' pane/patate e non appartiene anche a un altro gruppo
    amidaceo (pasta_riso, polenta, farine, fette biscottate, cereali,
    biscotti)."""
    if tipo != 'cena':
        return False
    if not _e_amido(catalogo, r):
        return False  # BLOCCO R9: la regola originale (livello_a.py) si applica SOLO ai piatti amido - un bug di BLOCCO R7 ometteva questo controllo, vietando anche la verdura.
    gr = {catalogo.classificazione[i['food_id']]['gruppo'] for i in r.ingredienti}
    d = r.riga
    if not (d['meal_slot'] == 'contorno' or gr.intersection(R.GRUPPI_PANE)):
        return False
    return not gr.intersection(R.GRUPPI_PANE + R.GRUPPI_PATATE) or bool(gr.intersection(R.ALTRI_GRUPPI_AMIDACEI))


def _costruisci_pasto(catalogo, tipo, modello, piatti, olio_a_livelli, budget):
    """Da una lista di Ricetta (già filtrate per il modello), verifica
    tempo/olio/amido/verdura e costruisce il Pasto se tutto torna,
    altrimenti None - stessa aritmetica di _pasto()/_vincoli_settimana
    (livello_a.py), nessuna formula nuova."""
    tempo = sum(0 if r.pronto else r.riga['prep_min'] for r in piatti)
    if tempo > budget:
        return None
    if sum(1 for r in piatti if _e_amido(catalogo, r)) > R.AMIDO_PORTATE_MAX:
        return None
    if not any(_e_verdura(r) for r in piatti):
        return None
    olio_termine = F(0)
    olio_livello = []
    for r in piatti:
        if not r.oli:
            continue
        olio_termine += _olio_termine_pasto(catalogo, r, olio_a_livelli)
        if olio_a_livelli:
            livelli = _livelli_olio(catalogo, r)
            if livelli is not None:
                ridotto, normale = livelli
                olio_livello.append((r.riga['id'], ridotto, normale))
    if olio_termine > R.OLIO_PASTO:
        return None
    nut_hi = {k: 0 for k in CAMPI}
    nut_lo = {k: 0 for k in CAMPI}
    pane_lo = F(0)
    for r in piatti:
        hi_r, lo_r, pane_r = _nut_bounds_pasto(catalogo, r)
        for k in CAMPI:
            nut_hi[k] += hi_r[k]
            nut_lo[k] += lo_r[k]
        pane_lo += pane_r
    return Pasto(
        tipo=tipo, modello=modello, piatti=tuple(piatti), olio_livello=tuple(olio_livello),
        nut_hi=nut_hi, nut_lo=nut_lo, pane_lo=pane_lo, tempo_min=tempo,
        dish_ids=frozenset(r.riga['id'] for r in piatti),
        ingredienti=frozenset(_ingredienti_contati(catalogo, piatti)),
        verdura=True, amido=sum(1 for r in piatti if _e_amido(catalogo, r)) > 0,
    )


def _enumera_principale(catalogo, profilo, ammessi, tipo, budget, trasportabile_richiesto, olio_a_livelli, limite):
    """pranzo/cena: le tre forme (unico, completo, secondo_contorno) di
    metadati.py/modello() - vedi notte.md per la derivazione dalle
    constraint esatte di _pasto()/_vincoli_settimana."""
    candidati = _ammessi_per_casella(catalogo, profilo, ammessi, tipo, budget, trasportabile_richiesto)
    primi = [r for r in candidati if r.riga['meal_slot'] == 'primo']
    secondi = [r for r in candidati if r.riga['meal_slot'] == 'secondo']
    contorni = [r for r in candidati if r.riga['meal_slot'] == 'contorno']
    primi_prot = [r for r in primi if 'proteina_principale' in (r.riga.get('ruoli_coperti') or [])]
    primi_non = [r for r in primi if 'proteina_principale' not in (r.riga.get('ruoli_coperti') or [])]
    contorni_ok = [r for r in contorni if not _vietato_a_cena(catalogo, r, tipo)]
    contorni_verdura = [r for r in contorni_ok if r.gruppo_contorno == 'verdura']
    contorni_base = [r for r in contorni_ok if r.gruppo_contorno == 'base']
    contorni_pane = [r for r in contorni_ok if r.gruppo_contorno == 'pane']

    pasti = []
    contatore = 0

    def aggiungi(modello, nucleo, con_base):
        nonlocal contatore
        opzioni_verdura = [None] + contorni_verdura
        opzioni_pane = [None] + contorni_pane
        opzioni_base = [None] + contorni_base if con_base else [None]
        for v in opzioni_verdura:
            for b in opzioni_base:
                for pn in opzioni_pane:
                    contatore += 1
                    if contatore > limite:
                        raise _LimiteSuperato()
                    piatti = list(nucleo) + [x for x in (v, b, pn) if x is not None]
                    p = _costruisci_pasto(catalogo, tipo, modello, piatti, olio_a_livelli, budget)
                    if p is not None:
                        pasti.append(p)

    for anchor in secondi:
        if _vietato_a_cena(catalogo, anchor, tipo):
            continue
        if 'base_amidacea' in (anchor.riga.get('ruoli_coperti') or []):
            aggiungi('unico', [anchor], con_base=False)
        aggiungi('secondo_contorno', [anchor], con_base=True)
        for pn in primi_non:
            aggiungi('completo', [anchor, pn], con_base=False)
    for anchor in primi_prot:
        if 'base_amidacea' in (anchor.riga.get('ruoli_coperti') or []):
            aggiungi('unico', [anchor], con_base=False)
    return pasti


def _enumera_semplice(catalogo, profilo, ammessi, tipo, budget, olio_a_livelli, limite, vuoto_ammesso):
    """colazione (esattamente1 piatto) e spuntino (0o1 piatto) - nessuna
    combinazione, un solo piatto per pasto, nessun amido/verdura da
    verificare (regole di _pasto(): sum(scelta)==1 per colazione,
    sum(scelta)<=1 per spuntino - niente altro struttura da rispettare)."""
    candidati = _ammessi_per_casella(catalogo, profilo, ammessi, tipo, budget, False)
    pasti = []
    if vuoto_ammesso:
        pasti.append(Pasto(tipo=tipo, modello=None, piatti=(), olio_livello=(), nut_hi={k: 0 for k in CAMPI},
                            nut_lo={k: 0 for k in CAMPI}, pane_lo=F(0), tempo_min=0, dish_ids=frozenset(),
                            ingredienti=frozenset(), verdura=True, amido=False))
    for r in candidati:
        if len(pasti) + 1 > limite:
            raise _LimiteSuperato()
        olio_termine = _olio_termine_pasto(catalogo, r, olio_a_livelli) if r.oli else F(0)
        if olio_termine > R.OLIO_PASTO:
            continue
        nut_hi, nut_lo, pane_lo = _nut_bounds_pasto(catalogo, r)
        olio_livello = ()
        if olio_a_livelli and r.oli:
            livelli = _livelli_olio(catalogo, r)
            if livelli is not None:
                olio_livello = ((r.riga['id'], livelli[0], livelli[1]),)
        pasti.append(Pasto(
            tipo=tipo, modello=None, piatti=(r,), olio_livello=olio_livello, nut_hi=nut_hi, nut_lo=nut_lo,
            pane_lo=pane_lo, tempo_min=0 if r.pronto else r.riga['prep_min'],
            dish_ids=frozenset([r.riga['id']]), ingredienti=frozenset(_ingredienti_contati(catalogo, [r])),
            verdura=_e_verdura(r), amido=_e_amido(catalogo, r),
        ))
    return pasti


def genera_pasti(catalogo, profilo, kcal, tipo_casella, budget, olio_a_livelli=False,
                  trasportabile_richiesto=False, solo_pronti=False, limite=LIMITE_PASTI_CASELLA):
    """Punto d'ingresso di PARTE1. `tipo_casella` in ('colazione',
    'spuntino','pranzo','cena'); `trasportabile_richiesto=True` per
    "pranzo portato da casa"; `solo_pronti=True` per "giorno senza
    cucina" (le uniche scelte valide SENZA dipendere da un avanzo
    preparato in un giorno precedente - l'avanzo stesso resta una regola
    CROSS-pasto, PARTE3 punto6, non precomponibile qui).

    Rilancia _LimiteSuperato se la casella supera `limite` pasti (brief
    punto3: non implementare una riduzione, solo fermarsi e proporla).
    """
    ammessi = catalogo.ammesse(profilo)
    if solo_pronti:
        ammessi = [r for r in ammessi if r.pronto]
    if tipo_casella in ('colazione', 'spuntino'):
        vuoto = tipo_casella == 'spuntino'
        return _enumera_semplice(catalogo, profilo, ammessi, tipo_casella, budget, olio_a_livelli, limite, vuoto)
    return _enumera_principale(catalogo, profilo, ammessi, tipo_casella, budget, trasportabile_richiesto, olio_a_livelli, limite)


# BLOCCO R7, riduzione4 ("ancora precomposta", decisa con Matteo dopo il
# controllo sui giorni senza cucina - vedi notte.md): pranzo/cena
# esplodono per via del PRODOTTO ancora×primi_non×verdura×base×pane, non
# per l'ancora da sola (36 ancore "unico" + 165 ancore "secondo_contorno/
# completo" su P01, ben dentro il limite). Si precompone SOLO l'ancora
# (primo proteico o secondo, con le regole che riguardano SOLO l'ancora:
# tempo, attrezzi, olio del proprio livello, esclusioni); i contorni
# restano booleani separati nel Livello A (PARTE3), con la compatibilita'
# ancora<->contorno espressa come TABELLA PER CATEGORIA (non per coppia
# di piatti): vedi `CATEGORIA_ANCORA` sotto.

@dataclass(frozen=True)
class Ancora:
    """Un'ancora valida: il primo proteico o il secondo che da solo
    determina il modello del pasto (vedi CATEGORIA_ANCORA). Stesso
    intervallo nutrizionale "su tutto il fattore ammesso" del Pasto."""
    tipo: str  # 'pranzo'|'cena'
    slot: str  # 'primo'|'secondo'
    amido: bool  # True = ammette SOLO verdura come contorno (modello "unico"); False = ammette anche un amido accompagnatore
    piatto: object  # Ricetta
    olio_livello: tuple
    nut_hi: dict
    nut_lo: dict
    pane_lo: F
    tempo_min: int
    dish_id: str
    ingredienti: frozenset
    verdura: bool


# Tabella di compatibilita' per CATEGORIA (brief punto5): quali categorie
# di contorno un'ancora ammette, secondo il proprio tratto `amido`. Non
# una regola per coppia di piatti - la stessa riga vale per OGNI ancora
# con lo stesso valore di `amido`.
#   - amido=True (l'ancora e' già proteina_principale+base_amidacea,
#     "piatto unico" per costruzione - metadati.py/modello()): un solo
#     amido per pasto e' già usato dall'ancora stessa, quindi NESSUN
#     accompagnamento amidaceo (ne' primo non-proteico, ne' contorno
#     base, ne' contorno pane) - solo verdura.
#   - amido=False (l'ancora e' un secondo non amidaceo): verdura SEMPRE
#     ammessa; in piu' AL MASSIMO UNO fra {primo non proteico (->
#     "completo"), contorno base, contorno pane} - stesso "un solo
#     amido" (AMIDO_PORTATE_MAX), stessa esclusione cena su amidacei non
#     pane/patate (_vietato_a_cena, applicata a monte sui candidati).
CATEGORIA_ANCORA = {
    True: {'verdura': True, 'primo_non_proteico': False, 'contorno_base': False, 'contorno_pane': False},
    False: {'verdura': True, 'primo_non_proteico': True, 'contorno_base': True, 'contorno_pane': True},
}


def genera_ancore(catalogo, profilo, kcal, tipo, budget, olio_a_livelli=False, trasportabile_richiesto=False):
    """Le ancore valide per (tipo, budget) - primi proteici e secondi
    ammessi, ciascuno con la propria categoria (vedi CATEGORIA_ANCORA).
    Un primo proteico SENZA base_amidacea non e' mai un'ancora valida:
    non potrebbe soddisfare nessun modello (unico richiede l'amido
    sull'ancora stessa; completo/secondo_contorno richiedono un
    secondo, non un primo, come ancora) - scartato, non e' "zero
    pasti/impossibile", e' semplicemente un piatto inutilizzabile come
    ancora con le regole attuali (verificato: 2/27 primi_prot su P01)."""
    ammessi = catalogo.ammesse(profilo)
    candidati = _ammessi_per_casella(catalogo, profilo, ammessi, tipo, budget, trasportabile_richiesto)
    primi_prot = [r for r in candidati if r.riga['meal_slot'] == 'primo' and 'proteina_principale' in (r.riga.get('ruoli_coperti') or [])]
    secondi = [r for r in candidati if r.riga['meal_slot'] == 'secondo' and not _vietato_a_cena(catalogo, r, tipo)]
    ancore = []
    for r in primi_prot:
        if not _e_amido(catalogo, r):
            continue  # inutilizzabile come ancora, vedi docstring.
        ancore.append(_ancora_da_ricetta(catalogo, tipo, 'primo', r, olio_a_livelli))
    for r in secondi:
        ancore.append(_ancora_da_ricetta(catalogo, tipo, 'secondo', r, olio_a_livelli))
    return ancore


def _ancora_da_ricetta(catalogo, tipo, slot, r, olio_a_livelli):
    nut_hi, nut_lo, pane_lo = _nut_bounds_pasto(catalogo, r)
    olio_livello = ()
    if olio_a_livelli and r.oli:
        livelli = _livelli_olio(catalogo, r)
        if livelli is not None:
            olio_livello = ((r.riga['id'], livelli[0], livelli[1]),)
    return Ancora(
        tipo=tipo, slot=slot, amido=_e_amido(catalogo, r), piatto=r, olio_livello=olio_livello,
        nut_hi=nut_hi, nut_lo=nut_lo, pane_lo=pane_lo, tempo_min=0 if r.pronto else r.riga['prep_min'],
        dish_id=r.riga['id'], ingredienti=frozenset(_ingredienti_contati(catalogo, [r])), verdura=_e_verdura(r),
    )
