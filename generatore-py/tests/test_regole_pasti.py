"""Le regole dei pasti approvate da Matteo (dati/notte/REGOLE-PASTI.md) nel generatore."""
import copy
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path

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


def test_mai_due_piatti_col_pangrattato_nello_stesso_pasto():
    # P25 e P34, seme 303: pasta con la mollica e un altro piatto impanato, 53-67 g in tutto.
    from test_ricerca_riparazione import modello
    req, cat, profilo, componenti, _ = modello('P34')
    with ab.contesto(profilo, 0, componenti):
        w = ab.ModelloAB(cat, profilo, 101, req['protein_g_min'])
    impanati = [v for v in w.voci if (v.giorno, v.pasto) == (1, 'cena')
                and any(i['food_id'] == rp.PANGRATTATO for i in v.ricetta.ingredienti)]
    primo = next(v for v in impanati if v.ricetta.riga['meal_slot'] == 'primo')
    altro = next(v for v in impanati if v.ricetta.riga['meal_slot'] != 'primo')
    assert fattibile(w, [altro.scelta]) and not fattibile(w, [primo.scelta, altro.scelta])


def test_pesce_con_patate_mai_con_i_cereali():
    # Decisione di Matteo del 25/12/2026: nei piani di prova c'erano 42 pasti così, per esempio salmone con patate e pasta.
    from test_ricerca_riparazione import modello
    req, cat, profilo, componenti, _ = modello('P34')
    with ab.contesto(profilo, 0, componenti):
        w = ab.ModelloAB(cat, profilo, 101, req['protein_g_min'])
    cena = [v for v in w.voci if (v.giorno, v.pasto) == (1, 'cena')]
    gruppi = lambda v: {cat.classificazione[i['food_id']]['gruppo'] for i in v.ricetta.ingredienti if i['grams']}
    pesce = [v for v in cena if rp.pesce_con_patate(cat, v.ricetta)]
    senza = [v for v in cena if gruppi(v) & rp.PESCE and 'patate' not in gruppi(v) and v.ricetta.riga['meal_slot'] == 'secondo']
    primi = [next(v for v in cena if v.ricetta.riga['meal_slot'] == 'primo'
                  and 'proteina_principale' not in v.ricetta.riga['ruoli_coperti'] and any(i['food_id'] == fid for i in v.ricetta.ingredienti))
             for fid in ('169736', '168877')]
    assert len(pesce) >= 3
    for primo in primi:
        assert not any(fattibile(w, [p.scelta, primo.scelta]) for p in pesce[:3])
    # Il pesce senza patate accanto a un primo resta permesso.
    assert fattibile(w, [pesce[0].scelta]) and any(fattibile(w, [s.scelta, p.scelta]) for s in senza for p in primi)


def test_il_ricontrollo_ferma_il_pesce_con_patate_e_pasta(settimana):
    def aggiungi(out):
        cena = next(m for m in out['giorni'][0]['pasti'] if m['tipo'] == 'cena')
        cena['piatti'] = [{'dish_id': str(n), 'ingredienti': [{'food_id': f, 'nome': '', 'grammi': g} for f, g in piatto]}
                          for n, piatto in enumerate(([('173686', 100), ('170028', 100)], [('169736', 50)]))]

    with pytest.raises(ValueError, match='pesce con patate'):
        controlla(settimana, aggiungi)


def test_generatore_e_giudice_leggono_la_stessa_polenta():
    import json
    giudice = json.loads((Path(__file__).parents[2] / 'banco/buon-senso.json').read_text())['regole_pasti']
    assert set(giudice['polenta']) == rp.POLENTA


def fattibile(w, accese):
    """Solo le regole con tutte le variabili di scelta: basta la propagazione."""
    from ortools.sat.python import cp_model
    m = w.m.clone()
    for x in accese:
        m.add(m.get_bool_var_from_proto_index(x.index) == 1)
    solver = cp_model.CpSolver()
    solver.parameters.max_deterministic_time = 0
    solver.parameters.max_time_in_seconds = 10
    return solver.solve(m) != cp_model.INFEASIBLE


def test_massimo_tre_colazioni_con_pancake_e_niente_speciali(settimana):
    out, cat, p, cal = settimana
    from quadrio_gen import piatto_normale as pn
    ids = [d['dish_id'] for g in out['giorni'] for m in g['pasti'] for d in m['piatti']]
    assert sum(i in pn.PANCAKE for i in ids) <= 3 and not set(ids) & pn.piatti_riservati(p)

    def pancake(quanti, rid):
        def cambia(out):
            for g in out['giorni'][:quanti]:
                next(m for m in g['pasti'] if m['tipo'] == 'colazione')['piatti'][0]['dish_id'] = rid
        return cambia

    normale = next(i for i in sorted(pn.PANCAKE) if pn.TABELLA['piatti'][i]['per'] == 'tutti')
    speciale = next(i for i, r in pn.TABELLA['piatti'].items() if r['nome'] == 'Yogurt di soia')
    with pytest.raises(ValueError, match='troppi pancake'):
        controlla(settimana, pancake(7, normale))
    with pytest.raises(ValueError, match='piatto speciale'):
        controlla(settimana, pancake(1, speciale))
