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
