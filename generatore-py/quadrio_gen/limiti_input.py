"""Limiti di input del generatore (Blocco 8 B e C).

Per valori validi non cambia nulla: `controlla` restituisce None e `limita_kcal`
restituisce la richiesta identica. I campi assenti non vengono controllati
(il perimetro minimo resta in `ab.verifica_profilo`).

Soglie scelte da Matteo nelle istruzioni del lavoro finale (non derivano da una
fonte clinica): eta 18-100, peso 40-220 kg, altezza 140-210 cm, attivita al
massimo 2 ore al giorno, 'dimagrire' non ammesso sotto BMI 18,5, nessun piano
sotto BMI 16, piano limitato a 5.000 kcal. La soglia di BMI 18,5 e' quella
dell'OMS per il sottopeso; non e' stata riverificata qui sul testo originale.
"""
import copy
import math
from fractions import Fraction

ETA = (18, 100)
PESO_KG = (40, 220)
ALTEZZA_CM = (140, 210)
ATTIVITA_ORE_GIORNO_MAX = 2
BMI_MIN_DIMAGRIRE = Fraction(37, 2)  # 18,5
BMI_GRAVE = 16
KCAL_MAX = 5000

_CAMPI = (
    ('eta', 'età', 'age', ETA, 'anni', 'years'),
    ('peso_kg', 'peso', 'weight', PESO_KG, 'kg', 'kg'),
    ('altezza_cm', 'altezza', 'height', ALTEZZA_CM, 'cm', 'cm'),
)
_DIMAGRIRE = ('dimagrire', 'dimagrimento')


def _numero(v):
    return not isinstance(v, bool) and isinstance(v, (int, float))


def _nonfinito(v):
    return _numero(v) and not math.isfinite(v)


def _kcal_non_valide(valore):
    it = 'Il valore delle calorie non è valido. Controlla di averlo scritto bene.'
    en = 'The calories value is not valid. Please check it was typed correctly.'
    return _errore('kcal', None, it, en, {}, {'azione': 'correggere_il_valore'})


def _fuori(codice_campo, nome_it, nome_en, valore, minimo, massimo, unita_it, unita_en):
    # NaN/inf: nel JSON dell'errore (allow_nan=False) il valore diventa None
    non_finito = _nonfinito(valore)
    if non_finito:
        valore, mostra = None, 'non valido'
    else:
        mostra = f'{valore} {unita_it}'
    mostra_en = 'not valid' if non_finito else f'{valore} {unita_en}'
    if massimo is None:
        it = (f'Per ora possiamo registrare al massimo {minimo} {unita_it} di {nome_it} al giorno. '
              f'Controlla il valore: se è corretto, parlane con il tuo medico o allenatore.')
        en = (f'For now we can record at most {minimo} {unita_en} of {nome_en} per day. '
              f'Please check the value: if it is correct, talk to your doctor or coach.')
        limiti = {'limite_max': minimo}
    else:
        it = (f'Il valore di {nome_it} ({mostra}) è fuori dall\'intervallo che possiamo gestire, '
              f'da {minimo} a {massimo} {unita_it}. Controlla di averlo scritto bene.')
        en = (f'The {nome_en} value ({mostra_en}) is outside the range we can handle, '
              f'{minimo} to {massimo} {unita_en}. Please check it was typed correctly.')
        limiti = {'limite_min': minimo, 'limite_max': massimo}
    return _errore(codice_campo, valore, it, en, limiti,
                   {'azione': 'correggere_il_valore'})


def _errore(campo, valore, frase, frase_en, limiti, proposta):
    return {'versione_formato': 1, 'esito': 'errore_input', 'giorni': [], 'avvisi': [], 'tempo_ms': 0,
            'motivo': {'codice': 'INPUT_FUORI_LIMITE', 'campo': campo, 'valore': valore, **limiti,
                       'frase': frase, 'frase_en': frase_en, 'spiegazione': [frase],
                       'proposta': proposta}}


def bmi_confronto(peso, altezza_cm, soglia):
    """peso/altezza^2 confrontato con `soglia` in aritmetica esatta: -1 sotto, 0 uguale, 1 sopra."""
    sinistra = Fraction(str(peso)) * 10000
    destra = Fraction(soglia) * Fraction(str(altezza_cm)) ** 2
    return (sinistra > destra) - (sinistra < destra)


def _valore(richiesta, chiave):
    profilo = richiesta.get('profilo') or {}
    return profilo.get(chiave, richiesta.get(chiave))


def controlla(richiesta):
    """None se i limiti sono rispettati; altrimenti l'esito completo (errore_input o impossibile)."""
    for chiave, nome_it, nome_en, (lo, hi), u_it, u_en in _CAMPI:
        v = _valore(richiesta, chiave)
        if _nonfinito(v) or (_numero(v) and not lo <= v <= hi):
            return _fuori(chiave, nome_it, nome_en, v, lo, hi, u_it, u_en)
    ore = _valore(richiesta, 'attivita_ore_giorno')
    if _nonfinito(ore) or (_numero(ore) and ore > ATTIVITA_ORE_GIORNO_MAX):
        return _fuori('attivita_ore_giorno', 'attività fisica', 'physical activity', ore,
                      ATTIVITA_ORE_GIORNO_MAX, None, 'ore', 'hours')
    if _nonfinito(richiesta.get('kcal')) or _nonfinito((richiesta.get('profilo') or {}).get('kcal')):
        return _kcal_non_valide(None)
    peso, altezza = _valore(richiesta, 'peso_kg'), _valore(richiesta, 'altezza_cm')
    if not (_numero(peso) and _numero(altezza)):
        return None
    if bmi_confronto(peso, altezza, BMI_GRAVE) < 0:
        return _sottopeso_grave(richiesta)
    obiettivo = _valore(richiesta, 'obiettivo')
    if obiettivo in _DIMAGRIRE and bmi_confronto(peso, altezza, BMI_MIN_DIMAGRIRE) < 0:
        it = ('Con il tuo peso e la tua altezza non possiamo proporre un piano per dimagrire: '
              'sarebbe meglio non perdere altro peso. Ti proponiamo un piano per mantenere il peso.')
        en = ('With your weight and height we cannot offer a weight-loss plan: it would be better '
              'not to lose more weight. We suggest a plan to maintain your weight instead.')
        return _errore('obiettivo', obiettivo, it, en,
                       {'bmi_minimo_dimagrire': 18.5}, {'obiettivo': 'mantenere'})
    return None


def _sottopeso_grave(richiesta):
    it = ('Con il peso e l\'altezza che hai indicato non ti proponiamo un piano: ti consigliamo '
          'di parlarne con un medico, che può seguirti con calma e nel modo giusto per te.')
    en = ('With the weight and height you entered we are not offering a plan: we recommend '
          'talking to a doctor, who can support you in the way that is right for you.')
    return {'versione_formato': 1, 'esito': 'impossibile', 'stato_ricerca': 'nessun_piano',
            'ricerca_esaurita': True, 'giorni': [], 'avvisi': [], 'micronutrienti': [],
            'gradino': None, 'concessioni': [], 'tempo_ms': 0, 'diagnostica': {},
            'seme': richiesta.get('seme'), 'protein_g_min': richiesta.get('protein_g_min'),
            'motivo': {'codice': 'GRAVE_SOTTOPESO_MEDICO', 'bmi_soglia': BMI_GRAVE,
                       'frase': it, 'frase_en': en, 'spiegazione': [it],
                       'consiglio': 'consultare_un_medico'}}


def avviso_limite_5000(kcal_richieste):
    it = ('Le calorie richieste superano le 5.000 al giorno: abbiamo preparato il piano a 5.000, '
          'il massimo che gestiamo. Se la tua attività richiede di più, valuta con un professionista.')
    en = ('The calories requested are above 5,000 per day: we prepared the plan at 5,000, '
          'the maximum we handle. If your activity needs more, please check with a professional.')
    return {'codice': 'LIMITE_5000_KCAL_ATLETI', 'kcal_richieste': kcal_richieste,
            'kcal_piano': KCAL_MAX, 'frase': it, 'frase_en': en}


def limita_kcal(richiesta):
    """(richiesta, avviso): sopra 5.000 kcal una copia con 5.000; altrimenti la stessa richiesta e None."""
    # si guarda request['kcal'] (non profilo.kcal) perche' prepara_richiesta sovrascrive profilo.kcal con request.kcal
    kcal = richiesta.get('kcal')
    if not (_numero(kcal) and kcal > KCAL_MAX):
        return richiesta, None
    r = copy.deepcopy(richiesta)
    r['kcal'] = KCAL_MAX
    if _numero((r.get('profilo') or {}).get('kcal')):
        r['profilo']['kcal'] = KCAL_MAX
    return r, avviso_limite_5000(kcal)
