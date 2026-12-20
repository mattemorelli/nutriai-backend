"""Blocco 7 parte D: campo Other (testo libero -> esclusioni nel catalogo).

La tabella FRASI raccoglie frasi vere (italiano e inglese, maiuscole, refusi): per ognuna le categorie e gli
alimenti che devono risultare esclusi, i codici degli avvisi e le parole non capite. Gli attesi sono stati
decisi leggendo il catalogo, non copiando un numero: un alimento in meno o in piu' fa fallire il test.
"""
import copy
import hashlib
from pathlib import Path

import pytest

from quadrio_gen import due_fasi_calcio as due
from quadrio_gen import testo_other as T

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / 'banco/catalogo/2026-12-18-lancio-italia.json'
SHA = hashlib.sha256(FOTO.read_bytes()).hexdigest()


@pytest.fixture(scope='module')
def ix():
    return T.indice_da_fotografia(FOTO, SHA)


# (frase, categorie, alimenti per nome, codici avviso senza prefisso, parole non capite)
FRASI = [
    ('niente funghi', [], ['Funghi champignon', 'Funghi cremini', 'Funghi porcini'], [], []),
    ('odio il coriandolo', [], ['Coriandolo fresco'], [], []),
    ('allergico alle pesche', [], ['Pesche', 'Pesche gialle'], [], []),
    ('no peperoni e cipolla cruda', [], ['Cipolla rossa', 'Cipolle', 'Peperone giallo', 'Peperone rosso'], ['ESCLUSIONE_PRUDENTE'], []),
    ('Niente PEPERONI!', [], ['Peperone giallo', 'Peperone rosso'], [], []),
    ('NO CIPOLLE', [], ['Cipolla rossa', 'Cipolle'], [], []),
    ('non mi piacciono le melanzane', [], ['Melanzane'], [], []),
    ('senza glutine e lattosio', ['glutine', 'lattosio'], [], [], []),
    ('allergico alle arachidi', ['arachidi'], [], ['V_SENZA_ALIMENTI'], []),
    ('no noccioline', ['arachidi'], [], ['V_SENZA_ALIMENTI'], []),
    ('non mangio il pesce spada', ['pesce'], [], ['ESCLUSIONE_PRUDENTE', 'NON_RICONOSCIUTO'], ['spada']),
    ('olio di arachide', ['arachidi'], [], ['V_SENZA_ALIMENTI', 'ESCLUSIONE_PRUDENTE'], []),
    ('latte di cocco', [], [], ['NON_RICONOSCIUTO'], ['cocco']),
    ('no latte', ['proteine_latte'], [], [], []),
    ('evito il latte di mandorla', [], ['Latte di mandorla'], [], []),
    ('non sopporto il tofu', [], ['Tofu', 'Tofu sodo'], [], []),
    ('no uova', ['uova'], [], [], []),
    ('odio i broccoli', [], ['Broccoli'], [], []),
    ('zucchine no grazie', [], ['Zucchina'], [], []),
    ('niente pomodoro', [], ['Passata di pomodoro', 'Pomodorini', 'Pomodoro'], ['ESCLUSIONE_PRUDENTE'], []),
    ('no pomodori', [], ['Passata di pomodoro', 'Pomodorini', 'Pomodoro'], ['ESCLUSIONE_PRUDENTE'], []),
    ('non voglio il sedano', ['sedano'], [], [], []),
    ('allergia al sesamo', ['sesamo'], [], [], []),
    ('intollerante alle noci', ['frutta_guscio'], [], ['ESCLUSIONE_PRUDENTE'], []),
    ('pomodro', [], ['Passata di pomodoro', 'Pomodorini', 'Pomodoro'], ['ESCLUSIONE_PRUDENTE'], []),
    ('brocoli', [], ['Broccoli'], ['ESCLUSIONE_PRUDENTE'], []),
    ('spinnaci', [], ['Spinaci'], ['ESCLUSIONE_PRUDENTE'], []),
    ('cioccolatto', [], ['Cioccolato fondente'], ['ESCLUSIONE_PRUDENTE'], []),
    ('fungi', [], ['Funghi champignon', 'Funghi cremini', 'Funghi porcini'], [], []),
    ('cipola', [], ['Cipolla rossa', 'Cipolle'], ['ESCLUSIONE_PRUDENTE'], []),
    ('no mushrooms', [], ['Funghi champignon', 'Funghi cremini', 'Funghi porcini'], [], []),
    ('I hate cilantro', [], ['Coriandolo fresco'], [], []),
    ('no onions', [], ['Cipolla rossa', 'Cipolle'], [], []),
    ("I don't like eggplant", [], ['Melanzane'], [], []),
    ('allergic to peanuts', ['arachidi'], [], ['V_SENZA_ALIMENTI'], []),
    ('no shellfish', ['crostacei', 'molluschi'], [], ['ESCLUSIONE_PRUDENTE'], []),
    ('peanut oil', ['arachidi'], [], ['V_SENZA_ALIMENTI', 'ESCLUSIONE_PRUDENTE'], []),
    ('coconut milk', [], [], ['NON_RICONOSCIUTO'], ['coconut']),
    ('no pork', ['maiale'], [], [], []),
    ('avoid fish', ['pesce'], [], [], []),
    ("I can't eat gluten", ['glutine'], [], [], []),
    ('no spicy food', [], ['Curry in polvere', 'Peperoncino fresco'], ['ESCLUSIONE_PRUDENTE'], []),
    ('niente piccante', [], ['Curry in polvere', 'Peperoncino fresco'], ['ESCLUSIONE_PRUDENTE'], []),
    ('no frutta secca', ['frutta_guscio'], ['Albicocche secche', 'Fichi secchi', 'Uvetta'], ['ESCLUSIONE_PRUDENTE'], []),
    ('niente carne rossa', ['carne_rossa'], [], [], []),
    ('non mangio carne', ['carne_bianca', 'carne_processata', 'carne_rossa'], [], ['V_SENZA_ALIMENTI'], []),
    ('no kimchi', [], [], ['NON_RICONOSCIUTO'], ['kimchi']),
    ('niente burro', [], [], [], []),
    ('mi piace il pesce', [], [], ['NON_RICONOSCIUTO'], ['mi piace il pesce']),
    ('no sushi e tofu', [], ['Tofu', 'Tofu sodo'], ['NON_RICONOSCIUTO'], ['sushi']),
    ('pesca', [], ['Pesche', 'Pesche gialle'], [], []),
    ('pere', [], ['Pera'], [], []),
    ('carote e sedano', ['sedano'], ['Carota'], [], []),
    ('ceci, lenticchie e fagioli', ['legumi'], [], [], []),
    ('no alcol', [], ['Vino bianco'], ['ESCLUSIONE_PRUDENTE'], []),
    ('farina di frumento', ['glutine'], [], ['ESCLUSIONE_PRUDENTE'], []),
    ('succo di limone', [], ['Succo di limone'], [], []),
    ('olio di oliva', [], ['Olio di oliva'], [], []),
    ('aceto balsamico', [], ['Aceto balsamico'], [], []),
    ('no pane', ['pane'], [], [], []),
    ('niente avena', ['glutine'], [], ['ESCLUSIONE_PRUDENTE'], []),
    ('nessun cavolo', [], ['Broccoli', 'Cavolo', 'Cavolo riccio', 'Cavolo verza'], [], []),
    ('uvetta e fichi secchi', [], ['Fichi secchi', 'Uvetta'], [], []),
]


def riassunto(frase, ix):
    r = T.interpreta(frase, ix)
    codici = [a['codice'].replace('TESTO_OTHER_', '').replace('VINCOLO_', 'V_') for a in r['avvisi']]
    return r, r['categorie'], sorted(ix.nome(f) for f in r['alimenti']), codici, [a['parola'] for a in r['avvisi'] if 'parola' in a]


def test_ci_sono_almeno_30_frasi():
    assert len(FRASI) >= 30


@pytest.mark.parametrize('frase,categorie,alimenti,codici,parole', FRASI, ids=[f[0] for f in FRASI])
def test_frase_vera(ix, frase, categorie, alimenti, codici, parole):
    _, c, a, cod, par = riassunto(frase, ix)
    assert (c, a, cod, par) == (categorie, alimenti, codici, parole)


def test_ogni_esclusione_prudente_ha_il_motivo_e_i_due_testi(ix):
    for frase, *_ in FRASI:
        for av in T.interpreta(frase, ix)['avvisi']:
            assert av['frase'] and av['frase_en'] and av['codice'] in (
                T.CODICE_PRUDENTE, T.CODICE_NON_RICONOSCIUTO, T.CODICE_SENZA_ALIMENTI)
            if av['codice'] == T.CODICE_PRUDENTE:
                assert av['motivo'], frase
            if av['codice'] == T.CODICE_NON_RICONOSCIUTO:
                assert av['parola'] in av['frase'], frase


def test_la_pesca_non_e_il_pesce(ix):
    assert riassunto('pesca', ix)[1:3] == ([], ['Pesche', 'Pesche gialle'])  # tutte le pesche, nessun pesce
    assert riassunto('pesche', ix)[1:3] == ([], ['Pesche', 'Pesche gialle'])
    assert riassunto('pesce', ix)[1] == ['pesce']


def test_olio_di_arachide_e_arachidi_anche_se_il_catalogo_non_ha_arachidi(ix):
    r, c, a, cod, _ = riassunto('olio di arachide', ix)
    assert c == ['arachidi'] and a == []
    assert cod == ['V_SENZA_ALIMENTI', 'ESCLUSIONE_PRUDENTE']  # lo dice


def test_latte_di_cocco_non_esclude_il_latte(ix):
    r, c, a, cod, par = riassunto('latte di cocco', ix)
    assert c == [] and a == [] and par == ['cocco']
    assert riassunto('coconut milk', ix)[4] == ['coconut']


def test_il_latte_da_solo_e_il_latte_animale_e_i_suoi_derivati(ix):
    r = T.interpreta('latte', ix)
    assert r['categorie'] == ['proteine_latte'] and r['alimenti'] == []
    assert 'latte_mandorla_it' not in ix.foods_per_cat.get('proteine_latte', set())


def test_il_latte_di_mandorla_e_solo_il_latte_di_mandorla(ix):
    assert riassunto('latte di mandorla', ix)[1:3] == ([], ['Latte di mandorla'])


def test_nessuna_parola_viene_ignorata_in_silenzio(ix):
    r = T.interpreta('kimchi', ix)
    assert r['categorie'] == [] and r['alimenti'] == []
    assert [a['parola'] for a in r['avvisi']] == ['kimchi']


def test_una_frase_con_una_parte_capita_e_una_no_esclude_e_avvisa(ix):
    _, c, a, cod, par = riassunto('torta di mele', ix)
    assert a == ['Mela', 'Mela Fuji'] and par == ['torta'] and 'ESCLUSIONE_PRUDENTE' in cod


def test_una_preferenza_positiva_non_esclude(ix):
    r = T.interpreta('mi piace il pesce', ix)
    assert r['categorie'] == [] and r['alimenti'] == []
    assert r['avvisi'][0]['codice'] == T.CODICE_NON_RICONOSCIUTO


def test_testo_vuoto_o_solo_rumore_non_produce_niente(ix):
    for t in ('', '   ', 'niente', 'no grazie'):
        r = T.interpreta(t, ix)
        assert r['categorie'] == [] and r['alimenti'] == [] and r['avvisi'] == []


def test_testo_non_valido_e_un_errore_di_input(ix):
    for t in (5, [1], ['a' * 201], ['x'] * 11, {'a': 1}):
        with pytest.raises(ValueError, match='testo_other'):
            T.interpreta(t, ix)


def test_piu_testi_in_una_lista(ix):
    r = T.interpreta(['niente funghi', 'allergico alle arachidi'], ix)
    assert r['categorie'] == ['arachidi'] and len(r['alimenti']) == 3


def test_i_nomi_dei_vincoli_arrivano_dal_catalogo_e_dalla_fonte_dichiarata():
    assert T.DATI['fonte'] and all(isinstance(v, dict) for v in T.DATI['sinonimi'].values())


def test_senza_testo_la_richiesta_resta_identica():
    req = {'profilo': {'dieta': 'onnivoro', 'vincoli': []}}
    assert T.espandi_profilo(req) == (req, [], [])
    assert T.espandi_profilo(req)[0] is req
    assert T.espandi_profilo({'profilo': {'dieta': 'onnivoro'}})[0]['profilo'] == {'dieta': 'onnivoro'}


def test_il_testo_diventa_vincoli_assoluti_di_tipo_altro(ix):
    req = {'profilo': {'dieta': 'onnivoro', 'vincoli': [{'tipo': 'allergia', 'severita': 'assoluto', 'categoria': 'glutine'}],
                       'testo_other': 'niente funghi e glutine'}}
    nuova, avvisi, interp = T.espandi_profilo(req, ix)
    assert 'testo_other' not in nuova['profilo'] and 'testo_other' in req['profilo']  # la richiesta originale non cambia
    vincoli = nuova['profilo']['vincoli']
    assert [v['categoria'] for v in vincoli if 'categoria' in v] == ['glutine']  # glutine gia' presente: nessun doppione
    altri = [v for v in vincoli if v['tipo'] == 'altro']
    assert sorted(v['alimento'] for v in altri) == ['168434', 'funghi_champignon_it', 'funghi_porcini_it']
    assert all(v['severita'] == 'assoluto' and v['origine'] == 'testo_other' for v in altri)
    assert avvisi == [] and len(interp) == 2


@pytest.fixture
def cattura(monkeypatch):
    viste = []

    def finta(req, cat0, inizio=None, **kw):
        viste.append(req)
        return {'esito': 'piano', 'avvisi': [], 'giorni': [], 'tempo_ms': 0}
    monkeypatch.setattr(due, '_genera_due_fasi', finta)
    return viste


def richiesta(**profilo):
    return {'profilo': {'dieta': 'onnivoro', 'kcal': 2100, **profilo}, 'kcal': 2100, 'seme': 1, 'protein_g_min': 80,
            'fotografia': str(FOTO), 'fotografia_sha256': SHA}


def test_l_ingresso_del_generatore_espande_il_testo_e_riporta_avvisi_e_interpretazione(cattura):
    out = due.genera_due_fasi(richiesta(testo_other='niente funghi, latte di cocco, kimchi'), None)
    inviata = cattura[0]['profilo']
    assert 'testo_other' not in inviata and len(inviata['vincoli']) == 3
    assert [a['parola'] for a in out['avvisi'] if a['codice'] == T.CODICE_NON_RICONOSCIUTO] == ['cocco', 'kimchi']
    assert [i['testo'] for i in out['testo_other']['interpretazioni']] == ['niente funghi', 'latte di cocco', 'kimchi']


def test_campo_assente_e_campo_vuoto_non_cambiano_il_piano(cattura):
    req = richiesta()
    out = due.genera_due_fasi(req, None)
    assert cattura[0] is req and out == {'esito': 'piano', 'avvisi': [], 'giorni': [], 'tempo_ms': 0}
    out2 = due.genera_due_fasi(richiesta(testo_other=''), None)
    assert 'testo_other' not in out2 and out2['avvisi'] == []


def test_testo_other_non_valido_e_un_errore_di_validazione(cattura):
    with pytest.raises(ValueError):
        due.genera_due_fasi(richiesta(testo_other=12), None)


def test_il_cambio_pasto_espande_testo_other_prima_di_rigenerare(monkeypatch):
    """_rigenera passa dal solito espandi_profilo: il profilo rigenerato ha gli stessi vincoli della generazione."""
    from quadrio_gen import cambio_pasto
    chiamate = []
    originale = T.espandi_profilo

    def spia(req, indice=None):
        chiamate.append(req['profilo'].get('testo_other'))
        return originale(req, indice)
    monkeypatch.setattr(T, 'espandi_profilo', spia)
    piano = {'seme': 1, 'inizio_settimana': '2026-12-14', 'copertura': None}
    with pytest.raises(Exception):  # il profilo di prova e' volutamente incompleto: ci si ferma dopo l'espansione
        cambio_pasto._rigenera(piano, [3], 'cena', 'fuori', (0, 0), 'tutti', {}, {}, 0,
                               profilo={'dieta': 'onnivoro', 'testo_other': 'niente funghi'},
                               kcal=2100, fotografia=str(FOTO), fotografia_sha256=SHA)
    assert chiamate == ['niente funghi']
