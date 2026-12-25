"""Cena troppo breve: l'avviso esce solo se è dimostrato, e la proposta solo se è verificata per quella persona."""
import json

import pytest

from quadrio_gen import cena_breve, due_fasi_calcio, servizio_ab
from quadrio_gen.calendario import da_profilo_banco
from quadrio_gen.catalogo import carica
from test_due_fasi_calcio import richiesta_profilo
from test_ricerca_riparazione import PERSONE


@pytest.fixture(scope='module')
def cat():
    base = richiesta_profilo('P01', 101, True)
    return carica(base['fotografia'], base['fotografia_sha256'])


def richiesta(ident, **campi):
    p = {'inizio_settimana': '2026-12-21', **PERSONE[ident], 'id': 'una-persona', **campi}
    p['calendario'] = da_profilo_banco(p, scelta='tutti').come_dict()
    return {'profilo': p, 'kcal': p['kcal'], 'seme': 101, 'protein_g_min': None}


def test_avviso_con_la_proposta_verificata(cat):
    # Decisione di Matteo, 25/12/2026: prima usciva solo «la ricerca è terminata senza trovare un piano» dopo 57 secondi.
    out = servizio_ab.esegui(richiesta('BR-E14'), cat)
    m = out['motivo']
    assert out['esito'] == 'impossibile' and out['stato_ricerca'] == 'impossibilita_dimostrata' and not out['giorni']
    assert m['codice'] == 'CENA_TROPPO_BREVE' and m['cena_min'] == 15
    assert m['kcal_massime_cena'] < m['kcal_minime_cena'] == pytest.approx(.25 * 2885)
    assert m['proposta'] == {'cena_min': 20, 'attrezzi_aggiunti': ['frullatore']}
    assert '15 minuti' in m['frase'] and '20 minuti a cena e un frullatore' in m['frase']
    assert '15 minutes' in m['frase_en'] and '20 minutes for dinner and a blender' in m['frase_en']
    assert out['tempo_ms'] < 60000
    json.dumps(out, allow_nan=False)


def _avviso(cat, genera, **campi):
    req = richiesta('BR-E14', **campi)
    return cena_breve.avviso(req, cat, due_fasi_calcio.time.monotonic(), genera)


def test_senza_verifica_nessuna_proposta(cat):
    provate = []
    out = _avviso(cat, lambda r: provate.append(r['profilo']) or {'esito': 'impossibile'})
    assert [(p['cena_min'], p['attrezzi']) for p in provate] == [(20, ['frullatore'])]
    assert out['motivo']['codice'] == 'CENA_TROPPO_BREVE' and 'proposta' not in out['motivo']
    assert '20 minuti' not in out['motivo']['frase'] and 'frullatore' not in out['motivo']['frase']


@pytest.mark.parametrize('ident,campi', [('BR-E14', {'cena_min': 20}), ('BR-E06', {}), ('P26', {})])
def test_senza_prova_nessun_avviso(cat, ident, campi):
    # Se la cena può arrivarci, un piano che manca resta un fallimento: mai un avviso.
    req = richiesta(ident, **campi)
    c, p, componenti = servizio_ab.prepara_richiesta(req, cat)
    assert cena_breve.prova(c, p, componenti, 101, None, due_fasi_calcio.time.monotonic() + 30) is None


@pytest.mark.parametrize('kcal,spuntini,minimo', [(3400, 0, 850), (3400, 1, 850), (2885, 0, .25 * 2885 / .9)])
def test_il_minimo_della_cena_e_quello_del_modello(cat, kcal, spuntini, minimo):
    # Da 3.300 kcal il modello mette almeno 2 spuntini: chiederne 0 non alza il minimo della cena.
    req = {**richiesta('BR-E14', kcal=kcal, numero_spuntini=spuntini), 'kcal': kcal}
    c, p, componenti = servizio_ab.prepara_richiesta(req, cat)
    trovata = cena_breve.prova(c, p, componenti, 101, None, due_fasi_calcio.time.monotonic() + 30)
    assert trovata['kcal_minime_cena'] == pytest.approx(minimo)


def test_tempo_finito_non_e_una_prova(cat):
    c, p, componenti = servizio_ab.prepara_richiesta(richiesta('BR-E14'), cat)
    assert cena_breve.prova(c, p, componenti, 101, None, 0) is None


def test_si_controlla_solo_chi_ha_poco_tempo_ed_esclusioni():
    assert cena_breve.da_controllare(richiesta('BR-E14'))
    assert not cena_breve.da_controllare(richiesta('BR-E14', cena_min=20))
    assert not cena_breve.da_controllare(richiesta('P23'))   # 15 minuti, nessuna esclusione
    # Una cena corta per altri motivi non è colpa del tempo e delle esclusioni.
    assert not cena_breve.da_controllare({**richiesta('BR-E14'), 'bloccati': [{'giorno': 1}]})
    assert not cena_breve.da_controllare(richiesta('BR-E14', tempi_pasti={'1': {'cena': 5}}))
