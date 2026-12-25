from fractions import Fraction
from time import monotonic
from types import SimpleNamespace

import pytest
from ortools.sat.python import cp_model

from quadrio_gen import budget_ab, capacita_ab, due_fasi_calcio as df, regole
from test_spuntini_pasti_scelti import catalogo, richiesta


@pytest.mark.parametrize('massimo,atteso', [(99, True), (100, False), (101, False)])
def test_prova_calorie_confine_esatto(massimo, atteso):
    m = cp_model.CpModel()
    energia = m.new_int_var(0, massimo, 'kcal')
    prova = capacita_ab.prova_limite(m, energia, 100, monotonic() + 2, massimizza=True)
    assert prova['impossibile'] is atteso
    assert prova['limite_intero'] == massimo


@pytest.mark.parametrize('minimo,atteso', [(999, False), (1000, False), (1001, True)])
def test_prova_costo_tolleranza_zero(minimo, atteso):
    m = cp_model.CpModel()
    costo = m.new_int_var(minimo, minimo + 100, 'costo')
    prova = capacita_ab.prova_limite(m, costo, 1000, monotonic() + 2, massimizza=False)
    assert prova['impossibile'] is atteso
    assert prova['limite_intero'] == minimo


def test_prova_scaduta_non_dichiara_impossibile():
    m = cp_model.CpModel()
    energia = m.new_int_var(0, 0, 'kcal')
    assert capacita_ab.prova_limite(m, energia, 100, monotonic() - 1, massimizza=True) == {
        'impossibile': False, 'stato': 'TEMPO_ESAURITO',
    }


def test_risposta_budget_distingue_limite_inferiore_da_prezzo_del_piano():
    out = budget_ab.esito_budget({'seme': 101, 'kcal': 1500, 'protein_g_min': None}, monotonic(),
                                Fraction('0.009'), Fraction('0.025'), cp_model.FEASIBLE,
                                limite_capacita=Fraction('0.0101'))
    motivo = out['motivo']
    assert out['stato_ricerca'] == 'impossibilita_dimostrata'
    assert motivo['codice'] == 'BUDGET_TROPPO_BASSO'
    assert motivo['costo_minimo_eur'] == 0.025
    assert motivo['costo_minimo_necessario_eur'] == 0.0101
    assert not motivo['minimo_dimostrato']
    assert '0,03' in motivo['frase']
    assert '0.03' in motivo['frase_en']


def test_limite_obiettivo_con_costante():
    m = cp_model.CpModel()
    costo = m.new_int_var(10, 20, 'costo')
    prova = capacita_ab.prova_limite(m, costo + 7, 16, monotonic() + 2, massimizza=False)
    assert prova['impossibile']
    assert prova['limite_intero'] == 17


@pytest.mark.parametrize('massimizza,estremo', [(True, 47), (False, -43)])
@pytest.mark.parametrize('interrotto', [False, True])
def test_limite_intero_con_ottimo_noto(monkeypatch, massimizza, estremo, interrotto):
    modello = cp_model.CpModel()
    x = modello.new_int_var(-5, 5, 'x')
    y = modello.new_int_var(-5, 5, 'y')
    modello.add(x + y == 1)  # da x=-4, y=5 a x=5, y=-4
    offset = 2 ** 53 + 1
    obiettivo = 7 * x - 3 * y + offset
    ottimo = offset + estremo
    solver = cp_model.CpSolver()
    if interrotto:
        # Fermarsi sul primo testimone subottimo evita di dipendere dal carico della macchina.
        modello.add_hint(x, 0)
        modello.add_hint(y, 1)
        solver.parameters.cp_model_presolve = False
        solver.parameters.search_branching = cp_model.HINT_SEARCH
        solver.parameters.stop_after_first_solution = True
    monkeypatch.setattr(cp_model, 'CpSolver', lambda: solver)
    prova = capacita_ab.prova_limite(modello, obiettivo, ottimo, monotonic() + 0.5,
                                    massimizza=massimizza)
    assert prova['stato'] == ('FEASIBLE' if interrotto else 'OPTIMAL')
    limite = prova['limite_intero']
    assert type(limite) is int
    assert not prova['impossibile']
    if interrotto:
        testimone = solver.value(obiettivo)
        assert testimone < ottimo <= limite if massimizza else limite <= ottimo < testimone
    else:
        assert limite == ottimo


@pytest.mark.parametrize('offset', [0, 7, -7])
def test_costo_aritmetico_somma_coefficienti_della_stessa_quantita(offset):
    m = cp_model.CpModel()
    q = m.new_int_var(0, 100, 'porzione')
    voce = SimpleNamespace(nutrienti={'kcal': [(q, 2), (q, 3)]})
    w = SimpleNamespace(voci=[voce], fascia_calorica_settimana=lambda: (Fraction(20, regole.SCALA_NUTRIENTI), 1))
    assert capacita_ab.minimo_costo_aritmetico(w, 6 * q + offset) == 24 + offset


def test_budget_molto_basso_ha_limite_esatto_sul_catalogo(catalogo):
    r = richiesta('P01', 'tutti')
    r['profilo']['budget_settimanale_eur'] = 0.01
    prova = df._precontrollo_quota(r, catalogo, 6, monotonic() + 3.5)
    senza = prova['limite_quota_centrale']
    assert senza['impossibile']
    assert senza['criterio'] == 'budget'
    assert Fraction(senza['limite_intero'], senza['scala']) > Fraction('0.01')
    assert prova['limite_quota_minima'] is None


@pytest.mark.parametrize('esplicito', [True, False])
def test_budget_calendario_tutti_avvia_i_gradini_senza_precontrollo(monkeypatch, catalogo, esplicito):
    r = richiesta('P01', 'tutti')
    if not esplicito:
        del r['profilo']['calendario']
    r['profilo']['budget_settimanale_eur'] = 1
    monkeypatch.setattr(df, '_precontrollo_quota',
                        lambda *args: pytest.fail('Precontrollo prima della ricerca con calendario tutti'))

    def attendi(dati, gradini, *args):
        candidato = budget_ab.esito_budget(r, dati['inizio'], Fraction(1), Fraction('1.10'), cp_model.OPTIMAL)
        return {passo: (candidato, None) for passo, _ in gradini}, False

    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    motivo = df.genera_due_fasi(r, catalogo)['motivo']
    assert motivo['codice'] == 'BUDGET_TROPPO_BASSO'
    assert motivo['minimo_dimostrato']
    assert motivo['costo_minimo_eur'] == 1.10
    assert '1,10 €' in motivo['frase']


@pytest.mark.parametrize('con_budget', [True, False])
@pytest.mark.parametrize('scelta', ['solo_colazione', 'pranzo_e_cena'])
def test_pasti_scelti_precontrollo_limitato_a_un_secondo(monkeypatch, catalogo, con_budget, scelta):
    r = richiesta('P01', scelta)
    if con_budget:
        r['profilo']['budget_settimanale_eur'] = 1
    monkeypatch.setattr(df.time, 'monotonic', lambda: 100.)

    def precontrollo(req, cat, step, scadenza):
        assert scadenza == 101.
        return {'quota_minima': False,
                'limite_quota_centrale': {'impossibile': False}, 'limite_quota_minima': None}

    def attendi(dati, gradini, *args):
        piano = {'esito': 'piano', 'tempo_ms': 100, 'diagnostica': {}, 'avvisi': []}
        return {0: (piano, None)}, False

    monkeypatch.setattr(df, '_precontrollo_quota', precontrollo)
    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    assert df.genera_due_fasi(r, catalogo)['esito'] == 'piano'


def test_prova_budget_comune_senza_testimone_resta_inconclusa():
    r = {'seme': 101, 'kcal': 1500, 'protein_g_min': None}
    out = df._esito_finale_budget(r, monotonic(), [None], ['INTERROTTO'], capacita='2')
    assert out['motivo']['codice'] == 'ricerca_non_conclusa'
    assert not out['ricerca_esaurita']


def test_due_calendari_non_confondono_il_minimo_di_un_solo_calendario():
    r = {'seme': 101, 'kcal': 1500, 'protein_g_min': None}
    t0 = monotonic()
    candidato = budget_ab.esito_budget(r, t0, Fraction(1), Fraction(3), cp_model.OPTIMAL)
    out = df._esito_finale_budget(r, t0, [candidato], ['INFEASIBLE'], capacita='2', due_calendari=True)
    motivo = out['motivo']
    assert motivo['costo_minimo_eur'] == 3
    assert motivo['costo_minimo_necessario_eur'] == 2
    assert not motivo['minimo_dimostrato']


def test_vincoli_incompatibili_non_inventano_un_massimo_calorico():
    r = {'seme': 101, 'kcal': 1500, 'protein_g_min': None}
    prova = {'impossibile': True, 'criterio': 'nessun_menu_compatibile'}
    out = df._nessun_menu_compatibile(r, monotonic(), {'limite_quota_minima': prova})
    assert out['ricerca_esaurita']
    assert out['motivo']['codice'] == 'VINCOLI_INCOMPATIBILI'
    assert 'kcal_massime_giorno' not in out['motivo']
    assert 'riducendo la parte di giornata' in out['motivo']['frase']


@pytest.mark.parametrize('criterio_con', ['budget', 'nessun_menu_compatibile'])
def test_budget_misto_cerca_il_testimone_nella_modalita_compatibile(monkeypatch, catalogo, criterio_con):
    r = richiesta('P01', 'solo_pranzo')
    r['profilo']['budget_settimanale_eur'] = 1
    senza = {'impossibile': True, 'criterio': 'budget', 'limite_intero': 2, 'scala': 1}
    con = {**senza, 'criterio': criterio_con}
    monkeypatch.setattr(df, '_precontrollo_quota', lambda *args, **kwargs: {
        'quota_minima': False, 'limite_quota_centrale': senza, 'limite_quota_minima': con,
    })

    def attendi(dati, gradini, *args):
        assert dati['limite_capacita_budget'] == '2'
        usa_spuntini = dati['richiesta']['profilo'].get('_quota_minima', False)
        assert usa_spuntini == (criterio_con == 'budget')
        candidato = budget_ab.esito_budget(r, dati['inizio'], Fraction(1), Fraction(3), cp_model.OPTIMAL)
        return {passo: (candidato, None) for passo, _ in gradini}, False

    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    motivo = df.genera_due_fasi(r, catalogo)['motivo']
    assert motivo['codice'] == 'BUDGET_TROPPO_BASSO'
    assert motivo['minimo_dimostrato'] == (criterio_con != 'budget')


@pytest.mark.parametrize('codice', ['BUDGET_TROPPO_BASSO', 'CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI'])
def test_sostenibili_preserva_il_messaggio_specifico(monkeypatch, catalogo, codice):
    r = richiesta('P01', 'solo_pranzo') | {'sostenibili': True}
    motivo = {'codice': codice, 'chiusura': 'impossibile_capacita',
              'frase': 'Motivo specifico.', 'frase_en': 'Specific reason.'}
    monkeypatch.setattr(df, '_genera_due_fasi', lambda *args, **kwargs: {
        'esito': 'impossibile', 'motivo': motivo.copy(), 'giorni': [],
    })
    out = df.genera_due_fasi(r, catalogo)
    assert out['motivo'] == motivo
    assert 'sostenibili' in out


@pytest.mark.parametrize('stato_gradino', ['INFEASIBLE', 'UNKNOWN'])
@pytest.mark.parametrize('scelta', ['solo_pranzo', 'solo_cena', 'pranzo_e_cena'])
@pytest.mark.parametrize('con_budget', [True, False])
def test_pasti_scelti_senza_prova_completa_invita_a_riprovare(monkeypatch, catalogo, stato_gradino, scelta, con_budget):
    r = richiesta('P09', scelta)
    if con_budget:
        r['profilo']['budget_settimanale_eur'] = 1
    monkeypatch.setattr(df, '_precontrollo_quota', lambda *args, **kwargs: {
        'quota_minima': False,
        'limite_quota_centrale': {'impossibile': False, 'limite_media_kcal': 2400, 'minimo_media_kcal': 1900},
        'limite_quota_minima': None,
    })

    def attendi(dati, gradini, *args):
        out = df._senza_piano(r, dati['inizio'], stato_gradino)
        if con_budget:
            out['diagnostica']['budget_controprova'] = {'stato_senza_budget': stato_gradino}
        return {passo: (out, None) for passo, _ in gradini}, False

    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    out = df.genera_due_fasi(r, catalogo)
    assert out['motivo']['status'] == 'UNKNOWN'
    assert out['motivo']['codice'] == 'ricerca_non_conclusa'
    assert out['motivo']['chiusura'] == 'tempo_esaurito'
    assert not out['ricerca_esaurita']
    assert 'riprova' in out['motivo']['frase']
    assert 'try again' in out['motivo']['frase_en']


@pytest.mark.parametrize('senza_budget', ['INFEASIBLE', 'UNKNOWN'])
def test_col_budget_si_prova_la_quota_minima_se_la_centrale_e_impossibile(monkeypatch, catalogo, senza_budget):
    r = richiesta('P09', 'pranzo_e_cena')
    r['profilo']['budget_settimanale_eur'] = 90
    monkeypatch.setattr(df, '_precontrollo_quota', lambda *args, **kwargs: {
        'quota_minima': False,
        'limite_quota_centrale': {'impossibile': False, 'limite_media_kcal': 2400, 'minimo_media_kcal': 1900},
        'limite_quota_minima': None,
    })
    quote = []

    def attendi(dati, gradini, *args):
        quote.append(bool(dati['richiesta']['profilo'].get(df.FLAG_QUOTA_MINIMA)))
        if quote[-1]:
            return {gradini[0][0]: ({'esito': 'piano', 'tempo_ms': 100, 'diagnostica': {}, 'avvisi': []}, None)}, False
        out = df._senza_piano(r, dati['inizio'], 'UNKNOWN')
        out['diagnostica']['budget_controprova'] = {'stato_senza_budget': senza_budget}
        return {passo: (out, None) for passo, _ in gradini}, False

    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    esito = df.genera_due_fasi(r, catalogo)['esito']
    # Se manca solo il tempo il tetto si dice onestamente, non si cambia quota di nascosto.
    assert (quote, esito) == (([False, True], 'piano') if senza_budget == 'INFEASIBLE' else ([False], 'impossibile'))


@pytest.mark.parametrize('scelta', ['solo_pranzo', 'solo_cena'])
@pytest.mark.parametrize('limite', [1189, 1500])
def test_finestra_estesa_per_il_pasto_singolo_vicino_al_minimo(monkeypatch, catalogo, scelta, limite):
    r = richiesta('P09', scelta)
    monkeypatch.setattr(df.time, 'monotonic', lambda: 100.)
    monkeypatch.setattr(capacita_ab, 'limite', lambda *args: {
        'impossibile': False, 'limite_media_kcal': limite, 'minimo_media_kcal': 1125,
    })
    scadenze = []

    def prova_estesa(cat, profilo, proteine, gradino, scadenza):
        scadenze.append(scadenza)
        ordinario = not profilo.get(df.FLAG_QUOTA_MINIMA)
        return {'impossibile': ordinario and scadenza > 101., 'criterio': 'media_settimanale'}

    def attendi(dati, gradini, *args):
        assert bool(dati['richiesta']['profilo'].get(df.FLAG_QUOTA_MINIMA)) == (limite == 1189)
        return {0: ({'esito': 'piano', 'tempo_ms': 100, 'diagnostica': {}, 'avvisi': []}, None)}, False

    monkeypatch.setattr(capacita_ab, 'estesa', prova_estesa)
    monkeypatch.setattr(df, '_attendi_gradini', attendi)
    assert df.genera_due_fasi(r, catalogo)['esito'] == 'piano'
    assert scadenze == ([102.55, 104.] if limite == 1189 else [101.])
