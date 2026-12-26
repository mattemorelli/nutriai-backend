"""Sola colazione che non basta: l'avviso esce solo se è dimostrato (decisione di Matteo, 25/12/2026, ore 22:06)."""
import json

import pytest

from quadrio_gen import colazione_corta, due_fasi_calcio as df, servizio_ab
from test_spuntini_pasti_scelti import TRE_O_PIU, UOMO, catalogo, richiesta  # noqa: F401


def persona(kcal, evita=TRE_O_PIU[1], id_profilo='P01', lattosio='allergia', **campi):
    r = richiesta(id_profilo, 'solo_colazione')
    r['kcal'] = kcal
    r['profilo'].update(kcal=kcal, **campi, vincoli=[
        {'categoria': c, 'tipo': lattosio if c == 'lattosio' else 'allergia', 'severita': 'assoluto'} for c in evita])
    return r


def prova(req, catalogo, tempo=30):  # noqa: F811
    c, p, componenti = servizio_ab.prepara_richiesta(req, catalogo)
    p[df.FLAG_QUOTA_MINIMA] = True
    return colazione_corta.prova(c, p, componenti, 101, None, df.time.monotonic() + tempo)


@pytest.mark.parametrize('id_profilo', ['P01', 'P08', 'P10'])
def test_avviso_con_i_numeri_della_persona(catalogo, id_profilo):  # noqa: F811
    # Prima usciva solo «con i pasti e le regole che hai scelto non riusciamo a comporre un menu».
    out = df.genera_due_fasi(persona(5000, id_profilo=id_profilo), catalogo)
    m = out['motivo']
    assert out['esito'] == 'impossibile' and out['stato_ricerca'] == 'impossibilita_dimostrata' and not out['giorni']
    assert m['codice'] == 'COLAZIONE_NON_BASTA' and 'proposta' not in m
    assert m['kcal_massime_colazione'] < m['kcal_minime_colazione'] == pytest.approx(.15 * 5000, abs=.1)
    for testo in (m['frase'], m['frase_en']):
        assert f"{round(m['kcal_massime_colazione'])} kcal" in testo and testo.rstrip('.').endswith('750')
    assert out['tempo_ms'] < 60000
    json.dumps(out, allow_nan=False)


@pytest.mark.parametrize('kcal,evita,lattosio', [
    (4900, TRE_O_PIU[1], 'allergia'), (5000, TRE_O_PIU[1], 'intolleranza'), (5000, TRE_O_PIU[0], 'allergia')])
def test_se_la_colazione_ci_arriva_esce_il_piano(catalogo, kcal, evita, lattosio):  # noqa: F811
    assert df.genera_due_fasi(persona(kcal, evita, lattosio=lattosio), catalogo)['esito'] == 'piano'


def test_se_la_causa_non_sono_le_calorie_nessun_avviso(catalogo):  # noqa: F811
    # Senza latte, soia e glutine mancano le proteine, non le calorie: l'avviso direbbe una cosa falsa.
    assert prova(persona(3250, ('glutine', 'lattosio', 'soia')), catalogo) is None


def test_tempo_finito_non_e_una_prova(catalogo):  # noqa: F811
    assert prova(persona(5000), catalogo, tempo=0) is None


def test_si_controlla_solo_la_sola_colazione_con_esclusioni():
    assert colazione_corta.da_controllare(persona(5000))
    assert not colazione_corta.da_controllare(persona(5000, ()))
    assert not colazione_corta.da_controllare({**persona(5000), 'bloccati': [{'giorno': 1}]})
    assert not colazione_corta.da_controllare(persona(5000, budget_fascia='bassa'))
    altra = richiesta('P01', 'solo_pranzo')
    altra['profilo']['vincoli'] = persona(5000)['profilo']['vincoli']
    assert not colazione_corta.da_controllare(altra)


# Decisione di Matteo, 26/12/2026, ore 01:53: anche quando mancano nutrienti l'avviso dice quali, coi numeri.
SENZA_TRE = ('glutine', 'lattosio', 'soia')
ANZIANA = {'sesso': 'F', 'eta': 72, 'altezza_cm': 153, 'peso_kg': 63}


@pytest.mark.parametrize('kcal,evita,campi,attesi', [
    (1500, SENZA_TRE, {}, {'proteine', 'calcio'}),
    (2800, SENZA_TRE, {}, {'proteine', 'calorie'}),
    (4300, (*SENZA_TRE, 'frutta_guscio'), {}, {'proteine', 'calcio', 'calorie'}),   # prima si fermava al precontrollo
    (4300, ('glutine', 'soia'), {'dieta': 'vegano'}, {'proteine', 'calcio', 'calorie'}),
    (1278, ('glutine', 'frutta_guscio'), ANZIANA, {'proteine'}),
])
def test_avviso_sui_nutrienti_che_mancano(catalogo, kcal, evita, campi, attesi):  # noqa: F811
    out = df.genera_due_fasi(persona(kcal, evita, **campi), catalogo)
    m = out['motivo']
    assert out['esito'] == 'impossibile' and out['stato_ricerca'] == 'impossibilita_dimostrata' and not out['giorni']
    assert m['codice'] == 'COLAZIONE_POCHI_NUTRIENTI' and 'proposta' not in m
    assert attesi <= {n['nutriente'] for n in m['mancano']}
    assert all(n['massimo'] < n['minimo'] for n in m['mancano'])
    for n in m['mancano'][:3]:
        assert n['nutriente'].capitalize() + ': ' in m['frase'] and n['nutriente_en'].capitalize() + ': ' in m['frase_en']
    assert out['tempo_ms'] < 60000
    json.dumps(out, allow_nan=False)


def test_vegano_senza_glutine_e_frutta_a_guscio_a_5000(catalogo):  # noqa: F811
    m = df.genera_due_fasi(persona(5000, ('glutine', 'frutta_guscio'), dieta='vegano'), catalogo)['motivo']
    assert m['codice'] == 'COLAZIONE_NON_BASTA' and m['kcal_massime_colazione'] < m['kcal_minime_colazione']


def test_nutrienti_col_tempo_finito_o_col_piano_nessun_avviso(catalogo):  # noqa: F811
    def nutrienti(req, tempo):
        c, p, componenti = servizio_ab.prepara_richiesta(req, catalogo)
        p[df.FLAG_QUOTA_MINIMA] = True
        return colazione_corta.prova_nutrienti(c, p, componenti, 101, None, df.time.monotonic() + tempo)
    assert nutrienti(persona(1500, SENZA_TRE), 0) is None
    assert nutrienti(persona(2000, ('glutine',)), 20) is None


def test_la_frase_dice_se_vale_per_un_giorno_o_in_media():
    # Il massimo del giorno più scarso non vale per tutti i giorni: la frase non deve dirlo.
    base = {'nutriente': 'proteine', 'nutriente_en': 'protein', 'unita': 'g', 'massimo': 5.2, 'minimo': 8.1}
    it, en = colazione_corta._frasi_nutrienti([{**base, 'criterio': 'giorno'}])
    assert 'Proteine: in almeno un giorno della settimana al massimo 5 g, ne servono 8.' in it
    assert 'Protein: on at least one day of the week at most 5 g, you need 8.' in en
    assert 'Proteine: in media ogni giorno al massimo 5 g' in colazione_corta._frasi_nutrienti(
        [{**base, 'criterio': 'media_settimanale'}])[0]


def test_niente_avviso_coi_sostenibili_o_a_tempo_quasi_finito(catalogo):  # noqa: F811
    r = persona(1500, SENZA_TRE)
    assert not colazione_corta.da_controllare({**r, 'sostenibili': True})
    ora = df.time.monotonic()
    assert df._avviso_colazione(r, catalogo, ora, ora + 4) is None


def test_i_numeri_della_frase_restano_diversi():
    assert colazione_corta._numeri(13.116, 13.168) == ('13.1', '13.2')
    assert colazione_corta._numeri(5.2, 8.1) == ('5', '8')
