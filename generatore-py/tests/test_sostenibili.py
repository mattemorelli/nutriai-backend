from fractions import Fraction

import pytest

from quadrio_gen import ab, due_fasi_calcio, servizio_ab
from quadrio_gen.catalogo import carica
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
