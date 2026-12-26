import copy
import json
import subprocess
import sys
import time
from collections import Counter
from fractions import Fraction

import pytest
from ortools.sat.python import cp_model

from quadrio_gen import ab, cambio_pasto, regole, regole_pasti, servizio_ab
from quadrio_gen.calendario import GIORNI, PASTI, Calendario
from quadrio_gen.cambio_pasto import ORDINE, CalorieModificabili, cambia_pasto
from quadrio_gen.catalogo import carica
from quadrio_gen.modello import lin
from _campione import scelte_e_punto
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
        scelte, status, s = scelte_e_punto(w, req['seme'])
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
    assert out['piatti_invariati'] == len(ids_prima & ids_dopo)
    assert out['piatti_invariati'] / out['piatti_totali_modificabili'] >= 0.8
    assert out['tempo_ms'] < 60_000
    for g in dopo['giorni'][1:]:
        obiettivo = dopo['copertura']['giorni'][g['giorno']-1]['quota'] * opzioni['kcal']
        assert .97 * obiettivo <= g['totali']['kcal'] <= 1.03 * obiettivo


def senza_posto_per_spuntini(piano, giorno, kcal):
    """Una colazione così grande è ammessa solo in un giorno senza spuntini (REGOLE-PASTI.md, punto 1)."""
    colazione = sum(d['totali']['kcal'] for d in pasto(piano, giorno, 'colazione')['piatti'])
    return colazione > regole_pasti.limiti('colazione', kcal, 1)[1]


def controlla_pasto_in_corso(base, giorno, quota):
    piano, opzioni = base
    out = cambia_pasto(piano, giorno, 'pranzo', oggi={'giorno': giorno, 'pasto': 'colazione'}, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    assert serializza(pasto(out['piano'], giorno, 'colazione')) == serializza(pasto(piano, giorno, 'colazione'))
    assert 'pranzo' in out['piano']['copertura']['giorni'][giorno]['fuori']
    assert 'colazione' not in out['piano']['copertura']['giorni'][giorno]['fuori']
    assert 'pranzo' not in {m['id'] for m in out['piano']['giorni'][giorno]['pasti']}
    kcal = sum(d['totali']['kcal'] for m in out['piano']['giorni'][giorno]['pasti']
               if m['id'] != 'colazione' for d in m['piatti'])
    assert .97 * quota * opzioni['kcal'] <= kcal <= 1.03 * quota * opzioni['kcal']
    return out['piano']


def test_oggi_con_pasto_in_corso(base):
    piano, opzioni = base
    giorno = next(g for g in range(7) if sum(d['totali']['kcal'] for d in pasto(piano, g, 'colazione')['piatti'])
                  < regole_pasti.limiti('colazione', opzioni['kcal'])[1] - 1)
    controlla_pasto_in_corso(base, giorno, .45)  # cena e due spuntini


def test_oggi_con_colazione_da_giorno_senza_spuntini(base):
    """Dopo una colazione così grande gli spuntini non ci stanno: la loro parte va agli altri pasti, non si pretende."""
    piano, opzioni = base
    giorni = [g for g in range(7) if senza_posto_per_spuntini(piano, g, opzioni['kcal'])]
    assert giorni, 'il piano di prova non ha più una colazione grande: cambiare seme'
    nuovo = controlla_pasto_in_corso(base, giorni[0], 33/88)
    assert {m['id'] for m in nuovo['giorni'][giorni[0]]['pasti']} == {'colazione', 'cena'}


@pytest.mark.parametrize(('ultimo', 'fatti', 'quota'), [
    # 1.500 kcal: colazione fino a 330 con due spuntini, 347 con uno, oltre con nessuno. Quote 19/36/33/12.
    ('colazione', {'colazione': 300}, .33 + .12),
    ('colazione', {'colazione': 340}, .33*94/88 + .06),
    ('colazione', {'colazione': 347.36842}, .33/.88),   # sul filo il modello ha un margine: niente spuntini
    ('colazione', {'colazione': 366}, .33/.88),
    # L'unico spuntino possibile è già stato mangiato.
    ('spuntino_1', {'colazione': 340, 'spuntino_1': 100}, .33*94/88),
    ('pranzo', {'colazione': 300, 'spuntino_1': 100}, .33 + .06),
    # Anche un pranzo grande toglie il posto agli spuntini (fino a 600 con due, 631 con uno).
    ('pranzo', {'colazione': 300, 'pranzo': 660}, .33/.88),
])
def test_obiettivo_del_resto_della_giornata(ultimo, fatti, quota):
    stati = {g: dict.fromkeys(PASTI, 'a_casa') for g in GIORNI}
    if 'pranzo' not in fatti:
        stati[1]['pranzo'] = 'fuori'
    ambito = CalorieModificabili(Calendario(stati, kcal=1500), 1500, (1, ORDINE.index(ultimo)), False,
                                 {(1, p): k for p, k in fatti.items()})
    assert float(ambito.obiettivo(1)) == pytest.approx(1500*quota)
    assert float(ambito.obiettivo(2)) == 1500


def test_piano_anche_se_la_ricerca_larga_non_conclude(base, monkeypatch):
    """P29/202, pranzo di oggi saltato: su tutta la settimana insieme 40 s non bastavano. Si parte da una vicina."""
    piano, opzioni = base
    giorno = next(g for g in range(7) if senza_posto_per_spuntini(piano, g, opzioni['kcal']))
    vero = cambio_pasto._solver
    larghe = []

    def corto(w, scadenza, massimo_s, prima):
        s = vero(w, scadenza, massimo_s, prima)
        if not prima:
            larghe.append(1)
            s.parameters.max_time_in_seconds = .01
        return s

    monkeypatch.setattr(cambio_pasto, '_solver', corto)
    out = cambia_pasto(piano, giorno, 'pranzo', oggi={'giorno': giorno, 'pasto': 'colazione'}, **opzioni)
    assert larghe and out['esito'] == 'piano', out.get('motivo')
    ids = [[{(m['id'], d['dish_id']) for m in g['pasti'] for d in m['piatti']} for g in p['giorni']]
           for p in (piano, out['piano'])]
    assert sum(not prima <= dopo for i, (prima, dopo) in enumerate(zip(*ids)) if i != giorno) <= 1


@pytest.mark.parametrize(('kcal', 'numero', 'quota'), [
    (1500, 1, .33*94/88),    # un solo spuntino chiesto e già mangiato: non se ne pretende un altro
    (1500, None, .33 + .06),
    (1500, 2, .33 + .06),
    (3400, 1, .30 + .095),   # da 3.300 kcal gli spuntini sono almeno due
])
def test_obiettivo_col_numero_di_spuntini_chiesto(kcal, numero, quota):
    stati = {g: dict.fromkeys(PASTI, 'a_casa') for g in GIORNI}
    fatti = {(1, 'colazione'): .19*kcal, (1, 'spuntino_1'): .06*kcal, (1, 'pranzo'): .35*kcal}
    ambito = CalorieModificabili(Calendario(stati, kcal=kcal), kcal, (1, 2), False, fatti, numero)
    assert float(ambito.obiettivo(1)) == pytest.approx(kcal*quota)
    assert float(ambito.obiettivo(2)) == kcal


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


@pytest.mark.parametrize('alterazione', ['ingredienti', 'copertura'])
def test_piano_manomesso_in_un_pasto_fisso(base, alterazione):
    piano, opzioni = base
    piano = copy.deepcopy(piano)
    if alterazione == 'ingredienti':
        ingrediente = pasto(piano, 0, 'cena')['piatti'][0]['ingredienti'][0]
        ingrediente['food_id'] = 'ingrediente-estraneo-alla-ricetta'
    else:
        piano['copertura']['giorni'][0]['quota'] = 0.99

    out = cambia_pasto(piano, 6, 'cena', oggi=5, **opzioni)

    assert out['esito'] in ('nessun_piano', 'errore_input')
    assert 'piano' not in out


@pytest.fixture(scope='module')
def ultimo_giorno_senza_cena(base):
    piano, opzioni = base
    out = cambia_pasto(piano, 6, 'cena', oggi=5, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    return out


def test_piatto_rifiutato_nello_storico_non_rientra(base, ultimo_giorno_senza_cena):
    piano, opzioni = base
    controllo = ultimo_giorno_senza_cena['piano']
    ids_pranzo = {d['dish_id'] for d in pasto(piano, 6, 'pranzo')['piatti']}
    dish_id = next(d['dish_id'] for d in pasto(controllo, 6, 'pranzo')['piatti']
                   if d['dish_id'] in ids_pranzo)
    # Il formato dello storico rappresenta il rifiuto con l'esito «cambiato».
    storico = [{'dish_id': dish_id, 'esito': 'cambiato'}]

    out = cambia_pasto(piano, 6, 'cena', oggi=5, storico_esiti=storico, **opzioni)

    assert out['esito'] == 'piano', out.get('motivo')
    ids = {d['dish_id'] for m in out['piano']['giorni'][6]['pasti'] for d in m['piatti']}
    assert dish_id not in ids, f'Piatto rifiutato riapparso nel giorno rigenerato: {dish_id}'


def test_piatto_con_ingrediente_sgradito_non_rientra(base, ultimo_giorno_senza_cena):
    piano, opzioni = base
    controllo = ultimo_giorno_senza_cena['piano']
    ids_originali = {d['dish_id'] for m in piano['giorni'][6]['pasti'] for d in m['piatti']}
    ingredienti_fissi = {i['food_id'] for g in piano['giorni'][:6] for m in g['pasti']
                         for d in m['piatti'] for i in d['ingredienti']}
    piatto, food_id = next(
        (d, i['food_id']) for m in controllo['giorni'][6]['pasti'] for d in m['piatti']
        if d['dish_id'] in ids_originali for i in d['ingredienti']
        if i['grammi'] > 0 and i['food_id'] not in ingredienti_fissi)
    profilo = copy.deepcopy(opzioni['profilo'])
    profilo.setdefault('vincoli', []).append({
        'tipo': 'non_gradito', 'severita': 'preferibile', 'alimento': food_id,
    })

    out = cambia_pasto(piano, 6, 'cena', oggi=5, **{**opzioni, 'profilo': profilo})

    assert out['esito'] == 'piano', out.get('motivo')
    piatti = [d for m in out['piano']['giorni'][6]['pasti'] for d in m['piatti']]
    assert piatto['dish_id'] not in {d['dish_id'] for d in piatti}
    assert all(i['food_id'] != food_id for d in piatti for i in d['ingredienti'])


def test_cambio_da_portare_sostituisce_i_piatti_non_trasportabili(base):
    piano, opzioni = base
    ricette = {r.riga['id']: r.riga for r in opzioni['catalogo'].ricette}
    giorno = next(g['giorno'] - 1 for g in reversed(piano['giorni'][1:])
                  if any(ricette[d['dish_id']].get('trasportabile') is not True
                         for d in pasto(piano, g['giorno'] - 1, 'cena')['piatti']))
    assert 'cena' not in piano['copertura']['giorni'][giorno]['da_portare']

    out = cambia_pasto(piano, giorno, 'cena', 'da_portare', oggi=giorno - 1, **opzioni)

    assert out['esito'] == 'piano', out.get('motivo')
    assert 'cena' in out['piano']['copertura']['giorni'][giorno]['da_portare']
    piatti = pasto(out['piano'], giorno, 'cena')['piatti']
    assert piatti
    assert all(ricette[d['dish_id']].get('trasportabile') is True for d in piatti)


def test_stesso_cambio_con_lo_stesso_seme(base):
    piano, opzioni = base
    primo = cambia_pasto(piano, 1, 'cena', oggi=0, **opzioni)
    secondo = cambia_pasto(piano, 1, 'cena', oggi=0, **opzioni)
    for out in (primo, secondo):
        assert out['esito'] == 'piano', out.get('motivo')
        assert out['piano']['seme'] == piano['seme']
        del out['tempo_ms'], out['piano']['tempo_ms']
        for fase in out['piano']['diagnostica']['settimana']:
            fase.pop('tempo_deterministico', None)

    assert primo == secondo
    print('Determinismo del cambio: uscite identiche al netto delle misure di tempo.')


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
        # Colazione, pranzo e spuntini al 78% della giornata: senza cena il tetto del 7° giorno è il 77% (70% + 10%).
        resto = lin([t for v in w.voci if v.giorno == 7 and v.pasto != 'cena' for t in v.nutrienti['kcal']])
        w.m.add(resto >= 78 * opzioni['kcal'] * regole.SCALA_NUTRIENTI // 100)
        scelte, status, s = scelte_e_punto(w, req['seme'], 60)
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


def test_cambio_pasto_accetta_budget_originale_in_ab_1(base, monkeypatch):
    from quadrio_gen import budget_ab
    from quadrio_gen.calendario import da_profilo

    piano, opzioni = base
    piano = copy.deepcopy(piano)
    piano['gradino']['id'] = 'AB_1'
    piano['concessioni'] = [{'regola': 'calorie_media', 'frase': ab.RELAX['calorie_media']}]
    profilo = {**opzioni['profilo'], 'budget_settimanale_eur': 1000}
    opzioni = {**opzioni, 'profilo': profilo}
    listino = dict.fromkeys(opzioni['catalogo'].foods, Fraction('0.01'))
    monkeypatch.setattr(budget_ab, 'prezzi', lambda: listino)

    rifiutato = cambia_pasto(piano, 6, 'cena', oggi=5, **opzioni)
    assert rifiutato['esito'] == 'errore_input'
    assert 'budget originale' in rifiutato['motivo']['dettaglio']

    budget_ab.annota(piano, None, da_profilo(profilo), Fraction(1000), listino)
    out = cambia_pasto(piano, 6, 'cena', oggi=5, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    assert out['piano']['gradino']['id'] == 'AB_1'
    assert out['piano']['budget']['limite_eur'] == 1000
    assert out['piano']['budget']['costo_eur'] <= 1000


def test_preparazione_sostituzioni_accetta_budget_originale_in_ab_1(base, monkeypatch):
    from quadrio_gen import budget_ab
    from quadrio_gen.calendario import da_profilo
    from quadrio_gen.sostituzioni_ab import prepara_da_piano, _SESSIONI

    piano, opzioni = base
    piano = copy.deepcopy(piano)
    piano['gradino']['id'] = 'AB_1'
    piano['concessioni'] = [{'regola': 'calorie_media', 'frase': ab.RELAX['calorie_media']}]
    req = richiesta_profilo('P01', piano['protein_g_min'], True)
    profilo = {**opzioni['profilo'], 'budget_settimanale_eur': 1000}
    listino = dict.fromkeys(opzioni['catalogo'].foods, Fraction('0.01'))
    monkeypatch.setattr(budget_ab, 'prezzi', lambda: listino)
    req.update(piano=piano, profilo=profilo)

    with pytest.raises(ValueError, match='budget originale'):
        prepara_da_piano(req)
    budget_ab.annota(piano, None, da_profilo(profilo), Fraction(1000), listino)
    out = prepara_da_piano(req)
    assert out['esito'] == 'piano_preparato', out
    _SESSIONI.pop(out['sessione_sostituzioni'])
    assert out['piano']['gradino']['id'] == 'AB_1'
    assert out['piano']['budget']['limite_eur'] == 1000
    assert out['piano']['budget']['costo_eur'] <= 1000


@pytest.mark.parametrize('giorno', [3, 4, 5, 6])
def test_settimana_cambiata_resta_modificabile(base, giorno):
    """Dopo «mangio fuori» il giudice delle sostituzioni riconosce la settimana appena confermata."""
    from quadrio_gen.calendario import da_profilo
    from quadrio_gen.sostituzioni_ab import esegui_richiesta, prepara_da_piano, _SESSIONI

    piano, opzioni = base
    out = cambia_pasto(piano, giorno, 'cena', oggi=1, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    origine = da_profilo(opzioni['profilo']).come_dict()
    calendario = copy.deepcopy(origine)
    calendario['stati'][next(k for k in calendario['stati'] if int(k) == giorno + 1)]['cena'] = 'fuori'
    req = richiesta_profilo('P01', piano['protein_g_min'], True)
    req.update(piano=out['piano'], profilo={**opzioni['profilo'], 'calendario': calendario},
               calendario_origine=origine)
    preparato = prepara_da_piano(req)
    assert preparato['esito'] == 'piano_preparato', preparato
    token = preparato['sessione_sostituzioni']
    altro = next(g for g in range(7, 0, -1) if g != giorno + 1)
    scelta = esegui_richiesta({'sessione_sostituzioni': token, 'piano': preparato['piano'],
                               'casella': {'giorno': altro, 'pasto': 'cena', 'posizione': 0}})
    assert scelta['esito'] == 'alternative', scelta
    for proposta in scelta['proposte']:
        for g in proposta['piano']['giorni']:
            obiettivo = proposta['piano']['copertura']['giorni'][g['giorno']-1]['quota'] * opzioni['kcal']
            assert .9 * obiettivo <= g['totali']['kcal'] <= 1.1 * obiettivo
    _SESSIONI.clear()


def test_preparazione_e_sostituzione_puliscono_i_nomi(base, monkeypatch):
    """A chi mangia glutine non torna la scritta «senza glutine» quando prepara o cambia un piatto (REGOLE-PASTI, 4)."""
    from quadrio_gen import sostituzioni_ab as sa

    piano, opzioni = base
    presente = next(i['food_id'] for i in piano['giorni'][0]['pasti'][1]['piatti'][0]['ingredienti'])

    def carica_con_scritta(*args):
        cat = carica(*args)
        cat.foods[presente] = {**cat.foods[presente], 'name_it': cat.foods[presente]['name_it'] + ' senza glutine'}
        return cat

    monkeypatch.setattr('quadrio_gen.catalogo.carica', carica_con_scritta)
    req = richiesta_profilo('P01', piano['protein_g_min'], True)
    req.update(piano=piano, profilo=opzioni['profilo'])
    preparato = sa.prepara_da_piano(req)
    assert preparato['esito'] == 'piano_preparato', preparato
    assert 'senza glutine' not in json.dumps(preparato['piano'], ensure_ascii=False).lower()
    scelta = sa.esegui_richiesta({'sessione_sostituzioni': preparato['sessione_sostituzioni'], 'piano': preparato['piano'],
                                  'casella': {'giorno': 7, 'pasto': 'cena', 'posizione': 0}})
    assert scelta['esito'] == 'alternative', scelta
    assert 'senza glutine' not in json.dumps(scelta, ensure_ascii=False).lower()
    sa._SESSIONI.clear()


def _calcio_irraggiungibile(monkeypatch):
    vero = ab.target_micro
    monkeypatch.setattr(ab, 'target_micro', lambda p, *a: {**vero(p, *a), 'calcium_mg_100g': 2500})


def test_calcio_basso_dopo_aver_tolto_un_pasto_si_accetta_con_avviso(base, monkeypatch):
    """Decisione di Matteo del 25/12: vale solo se è la persona a togliere il pasto. Lo sgarro resta com'era."""
    from quadrio_gen.calendario import da_profilo
    from quadrio_gen.sostituzioni_ab import prepara_da_piano, _SESSIONI

    piano, opzioni = base
    _calcio_irraggiungibile(monkeypatch)
    out = cambia_pasto(piano, 4, 'cena', oggi=1, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    avviso = out['piano']['avvisi'][0]
    assert avviso['codice'] == 'CALCIO_BASSO_DOPO_CAMBIO'
    assert avviso['frase'] and avviso['frase_en']
    foods = opzioni['catalogo'].foods
    vero = sum(float(q) * (foods[f].get('calcium_mg_100g') or 0) / 100 for f, q in spesa(out['piano']).items())
    assert avviso['calcio_previsto_mg'] == pytest.approx(vero, abs=.1)
    assert avviso['calcio_previsto_mg'] < avviso['calcio_minimo_mg']
    assert cambia_pasto(piano, 4, 'cena', 'libero', oggi=1, **opzioni)['esito'] == 'nessun_piano'

    # La settimana accettata resta modificabile solo se chi chiede dichiara l'avviso.
    origine = da_profilo(opzioni['profilo']).come_dict()
    calendario = copy.deepcopy(origine)
    calendario['stati'][next(k for k in calendario['stati'] if int(k) == 5)]['cena'] = 'fuori'
    req = richiesta_profilo('P01', piano['protein_g_min'], True)
    req.update(piano=out['piano'], profilo={**opzioni['profilo'], 'calendario': calendario}, calendario_origine=origine)
    assert prepara_da_piano(req)['esito'] == 'piano_non_preparabile'
    preparato = prepara_da_piano({**req, 'calcio_avvisato': True})
    assert preparato['esito'] == 'piano_preparato', preparato
    assert preparato['piano']['avvisi'][0]['codice'] == 'CALCIO_BASSO_DOPO_CAMBIO'
    _SESSIONI.pop(preparato['sessione_sostituzioni'])


def test_calcio_basso_senza_pasti_tolti_resta_vietato(base, monkeypatch):
    from quadrio_gen.calendario import da_profilo
    from quadrio_gen.sostituzioni_ab import prepara_da_piano

    piano, opzioni = base
    _calcio_irraggiungibile(monkeypatch)
    req = richiesta_profilo('P01', piano['protein_g_min'], True)
    req.update(piano=piano, profilo=opzioni['profilo'], calendario_origine=da_profilo(opzioni['profilo']).come_dict(),
               calcio_avvisato=True)
    assert prepara_da_piano(req)['esito'] == 'piano_non_preparabile'


def test_calcio_raggiungibile_dopo_il_cambio_senza_avviso(base):
    piano, opzioni = base
    out = cambia_pasto(piano, 4, 'cena', oggi=1, **opzioni)
    assert out['esito'] == 'piano'
    assert not any(isinstance(a, dict) and a.get('codice') == 'CALCIO_BASSO_DOPO_CAMBIO' for a in out['piano']['avvisi'])


def test_sposta_cambia_solo_le_porzioni_dei_due_giorni(base):
    from quadrio_gen.sostituzioni_ab import prepara_da_piano, _SESSIONI

    piano, opzioni = base
    richiesta = {**richiesta_profilo('P01', piano['protein_g_min'], True), 'profilo': opzioni['profilo']}
    provati = 0
    for a in range(6):
        for b in range(a + 1, 7):
            for nome in ('pranzo', 'cena'):
                nuovo = copy.deepcopy(piano)
                pa, pb = pasto(nuovo, a, nome)['piatti'], pasto(nuovo, b, nome)['piatti']
                if pa[0]['slot'] != pb[0]['slot'] or pa[0]['dish_id'] == pb[0]['dish_id'] or pa[0]['avanzo'] or pb[0]['avanzo']:
                    continue
                pa[0], pb[0] = pb[0], pa[0]
                req = {**richiesta, 'piano': nuovo}
                if prepara_da_piano(req)['esito'] == 'piano_preparato':
                    continue
                provati += 1
                out = prepara_da_piano({**req, 'giorni_modificabili': [a + 1, b + 1]})
                if out['esito'] != 'piano_preparato':
                    continue
                _SESSIONI.pop(out['sessione_sostituzioni'])
                assert out['porzioni_cambiate']
                assert {c['giorno'] for c in out['porzioni_cambiate']} <= {a + 1, b + 1}
                for prima, dopo in zip(nuovo['giorni'], out['piano']['giorni']):
                    assert [[d['dish_id'] for d in m['piatti']] for m in prima['pasti']] == \
                        [[d['dish_id'] for d in m['piatti']] for m in dopo['pasti']]
                    if prima['giorno'] not in (a + 1, b + 1):
                        assert spesa({'giorni': [prima]}) == spesa({'giorni': [dopo]})
                return
    pytest.fail(f'nessuno dei {provati} scambi riesce aggiustando le porzioni')


@pytest.mark.parametrize('giorni', [[1], [1, 1], [0, 2], [1, 2, 3], 'lunedì', [True, 2]])
def test_sposta_giorni_modificabili_non_validi(base, giorni):
    from quadrio_gen.sostituzioni_ab import prepara_da_piano

    piano, opzioni = base
    req = {**richiesta_profilo('P01', piano['protein_g_min'], True), 'profilo': opzioni['profilo'], 'piano': piano}
    with pytest.raises(ValueError, match='giorni_modificabili'):
        prepara_da_piano({**req, 'giorni_modificabili': giorni})
