from contextlib import contextmanager, nullcontext
from fractions import Fraction
from types import SimpleNamespace
import time

from ortools.sat.python import cp_model
import pytest


@pytest.fixture
def budget():
    from quadrio_gen import budget_ab
    return budget_ab


def _piano(*ingredienti):
    return {'esito': 'piano', 'giorni': [{'pasti': [{'piatti': [
        {'ingredienti': [{'food_id': fid, 'grammi': grammi} for fid, grammi in ingredienti]}
    ]}]}]}


def test_costo_porzione_e_olio(budget):
    piano = _piano(('riso', 73.5), ('olio', 5.25), ('riso', 20))
    assert budget.costo_piano(piano, {'riso': Fraction('0.003'), 'olio': Fraction('0.012')}) == (
        Fraction('0.3435'), set())


@pytest.fixture
def modello(monkeypatch, budget):
    from quadrio_gen import servizio_ab

    listino = {'riso': Fraction('0.01'), 'olio': Fraction('0.02'), 'orzo': Fraction('0.02')}
    monkeypatch.setattr(budget, 'prezzi', lambda: listino)
    monkeypatch.setattr(budget, 'da_profilo', lambda p: SimpleNamespace(D=Fraction(7)))
    monkeypatch.setattr(servizio_ab, 'duplicati_colazioni', lambda *args, **kwargs: False)

    def formatta(request, w, start, proofs, scelte, solver, status):
        richiesti = []
        for v in w.voci:
            if solver.boolean_value(v.scelta):
                for i in v.ricetta.ingredienti:
                    fid = i['food_id']
                    grammi = (solver.value(v.oli[fid]) / 1000 if fid in v.oli
                              else i['grams'] * solver.value(v.fattore) / 1000)
                    richiesti.append((fid, grammi))
        return {**_piano(*richiesti), 'diagnostica': {}}

    monkeypatch.setattr(servizio_ab, 'verifica_e_formatta', formatta)

    def crea(limite):
        m = cp_model.CpModel()
        voci = []
        for fid, grammi in [('riso', 100), ('orzo', 100), ('ignoto', 100)]:
            scelta = m.new_bool_var(fid)
            fattore = m.new_int_var(0, 1000, fid+'_fattore')
            olio = m.new_int_var(0, 5000, fid+'_olio')
            m.add(fattore == 1000 * scelta)
            m.add(olio == 5000 * scelta)
            ricetta = SimpleNamespace(riga={'id': fid}, ingredienti=[
                {'food_id': fid, 'grams': grammi}, {'food_id': 'olio', 'grams': 15},
            ], pronto=True)
            voci.append(SimpleNamespace(giorno=1, pasto='pranzo', scelta=scelta,
                                         fattore=fattore, ricetta=ricetta, oli={'olio': olio}))
        m.add_exactly_one(v.scelta for v in voci)
        m.maximize(voci[1].scelta)
        return SimpleNamespace(m=m, voci=voci, seme=101, cucina={1}, step=0, catalogo=None,
                               vincolo_ar_calcio=None,
                               profilo={'budget_settimanale_eur': limite, 'kcal': 2000})

    return crea


@pytest.fixture
def esegui(monkeypatch, budget):
    from quadrio_gen import ab, due_fasi_calcio as due, servizio_ab

    fasi = []
    monkeypatch.setattr(servizio_ab, 'prepara_richiesta', lambda req, cat: (cat, req['profilo'], []))
    monkeypatch.setattr(ab, 'contesto', lambda *args: nullcontext())
    monkeypatch.setattr(due.capacita_ab, 'limite', lambda *args: {'impossibile': False})
    monkeypatch.setattr(due, 'RICERCA_A_CAMPIONE', False)  # prova della vecchia ricerca in due fasi
    monkeypatch.setattr(due, '_rispetta_ar_calcio', lambda *args: True)
    monkeypatch.setattr(due, '_fase1', lambda *args: fasi.append('fase1') or {})

    def cerca(w):
        monkeypatch.setattr(ab, 'ModelloAB', lambda *args: w)

        def risolvi(scadenza, **kwargs):
            fasi.append('fase2')
            assert w.m.has_objective()
            solver = cp_model.CpSolver()
            stato = solver.solve(w.m)
            days = ab.scelte_risolte(w, solver) if stato in budget.FATTIBILE else None
            return days, stato, solver

        w.risolvi_ab = risolvi
        start = time.monotonic()
        req = {'profilo': w.profilo, 'seme': w.seme, 'kcal': 2000, 'protein_g_min': 70}
        return due._cerca_gradino(req, None, start, start + 40, w.step, 1)

    return cerca, fasi


@pytest.mark.parametrize('step', [0, 2])
def test_tetto_rigido_nella_ricerca_ordinaria(budget, modello, esegui, monkeypatch, step):
    w = modello(1.11)
    w.step = step
    def inatteso(*args):
        pytest.fail('Minimizzazione eseguita dopo un piano entro il tetto')

    monkeypatch.setattr(budget, '_risolvi', inatteso)
    cerca, fasi = esegui
    out = cerca(w)
    assert fasi == ['fase1', 'fase2']
    assert out['esito'] == 'piano'
    assert out['budget']['costo_eur'] == out['costo_piano_euro_settimana'] == 1.1
    assert out['costo_piano_euro_settimana'] <= out['budget_limite_euro_settimana']
    w.m.add(w.voci[1].scelta == 1)
    assert cp_model.CpSolver().solve(w.m) == cp_model.INFEASIBLE


def test_budget_troppo_basso_usa_il_minimo_del_solver(modello, esegui):
    cerca, fasi = esegui
    out = cerca(modello(1.09))
    assert fasi == ['fase1', 'fase2']
    assert out['esito'] == 'impossibile'
    assert out['giorni'] == []
    motivo = out['motivo']
    assert motivo['codice'] == 'BUDGET_TROPPO_BASSO'
    assert motivo['costo_minimo_eur'] == 1.1
    assert motivo['minimo_dimostrato'] is True
    assert motivo['frase'] and motivo['frase_en']


def test_spento_identico_e_nessun_listino_letto(budget, monkeypatch):
    from quadrio_gen import due_fasi_calcio as due

    def _attendi(dati, gradini, *args):
        assert len(gradini) > 1
        piano = {'esito': 'piano', 'tempo_ms': 0, 'diagnostica': {}, 'giorni': []}
        return {0: (piano, None)}, False

    def inatteso():
        pytest.fail('Listino letto a budget spento')

    monkeypatch.setattr(due, '_attendi_gradini', _attendi)
    monkeypatch.setattr(budget, 'prezzi', inatteso)
    req = {'profilo': {}, 'seme': 101, 'kcal': 2000, 'protein_g_min': 70}
    prima = due.genera_due_fasi(req, None)
    dopo = due.genera_due_fasi({**req, 'profilo': {'budget_fascia': False}}, None)
    prima.pop('tempo_ms')
    dopo.pop('tempo_ms')
    assert prima == dopo
    assert 'budget' not in dopo


def test_ingrediente_senza_prezzo_escluso(budget, modello, esegui):
    w = modello(100)
    w.m.add(w.voci[-1].scelta == 1)
    out = esegui[0](w)
    assert out['esito'] == 'impossibile'
    assert out['motivo']['codice'] == 'ricerca_non_conclusa'
    assert out['motivo']['chiusura'] == 'costo_non_verificabile'
    assert budget.costo_piano(_piano(('ignoto', 100)), {}) == (0, {'ignoto'})


def test_impossibile_anche_senza_tetto_ha_il_motivo_ordinario(modello, esegui):
    w = modello(100)
    w.m.add_bool_or([])
    out = esegui[0](w)
    assert out['esito'] == 'impossibile'
    assert out['giorni'] == []
    assert out['motivo']['status'] == 'INFEASIBLE'
    assert out['motivo']['codice'] == 'ricerca_non_conclusa'
    assert out['motivo']['chiusura'] == 'impossibilita_dimostrata'
    assert out['diagnostica']['budget_controprova']['stato_senza_budget'] == 'INFEASIBLE'
    assert 'costo_minimo_eur' not in out['motivo']


def test_fasce_scalano_con_i_pasti_coperti(budget, monkeypatch):
    from quadrio_gen.calendario import da_profilo_banco

    monkeypatch.setattr(budget, 'fasce', lambda: {'bassa': 40, 'media': 60, 'alta': 80})
    monkeypatch.setattr(budget, 'curva', lambda: (Fraction(1), Fraction(0)))
    intero = da_profilo_banco({'pranzo_fuori': False}, scelta='tutti')
    parziale = da_profilo_banco({'pranzo_fuori': False, 'kcal': 2000}, scelta='solo_pranzo')
    for fascia, atteso in [('bassa', Fraction('207.2')), ('media', Fraction('310.8')), ('alta', Fraction('414.4'))]:
        nome, euro = budget.richiesta({'budget_fascia': fascia})
        assert nome == fascia
        assert budget.limite_persona(nome, euro, intero, 2000) == euro * 14
        assert budget.limite_persona(nome, euro, parziale, 2000) == atteso


def test_ricontrollo_non_superato_senza_piano_pulito(budget, modello, esegui, monkeypatch):
    def rifiuta(*args, **kwargs):
        raise budget.RicontrolloBudget('Ricontrollo del budget non superato.')

    monkeypatch.setattr(budget, 'annota', rifiuta)
    w = modello(100)
    w.num_workers_ricerca = 1
    budget.applica(w)
    with pytest.raises(budget.RicontrolloBudget):
        budget.annota_modello(_piano(('riso', 100)), w)
    start = time.monotonic()
    out = budget.concludi(w, {'seme': 101, 'kcal': 2000, 'protein_g_min': 70},
                          start, start + 5, 'UNKNOWN')
    assert out['esito'] == 'impossibile'
    assert out['giorni'] == []
    assert out['motivo']['chiusura'] == 'ricontrollo_costo_non_superato'


def test_minimo_non_ottimo_non_e_dimostrato(budget, modello, monkeypatch):
    w = modello(1.09)
    budget.applica(w)
    valore = int(Fraction('1.10') * w.budget.scala)
    solver_min = SimpleNamespace(value=lambda espressione: valore, best_objective_bound=valore)
    monkeypatch.setattr(budget, '_risolvi', lambda *args: (
        cp_model.FEASIBLE, _piano(('riso', 100), ('olio', 5)), solver_min))
    start = time.monotonic()
    out = budget.concludi(w, {'seme': 101, 'kcal': 2000, 'protein_g_min': 70},
                          start, start + 5, 'UNKNOWN')
    assert out['motivo']['codice'] == 'BUDGET_TROPPO_BASSO'
    assert out['motivo']['minimo_dimostrato'] is False
    assert out['motivo']['costo_minimo_eur'] == 1.1
    assert 'Abbiamo trovato un piano da 1,10 € a settimana.' in out['motivo']['frase']
    assert 'We found a plan that costs €1.10 per week.' in out['motivo']['frase_en']
    assert out['motivo']['spiegazione'] == [out['motivo']['frase']]
    assert 'minimo' not in out['motivo']['frase'].lower()
    assert 'minimum' not in out['motivo']['frase_en'].lower()


def test_verifica_originale_con_budget_attivo(budget):
    cal = SimpleNamespace(D=Fraction(7))
    profilo = {'budget_settimanale_eur': 50}
    ok = {**_piano(), 'budget': {'fascia': None, 'limite_eur': 50.0}}
    budget.verifica_originale(ok, profilo, cal, 2000)
    for piano in [{'budget': {'fascia': None, 'limite_eur': 40.0}}, {}]:
        with pytest.raises(ValueError):
            budget.verifica_originale(piano, profilo, cal, 2000)
    with pytest.raises(ValueError):
        budget.verifica_originale({'budget': {'fascia': None, 'limite_eur': 50.0}}, {}, cal, 2000)
    budget.verifica_originale({}, {}, cal, 2000)


def test_prezzi_normalizzati_a_0_9116(budget):
    import json
    aggiornamenti = json.loads((budget.DATI / 'aggiornamenti.json').read_text())
    liquide = {'173469', 'aceto_balsamico_it', 'aceto_vino_it', 'vino_bianco_it'}
    con_kg = [fid for fid, r in aggiornamenti.items() if 'eur_per_kg' in r]
    # pasta senza glutine e latte senza lattosio (24/12), bevanda di avena, avocado, semi e soia con calcio (25/12)
    assert {'168899', '2705391', '2705412', '171705', '170562', '170556', '1999630'} <= set(con_kg)
    assert len(con_kg) == 62 and not liquide & set(con_kg)
    for fid in con_kg:
        r = aggiornamenti[fid]
        assert r['normalizzazione'] == 0.9116, fid
        assert r['eur_per_g'] == round(r['eur_per_kg'] / 1000 * 0.9116, 8), fid
    for fid, r in aggiornamenti.items():
        assert r['normalizzazione'] == 0.9116 if fid in liquide else True
    # Spezie care reali (liofilizzata, cardamomo, vaniglia): sopra 0,2 euro/g per davvero.
    care = {'170075', 'cardamomo_it', 'vaniglia_it'}
    for fid, prezzo in budget.prezzi().items():
        assert prezzo > 0, fid
        assert (prezzo > Fraction(1, 5)) == (fid in care), fid


def test_stessi_gradini_e_precedenza_con_e_senza_budget(budget, monkeypatch):
    from quadrio_gen import ab, due_fasi_calcio as due

    def attendi(dati, gradini, scadenza, partenze):
        attesi, gruppi = due.gradini_e_partenze(dati['richiesta']['kcal'], 'B_prima')
        assert gradini == attesi
        assert partenze['gruppi'] == gruppi
        piani = {}
        for step in (2, ab.ULTIMO_PASSO):
            piano = _piano(('riso', 100))
            piano.update(tempo_ms=0, diagnostica={}, gradino={'id': f'AB_{step}'})
            if 'budget_settimanale_eur' in dati['richiesta']['profilo']:
                from quadrio_gen.calendario import da_profilo
                budget.annota(piano, None, da_profilo({}), Fraction(2), {'riso': Fraction('0.01')})
            piani[step] = piano, None
        return piani, False

    monkeypatch.setattr(due, '_attendi_gradini', attendi)
    for profilo in ({}, {'budget_settimanale_eur': 2}):
        req = {'profilo': profilo, 'kcal': ab.SOGLIA_ALTA, 'seme': 101, 'protein_g_min': 70}
        out = due.genera_due_fasi(req, None)
        assert out['gradino']['id'] == 'AB_2'
        if profilo:
            assert out['costo_piano_euro_settimana'] == 1 <= out['budget_limite_euro_settimana']


@pytest.mark.parametrize('limite, ingredienti', [
    (Fraction('0.99'), [('riso', 100)]),
    (Fraction('0.9999999999'), [('riso', 100)]),
    (Fraction('0.99999999999'), [('riso', 100)]),
    (Fraction(50), [('riso', 100), ('ignoto', 1)]),
])
def test_annota_ricontrolla_quantita_effettive(budget, limite, ingredienti):
    from quadrio_gen.calendario import da_profilo

    cal = da_profilo({})
    listino = {'riso': Fraction('0.01')}
    piano = _piano(*ingredienti)
    with pytest.raises(budget.RicontrolloBudget):
        budget.annota(piano, None, cal, limite, listino)
    assert 'budget' not in piano

    valido = _piano(('riso', 100))
    budget.annota(valido, None, cal, Fraction(1), listino)
    assert valido['budget_fascia'] is None
    assert valido['costo_piano_euro_settimana'] == valido['budget_limite_euro_settimana'] == 1


def test_fascia_da_misurare_errore_esplicito(budget, monkeypatch, tmp_path):
    (tmp_path / 'fasce.json').write_text(
        '{"unita":"EUR/1000_kcal","soglie":{"bassa":null,"media":null,"alta":null}}'
    )
    budget.fasce.cache_clear()
    monkeypatch.setattr(budget, 'DATI', tmp_path)
    try:
        with pytest.raises(ValueError, match='da misurare'):
            budget.richiesta({'budget_fascia': 'media'})
    finally:
        budget.fasce.cache_clear()


def test_fasce_misurate_su_tutti_i_profili_e_tre_semi(budget):
    import json

    dati = json.loads((budget.DATI / 'fasce.json').read_text())
    assert (dati['stato'], dati['profili'], dati['semi']) == ('misurato', 36, [101, 202, 303])
    assert sum(m['settimane'] for m in dati['misura'].values()) == 108
    assert dati['percentili_soglie'] == {'bassa': 10, 'media': 50, 'alta': 90}
    for fascia, soglia in dati['soglie'].items():
        assert budget.richiesta({'budget_fascia': fascia}) == (fascia, Fraction(str(soglia)))


def test_fascia_piu_alta_per_chi_mangia_poco_e_per_chi_evita_il_glutine(budget):
    from quadrio_gen.calendario import da_profilo_banco

    cal = da_profilo_banco({'pranzo_fuori': False}, scelta='tutti')
    glutine = {'vincoli': [{'categoria': 'glutine', 'tipo': 'allergia', 'severita': 'assoluto'}]}
    for fascia in budget.FASCE:
        limite = {(k, bool(p)): budget.limite_persona(*budget.richiesta({'budget_fascia': fascia, **p}), cal, k)
                  for k in (1500, 3000) for p in ({}, glutine)}
        assert limite[1500, False] / 1500 > limite[3000, False] / 3000
        assert limite[3000, False] > limite[1500, False]
        assert all(limite[k, True] > limite[k, False] for k in (1500, 3000))


def test_la_fascia_senza_glutine_lo_dice(budget):
    from quadrio_gen.calendario import da_profilo_banco

    cal, listino = da_profilo_banco({'pranzo_fuori': False}, scelta='tutti'), {'riso': Fraction(1, 100)}
    glutine = {'vincoli': [{'categoria': 'glutine', 'tipo': 'allergia', 'severita': 'assoluto'}]}
    for profilo, fascia, detto in ((glutine, 'bassa', True), ({}, 'bassa', False), (glutine, None, False)):
        out = _piano(('riso', 100))
        budget.annota(out, fascia, cal, Fraction(1), listino, profilo)
        assert ('nota' in out['budget'] and 'nota_en' in out['budget']) is detto


@pytest.mark.parametrize(('prima', 'seconda', 'esito', 'passaggi'), [
    ((('riso', 90),), None, 'piano', 1),
    ((('riso', 110),), (('riso', 100),), 'piano', 2),
    ((('riso', 110),), (('riso', 101),), 'impossibile', 2),
    ((('riso', 110),), (('riso', 100.00000001),), 'impossibile', 2),
    ((('riso', 90), ('ignoto', 1)), None, 'impossibile', 2),
    (None, (('riso', 100),), 'piano', 2),
])
def test_lavoratore_prova_prima_la_ricerca_ordinaria(budget, monkeypatch, prima, seconda, esito, passaggi):
    from quadrio_gen import due_fasi_calcio as due

    profilo = {'budget_settimanale_eur': 1}
    request = {'profilo': profilo, 'kcal': 2000, 'seme': 101, 'protein_g_min': 70}
    inizio = time.monotonic()
    deadline = inizio + 57.5
    chiamate = []

    def cerca(req, cat, t0, scadenza, gradino, worker, *args, **kwargs):
        assert (t0, gradino, worker, req['seme']) == (inizio, 2, 3, 101)
        con_tetto = budget.richiesta(req['profilo']) is not None
        chiamate.append(con_tetto)
        assert scadenza == deadline if con_tetto else inizio < scadenza < deadline
        ingredienti = seconda if con_tetto else prima
        if ingredienti is None:
            return due._senza_piano(req, t0, 'UNKNOWN')
        return {**_piano(*ingredienti), 'diagnostica': {}, 'tempo_ms': 0}

    monkeypatch.setattr(due, '_cerca_gradino', cerca)
    monkeypatch.setattr(due, 'carica', lambda *_: None)
    monkeypatch.setattr(budget, 'prezzi', lambda: {'riso': Fraction('0.01')})
    out = due._lavoratore({'richiesta': {**request, 'fotografia': 'foto', 'fotografia_sha256': ''},
                           'inizio': inizio, 'deadline': deadline, 'passo': 2, 'worker': 3})
    assert chiamate == ([False] if passaggi == 1 else [False, True])
    assert out['esito'] == esito
    if esito == 'piano':
        assert out['costo_piano_euro_settimana'] == (0.9 if passaggi == 1 else 1)
        assert out['budget_limite_euro_settimana'] == 1
    else:
        assert out['giorni'] == []


@pytest.mark.parametrize(('passo', 'residuo'), [(2, -0.01), (2, 0), (2, 0.1), (2, 13.9), (6, 19.9)])
def test_budget_tempo_residuo_insufficiente(budget, monkeypatch, passo, residuo):
    from quadrio_gen import due_fasi_calcio as due

    adesso = 100.0
    inizio = adesso - 57.5 + residuo
    monkeypatch.setattr(due, 'time', SimpleNamespace(monotonic=lambda: adesso))
    monkeypatch.setattr(due, '_cerca_gradino', lambda *a, **k: pytest.fail('Ricerca avviata senza tempo utile'))
    richiesta = {'profilo': {'budget_settimanale_eur': 1}, 'kcal': 2000, 'seme': 101, 'protein_g_min': 70}
    dati = {'richiesta': richiesta, 'inizio': inizio, 'deadline': adesso + residuo, 'passo': passo, 'worker': 3}

    out, traccia = due._cerca_con_budget(dati, None, None, budget.richiesta(richiesta['profilo']), {})

    assert out['motivo']['codice'] == 'ricerca_non_conclusa'
    assert out['motivo']['chiusura'] == 'tempo_esaurito'
    assert out['giorni'] == traccia == []
    assert out['tempo_ms'] < 60_000


@pytest.mark.parametrize('uscita_ordinaria', [True, False])
def test_budget_chiude_sessione_se_entro_fallisce(budget, monkeypatch, uscita_ordinaria):
    from quadrio_gen import due_fasi_calcio as due, sostituzioni_ab

    token = 'sessione-ordinaria'
    chiamate = []

    def cerca(*args, **kwargs):
        sostituzioni_ab._SESSIONI[token] = object()
        return {**_piano(('riso', 110)), 'diagnostica': {}, 'sessione_sostituzioni': token}

    @contextmanager
    def entro(*args, **kwargs):
        chiamate.append(None)
        if len(chiamate) == 2:
            raise RuntimeError('errore entro')
        yield []
        if uscita_ordinaria:
            raise RuntimeError('errore entro')

    monkeypatch.setattr(sostituzioni_ab, '_SESSIONI', {})
    monkeypatch.setattr(due, '_cerca_gradino', cerca)
    monkeypatch.setattr(due, 'entro', entro)
    monkeypatch.setattr(budget, 'prezzi', lambda: {'riso': Fraction('0.01')})
    richiesta = {'profilo': {'budget_settimanale_eur': 1}, 'kcal': 2000, 'seme': 101, 'protein_g_min': 70}
    inizio = time.monotonic()
    dati = {'richiesta': richiesta, 'inizio': inizio, 'deadline': inizio + 57.5, 'passo': 2, 'worker': 3}

    with pytest.raises(RuntimeError, match='errore entro'):
        due._cerca_con_budget(dati, None, None, budget.richiesta(richiesta['profilo']), {})
    assert token not in sostituzioni_ab._SESSIONI


def test_sessione_del_piano_ordinario_applica_il_tetto(modello, monkeypatch):
    from quadrio_gen import sostituzioni_ab

    w = modello(None)
    sessione = SimpleNamespace(w=w, base={})
    monkeypatch.setitem(sostituzioni_ab._SESSIONI, 'token', sessione)
    piano = {**_piano(('riso', 100), ('olio', 5)), 'sessione_sostituzioni': 'token'}
    sostituzioni_ab.applica_budget_sessione(piano, {'budget_settimanale_eur': 1.11})
    assert sessione.base == piano
    assert w.budget.limite == Fraction('1.11')
    assert cp_model.CpSolver().solve(w.m) == cp_model.OPTIMAL
    w.m.add(w.voci[1].scelta == 1)
    assert cp_model.CpSolver().solve(w.m) == cp_model.INFEASIBLE


def test_tetto_fisso_e_fascia_sul_calendario_effettivo(budget, monkeypatch):
    from quadrio_gen.calendario import da_profilo

    monkeypatch.setattr(budget, 'fasce', lambda: {'media': 4})
    monkeypatch.setattr(budget, 'curva', lambda: (Fraction(1), Fraction(0)))
    cal = da_profilo({}).come_dict()
    cal['scelta'] = 'pranzo_e_cena'
    cal['stati']['1']['pranzo'] = 'fuori'
    cal['stati']['2']['cena'] = 'libero'
    cal['stati']['3']['pranzo'] = 'da_portare'
    profilo = {'calendario': cal, 'kcal': 2000}
    # 6 pranzi al 37% e 6 cene al 32% del target di 2000 kcal.
    calendario = da_profilo(profilo)
    assert calendario.copertura(2000)['target_coperto_kcal'] == 8280
    for campo, valore, atteso in (
        ('budget_fascia', 'media', Fraction('33.12')),
        ('budget_settimanale_eur', 50, Fraction(50)),
    ):
        w = SimpleNamespace(profilo={**profilo, campo: valore}, m=cp_model.CpModel(), voci=[])
        budget.applica(w)
        assert w.budget.limite == atteso


@pytest.mark.parametrize('ultimo', ['UNKNOWN', 'INTERROTTO', 'INFEASIBLE'])
def test_tetto_basso_richiede_prova_in_ogni_gradino(budget, monkeypatch, ultimo):
    from quadrio_gen import ab, due_fasi_calcio as due

    req = {'profilo': {'budget_settimanale_eur': 1}, 'kcal': 2000, 'seme': 101, 'protein_g_min': 70}

    def attendi(dati, gradini, *args):
        risultati = {}
        for step, _ in gradini:
            if step == ab.PASSO_C and ultimo != 'INFEASIBLE':
                out = due._senza_piano(req, dati['inizio'], ultimo)
            else:
                costo = Fraction('1.10' if step == 2 else '2.30')
                out = budget.esito_budget(req, dati['inizio'], Fraction(1), costo, cp_model.OPTIMAL)
            risultati[step] = out, None
        return risultati, False

    monkeypatch.setattr(due, '_attendi_gradini', attendi)
    motivo = due.genera_due_fasi(req, None)['motivo']
    if ultimo != 'INFEASIBLE':
        assert motivo['codice'] == 'ricerca_non_conclusa'
        assert motivo['status'] == ultimo
    else:
        assert motivo['codice'] == 'BUDGET_TROPPO_BASSO'
        assert motivo['costo_minimo_eur'] == 1.1
        assert '1,10 €' in motivo['frase']
        assert '€1.10' in motivo['frase_en']


def test_gradino_concreto_senza_budget_non_esclude_ricette(modello, esegui, budget, monkeypatch):
    w = modello(100)
    del w.profilo['budget_settimanale_eur']
    w.m.add(w.voci[-1].scelta == 1)
    monkeypatch.setattr(budget, 'prezzi', lambda: pytest.fail('Listino letto senza budget'))
    out = esegui[0](w)
    assert out['esito'] == 'piano'
    assert budget.costo_piano(out, {'olio': Fraction('0.02')}) == (Fraction('0.1'), {'ignoto'})
    assert 'budget' not in out
    con_budget = modello(100)
    con_budget.step = 2
    monkeypatch.setattr(budget, 'prezzi', lambda: {'riso': Fraction('0.01'), 'olio': Fraction('0.02')})
    out = esegui[0](con_budget)
    assert out['costo_piano_euro_settimana'] == 1.1 <= out['budget_limite_euro_settimana']


def test_vincoli_salute_e_concessioni_restano_quelli_standard_a_ogni_gradino(budget, monkeypatch):
    from collections import defaultdict
    from math import ceil, floor

    from quadrio_gen import ab, regole as R, servizio_ab
    from quadrio_gen.catalogo import carica
    from test_due_fasi_calcio import richiesta_profilo

    req = richiesta_profilo('P01', 66, True)
    req['kcal'] = ab.SOGLIA_ALTA
    req['profilo'].update(budget_settimanale_eur=1000, numero_spuntini=2)
    cat, profilo, componenti = servizio_ab.prepara_richiesta(
        req, carica(req['fotografia'], req['fotografia_sha256']))
    gruppi = defaultdict(list)
    regola = ab.ModelloAB.regola

    def registra(w, gruppo, espressione):
        vincolo = regola(w, gruppo, espressione)
        gruppi[gruppo].append(vincolo.index)
        return vincolo

    monkeypatch.setattr(ab.ModelloAB, 'regola', registra)
    for step in range(ab.ULTIMO_PASSO + 1):
        gruppi.clear()
        with ab.contesto(profilo, step, componenti):
            w = ab.ModelloAB(cat, profilo, req['seme'], step=step)
            S = R.SCALA_NUTRIENTI
            assert R.PROTEINE_KG == Fraction(9, 10)
            assert R.SATURI_GIORNO == R.SATURI_MEDIA == Fraction(1, 10)
            attese = ab.concessioni_attive({k: v for k, v in profilo.items()
                                            if k != 'budget_settimanale_eur'}, step)
            assert w.concesse == attese
            dichiarate = ab.dichiarazioni(w.concesse, step, {})
            assert [c['regola'] for c in dichiarate] == [k for k in ab.RELAX if k in attese]
            vincoli = w.m.proto.constraints

            def domini(gruppo):
                return [list(vincoli[i].linear.domain) for i in gruppi[gruppo]]

            assert min(d[0] for d in domini('fibra')) >= 25 * S
            assert min(d[0] for d in domini('frutta_verdura')) >= 400 * S
            assert max(d[-1] for d in domini('sale')[:-1]) <= 5 * S
            assert domini('sale')[-1][-1] <= floor(5 * w.D * S)
            assert max(d[-1] for d in domini('zuccheri_liberi')) <= 0
            assert max(d[-1] for d in domini('saturi')) <= 0
            assert all(d[0] == ceil(w.minimo_proteico_giorno(g) * S)
                       for d, g in zip([d for d in domini('proteine_minime') if d[0] > 0], w.giorni_attivi, strict=True))
            assert gruppi['scelte_utente']
            assert any(g.startswith('quota_') and g.endswith('_max') for g in gruppi)
            prima = [str(v) for v in vincoli]
            budget.applica(w)
            assert [str(v) for v in vincoli][:len(prima)] == prima
            assert list(w.m.proto.constraints[w.budget.indice_tetto].linear.domain)[-1] == w.budget.tetto

    assert budget.limite_persona(None, Fraction(1000), w.calendario, req['kcal']) == 1000


def _sessione_cara(w, sostituzioni_ab, limite):
    solver = cp_model.CpSolver()
    assert solver.solve(w.m) == cp_model.OPTIMAL
    assert solver.boolean_value(w.voci[1].scelta)
    w.concesse, w.catalogo = (), SimpleNamespace(foods={})
    sessione = SimpleNamespace(w=w, base={}, soluzione=list(solver.response_proto.solution))
    sostituzioni_ab._SESSIONI['cara'] = sessione
    piano = {**_piano(('orzo', 100), ('olio', 5)), 'sessione_sostituzioni': 'cara'}
    return sostituzioni_ab.applica_budget_sessione(piano, {'budget_settimanale_eur': limite})


@pytest.mark.parametrize(('limite', 'stato'), [(1.11, 'DENTRO_IL_TETTO'), (1.0, 'OLTRE_IL_TETTO')])
def test_discesa_del_costo_dal_piano_libero(modello, monkeypatch, limite, stato):
    from quadrio_gen import ab, due_fasi_calcio as due, sostituzioni_ab

    monkeypatch.setattr(sostituzioni_ab, '_SESSIONI', {})
    monkeypatch.setattr(ab, 'contesto', lambda *a, **k: nullcontext())
    punti = []

    def recupera(richiesta, w, inizio, scadenza, punto):
        punti.append([v.ricetta.riga['id'] for v in w.voci if punto[0].boolean_value(v.scelta)])
        return {'esito': 'piano'}

    monkeypatch.setattr(due, '_recupera_punto', recupera)
    monkeypatch.setattr(due, 'MINIMO_ULTIMO_SOLVE_S', 0.2)
    sessione = _sessione_cara(modello(None), sostituzioni_ab, limite)
    adesso = time.monotonic()
    out, prova = due._scendi_di_costo({'seme': 101}, sessione, adesso, adesso + 1, 2)

    assert prova['status'] == stato
    if stato == 'DENTRO_IL_TETTO':
        assert out == {'esito': 'piano'} and punti == [['riso']]
    else:
        # Sotto il costo del piatto più economico non esce mai un piano: il tetto non si allarga.
        assert out is None and punti == [] and prova['eccesso_finale_eur'] > 0
