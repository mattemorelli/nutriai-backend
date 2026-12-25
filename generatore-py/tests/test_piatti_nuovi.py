"""Piatti aggiunti nella fotografia locale del 24/12: cibo vero, allergeni giusti, colazioni sostanziose per tutti."""
import importlib.util
import json
from pathlib import Path
import re

import pytest

from quadrio_gen import piatto_normale, regole_pasti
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


V = lambda categoria, tipo: {'categoria': categoria, 'tipo': tipo, 'severita': 'assoluto'}


@pytest.mark.parametrize('vincoli, latte, pasta', [
    ([], False, False), ([V('lattosio', 'intolleranza')], True, False),
    ([V('lattosio', 'allergia')], False, False), ([V('glutine', 'allergia')], False, True),
    ([V('lattosio', 'intolleranza'), V('lattosio', 'allergia')], False, False)])
def test_latte_e_pasta_speciali_solo_a_chi_servono(vincoli, latte, pasta):
    # Chi scrive «allergia» al lattosio può essere allergico al latte: il latte delattosato non gli va mai dato.
    esclusi = regole_pasti.alimenti_esclusi(CIBI, {}, {'vincoli': vincoli})
    assert ('2705391' not in esclusi, '168899' not in esclusi) == (latte, pasta)
    assert 'proteine_latte' in CATEGORIE['2705391'] and 'lattosio' not in CATEGORIE['2705391']
    assert 'glutine' not in CATEGORIE.get('168899', set())


def test_la_colazione_media_non_scende_sotto_il_15_per_cento():
    # Il 13% è il minimo di un singolo giorno: con quello come quota la settimana media usciva dalle regole.
    fasce = json.loads((ROOT / 'generatore-py/dati/quote-pasti.json').read_text())['fasce']
    assert min(f['minima'].get('colazione', 15) for f in fasce) == 15


def test_un_alimento_nuovo_viene_solo_da_una_scheda_ufficiale():
    spec = importlib.util.spec_from_file_location('costruisci', ROOT / 'strumenti/costruisci-catalogo-notte.py')
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    a, colonne = OVERLAY['alimenti_nuovi']['168899'], FOTO['foods']['colonne']
    codici = {c['codice'] for c in FOTO['categorie']['righe']}
    assert modulo.alimento('168899', a, colonne, codici)['kcal_100g'] == a['campi']['kcal_100g']
    for fid, scheda in (('pasta_inventata_it', a), ('168899', {**a, 'fonte': 'https://example.org'}), ('168899', {**a, 'categorie': ['boh']})):
        with pytest.raises(ValueError):
            modulo.alimento(fid, scheda, colonne, codici)


CHI = piatto_normale.TABELLA
NETTO = lambda *cc: {'vincoli': [V(c, 'intolleranza') for c in cc]}


def test_ogni_piatto_e_componente_dice_per_chi_e():
    assert set(CHI['piatti']) == {d['id'] for d in PIATTI.values()} | {d['id'] for d in FOTO['dishes']['righe']}
    assert set(CHI['componenti_colazione']) == {f for f, r in CIBI.items() if r.get('componente_colazione')}
    assert {i: r['per'] for i, r in CHI['alimenti'].items() if i in regole_pasti.REGOLE['solo_per_chi_evita']} == regole_pasti.REGOLE['solo_per_chi_evita']
    di_piatto = {}
    for r in FOTO['dish_ingredients']['righe']:
        di_piatto.setdefault(r['dish_id'], set()).add(r['food_id'])
    for i, r in CHI['piatti'].items():
        for f in di_piatto[i] & set(CHI['alimenti']):
            assert set(CHI['alimenti'][f]['per']) <= set(r['per']), r['nome']


def test_a_chi_mangia_di_tutto_nessun_piatto_speciale():
    riservati = {CHI['piatti'][i]['nome'] for i in piatto_normale.piatti_riservati({'vincoli': []})}
    assert {'Yogurt di soia', 'Cereali con latte di mandorla', 'Pancake con farina di riso', 'Pasta senza glutine e piselli'} <= riservati
    assert not {'Pancake alla banana', 'Yogurt con avena e banana', 'Riso e piselli', 'Gallette di riso'} & riservati
    leggero = {'vincoli': [{'categoria': 'lattosio', 'tipo': 'non_gradito', 'severita': 'preferibile'}]}
    assert piatto_normale.evita(leggero) == set()
    assert 'latte_soia_it' in regole_pasti.alimenti_esclusi(CIBI, {}, leggero)


@pytest.mark.parametrize('profilo, si, no', [
    (NETTO('lattosio'), ['Yogurt di soia'], ['Cereali con latte di mandorla', 'Pancake con farina di riso e latte di soia', 'Crêpes vegane al cacao con banana']),
    (NETTO('lattosio', 'soia'), ['Cereali con latte di mandorla'], ['Pancake con farina di riso']),
    (NETTO('glutine'), ['Pancake con farina di riso'], ['Crêpes vegane di riso con banana', 'Yogurt di soia']),
    (NETTO('glutine', 'latte'), ['Pancake con farina di riso e latte di soia'], ['Crêpes vegane di riso con banana']),
    ({'dieta': 'vegano'}, ['Crêpes vegane al cacao con banana', 'Yogurt di soia'], ['Crêpes vegane di riso con banana'])])
def test_un_piatto_speciale_esce_solo_se_servono_tutte_le_condizioni(profilo, si, no):
    riservati = {CHI['piatti'][i]['nome'] for i in piatto_normale.piatti_riservati(profilo)}
    assert not riservati & set(si) and set(no) <= riservati


def test_la_bevanda_di_avena_va_solo_a_chi_evita_latte_e_soia():
    # BR-E17 (vegano, senza soia e senza frutta secca) non aveva nessun «latte» per la colazione componibile.
    fuori = lambda p: '2705412' in regole_pasti.alimenti_esclusi(CIBI, {}, p)
    assert not fuori(NETTO('latte', 'soia')) and not fuori({'dieta': 'vegano', **NETTO('soia')})
    assert fuori({'vincoli': []}) and fuori(NETTO('latte')) and fuori(NETTO('soia'))
    assert 'glutine' in OVERLAY['foods']['2705412']['categorie'] if '2705412' in OVERLAY['foods'] else OVERLAY['alimenti_nuovi']['2705412']['categorie']


def test_nessun_nome_resta_monco_senza_le_parole_senza_glutine():
    for nome in [d['name'] for d in FOTO['dishes']['righe']] + [f['name_it'] for f in CIBI.values()] + ['Pancake senza glutine e senza lattosio']:
        corto = regole_pasti.SENZA_GLUTINE.sub('', nome)
        assert corto and not re.search(r'\b(e|con|di|senza)$|\b(e|con) e\b|\(\)', corto), nome
    assert regole_pasti.SENZA_GLUTINE.sub('', 'Pancake senza glutine e senza lattosio') == 'Pancake senza lattosio'


def test_i_primi_freddi_non_sono_sempre():
    for p in OVERLAY['piatti']:
        if p['meal_slot'] == 'primo' and (p['freddo'] or 'fredda' in p['name'] or p['name'].startswith('Insalata di riso')):
            assert p['freddo'] and p['stagione_piatto'] == 'estate', p['name']
