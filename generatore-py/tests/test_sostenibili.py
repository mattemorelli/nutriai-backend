import copy
import json
from fractions import Fraction

import pytest

from quadrio_gen import ab, due_fasi_calcio, servizio_ab
from quadrio_gen.catalogo import carica
from test_cambio_pasto import base  # noqa: F401  (fixture)
from test_due_fasi_calcio import richiesta_profilo


@pytest.fixture
def richiesta_catalogo():
    req = richiesta_profilo('P01', 66, corrente=True)
    return req, carica(req['fotografia'], req['fotografia_sha256'])


def test_filtra_alimenti_e_piatti_prima_della_ricerca(richiesta_catalogo):
    req, cat = richiesta_catalogo
    vietati = {'171955', '173686', 'nasello_it'}
    assert not vietati & cat.vietati(req['profilo'])
    cat, profilo, componenti = servizio_ab.prepara_richiesta({**req, 'sostenibili': True}, cat)
    assert vietati <= cat.vietati(profilo)
    assert cat.ammesse(profilo)
    assert all(v not in componenti for v in ('componente:' + fid for fid in vietati))
    assert not any(i['food_id'] in vietati for r in cat.ammesse(profilo) for i in r.ingredienti)


def test_richiesta_non_booleana_rifiutata(richiesta_catalogo):
    req, cat = richiesta_catalogo
    with pytest.raises(ValueError, match='sostenibili.*booleano'):
        due_fasi_calcio.genera_due_fasi({**req, 'sostenibili': 'true'}, cat)


def test_piatto_bloccato_incompatibile_restituisce_nessun_piano(richiesta_catalogo):
    req, cat = richiesta_catalogo
    ricetta = next(r for r in cat.ricette if any(i['food_id'] == '171955' for i in r.ingredienti))
    bloccati = [{'giorno': 1, 'pasto': 'cena', 'posizione': 0, 'piatto': {
        'dish_id': ricetta.riga['id'], 'fattore_scala': {'numeratore': 1, 'denominatore': 1},
        'ingredienti': [{'food_id': i['food_id'], 'grammi': i['grams']} for i in ricetta.ingredienti],
    }}]
    out = due_fasi_calcio.genera_due_fasi({**req, 'sostenibili': True, 'bloccati': bloccati}, cat)
    assert out['esito'] == 'impossibile' and out['giorni'] == []
    assert out['motivo']['codice_app'] == 'SOSTENIBILI_INCOMPATIBILI'
    assert out['motivo']['frase'] and out['motivo']['frase_en']
    assert {'171955', '173686', 'nasello_it'} == {a['food_id'] for a in out['sostenibili']['alimenti_esclusi']}
    assert ricetta.riga['id'] in {p['dish_id'] for p in out['sostenibili']['piatti_esclusi']}


def test_spento_e_assente_producono_lo_stesso_modello(richiesta_catalogo):
    req, cat = richiesta_catalogo
    modelli = []
    for richiesta in (req, {**req, 'sostenibili': False, 'riuso_ingredienti': False}):
        catalogo, p, componenti = servizio_ab.prepara_richiesta(richiesta, cat)
        with ab.contesto(p, 0, componenti):
            w = ab.ModelloAB(catalogo, p, req['seme'], Fraction(req['protein_g_min']))
        modelli.append(str(w.m.proto).encode())
    assert modelli[0] == modelli[1]


def _vietati_da_file():
    from pathlib import Path
    percorso = Path(__file__).parents[1] / 'dati' / 'sostenibili.json'
    return {voce['food_id'] for voce in json.loads(percorso.read_text(encoding='utf-8'))}


def test_piano_reale_con_sostenibili_non_contiene_specie_escluse(richiesta_catalogo):
    req, cat = richiesta_catalogo
    vietati = _vietati_da_file()
    assert vietati
    out = due_fasi_calcio.genera_due_fasi({**req, 'sostenibili': True}, cat)
    assert out['esito'] == 'piano', out.get('motivo')
    usati = {i['food_id'] for g in out['giorni'] for p in g['pasti'] for d in p['piatti']
             for i in d['ingredienti']}
    assert usati
    assert not usati & vietati
    assert {a['food_id'] for a in out['sostenibili']['alimenti_esclusi']} == vietati


@pytest.fixture
def piano_con_specie_esclusa(monkeypatch, base):
    """Piano di partenza reale; l'elenco delle specie escluse è ridotto a un alimento che il piano usa."""
    from quadrio_gen import sostenibili
    piano, opzioni = base
    piano = copy.deepcopy(piano)
    usato = piano['giorni'][0]['pasti'][0]['piatti'][0]['ingredienti'][0]['food_id']
    monkeypatch.setattr(sostenibili, '_elenco', lambda: [{'food_id': usato, 'nome': 'prova'}])
    return piano, opzioni, usato


def test_cambio_pasto_rifiuta_piano_con_specie_esclusa(piano_con_specie_esclusa):
    from quadrio_gen.cambio_pasto import cambia_pasto
    piano, opzioni, usato = piano_con_specie_esclusa
    piano['sostenibili'] = {'alimenti_esclusi': [], 'piatti_esclusi': []}
    out = cambia_pasto(piano, 6, 'cena', oggi=5, **opzioni)
    assert out['esito'] == 'nessun_piano', out.get('esito')
    assert 'piano' not in out
    assert out['motivo']['codice'] == 'VINCOLI_INCOMPATIBILI'


def test_cambio_pasto_controllo_finale_se_il_modello_non_blocca(piano_con_specie_esclusa, monkeypatch):
    from quadrio_gen import sostenibili
    from quadrio_gen.cambio_pasto import cambia_pasto
    piano, opzioni, usato = piano_con_specie_esclusa
    piano['sostenibili'] = {'alimenti_esclusi': [], 'piatti_esclusi': []}
    monkeypatch.setattr(sostenibili, 'vincoli', lambda cat: [])
    out = cambia_pasto(piano, 6, 'cena', oggi=5, **opzioni)
    assert out['esito'] == 'nessun_piano', out.get('esito')
    assert 'scelta sostenibile' in out['motivo']['dettaglio']


def test_preparazione_sostituzioni_rifiuta_piano_con_specie_esclusa(piano_con_specie_esclusa):
    from quadrio_gen.sostituzioni_ab import prepara_da_piano
    piano, opzioni, usato = piano_con_specie_esclusa
    req = richiesta_profilo('P01', piano['protein_g_min'], True)
    req.update(piano=piano, profilo=opzioni['profilo'], sostenibili=True)
    out = prepara_da_piano(req)
    assert out['esito'] == 'piano_non_preparabile'
    assert 'scelta sostenibile' in out['messaggio']


def test_preparazione_sostituzioni_senza_opzione_non_rifiuta_per_sostenibili(piano_con_specie_esclusa):
    from quadrio_gen.sostituzioni_ab import prepara_da_piano, _SESSIONI
    piano, opzioni, usato = piano_con_specie_esclusa
    req = richiesta_profilo('P01', piano['protein_g_min'], True)
    req.update(piano=piano, profilo=opzioni['profilo'])
    out = prepara_da_piano(req)
    assert out.get('messaggio') != 'Il piano salvato contiene alimenti esclusi dalla scelta sostenibile.'
    _SESSIONI.pop(out.get('sessione_sostituzioni'), None)
