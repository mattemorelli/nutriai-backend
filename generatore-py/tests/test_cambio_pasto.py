import copy
import json
import subprocess
import sys
import time
from collections import Counter
from fractions import Fraction

import pytest
from ortools.sat.python import cp_model

from quadrio_gen import ab, regole, servizio_ab
from quadrio_gen.cambio_pasto import cambia_pasto
from quadrio_gen.catalogo import carica
from quadrio_gen.modello import lin
from test_due_fasi_calcio import richiesta_profilo


def serializza(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode()


@pytest.fixture(scope='module')
def base():
    req = richiesta_profilo('P01', 66, True)
    cat0 = carica(req['fotografia'], req['fotografia_sha256'])
    cat, profilo, componenti = servizio_ab.prepara_richiesta(req, cat0)
    inizio = time.monotonic()
    with ab.contesto(profilo, 0, componenti):
        w = ab.ModelloAB(cat, profilo, req['seme'], req['protein_g_min'])
        w.m.clear_objective()
        s = cp_model.CpSolver()
        s.parameters.num_workers = 4
        s.parameters.max_time_in_seconds = 20
        while True:
            status = s.solve(w.m)
            assert status in (cp_model.FEASIBLE, cp_model.OPTIMAL)
            scelte = ab.scelte_risolte(w, s)
            if not servizio_ab.duplicati_colazioni(w, scelte):
                break
        piano = servizio_ab.verifica_e_formatta(req, w, inizio, [], scelte, s, status)
    return piano, {'profilo': profilo, 'kcal': req['kcal'], 'catalogo': cat0}


def pasto(piano, giorno, nome):
    return next(m for m in piano['giorni'][giorno]['pasti'] if m['id'] == nome)


def spesa(piano):
    grammi = Counter()
    for g in piano['giorni']:
        for m in g['pasti']:
            for d in m['piatti']:
                for i in d['ingredienti']:
                    grammi[i['food_id']] += Fraction(str(i['grammi']))
    return grammi


def test_ieri_registra_senza_risolvere(base):
    piano, _ = base
    prima = serializza(piano)
    out = cambia_pasto(piano, 0, 'cena', oggi=1)
    assert out['esito'] == 'piano'
    assert out['registrato'] == {'giorno': 0, 'pasto': 'cena', 'stato': 'fuori'}
    assert serializza(out['piano']) == serializza(piano) == prima
    assert out['differenza_spesa'] == {'tolti': [], 'aggiunti': []}


@pytest.mark.parametrize('giorno', [1, 6])
def test_futuro_e_ultimo_giorno(base, giorno):
    piano, opzioni = base
    prima = serializza(piano)
    out = cambia_pasto(piano, giorno, 'cena', oggi=0, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    dopo = out['piano']
    assert serializza(dopo['giorni'][0]) == serializza(piano['giorni'][0])
    assert serializza(piano) == prima
    assert 'cena' in dopo['copertura']['giorni'][giorno]['fuori']
    assert not any(m['id'] == 'cena' for m in dopo['giorni'][giorno]['pasti'])
    assert out['differenza_spesa']['tolti']
    delta = out['differenza_spesa']
    saldo = spesa(piano)
    for chiave, segno in [('tolti', -1), ('aggiunti', 1)]:
        for i in delta[chiave]:
            saldo[i['food_id']] += segno * Fraction(str(i['grammi']))
    attesa = spesa(dopo)
    assert saldo == pytest.approx({fid: attesa[fid] for fid in saldo.keys() | attesa.keys()}, abs=1e-8)
    ids_prima = {(g['giorno'], m['id'], d['dish_id']) for g in piano['giorni'][1:]
                 for m in g['pasti'] if (g['giorno'], m['id']) != (giorno+1, 'cena') for d in m['piatti']}
    ids_dopo = {(g['giorno'], m['id'], d['dish_id']) for g in dopo['giorni'][1:]
                for m in g['pasti'] for d in m['piatti']}
    assert out['piatti_totali_modificabili'] == len(ids_prima)
    assert out['piatti_invariati'] == len(ids_prima & ids_dopo) > 0
    assert out['tempo_ms'] < 60_000
    for g in dopo['giorni'][1:]:
        obiettivo = dopo['copertura']['giorni'][g['giorno']-1]['quota'] * opzioni['kcal']
        assert .97 * obiettivo <= g['totali']['kcal'] <= 1.03 * obiettivo


def test_oggi_con_pasto_in_corso(base):
    piano, opzioni = base
    out = cambia_pasto(piano, 0, 'pranzo', oggi={'giorno': 0, 'pasto': 'colazione'}, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    assert serializza(pasto(out['piano'], 0, 'colazione')) == serializza(pasto(piano, 0, 'colazione'))
    assert 'pranzo' in out['piano']['copertura']['giorni'][0]['fuori']
    assert 'colazione' not in out['piano']['copertura']['giorni'][0]['fuori']
    assert 'pranzo' not in {m['id'] for m in out['piano']['giorni'][0]['pasti']}
    kcal = sum(d['totali']['kcal'] for m in out['piano']['giorni'][0]['pasti']
               if m['id'] != 'colazione' for d in m['piatti'])
    assert .97 * .4 * opzioni['kcal'] <= kcal <= 1.03 * .4 * opzioni['kcal']


def test_oggi_intero_fisso_senza_pasto_in_corso(base):
    piano, _ = base
    out = cambia_pasto(piano, 0, 'pranzo', oggi=0)
    assert out['registrato']['pasto'] == 'pranzo'
    assert serializza(out['piano']) == serializza(piano)


@pytest.mark.parametrize(('stato', 'codice'), [
    ('fuori', 'PASTO_GIA_FUORI'), ('non_richiesto', 'PASTO_NON_RICHIESTO'),
])
def test_pasto_senza_piatti(base, stato, codice):
    piano = copy.deepcopy(base[0])
    cop = piano['copertura']['giorni'][1]
    cop['richiesti'].remove('cena')
    cop[stato].append('cena')
    piano['giorni'][1]['pasti'] = [m for m in piano['giorni'][1]['pasti'] if m['id'] != 'cena']
    out = cambia_pasto(piano, 1, 'cena', oggi=0)
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == codice


def test_vincolo_utente_incompatibile(base):
    piano, opzioni = base
    blocco = {'giorno': 2, 'pasto': 'cena', 'posizione': 0, 'piatto': pasto(piano, 1, 'cena')['piatti'][0]}
    out = cambia_pasto(piano, 1, 'cena', oggi=0, bloccati=[blocco], **opzioni)
    assert out['esito'] == 'nessun_piano'
    assert out['motivo']['codice'] == 'VINCOLI_INCOMPATIBILI'
    assert out['motivo']['frase'] and out['motivo']['frase_en']
    assert 'piano' not in out


def test_modello_dimostra_impossibile_portare_un_piatto_bloccato(base):
    piano, opzioni = base
    ricette = {r.riga['id']: r.riga for r in opzioni['catalogo'].ricette}
    giorno, posizione, piatto = next(
        (g['giorno'], i, d) for g in piano['giorni'][1:] for m in g['pasti'] if m['id'] == 'cena'
        for i, d in enumerate(m['piatti']) if ricette[d['dish_id']]['trasportabile'] is not True)
    blocco = {'giorno': giorno, 'pasto': 'cena', 'posizione': posizione, 'piatto': piatto}
    out = cambia_pasto(piano, giorno-1, 'cena', 'da_portare', oggi=giorno-2, bloccati=[blocco], **opzioni)
    assert out['esito'] == 'nessun_piano'
    assert out['motivo']['codice'] == 'VINCOLI_INCOMPATIBILI'
    assert out['motivo']['status'] == 'INFEASIBLE'


def test_togliere_la_cena_rende_impossibile_rientrare_nelle_calorie(base):
    piano, opzioni = base
    cat, profilo, componenti = servizio_ab.prepara_richiesta(opzioni, opzioni['catalogo'])
    req = {'seme': piano['seme'], 'protein_g_min': piano['protein_g_min']}
    inizio = time.monotonic()
    with ab.contesto(profilo, 0, componenti):
        w = ab.ModelloAB(cat, profilo, req['seme'], req['protein_g_min'])
        w.m.clear_objective()
        resto = lin([t for v in w.voci if v.giorno == 7 and v.pasto != 'cena' for t in v.nutrienti['kcal']])
        w.m.add(resto >= 64 * opzioni['kcal'] * regole.SCALA_NUTRIENTI // 100)
        s = cp_model.CpSolver()
        s.parameters.num_workers = 4
        s.parameters.max_time_in_seconds = 20
        while True:
            status = s.solve(w.m)
            assert status in (cp_model.FEASIBLE, cp_model.OPTIMAL)
            scelte = ab.scelte_risolte(w, s)
            if not servizio_ab.duplicati_colazioni(w, scelte):
                break
        piano = servizio_ab.verifica_e_formatta(req, w, inizio, [], scelte, s, status)
    blocchi = [{'giorno': 7, 'pasto': m['id'], 'posizione': i, 'piatto': d}
               for m in piano['giorni'][6]['pasti'] if m['id'] != 'cena'
               for i, d in enumerate(m['piatti'])]
    out = cambia_pasto(piano, 6, 'cena', oggi=5, bloccati=blocchi, **opzioni)
    assert out['esito'] == 'nessun_piano'
    assert out['motivo']['codice'] == 'VINCOLI_INCOMPATIBILI'
    assert out['motivo']['status'] == 'INFEASIBLE'


@pytest.mark.parametrize('args', [
    {'giorno': -1}, {'giorno': True}, {'giorno': 7}, {'pasto': 'merenda'},
    {'nuovo_stato': []}, {'nuovo_stato': 'sconosciuto'}, {'oggi': 7},
    {'oggi': {'giorno': 1, 'pasto': 'merenda'}}, {'oggi': False},
])
def test_input_invalidi(base, args):
    out = cambia_pasto(base[0], **{**dict(giorno=1, pasto='cena', oggi=0), **args})
    assert out['esito'] == 'errore_input'
    assert out['motivo']['frase'] and out['motivo']['frase_en']


def test_ingresso_json(base):
    request = {'piano_corrente': base[0], 'giorno': 0, 'pasto': 'cena', 'oggi': 1}
    r = subprocess.run([sys.executable, '-m', 'quadrio_gen.cambio_pasto'],
                       input=serializza(request), capture_output=True, check=True, timeout=5)
    assert serializza(json.loads(r.stdout)['piano']) == serializza(base[0])
