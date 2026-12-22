"""Calibrazione del fabbisogno sulle pesate reali (Blocco 8 A).

Funzione pura: nessun accesso a database o rete, nessun effetto sul generatore.
Chi la chiama (l'app) decide se salvare le kcal corrette.

Metodo
------
1. Le pesate dello stesso giorno si mediano; si ordinano per data.
2. Controlli: servono almeno 14 giorni di pesate (almeno 6 pesate), nessun
   buco oltre 7 giorni, nessun valore fuori 40-220 kg (come i limiti di input),
   nessun salto oltre 3 kg fra pesate a meno di 8 giorni (copre i refusi tipo
   7,5 al posto di 75), nessun rumore eccessivo. Se un controllo fallisce NON
   si corregge nulla e si dice perche'.
3. Media mobile a 7 giorni sulle pesate (solo finestre intere, cioe' interamente
   dentro la serie, con almeno 3 pesate). La
   tendenza e' la variazione fra la prima e l'ultima media mobile divisa per
   il tempo fra i BARICENTRI temporali delle due finestre (data media delle
   pesate che le compongono), non fra le date delle pesate: la media mobile
   e' centrata circa 3 giorni prima della sua data e la prima finestra ne ha
   meno, quindi dividere per le date sottostimava la tendenza di circa il 13%.
   Su una serie lineare senza rumore il metodo restituisce la pendenza esatta.
4. Bilancio osservato = tendenza (kg/giorno) * 7.700 kcal/kg. Spesa stimata =
   kcal attuali - bilancio osservato. kcal ideali = spesa stimata + bilancio
   voluto dall'obiettivo (stessi ritmi settimanali di fabbisogno.js:
   dimagrire -0,6% del peso a settimana, mantenere 0, aumentare +0,25%).
5. La correzione e' limitata a 100 kcal al giorno per chiamata (passo
   massimo; l'app deve chiamare al massimo una volta a settimana, oppure
   passare `ultima_correzione`: se sono passati meno di 7 giorni dall'ultima
   pesata considerata si risponde NESSUNA_CORREZIONE_TROPPO_PRESTO), arrotondata a 10 kcal, ignorata se sotto 50 kcal
   (gia' in linea) e mai sotto i minimi sicuri (1.200 kcal come in
   fabbisogno.js; il basale se fornito) ne' sopra 5.000.

Fonti (verificate su Europe PMC il 2026-12-20)
-----------------------------------------------
- Wishnofsky M. "Caloric equivalents of gained or lost weight." Am J Clin Nutr.
  1958;6(5):542-546. PMID 13594881. DOI 10.1093/ajcn/6.5.542.
  Origine della regola ~7.700 kcal per kg di peso perso o preso (3.500 kcal/lb).
- Hall KD, Sacks G, Chandramohan D, Chow CC, Wang YC, Gortmaker SL, Swinburn BA.
  "Quantification of the effect of energy imbalance on bodyweight."
  Lancet. 2011;378(9793):826-837. PMID 21872751. DOI 10.1016/S0140-6736(11)60812-X.
  Mostra che la regola statica sovrastima il cambiamento nel lungo periodo:
  per questo la correzione e' a passi piccoli, ripetibili ogni settimana,
  e non una conversione unica di grande entita'.
Da verificare (non fonti): i valori 100 kcal/settimana, 50 kcal di zona morta,
3 kg di salto, 7 giorni di buco e 1 kg di rumore sono scelte prudenziali
di progetto, non derivate da uno studio.
"""
import datetime
import math
import statistics

KCAL_PER_KG = 7700
MIN_GIORNI = 14
MIN_PESATE = 6
MAX_BUCO_GIORNI = 7
MAX_SALTO_KG = 3.0
FINESTRA_GIORNI = 7
PESO_MIN, PESO_MAX = 40, 220
PASSO_MAX_KCAL = 100
ZONA_MORTA_KCAL = 50
ARROTONDA_KCAL = 10
MINIMO_SICURO_KCAL = 1200
MASSIMO_KCAL = 5000
GIORNI_FRA_CORREZIONI = 7
MIN_PESATE_FINESTRA = 3
RUMORE_MAX_KG = 1.0
BILANCIO_MAX_KCAL = 1500
RITMO_SETTIMANALE = {'dimagrire': -0.006, 'mantenere': 0.0, 'aumentare': 0.0025}
_ALIAS = {'dimagrimento': 'dimagrire', 'mantenimento': 'mantenere', 'massa': 'aumentare'}

FONTI = (
    {'id': 'PMID 13594881', 'citazione': 'Wishnofsky M. Caloric equivalents of gained or lost weight. '
     'Am J Clin Nutr 1958;6(5):542-546. DOI 10.1093/ajcn/6.5.542'},
    {'id': 'PMID 21872751', 'citazione': 'Hall KD, Sacks G, Chandramohan D, Chow CC, Wang YC, Gortmaker SL, '
     'Swinburn BA. Quantification of the effect of energy imbalance on bodyweight. '
     'Lancet 2011;378(9793):826-837. DOI 10.1016/S0140-6736(11)60812-X'},
)

_TESTI = {
    'CALIBRAZIONE_APPLICATA': (
        'Abbiamo aggiustato le tue calorie giornaliere in base all\'andamento del tuo peso, con un piccolo passo.',
        'We adjusted your daily calories based on how your weight has been changing, with a small step.'),
    'NESSUNA_CORREZIONE_GIA_IN_LINEA': (
        'Il tuo peso sta andando come previsto: lasciamo le calorie invariate.',
        'Your weight is moving as expected: we are keeping your calories unchanged.'),
    'NESSUNA_CORREZIONE_DATI_INSUFFICIENTI': (
        'Servono almeno due settimane di pesate regolari per aggiustare le calorie: continua a pesarti e riproviamo.',
        'We need at least two weeks of regular weigh-ins to adjust your calories: keep weighing in and we will try again.'),
    'NESSUNA_CORREZIONE_BUCHI': (
        'Ci sono troppi giorni senza pesate: con una pesata a settimana almeno, potremo aggiustare le calorie.',
        'There are too many days without weigh-ins: with at least one a week we will be able to adjust your calories.'),
    'NESSUNA_CORREZIONE_DATI_STRANI': (
        'Alcune pesate sembrano insolite (forse un errore di scrittura): controllale e riproviamo, nel frattempo non cambiamo nulla.',
        'Some weigh-ins look unusual (perhaps a typo): please check them and we will try again, meanwhile nothing changes.'),
    'NESSUNA_CORREZIONE_MINIMO_SICURO': (
        'Per la tua sicurezza non scendiamo sotto un minimo di calorie: lasciamo il valore attuale.',
        'For your safety we do not go below a minimum amount of calories: we are keeping your current value.'),
    'NESSUNA_CORREZIONE_TROPPO_PRESTO': (
        'Abbiamo aggiustato le tue calorie da meno di una settimana: aspettiamo qualche giorno per vedere l\'effetto.',
        'We adjusted your calories less than a week ago: let us wait a few days to see the effect.'),
    'NESSUNA_CORREZIONE_KCAL_OLTRE_LIMITE': (
        'Le calorie indicate superano le 5.000 al giorno, il massimo che gestiamo: non le modifichiamo.',
        'The calories provided are above 5,000 per day, the maximum we handle: we are not changing them.'),
    'NESSUNA_CORREZIONE_DATI_NON_VALIDI': (
        'Non riusciamo a leggere le pesate o le calorie indicate: controlla i dati e riproviamo.',
        'We cannot read the weigh-ins or calories provided: please check the data and try again.'),
}


def _esito(codice, kcal, correzione=False, **dettagli):
    it, en = _TESTI[codice]
    return {'correzione': correzione, 'kcal': kcal, 'delta_kcal': (kcal - dettagli['kcal_attuali']) if correzione else 0,
            'motivo': codice, 'frase': it, 'frase_en': en, 'dettagli': dettagli, 'fonti': list(FONTI)}


def _data(v):
    if isinstance(v, datetime.datetime):
        return v.date()
    if isinstance(v, datetime.date):
        return v
    if isinstance(v, str):
        return datetime.date.fromisoformat(v[:10])
    raise ValueError('data non valida')


def _leggi(pesate):
    per_giorno = {}
    for p in pesate:
        d = _data(p['data'])
        kg = p['kg']
        if isinstance(kg, str):
            kg = float(kg.replace(',', '.'))
        if isinstance(kg, bool) or not isinstance(kg, (int, float)) or kg != kg:
            raise ValueError('kg non valido')
        per_giorno.setdefault(d, []).append(float(kg))
    return sorted((d, sum(v) / len(v)) for d, v in per_giorno.items())


def media_mobile(serie, finestra=FINESTRA_GIORNI):
    """Per ogni pesata: (data, media delle pesate negli ultimi `finestra` giorni, quante pesate)."""
    out = []
    for d, _ in serie:
        vicini = [kg for dd, kg in serie if 0 <= (d - dd).days < finestra]
        out.append((d, sum(vicini) / len(vicini), len(vicini)))
    return out


def baricentro(serie, data, finestra=FINESTRA_GIORNI):
    """Giorno medio (come numero, giorni dall'ordinale) delle pesate della finestra che finisce in `data`."""
    giorni = [dd.toordinal() for dd, _ in serie if 0 <= (data - dd).days < finestra]
    return sum(giorni) / len(giorni)


def calibra(pesate, kcal_attuali, obiettivo, *, minimo_kcal=MINIMO_SICURO_KCAL, basale_kcal=None,
            ultima_correzione=None):
    """Restituisce l'esito della calibrazione (dict). Mai un'eccezione per dati strani.

    `ultima_correzione` (opzionale, data o 'AAAA-MM-GG'): se sono passati meno di 7 giorni
    fra quella data e l'ultima pesata, nessuna correzione (NESSUNA_CORREZIONE_TROPPO_PRESTO).
    """
    try:
        obiettivo = _ALIAS.get(obiettivo, obiettivo)
        serie = _leggi(pesate)
        assert obiettivo in RITMO_SETTIMANALE
        assert not isinstance(kcal_attuali, bool) and isinstance(kcal_attuali, (int, float)) and kcal_attuali > 0
        assert math.isfinite(kcal_attuali)
        ultima = None if ultima_correzione is None else _data(ultima_correzione)
    except (ValueError, KeyError, TypeError, AssertionError):
        return _esito('NESSUNA_CORREZIONE_DATI_NON_VALIDI', kcal_attuali, kcal_attuali=kcal_attuali)
    base = {'kcal_attuali': kcal_attuali, 'pesate': len(serie)}
    if kcal_attuali > MASSIMO_KCAL:
        return _esito('NESSUNA_CORREZIONE_KCAL_OLTRE_LIMITE', kcal_attuali, **base)
    if not serie:
        return _esito('NESSUNA_CORREZIONE_DATI_INSUFFICIENTI', kcal_attuali, **base)
    if ultima is not None and 0 <= (serie[-1][0] - ultima).days < GIORNI_FRA_CORREZIONI:
        return _esito('NESSUNA_CORREZIONE_TROPPO_PRESTO', kcal_attuali, **base)
    fuori = [(d.isoformat(), kg) for d, kg in serie if not PESO_MIN <= kg <= PESO_MAX]
    salti = [(b[0].isoformat(), round(b[1] - a[1], 2)) for a, b in zip(serie, serie[1:])
             if (b[0] - a[0]).days <= MAX_BUCO_GIORNI and abs(b[1] - a[1]) > MAX_SALTO_KG]
    if fuori or salti:
        return _esito('NESSUNA_CORREZIONE_DATI_STRANI', kcal_attuali, valori_fuori_intervallo=fuori, salti=salti, **base)
    giorni = (serie[-1][0] - serie[0][0]).days
    if giorni < MIN_GIORNI or len(serie) < MIN_PESATE:
        return _esito('NESSUNA_CORREZIONE_DATI_INSUFFICIENTI', kcal_attuali, giorni=giorni, **base)
    buco = max((b[0] - a[0]).days for a, b in zip(serie, serie[1:]))
    if buco > MAX_BUCO_GIORNI:
        return _esito('NESSUNA_CORREZIONE_BUCHI', kcal_attuali, buco_max_giorni=buco, **base)
    mm = media_mobile(serie)
    rumore = statistics.pstdev([kg - m for (_, kg), (_, m, _) in zip(serie, mm)])
    if rumore > RUMORE_MAX_KG:
        return _esito('NESSUNA_CORREZIONE_DATI_STRANI', kcal_attuali, rumore_kg=round(rumore, 2), **base)
    # solo finestre intere (7 giorni dentro la serie) con almeno 3 pesate: una finestra parziale
    # all'inizio non cancella il rumore e sposterebbe la tendenza
    pieni = [x for x in mm if x[2] >= MIN_PESATE_FINESTRA and (x[0] - serie[0][0]).days >= FINESTRA_GIORNI - 1]
    if len(pieni) >= 2:
        giorni_trend = baricentro(serie, pieni[-1][0]) - baricentro(serie, pieni[0][0])
    else:
        giorni_trend = 0
    if giorni_trend < FINESTRA_GIORNI:
        return _esito('NESSUNA_CORREZIONE_DATI_INSUFFICIENTI', kcal_attuali, giorni=giorni, **base)
    tendenza = (pieni[-1][1] - pieni[0][1]) / giorni_trend  # kg al giorno
    bilancio = tendenza * KCAL_PER_KG
    dettagli = dict(base, giorni=giorni, tendenza_kg_settimana=round(tendenza * 7, 3), bilancio_osservato_kcal=round(bilancio))
    if abs(bilancio) > BILANCIO_MAX_KCAL:
        return _esito('NESSUNA_CORREZIONE_DATI_STRANI', kcal_attuali, **dettagli)
    spesa = kcal_attuali - bilancio
    voluto = RITMO_SETTIMANALE[obiettivo] * pieni[-1][1] * KCAL_PER_KG / 7
    delta = max(-PASSO_MAX_KCAL, min(PASSO_MAX_KCAL, spesa + voluto - kcal_attuali))
    nuove = round((kcal_attuali + delta) / ARROTONDA_KCAL) * ARROTONDA_KCAL
    pavimento = math.ceil(max(minimo_kcal, basale_kcal or 0) / ARROTONDA_KCAL) * ARROTONDA_KCAL
    dettagli.update(spesa_stimata_kcal=round(spesa), minimo_sicuro_kcal=pavimento)
    if delta < 0 and nuove < pavimento:
        nuove = pavimento
        dettagli['limitata_dal_minimo'] = True
        if nuove >= kcal_attuali:
            return _esito('NESSUNA_CORREZIONE_MINIMO_SICURO', kcal_attuali, **dettagli)
    nuove = min(nuove, MASSIMO_KCAL)
    if abs(nuove - kcal_attuali) < ZONA_MORTA_KCAL:
        return _esito('NESSUNA_CORREZIONE_GIA_IN_LINEA', kcal_attuali, **dettagli)
    return _esito('CALIBRAZIONE_APPLICATA', int(nuove), True, **dettagli)
