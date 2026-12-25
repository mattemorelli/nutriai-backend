"""Le regole dei pasti approvate da Matteo (dati/notte/REGOLE-PASTI.md) nel generatore."""
import copy
from datetime import date, timedelta
from fractions import Fraction as F

import pytest

from quadrio_gen import ab, regole_pasti as rp, servizio_ab
from quadrio_gen.calendario import da_profilo
import _campione
from test_due_fasi_calcio import richiesta_profilo


def test_limiti_e_spuntini_mancanti():
    assert rp.limiti('pranzo', 2000) == (600, 800)
    assert rp.limiti('pranzo', 2000, 1) == (F(600)/F('0.95'), F(800)/F('0.95'))
    assert rp.limiti('cena', 2000, 0) == (F(500)/F('0.9'), F(700)/F('0.9'))
    assert rp.limiti('colazione', 1200)[0] == 200
    assert [rp.limiti('spuntino', k)[1] for k in (2000, 2800)] == [200, 336]


@pytest.mark.parametrize('kcal,g', [(1749, 650), (1750, 750), (2250, 750), (2251, 800), (2799, 800), (2800, 950)])
def test_peso_del_pasto(kcal, g):
    assert (rp.peso_massimo(kcal), rp.peso_massimo(kcal, True)) == (g, g + 150)


@pytest.fixture(scope='module')
def settimana():
    from quadrio_gen.catalogo import carica
    req = richiesta_profilo('P01', 66, True)
    cat, p, componenti = servizio_ab.prepara_richiesta(req, carica(req['fotografia'], req['fotografia_sha256']))
    with ab.contesto(p, 0, componenti):
        w = ab.ModelloAB(cat, p, req['seme'], req['protein_g_min'])
        out = _campione.genera(req, w)
    return out, cat, p, w.calendario


def controlla(settimana, cambia=None):
    out, cat, p, cal = settimana
    out = copy.deepcopy(out)
    if cambia:
        cambia(out)
    rp.verifica(out, cat, p, cal)


def test_la_settimana_rispetta_le_regole(settimana):
    controlla(settimana)
    out, cat, p, _ = settimana
    inizio = date.fromisoformat(p['inizio_settimana'])
    for g in out['giorni']:
        for m in g['pasti']:
            for d in m['piatti']:
                for i in d['ingredienti']:
                    assert 'senza glutine' not in i['nome'].lower()
                    if cat.classificazione[i['food_id']]['gruppo'] == 'frutta_fresca':
                        assert (inizio + timedelta(days=g['giorno'] - 1)).month in rp.MESI_FRUTTA[i['food_id']]


def test_il_ricontrollo_ferma_quantita_e_percentuali(settimana):
    def gonfia(out):
        pranzo = next(m for m in out['giorni'][0]['pasti'] if m['tipo'] == 'pranzo')
        for d in pranzo['piatti']:
            for i in d['ingredienti']:
                i['grammi'] *= 2

    with pytest.raises(ValueError, match='percentuale di pranzo'):
        controlla(settimana, gonfia)


def test_il_latte_di_soia_nello_spuntino_non_supera_200_g():
    # Il giudice lo conta come soia fuori dalla colazione: tre spuntini di BR-E14 ne avevano 250 g.
    from types import SimpleNamespace
    from test_ricerca_riparazione import modello
    _, cat, profilo, _, _ = modello('BR-E14')
    w = SimpleNamespace(_porzioni_pasto={}, calendario=da_profilo(profilo), profilo=profilo, catalogo=cat)
    r = next(r for r in cat.ricette if r.riga['name'] == 'Latte di soia con fiocchi di mais')
    soia = next(F(str(i['grams'])) for i in r.ingredienti if i['food_id'] == 'latte_soia_it')
    assert soia * rp.limiti_fattore(w, r, 'spuntino')[1] <= 200 * rp.R.FATTORE_SCALA


def test_sfoglia_e_pangrattato_si_sommano_come_nel_giudice(settimana):
    # BR-C11 e BR-C13: torta pasqualina con 158 g fra uova e sfoglia, due piatti insieme con 53 g di pangrattato.
    cat = settimana[1]
    torta = next(r for r in cat.ricette if r.riga['name'] == 'Torta pasqualina')
    grammi = {i['food_id']: F(str(i['grams'])) for i in torta.ingredienti}
    assert rp.somme_ricetta(cat, torta)['uova'] == grammi['uovo_grande_it'] + grammi['172738']
    sarde = next(r for r in cat.ricette if r.riga['name'] == 'Sardine gratinate veloci')
    assert rp.somme_ricetta(cat, sarde)['pangrattato'] > 0 and rp.tetto('pangrattato', 3100) == 50
