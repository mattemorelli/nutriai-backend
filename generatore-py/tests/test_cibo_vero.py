"""Solo cibo vero: nessuna polvere, tetti per pasto, pasti non minuscoli, proteine del giorno."""
import hashlib
import json
from pathlib import Path

import pytest

from quadrio_gen import cibo_vero, regole as R
from quadrio_gen.ab import prepara_catalogo, ricette_colazione_componenti
from quadrio_gen.catalogo import carica

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())['file']
PROFILO = {'peso_kg': 70, 'altezza_cm': 175, 'kcal': 2200}


@pytest.fixture(scope='module')
def cat():
    return prepara_catalogo(carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest()))


def test_componenti_colazione_senza_polveri_aceti_e_friselle(cat):
    componenti = {fid for fid, _, _ in ricette_colazione_componenti(cat)}
    assert not componenti & {'173177', '173469', 'crema_riso_it', 'friselle_it'}
    assert {'latte_ps_it', '171284', 'mela_it', 'avena_it', 'fette_biscottate_sg_it'} <= componenti
    assert componenti <= set(R.RUOLI_COLAZIONE['gruppi'])


def piano(tipo, *piatti):
    return {'giorni': [{'giorno': 1, 'pasti': [{'tipo': tipo, 'piatti': [
        {'ingredienti': [{'food_id': f, 'grammi': g} for f, g in p.items()]} for p in piatti]}]}]}


def test_ricontrollo(cat):
    cena = {'uovo_grande_it': 100, 'pane_comune_crea': 60, '171413': 15}
    cibo_vero.verifica(piano('cena', cena, {'170393': 200}), cat, PROFILO)
    with pytest.raises(ValueError, match='troppo 170393'):
        cibo_vero.verifica(piano('cena', {**cena, '170393': 200}, {'170393': 200}), cat, PROFILO)
    with pytest.raises(ValueError, match='troppo 169230'):
        cibo_vero.verifica(piano('cena', {**cena, '169230': 12}), cat, PROFILO)
    with pytest.raises(ValueError, match='troppo piccolo'):
        cibo_vero.verifica(piano('colazione', {'mela_it': 150}), cat, PROFILO)
    cibo_vero.verifica(piano('colazione', {'mela_it': 150}), cat, PROFILO, pasti_minimi=False)


def test_proteine_massime():
    assert float(cibo_vero.proteine_massime(PROFILO)) == pytest.approx(154)
    assert float(cibo_vero.proteine_massime({**PROFILO, 'kcal': 3500})) == pytest.approx(236.25)


def test_condimenti_con_lo_stesso_tetto_del_giudice(cat):
    # Coda 10, P07/202: 20 g di succo di limone sull'insalata e 10,11 sulla carne nella stessa cena, oltre i 30 del giudice.
    giudice = json.loads((ROOT / 'banco/buon-senso.json').read_text())['alimenti']
    altrove = {'171413', '173468', '172738', 'pangrattato_it'}  # olio, sale, sfoglia e pangrattato hanno già una loro regola
    usati = {i['food_id'] for r in cat.ricette if r.riga['meal_slot'] not in ('colazione', 'spuntino') for i in r.ingredienti}
    soli = {f for f in usati if cat.classificazione[f]['gruppo'] is None and f in giudice} - altrove
    assert 'succo_limone_it' in soli
    assert {f: cibo_vero.tetto_pasto(cat, f) for f in soli} == {f: giudice[f]['max_g'] for f in soli}
    with pytest.raises(ValueError, match='troppo succo_limone_it'):
        cibo_vero.verifica(piano('cena', {'uovo_grande_it': 100, 'pane_comune_crea': 60, '171413': 15, 'succo_limone_it': 20},
                                 {'succo_limone_it': 10.11}), cat, PROFILO)


def test_un_frutto_solo_al_massimo_150_g_due_frutti_fino_a_225(cat):
    # I 225 g di REGOLE-PASTI.md sono la somma del pasto; il giudice accetta al massimo 150 g dello stesso frutto.
    from quadrio_gen import ab
    giudice = json.loads((ROOT / 'banco/buon-senso.json').read_text())['alimenti']
    profilo = {**PROFILO, 'eta': 30, 'sesso': 'M', 'vincoli': [], 'dieta': 'onnivoro'}
    for kcal in (2200, 3400, 4900):
        with ab.contesto({**profilo, 'kcal': kcal}, 0):
            assert {float(cibo_vero.tetto_pasto(cat, f)) for f in ('banana_it', 'pera_it', 'kiwi_it')} == {giudice['banana_it']['max_g']} == {150}
            assert R.FRUTTA_FRESCA_PASTO == 225


def test_nessun_alimento_oltre_il_massimo_del_giudice(cat):
    # Coda 13: l'avocado (nuovo) aveva solo il tetto delle verdure, 300 g, e arrivava a 145 g contro i 100 del giudice.
    from quadrio_gen import ab
    giudice = json.loads((ROOT / 'banco/buon-senso.json').read_text())['alimenti']
    profilo = {**PROFILO, 'eta': 30, 'sesso': 'M', 'vincoli': [], 'dieta': 'onnivoro'}
    usati = {i['food_id'] for r in cat.ricette if r.riga['meal_slot'] not in ('colazione', 'spuntino') for i in r.ingredienti}
    assert '171705' in usati <= set(giudice)
    for kcal in (1500, 2200, 3400, 4900):
        with ab.contesto({**profilo, 'kcal': kcal}, 0):
            tetti = {f: cibo_vero.tetto_pasto(cat, f) for f in usati}
        assert not {f: t for f, t in tetti.items() if t is not None and t > giudice[f]['max_g']}
