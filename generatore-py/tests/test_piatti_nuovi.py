"""Piatti aggiunti nella fotografia locale del 24/12: cibo vero, allergeni giusti, colazioni sostanziose per tutti."""
import importlib.util
import json
from pathlib import Path

import pytest

from quadrio_gen.catalogo import ricette_riservate

ROOT = Path(__file__).resolve().parents[2]
OVERLAY = json.loads((ROOT / 'banco/catalogo-overlay/2026-12-24-notte.json').read_text())
FOTO = json.loads((ROOT / json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())['file']).read_text())['tabelle']
CIBI = {f['id']: f for f in FOTO['foods']['righe']}
PIATTI = {d['name']: d for d in FOTO['dishes']['righe']}
CATEGORIE = {}
for riga in FOTO['categorie_alimenti']['righe']:
    CATEGORIE.setdefault(riga['food_id'], set()).add(riga['categoria'])


def kcal(p):
    return sum(g * CIBI[f]['kcal_100g'] / 100 for f, g in p['ingredienti'].items())


def allergeni(p):
    return set().union(*(CATEGORIE.get(f, set()) for f in p['ingredienti']))


@pytest.mark.parametrize('p', OVERLAY['piatti'], ids=lambda p: p['name'])
def test_piatto_nella_fotografia(p):
    d = PIATTI[p['name']]
    righe = {i['food_id']: i['grams'] for i in FOTO['dish_ingredients']['righe'] if i['dish_id'] == d['id']}
    assert righe == p['ingredienti'] and set(righe) <= set(CIBI)
    assert d['contiene_glutine'] == ('glutine' in allergeni(p))
    assert d['contiene_lattosio'] == ('lattosio' in allergeni(p))
    assert d['contiene_frutta_secca'] == ('frutta_guscio' in allergeni(p))
    assert 5 <= len(p['steps']) == len(p['steps_en']) <= 8
    assert d['prep_min'] <= 30 and d['health_score'] >= 6 and p['fonte'].startswith('https://')


def test_registro_e_controllo_dei_piatti():
    # REGOLE-PIATTI.md, B e C: fonti lette, dosi, tempi, allergeni, passaggi e doppioni.
    spec = importlib.util.spec_from_file_location('controlla', ROOT / 'banco/controlla-piatti-nuovi.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert {p['name']: e for p in OVERLAY['piatti'] if (e := m.controlla(p)[0])} == {}
    assert m.doppioni() == []


def test_i_piatti_tolti_non_tornano():
    registro = json.loads((ROOT / 'banco/piatti-nuovi-registro.json').read_text())
    tolti = {r['id'] for r in registro if r['esito'] == 'tolto'}
    assert len(tolti) >= 70 and not tolti & {d['id'] for d in PIATTI.values()}


def test_gli_attrezzi_di_base_non_si_elencano():
    # Il giudice conta il piano cottura come sempre presente: elencarlo faceva risultare 102 settimane su 108 «senza attrezzo».
    assert not {a for d in PIATTI.values() for a in d['attrezzi'] or ()} & {'piano cottura', 'piano_cottura', 'padella', 'pentola'}


def test_ogni_piatto_nuovo_sta_nei_pasti_giusti():
    tabella = json.loads((ROOT / 'banco/buon-senso.json').read_text())
    regole = tabella.get('alimenti', tabella)
    pasti = {'colazione': {'colazione'}, 'spuntino': {'spuntino'}}
    for p in OVERLAY['piatti']:
        for f in p['ingredienti']:
            assert pasti.get(p['meal_slot'], {'pranzo', 'cena'}) <= set(regole[f]['pasti']), (p['name'], f)


@pytest.mark.parametrize('evita', [{'glutine'}, {'lattosio'}, {'glutine', 'lattosio'}, {'frutta_guscio'},
                                   {'glutine', 'lattosio', 'frutta_guscio'}, {'uova', 'glutine'}])
def test_colazione_sostanziosa_anche_con_allergie(evita):
    # Per 3.200 kcal la colazione vale il 17%: senza questi piatti nessuna colazione senza glutine arrivava a 512 kcal.
    assert max(kcal(p) for p in OVERLAY['piatti'] if p['meal_slot'] == 'colazione' and not allergeni(p) & evita) >= 510


def test_pane_senza_glutine_solo_a_chi_esclude_il_glutine():
    spuntino = PIATTI['Pane senza glutine con ricotta e miele']['id']
    assert spuntino in ricette_riservate({'vincoli': []})
    assert spuntino not in ricette_riservate({'vincoli': [{'categoria': 'glutine', 'tipo': 'allergia', 'severita': 'assoluto'}]})


def test_il_costruttore_rifiuta_alimenti_inventati():
    spec = importlib.util.spec_from_file_location('costruisci', ROOT / 'strumenti/costruisci-catalogo-notte.py')
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    p = {**OVERLAY['piatti'][0], 'ingredienti': {'cibo_inventato_it': 100}}
    with pytest.raises(ValueError, match='inesistenti'):
        modulo.piatto(p, CIBI, CATEGORIE, FOTO['dishes']['colonne'], set())
