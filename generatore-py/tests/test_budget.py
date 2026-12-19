from contextlib import nullcontext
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
        return due._cerca_gradino(req, None, start, start + 40, 0, 1)

    return cerca, fasi


def test_tetto_rigido_nella_ricerca_ordinaria(budget, modello, esegui, monkeypatch):
    w = modello(1.11)
    def inatteso(*args):
        pytest.fail('Minimizzazione eseguita dopo un piano entro il tetto')

    monkeypatch.setattr(budget, '_risolvi', inatteso)
    cerca, fasi = esegui
    out = cerca(w)
    assert fasi == ['fase1', 'fase2']
    assert out['esito'] == 'piano'
    assert out['budget']['costo_eur'] == 1.1 <= out['budget']['limite_eur']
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
    assert budget.costo_piano(_piano(('ignoto', 100)), {}) == (0, {'ignoto'})


def test_ab0_impossibile_anche_senza_tetto_ha_un_motivo_distinto(modello, esegui):
    w = modello(100)
    w.m.add_bool_or([])
    out = esegui[0](w)
    assert out['esito'] == 'impossibile'
    assert out['giorni'] == []
    assert out['ricerca_esaurita'] is True
    assert out['stato_ricerca'] == 'impossibilita_dimostrata'
    assert out['motivo']['codice'] == 'BUDGET_RICHIEDE_CONCESSIONI'
    assert out['motivo']['frase'] and out['motivo']['frase_en']
    assert 'costo_minimo_eur' not in out['motivo']


def test_fasce_scalano_con_i_pasti_coperti(budget, monkeypatch):
    from quadrio_gen.calendario import da_profilo_banco

    monkeypatch.setattr(budget, 'fasce', lambda: {'bassa': 40, 'media': 60, 'alta': 80})
    intero = da_profilo_banco({'pranzo_fuori': False}, scelta='tutti')
    parziale = da_profilo_banco({'pranzo_fuori': False}, scelta='solo_pranzo')
    for fascia, atteso in [('bassa', 16), ('media', 24), ('alta', 32)]:
        nome, euro = budget.richiesta({'budget_fascia': fascia})
        assert nome == fascia
        assert budget.limite_scalato(euro, intero) == euro
        assert budget.limite_scalato(euro, parziale) == atteso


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
    assert out['motivo']['chiusura'] == 'tempo_esaurito'


def test_minimo_non_ottimo_non_e_dimostrato(budget, modello, monkeypatch):
    w = modello(1.09)
    budget.applica(w)
    solver_min = SimpleNamespace(value=lambda espressione: 10**9, best_objective_bound=10**9)
    monkeypatch.setattr(budget, '_risolvi', lambda *args: (
        cp_model.FEASIBLE, {'esito': 'piano'}, solver_min))
    start = time.monotonic()
    out = budget.concludi(w, {'seme': 101, 'kcal': 2000, 'protein_g_min': 70},
                          start, start + 5, 'UNKNOWN')
    assert out['motivo']['codice'] == 'BUDGET_TROPPO_BASSO'
    assert out['motivo']['minimo_dimostrato'] is False


def test_verifica_originale_con_budget_attivo(budget):
    cal = SimpleNamespace(D=Fraction(7))
    profilo = {'budget_settimanale_eur': 50}
    ok = {'budget': {'fascia': None, 'limite_eur': 50.0}}
    budget.verifica_originale(ok, profilo, cal, 0)
    for piano in [{'budget': {'fascia': None, 'limite_eur': 40.0}}, {}]:
        with pytest.raises(ValueError):
            budget.verifica_originale(piano, profilo, cal, 0)
    with pytest.raises(ValueError):
        budget.verifica_originale({'budget': {'fascia': None, 'limite_eur': 50.0}}, {}, cal, 0)
    budget.verifica_originale({}, {}, cal, 0)


def test_prezzi_normalizzati_a_0_9116(budget):
    import json
    aggiornamenti = json.loads((budget.DATI / 'aggiornamenti.json').read_text())
    liquide = {'173469', 'aceto_balsamico_it', 'aceto_vino_it', 'vino_bianco_it'}
    con_kg = [fid for fid, r in aggiornamenti.items() if 'eur_per_kg' in r]
    assert len(con_kg) == 54 and not liquide & set(con_kg)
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
