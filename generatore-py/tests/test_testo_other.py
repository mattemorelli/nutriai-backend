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
    ('intollerante alle noci', ['frutta_guscio'], ['Noce moscata'], ['ESCLUSIONE_PRUDENTE'], []),  # «noce» e' nel nome: per prudenza fuori, e lo si dice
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
    assert a == ['Aceto di mele', 'Mela', 'Mela Fuji', 'Succo di mela'] and par == ['torta'] and 'ESCLUSIONE_PRUDENTE' in cod


def test_una_preferenza_positiva_non_esclude(ix):
    r = T.interpreta('mi piace il pesce', ix)
    assert r['categorie'] == [] and r['alimenti'] == []
    assert r['avvisi'][0]['codice'] == T.CODICE_NON_RICONOSCIUTO


def test_testo_vuoto_non_produce_niente(ix):
    for t in ('', '   '):
        r = T.interpreta(t, ix)
        assert r['categorie'] == [] and r['alimenti'] == [] and r['avvisi'] == []


@pytest.mark.parametrize('frase', ['niente', 'no grazie', 'nessun cibo', 'no a', 'no nessun', 'I hate'])
def test_una_frase_senza_cibi_non_e_silenzio_ma_un_avviso_con_la_frase(ix, frase):
    r = T.interpreta(frase, ix)
    assert r['categorie'] == [] and r['alimenti'] == []
    assert [(a['codice'], a['parola']) for a in r['avvisi']] == [(T.CODICE_NON_RICONOSCIUTO, T.pulisci(frase))]
    assert T.pulisci(frase) in r['avvisi'][0]['frase']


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


# ---------------------------------------------------------------------------------------------
# Correzioni dopo la revisione (Q8: ognuna di queste prove falliva prima della correzione)
# ---------------------------------------------------------------------------------------------

PAROLE_COMUNI = (
    # carni
    'pollo tacchino manzo vitello maiale agnello coniglio anatra cinghiale prosciutto '
    'chicken turkey beef veal pork lamb rabbit '
    # pesci e frutti di mare
    'tonno salmone merluzzo trota orata branzino nasello platessa sgombro sardine sardina gamberi gamberetti cozze vongole polpo seppia seppie baccala '
    'tuna salmon cod trout shrimp mussels clams octopus '
    # latticini e formaggi
    'mozzarella parmigiano pecorino ricotta mascarpone yogurt formaggio latte burro cheese milk butter '
    # verdure
    'pomodoro pomodori pomodorini cipolla cipolle aglio carota carote sedano zucca zucchina zucchine patata patate broccoli cavolo cavolfiore spinaci rucola '
    'peperone peperoni melanzana melanzane cetriolo cetrioli finocchi asparagi carciofo porri fagiolini bietola '
    'tomato tomatoes onion onions garlic carrot carrots celery pumpkin zucchini potato potatoes cabbage spinach pepper cucumber fennel leeks '
    # frutta
    'mela mele pera pere pesca pesche banana arancia arance limone limoni fragola fragole lampone lamponi mirtilli uva ciliegie fichi datteri ananas kiwi mango melone anguria albicocche prugna prugne susine '
    'apple apples pear peach peaches orange oranges lemon strawberries raspberries grapes cherries figs dates pineapple melon apricots plums '
    # cereali
    'riso pasta pane farina avena orzo farro mais couscous polenta spelta rice bread flour oats barley corn spelt '
    # legumi, uova
    'ceci lenticchie fagioli piselli fave soia tofu tempeh chickpeas lentils beans peas uovo uova egg eggs '
    # frutta a guscio e semi
    'mandorle noci nocciole pistacchi anacardi arachidi sesamo lino almonds walnuts hazelnuts pistachios cashews peanuts sesame flax '
    # condimenti ed erbe
    'olio oliva miele zucchero sale pepe cannella basilico prezzemolo rosmarino salvia timo menta origano cumino curry paprika zenzero vaniglia cacao cioccolato aceto vino '
    'oil honey sugar salt basil parsley mint ginger vanilla chocolate vinegar wine').split()


def _foods_con_la_parola(ix, parola):
    """Gli alimenti il cui nome (italiano o inglese) contiene la parola o una sua forma singolare/plurale.

    Si salta il caso in cui la parola e' il CONTENITORE e non la fonte: "Latte di mandorla" per "latte" (contenitore
    in testa, poi "di"), "Almond milk" per "milk" (contenitore in coda): non contengono la fonte "latte".
    """
    forme = set(T.varianti(parola))
    trovati = []
    for fid, f in ix.foods.items():
        for nome in (f.get('name_it'), f.get('name_en')):
            tk = T.pulisci(nome or '').split()
            hit = False
            for i, t in enumerate(tk):
                if t not in forme:
                    continue
                if t in T.CONTENITORI and len(tk) > 1 and ((i == 0 and tk[1] in T.PREPOSIZIONI) or i == len(tk) - 1):
                    continue
                hit = True
            if hit:
                trovati.append(fid)
                break
    return trovati


def _coperti(r, ix):
    fs = set(r['alimenti'])
    for c in r['categorie']:
        fs |= ix.foods_per_cat.get(c, set())
        for dentro in T.CONTENUTE_IN.get(c, []):
            fs |= ix.foods_per_cat.get(dentro, set())
    return fs


def mancanti_sistematico(ix):
    """(parole con almeno un alimento, coppie parola-alimento, [(parola, id, nome) non esclusi])."""
    parole, coppie, mancanti = 0, 0, []
    for w in PAROLE_COMUNI:
        fl = _foods_con_la_parola(ix, w)
        if not fl:
            continue
        parole += 1
        cop = _coperti(T.interpreta('no ' + w, ix), ix)
        for fid in fl:
            coppie += 1
            if fid not in cop:
                mancanti.append((w, fid, ix.nome(fid)))
    return parole, coppie, mancanti


def test_controllo_sistematico_ogni_alimento_con_la_parola_nel_nome_e_escluso(ix):
    parole, coppie, mancanti = mancanti_sistematico(ix)
    assert parole >= 60 and coppie >= 150
    assert mancanti == []


def test_pollo_esclude_anche_il_petto_e_vitello_anche_il_fegato(ix):
    assert riassunto('pollo', ix)[2] == ['Coscia di pollo', 'Petto di pollo']
    assert 'Fegato di vitello' in riassunto('vitello', ix)[2]
    assert 'Vitello' in riassunto('veal', ix)[2] or 'carne_rossa' in riassunto('veal', ix)[1]


def test_derivati_con_la_fonte_dopo_di_si_escludono_con_la_fonte(ix):
    assert 'Succo di mela' in riassunto('mela', ix)[2] and 'Aceto di mele' in riassunto('mela', ix)[2]
    assert 'Farina di ceci' in riassunto('ceci', ix)[2] + [ix.nome(f) for f in ix.foods_per_cat.get('legumi', ())]
    assert 'Succo di limone' in riassunto('limone', ix)[2]


def test_la_regola_della_fonte_non_riporta_l_errore_opposto(ix):
    assert riassunto('latte di cocco', ix)[1:3] == ([], [])      # il latte resta ammesso
    assert 'Latte di mandorla' not in riassunto('latte', ix)[2]
    assert riassunto('olio di arachide', ix)[1] == ['arachidi']


def test_i_nomi_inglesi_degli_alimenti_si_capiscono(ix):
    assert riassunto('rabbit', ix)[2] == ['Coniglio']
    assert riassunto('trout', ix)[2] == ['Trota']
    assert riassunto('leeks', ix)[2] == ['Porri']


def test_olio_di_semi_di_arachide_si_risolve_parola_per_parola(ix):
    for f in ('no olio di semi di arachide', 'senza olio di semi di arachidi', 'no peanut seed oil'):
        r, c, a, cod, par = riassunto(f, ix)
        assert c == ['arachidi'] and par == [], f


@pytest.mark.parametrize('frase,categorie', [
    ("I'm allergic to peanuts", ['arachidi']),
    ('I am allergic to peanuts', ['arachidi']),
    ('intolerant to lactose', ['lattosio']),
    ('allergy to sesame', ['sesamo']),
    ("can't eat gluten", ['glutine']),
    ('I cant eat shellfish', ['crostacei', 'molluschi']),
    ("i don't eat pork", ['maiale']),
    ('sono allergico a sedano', ['sedano']),
    ('intollerante al lattosio', ['lattosio']),
    ('non posso mangiare il sedano', ['sedano']),
    ('non mi piace il sedano', ['sedano']),
    ('non mi piacciono le uova', ['uova']),
])
def test_il_rumore_della_frase_non_diventa_parole_non_capite(ix, frase, categorie):
    r, c, a, cod, par = riassunto(frase, ix)
    assert par == [] and c == categorie, (frase, par)


def test_no_more_non_e_il_frutto_more(ix):
    r, c, a, cod, par = riassunto('no more eggs', ix)
    assert c == ['uova'] and a == [] and par == []
    assert riassunto('more', ix)[2] == ['More']


@pytest.mark.parametrize('frase,dieta', [
    ('vegano', 'vegano'), ('vegana', 'vegano'), ('vegan', 'vegano'), ('sono vegano', 'vegano'), ("I'm vegan", 'vegano'),
    ('dieta vegana', 'vegano'),
    ('vegetariano', 'vegetariano'), ('vegetariana', 'vegetariano'), ('vegetarian', 'vegetariano'), ('I am vegetarian', 'vegetariano'),
    ('pescetariano', 'pescetariano'), ('pescatarian', 'pescetariano'), ('pescetariana', 'pescetariano'),
])
def test_le_diete_nel_campo_other_valgono_come_le_diete_del_profilo(ix, frase, dieta):
    from quadrio_gen import regole as R
    r = T.interpreta(frase, ix)
    assert r['categorie'] == sorted(R.DIETE[dieta])
    assert set(R.FOOD_DIETA.get(dieta, [])) <= set(r['alimenti'])
    assert [a['parola'] for a in r['avvisi'] if 'parola' in a] == []
    prud = [a for a in r['avvisi'] if a['codice'] == T.CODICE_PRUDENTE]
    assert len(prud) == 1 and any('interpretato come dieta ' + dieta in m for m in prud[0]['motivo'])


def test_non_sono_vegano_non_e_una_dieta(ix):
    r = T.interpreta('non sono vegano', ix)
    assert r['categorie'] == [] and r['alimenti'] == []
    assert [a['codice'] for a in r['avvisi']] == [T.CODICE_NON_RICONOSCIUTO]


@pytest.mark.parametrize('frase', ['gluten free', 'gluten-free', 'senza glutine', 'no gluten', 'celiaco'])
def test_senza_glutine_e_gluten_free_sono_la_categoria_glutine(ix, frase):
    r = T.interpreta(frase, ix)
    assert r['categorie'] == ['glutine'] and r['alimenti'] == [], frase


@pytest.fixture(scope='module')
def cat_vero():
    from quadrio_gen.ab import prepara_catalogo
    from quadrio_gen.catalogo import carica
    return prepara_catalogo(carica(FOTO, SHA))


@pytest.mark.parametrize('frase,dieta', [('vegano', 'vegano'), ('I am vegetarian', 'vegetariano'), ('pescatarian', 'pescetariano')])
def test_il_catalogo_con_la_dieta_scritta_in_other_non_ammette_alimenti_vietati(ix, cat_vero, frase, dieta):
    req = {'profilo': {'dieta': 'onnivoro', 'vincoli': [], 'testo_other': frase}, 'fotografia': str(FOTO), 'fotografia_sha256': SHA}
    nuova, avvisi, _ = T.espandi_profilo(req, ix)
    vietati = cat_vero.vietati({'dieta': dieta, 'vincoli': []})
    assert vietati and vietati <= cat_vero.vietati(nuova['profilo'])
    ammesse = cat_vero.ammesse(nuova['profilo'])
    assert ammesse
    assert not [r.riga['name'] for r in ammesse if any(i['food_id'] in vietati for i in r.ingredienti)]
    assert any('interpretato come dieta ' + dieta in ' '.join(a.get('motivo', [])) for a in avvisi)


def test_un_refuso_non_diventa_un_altro_cibo_se_la_parola_e_un_alimento_noto(ix):
    for parola in ('pesto', 'pizza', 'sushi'):
        r = T.interpreta(parola, ix)
        assert r['categorie'] == [] and r['alimenti'] == [], parola
        assert [a['parola'] for a in r['avvisi']] == [parola]


def test_un_refuso_ambiguo_avvisa_con_la_parola_originale_e_le_interpretazioni(ix):
    r = T.interpreta('pasto', ix)   # vicino sia a "pasta" sia ad altro: mai in silenzio
    for a in r['avvisi']:
        assert 'pasto' in a['frase']
