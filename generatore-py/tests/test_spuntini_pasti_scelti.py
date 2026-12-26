import json

import pytest
from ortools.sat.python import cp_model

from _catalogo import ROOT, carica_fotografia
from quadrio_gen import ab, due_fasi_calcio as df, regole as R, servizio_ab
from quadrio_gen.calendario import da_profilo_banco
from quadrio_gen.formato import piano

FLAG = '_spuntini_pasti_scelti'
QUOTA = '_quota_minima'


@pytest.fixture(scope='module')
def catalogo():
    puntatore = json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())
    return carica_fotografia(ROOT / puntatore['file'])


@pytest.fixture(scope='module')
def catalogo_povero():
    # Prima dei piatti sostanziosi del 24/12: qui la quota centrale è davvero fuori portata anche a pranzo e a cena.
    return carica_fotografia(ROOT / 'banco/catalogo/2026-12-24-cibo-vero.json')


def richiesta(id_profilo, scelta, *, solo_primo_giorno=False):
    profilo = next(p for p in json.loads((ROOT / 'banco/profili.json').read_text()) if p['id'] == id_profilo)
    cal = da_profilo_banco(profilo, scelta=scelta).come_dict()
    if solo_primo_giorno:
        for giorno in range(2, 8):
            cal['stati'][str(giorno)] = dict.fromkeys(cal['stati'][str(giorno)], 'fuori')
    return {'profilo': {**profilo, 'calendario': cal, 'inizio_settimana': '2026-12-14'},
            'kcal': profilo['kcal'], 'seme': 101, 'protein_g_min': None}


def sostituisci_gradini(monkeypatch, verifica):
    def attendi(dati, gradini, scadenza, partenze=None):
        verifica(dati['richiesta'], gradini)
        return {0: ({'esito': 'piano', 'tempo_ms': 100, 'diagnostica': {}, 'avvisi': []}, None)}, False

    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    monkeypatch.setattr(df.time, 'monotonic', lambda: 100.)


def test_p01_limite_sufficiente_output_invariato(monkeypatch, catalogo, tmp_path):
    r = richiesta('P01', 'solo_colazione')

    def verifica(req, gradini):
        assert FLAG not in req['profilo']

    sostituisci_gradini(monkeypatch, verifica)
    senza_traccia = df.genera_due_fasi(r, catalogo)
    trace = tmp_path / 'traccia.jsonl'
    risultato = df.genera_due_fasi(r, catalogo, log_tempi=str(trace))
    assert json.dumps(risultato) == json.dumps(senza_traccia)
    assert risultato['avvisi'] == []
    assert 'quota_minima' not in risultato['diagnostica']
    eventi = [json.loads(riga) for riga in trace.read_text().splitlines()]
    decisione, = [e for e in eventi if e['evento'] == 'precontrollo_quota']
    assert decisione['quota_minima'] is False
    assert not decisione['limite_quota_centrale']['impossibile']
    assert decisione['limite_quota_minima'] is None


@pytest.mark.parametrize('id_profilo,scelta,kcal,criterio,step', [
    ('P13', 'pranzo_e_cena', 5000, 'media_settimanale', 7),
    ('P20', 'solo_pranzo', 5000, 'giorno', 7),
    ('P13', 'solo_colazione', 3900, 'media_settimanale', 7),
])
def test_limite_porta_tutti_i_gradini_alla_quota_minima(monkeypatch, catalogo_povero, id_profilo, scelta, kcal, criterio, step):
    r = richiesta(id_profilo, scelta)
    r['kcal'] = kcal

    def verifica(req, gradini):
        assert req['profilo'][QUOTA] is True
        assert max(s for s, _ in gradini) == step
        assert json.loads(json.dumps(req))['profilo'][QUOTA] is True

    sostituisci_gradini(monkeypatch, verifica)
    risultato = df.genera_due_fasi(r, catalogo_povero)
    diag = risultato['diagnostica']
    assert diag['quota_minima'] is True
    assert diag['limite_quota_centrale']['criterio'] == criterio
    assert not diag['limite_quota_minima']['impossibile']
    assert QUOTA not in r['profilo']
    assert f'"{QUOTA}"' not in json.dumps(risultato)


TRE_O_PIU = [('glutine', 'lattosio', 'uova'), ('glutine', 'lattosio', 'uova', 'frutta_guscio')]
UOMO = {'sesso': 'M', 'eta': 45, 'altezza_cm': 186, 'peso_kg': 92}


# Tutti i test di sola colazione usano la ricerca vera: un piano finto non dimostra che il piano esce.
def sola_colazione(catalogo, id_profilo, evita, kcal, *, lattosio='intolleranza', seme=101, **persona):
    r = richiesta(id_profilo, 'solo_colazione')
    r.update(kcal=kcal, seme=seme)
    r['profilo'].update(kcal=kcal, **persona, vincoli=[
        {'categoria': c, 'tipo': lattosio if c == 'lattosio' else 'allergia', 'severita': 'assoluto'} for c in evita])
    out = df.genera_due_fasi(r, catalogo)
    assert out['esito'] == 'piano', out.get('motivo')
    piatti = [p for g in out['giorni'] for p in g['pasti']]
    assert len(piatti) == 7
    return piatti


@pytest.mark.parametrize('evita,kcal,peso', [
    (('glutine', 'lattosio'), 3100, 92), (('glutine', 'lattosio'), 3250, 92), (('glutine', 'lattosio'), 3600, 92),
    (('lattosio',), 3250, 92), (('lattosio',), 4200, 92), (('glutine',), 4500, 98), (('glutine',), 5000, 98), ((), 5000, 98)])
def test_sola_colazione_per_chi_mangia_molto(catalogo, evita, kcal, peso):
    sola_colazione(catalogo, 'P01', evita, kcal, **{**UOMO, 'peso_kg': peso})


@pytest.mark.parametrize('seme', [101, 202, 303])
def test_sola_colazione_senza_glutine_e_lattosio_a_3073_kcal(catalogo, seme):
    sola_colazione(catalogo, 'P01', ('glutine', 'lattosio'), 3073, seme=seme, **UOMO)


@pytest.mark.parametrize('id_profilo', ['P01', 'P08', 'P10'])
@pytest.mark.parametrize('evita', [(), ('glutine',), ('uova',), ('glutine', 'lattosio'), *TRE_O_PIU], ids='-'.join)
def test_sola_colazione_a_5000_kcal(catalogo, id_profilo, evita):
    sola_colazione(catalogo, id_profilo, evita, 5000)


def test_sola_colazione_a_5000_kcal_senza_glutine_e_con_allergia_al_latte(catalogo):
    sola_colazione(catalogo, 'P01', ('glutine', 'lattosio'), 5000, lattosio='allergia')


@pytest.mark.parametrize('lattosio', ['intolleranza', 'allergia'])
@pytest.mark.parametrize('evita', TRE_O_PIU, ids='-'.join)
def test_sola_colazione_a_4000_kcal_anche_con_tre_o_quattro_allergie(catalogo, evita, lattosio):
    sola_colazione(catalogo, 'P01', evita, 4000, lattosio=lattosio)


@pytest.mark.parametrize('kcal,minimo,massimo', [(3199, 0, 2), (3200, 0, 3), (3299, 0, 3), (3300, 2, 3)])
def test_soglie_slot_e_giorni_attivi(catalogo, kcal, minimo, massimo):
    r = richiesta('P01', 'solo_pranzo', solo_primo_giorno=True)
    r['kcal'] = kcal
    r['profilo']['calendario']['stati']['1']['pranzo'] = 'da_portare'
    r['profilo'].update({FLAG: True, 'numero_spuntini': 0})
    cat, profilo, componenti = servizio_ab.prepara_richiesta(r, catalogo)
    with ab.contesto(profilo, 0, componenti):
        assert (R.SPUNTINI_MIN, R.SPUNTINI_MAX) == (minimo, massimo)
        w = ab.ModelloAB(cat, profilo, r['seme'])
        assert set(w.pasti) == {(1, 'pranzo'), *((1, f'spuntino_{i}') for i in range(1, massimo + 1))}
        if minimo:
            indici = {v.scelta.index for v in w.voci if v.pasto.startswith('spuntino_')}
            assert any(c.has_linear() and set(c.linear.vars) == indici and c.linear.domain[0] == minimo
                       for c in w.m.proto.constraints)


def test_impossibile_anche_con_la_quota_minima_chiude_senza_gradini(monkeypatch, catalogo):
    r = richiesta('P13', 'pranzo_e_cena')
    # Le esclusioni lasciano il catalogo reale senza ricette per questo profilo.
    r['profilo']['vincoli'] = [{'tipo': 'allergia', 'alimento': fid} for fid in catalogo.foods]
    monkeypatch.setattr(df, '_attendi_gradini', lambda *args: pytest.fail('Gradini avviati'))
    risultato = df.genera_due_fasi(r, catalogo)
    assert risultato['esito'] == 'impossibile'
    assert risultato['giorni'] == []
    motivo = risultato['motivo']
    assert motivo['codice'] == 'CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI'
    assert motivo['frase'] and motivo['frase_en']
    assert motivo['kcal_massime_giorno'] == motivo['kcal_massime_media_settimana'] == 0
    assert motivo['kcal_minime_richieste'] == pytest.approx(2900*.9*.55)  # 30% del pranzo + 25% della cena
    assert motivo['quota_minima_provata'] is True
    diag = risultato['diagnostica']
    assert diag['quota_minima'] is False
    assert diag['limite_quota_centrale']['impossibile'] and diag['limite_quota_minima']['impossibile']
    assert FLAG not in json.dumps(risultato)


def test_tutti_salta_precontrollo_e_conserva_output(monkeypatch, catalogo):
    r = richiesta('P01', 'tutti')
    monkeypatch.setattr(df.capacita_ab, 'limite', lambda *args: pytest.fail('Precontrollo per tutti'))
    sostituisci_gradini(monkeypatch, lambda req, _: None)
    risultato = df.genera_due_fasi(r, catalogo)
    assert risultato['avvisi'] == []
    assert 'quota_minima' not in risultato['diagnostica']
    cat, profilo, componenti = servizio_ab.prepara_richiesta(r, catalogo)
    with ab.contesto(profilo, 0, componenti):
        assert (R.SPUNTINI_MIN, R.SPUNTINI_MAX) == (0, 2)
        w = ab.ModelloAB(cat, profilo, r['seme'])
        assert (1, 'spuntino_1') in w.pasti and (7, 'spuntino_2') in w.pasti


def test_flag_utente_rimosso_senza_calendario(monkeypatch, catalogo):
    r = richiesta('P01', 'solo_colazione')
    del r['profilo']['calendario']
    r['profilo'][FLAG] = True

    def verifica(req, gradini):
        assert FLAG not in req['profilo']

    sostituisci_gradini(monkeypatch, verifica)
    risultato = df.genera_due_fasi(r, catalogo)
    assert risultato['esito'] == 'piano'
    assert FLAG not in json.dumps(risultato)


def test_piano_con_spuntino_e_ricontrollo_senza_modalita(catalogo):
    # A pranzo c'è posto: 30% del pranzo e 5% dello spuntino fanno la quota del 35%.
    r = richiesta('P01', 'solo_pranzo', solo_primo_giorno=True)
    r['profilo'][FLAG] = True
    cat, profilo, componenti = servizio_ab.prepara_richiesta(r, catalogo)
    with ab.contesto(profilo, 0, componenti):
        w = ab.ModelloAB(cat, profilo, r['seme'])
        w.m.add(sum(v.scelta for v in w.pasti[1, 'spuntino_1']) == 1)
        w.m.clear_objective()
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        solver.parameters.max_time_in_seconds = 3
        status = solver.solve(w.m)
        assert status in (cp_model.FEASIBLE, cp_model.OPTIMAL)
        scelte = ab.scelte_risolte(w, solver)
        risultato = servizio_ab.verifica_e_formatta(r, w, 0, [], scelte, solver, status)
        spuntini = [m for m in risultato['giorni'][0]['pasti'] if m['tipo'] == 'spuntino']
        assert 1 <= len(spuntini) <= 2
        assert all(not g['pasti'] for g in risultato['giorni'][1:])
        avviso, = [a for a in risultato['avvisi'] if isinstance(a, dict) and a.get('codice') == 'SPUNTINO_AGGIUNTO']
        assert avviso['frase'] and avviso['frase_en']
        assert FLAG not in json.dumps(risultato)
        assert risultato['copertura']['giorni'][0]['quota'] == 0.36
        senza_modalita = {k: v for k, v in profilo.items() if k != FLAG}
        with pytest.raises(ValueError, match='spuntino non richiesto'):
            piano(cat, scelte, r['seme'], None, False, None, [], senza_modalita, r['kcal'])
