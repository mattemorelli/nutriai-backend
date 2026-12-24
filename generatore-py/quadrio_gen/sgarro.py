"""Registrazione dei pasti liberi e previsione energetica indipendente dal piano."""
from fractions import Fraction
from math import isfinite

from .calendario import Calendario, PASTI
from .cambio_pasto import (
    _ERRORI_STATO, _cambia_pasti, _errore_input, _giorno_valido, _input_non_valido,
    _leggi_piano, _main,
)

_FONTI = (
    {
        'id': 'PMID 26803805', 'citazione': 'Urban et al., J Acad Nutr Diet, 2016',
        'url': 'https://pubmed.ncbi.nlm.nih.gov/26803805/',
        'descrizione': 'Pasti di ristoranti non di catena, 1205 ± 465 kcal in media.',
    },
    {
        'id': 'PMC6290483', 'citazione': 'Robinson et al., BMJ, 2018',
        'url': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6290483/',
        'descrizione': 'Piatti principali delle catene britanniche, 977 kcal in media.',
    },
)
_DA_CONFERMARE = (
    'Da confermare con Matteo: 1205 kcal come stima centrale di un pasto libero, '
    '7700 kcal/kg per la variazione di peso e la quota ordinaria della colazione usata per la colazione libera, '
    'priva di una fonte specifica.'
)


def _giorni_validi(giorni):
    return (isinstance(giorni, (list, tuple)) and 1 <= len(giorni) <= 3
            and all(_giorno_valido(g) for g in giorni) and len(set(giorni)) == len(giorni))


def _errore_giorni():
    return _errore_input('SGARRO_GIORNI_NON_VALIDI', 'Scegli da uno a tre giorni distinti da 0 a 6.',
                         'Choose one to three distinct days from 0 to 6.')


def imposta_sgarro(piano_corrente, giorni, pasto='cena', *, oggi, profilo=None, kcal=None,
                   catalogo=None, fotografia=None, fotografia_sha256=None,
                   bloccati=None, storico_esiti=None):
    """Applica fino a tre pasti liberi con un solo ricalcolo del futuro."""
    if not _giorni_validi(giorni):
        return {**_errore_giorni(), 'tempo_ms': 0}
    return _cambia_pasti(piano_corrente, giorni, pasto, 'libero', oggi=oggi, multiplo=True,
                        profilo=profilo, kcal=kcal, catalogo=catalogo, fotografia=fotografia,
                        fotografia_sha256=fotografia_sha256, bloccati=bloccati, storico_esiti=storico_esiti)


def previsione_sgarro(piano_corrente, giorni, pasto='cena', *, kcal):
    """Stima lo scostamento dalla quota ordinaria dei pasti indicati."""
    if not _giorni_validi(giorni):
        return _errore_giorni()
    try:
        if pasto not in PASTI or type(kcal) not in (int, float) or not isfinite(kcal) or kcal <= 0:
            raise ValueError('Servono un pasto valido e le kcal giornaliere di profilo.')
        scelta, stati, _ = _leggi_piano(piano_corrente)
        for giorno in giorni:
            stato = stati[giorno + 1][pasto]
            if stato in ('fuori', 'non_richiesto'):
                return _errore_input(*_ERRORI_STATO[stato])
    except (ValueError, KeyError, TypeError, OverflowError) as exc:
        return _input_non_valido(exc)

    minima = piano_corrente['copertura'].get('quota_pasti') == 'minima'
    quota = Fraction(str(kcal)) * Calendario(stati, scelta=scelta, kcal=kcal, quota_minima=minima).quota_pasto(pasto)
    centrale, minimo = (quota, quota) if pasto == 'colazione' else (1205, 977)
    stima = {'centrale': centrale, 'min': minimo, 'max': centrale}
    surplus = {k: v - quota for k, v in stima.items()}
    settimanale = {k: v * len(giorni) for k, v in surplus.items()}
    return {
        'esito': 'previsione',
        'sgarri': [
            {'giorno': g, 'pasto': pasto, 'quota_normale_kcal': float(quota),
             'stima_kcal': {k: float(v) for k, v in stima.items()},
             'surplus_kcal': {k: float(v) for k, v in surplus.items()}}
            for g in giorni
        ],
        'surplus_settimanale_kcal': {k: float(v) for k, v in settimanale.items()},
        'variazione_peso_kg': {k: float(v / 7700) for k, v in settimanale.items()},
        'da_confermare': _DA_CONFERMARE,
        'fonti': [dict(fonte) for fonte in _FONTI],
    }


if __name__ == '__main__':
    _main(imposta_sgarro)
