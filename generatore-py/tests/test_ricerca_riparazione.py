"""Tante kcal in pochi pasti: si parte da una settimana povera e la si ripara fino a rispettare tutto."""
from types import SimpleNamespace
import json
from pathlib import Path
import random
import time

import pytest

from quadrio_gen import ab, piatto_normale, ricerca_campione, ricerca_riparazione, servizio_ab
from quadrio_gen.calendario import da_profilo_banco
from quadrio_gen.catalogo import carica
from quadrio_gen.due_fasi_calcio import TENTATIVI_GRADINI_STRETTI, _recupera_punto, _tentativi
from test_due_fasi_calcio import richiesta_profilo

BANCO = Path(__file__).resolve().parents[2] / 'banco'
PERSONE = {p['id']: p for f in ('persone-e2', 'profili-realistici-non-graditi', 'profili') for p in json.loads((BANCO / f'{f}.json').read_text())}


def modello(ident):
    base = richiesta_profilo('P01', 101, True)
    p = {'inizio_settimana': '2026-12-21', **PERSONE[ident]}
    p['calendario'] = da_profilo_banco(p, scelta='tutti').come_dict()
    req = {'profilo': p, 'kcal': p['kcal'], 'seme': 101, 'protein_g_min': None}
    cat, profilo, componenti = servizio_ab.prepara_richiesta(req, carica(base['fotografia'], base['fotografia_sha256']))
    return req, cat, profilo, componenti, ab.ultimo_passo(profilo)


@pytest.mark.parametrize('ident,atteso', [('BR-C11', True), ('BR-A17', True), ('P01', False), ('BR-E14', True)])
def test_si_usa_solo_per_chi_ha_pasti_vicini_ai_tetti(ident, atteso):
    req, cat, profilo, componenti, passo = modello(ident)
    with ab.contesto(profilo, passo, componenti):
        assert ricerca_riparazione.serve(ab.ModelloAB(cat, profilo, 101, None, step=passo)) is atteso


def test_3100_kcal_senza_spuntini_ha_un_piano_ricontrollato():
    # BR-C11: con i soli campioni nessun piano in 170 s con dieci processi.
    req, cat, profilo, componenti, passo = modello('BR-C11')
    with ab.contesto(profilo, passo, componenti):
        w = ab.ModelloAB(cat, profilo, 101, None, step=passo)
        prima = str(w.m.proto)
        inizio = time.monotonic()
        out, stato, traccia = ricerca_riparazione.cerca(
            w, 101, inizio + 60, 3, lambda punto: _recupera_punto(req, w, inizio, inizio + 60, punto))
        assert str(w.m.proto) == prima
    assert stato == 'piano' and out['esito'] == 'piano'
    assert traccia[-1]['manca_kcal'] == 0
    for g in out['giorni']:
        assert .9 * 3099 <= g['totali']['kcal'] <= 1.1 * 3099


@pytest.mark.xfail(strict=True, reason='Avviso al posto del piano, deciso da Matteo il 25/12/2026 (test_cena_breve.py): in inverno nessun piatto vero da 15 minuti dà 721 kcal a cena')
def test_vegano_senza_glutine_ha_un_piano_anche_con_il_seme_che_falliva():
    # BR-E14 con seme 202: nessun piano in 60 s sul modello intero, né riaprendo solo gruppi di giorni.
    req, cat, profilo, componenti, passo = modello('BR-E14')
    with ab.contesto(profilo, passo, componenti):
        w = ab.ModelloAB(cat, profilo, 202, None, step=passo)
        inizio = time.monotonic()
        out, stato, traccia = ricerca_riparazione.cerca(
            w, 202, inizio + 55, 3, lambda punto: _recupera_punto(req, w, inizio, inizio + 55, punto))
    assert stato == 'piano' and out['esito'] == 'piano'


def test_restano_accese_abbastanza_colazioni_senza_pancake():
    # BR-C11: 10 delle 12 colazioni accese erano pancake, che si possono mangiare solo 3 volte a settimana.
    req, cat, profilo, componenti, passo = modello('BR-C11')
    with ab.contesto(profilo, passo, componenti):
        w = ab.ModelloAB(cat, profilo, 101, None, step=passo)
        base, _ = ricerca_riparazione._con_scarti(w, set())
    accese = {v.ricetta.riga['name']: v.ricetta.riga['id'] for v in w.voci
              if v.pasto == 'colazione' and list(base.proto.variables[v.scelta.index].domain)[-1]}
    normali = {n for n, i in accese.items() if i not in piatto_normale.PANCAKE}
    assert len(normali) >= 15 and {'Fiocchi di avena', 'Yogurt greco', 'Banana'} <= normali
    assert len(accese) - len(normali) >= piatto_normale.PANCAKE_MAX


def test_alla_fine_si_riaccendono_tutti_i_piatti():
    # BR-E06 si fermava a 101 kcal dalla fine: con i soli piatti ricchi non c'era niente da scambiare.
    req, cat, profilo, componenti, passo = modello('BR-E06')
    with ab.contesto(profilo, passo, componenti):
        w = ab.ModelloAB(cat, profilo, 101, None, step=passo)
        ricchi, _ = ricerca_riparazione._con_scarti(w, set())
        tutti, _ = ricerca_riparazione._con_scarti(w, set(), tutti=True)
        inizio = time.monotonic()
        out, stato, _ = ricerca_riparazione.cerca(
            w, 101, inizio + 55, 3, lambda punto: _recupera_punto(req, w, inizio, inizio + 55, punto))
    aperti = lambda m: {v.scelta.index for v in w.voci if list(m.proto.variables[v.scelta.index].domain)[-1]}
    assert len(ricchi.proto.variables) == len(tutti.proto.variables)
    assert aperti(ricchi) < aperti(tutti) == aperti(w.m)
    assert stato == 'piano' and out['esito'] == 'piano'


def test_un_piatto_entrato_alla_fine_resta_acceso_anche_nelle_zone_dei_piatti_ricchi():
    # BR-A17, seme 404: dopo un piatto non ricco, quattro zone su sei finivano impossibili in 0,01 s fino alla scadenza.
    req, cat, profilo, componenti, passo = modello('BR-A17')
    with ab.contesto(profilo, passo, componenti):
        w = ab.ModelloAB(cat, profilo, 101, None, step=passo)
        ricchi, _ = ricerca_riparazione._con_scarti(w, set())
    aperti = lambda m, v: list(m.proto.variables[v.scelta.index].domain)[-1]
    spento = next(v for v in w.voci if aperti(w.m, v) and not aperti(ricchi, v))
    punto = [0] * len(ricchi.proto.variables)
    punto[spento.scelta.index] = 1
    ricerca_riparazione._riaccendi_scelti(w, ricchi, punto)
    for x in (spento.scelta, spento.fattore, *spento.oli.values()):
        assert list(ricchi.proto.variables[x.index].domain) == list(w.m.proto.variables[x.index].domain)
    altri = [v for v in w.voci if v.ricetta.riga['id'] != spento.ricetta.riga['id'] and aperti(w.m, v)]
    assert any(not aperti(ricchi, v) for v in altri)   # gli altri restano spenti


def test_nei_giorni_senza_cucina_e_senza_avanzi_i_piatti_pronti_restano_accesi():
    # N20261224-082 il lunedì non cucina: ha due soli secondi pronti e i campioni ne spegnevano quasi sempre uno.
    req, cat, profilo, componenti, passo = modello('N20261224-082')
    with ab.contesto(profilo, passo, componenti):
        w = ab.ModelloAB(cat, profilo, 101, None, step=passo)
        ricchi, _ = ricerca_riparazione._con_scarti(w, set())
    pronti = [v for v in w.voci if v.giorno == 1 and v.ricetta.pronto and v.pasto in ('pranzo', 'cena')]
    assert {v.ricetta.riga['meal_slot'] for v in pronti} == {'secondo', 'contorno'}
    for k in range(20):
        accesi = ricerca_campione.giorni_accesi(w, (2, 3, 4), random.Random(k))
        assert all(1 in accesi[v.ricetta.riga['id']] for v in pronti)
        assert any(6 not in accesi[v.ricetta.riga['id']] for v in pronti)  # il sabato ha gli avanzi del venerdì
    assert all(list(ricchi.proto.variables[v.scelta.index].domain)[-1] for v in pronti)


def test_si_uniscono_solo_miglioramenti_di_giorni_diversi():
    # Prima si teneva solo la zona migliore di ogni giro e le altre cinque erano lavoro perso.
    esiti = [(50, {1, 2}), (60, {3, 4}), (70, {2, 5}), (100, {6, 7})]
    assert ricerca_riparazione._da_unire(esiti, 100) == [(0, 1), (1, 2)]


def test_i_miglioramenti_di_giorni_singoli_si_sommano_tutti():
    # Prima si univano al massimo tre zone: con un giorno per zona gli altri miglioramenti andavano persi.
    esiti = [(50 + g, {g}) for g in range(1, 8)]
    assert ricerca_riparazione._da_unire(esiti, 100)[0] == tuple(range(7))


def test_zone_di_un_giorno():
    # Con un giorno solo il tempo della zona era zero.
    w = SimpleNamespace(voci=[])
    zone = ricerca_riparazione._zone(w, 1)
    assert [z[2] for z in zone] == [{g} for g in range(1, 8)] and all(z[1] == ricerca_riparazione.LIMITE_PASSO for z in zone)


def test_si_riaprono_solo_i_giorni_a_cui_manca_energia():
    zone = [(None, 1, {1, 2}), (None, 1, {3, 4}), (None, 1, {4, 5})]
    scelte = ricerca_riparazione._scegli(zone, {4}, 2)
    assert [z[2] for z in scelte] == [{3, 4}, {4, 5}] and len(zone) == 1
    altre = [(0, 0, {1, 2}), (0, 0, {1, 4}), (0, 0, {2, 3})]
    assert ricerca_riparazione._scegli(list(altre), {4}, 2) is None
    assert ricerca_riparazione._scegli(altre, {4}, 2, completa=True) == [(0, 0, {1, 4}), (0, 0, {1, 2})] and altre == [(0, 0, {2, 3})]
    assert ricerca_riparazione._scegli(zone, {4}, 1) is None


def test_la_partenza_puo_mancare_anche_le_proteine_del_giorno():
    # BR-E11, seme 202: vegana senza soia e senza glutine, in 50 s non si trovava nemmeno la settimana di partenza.
    req, cat, profilo, componenti, passo = modello('BR-E11')
    with ab.contesto(profilo, passo, componenti):
        w = ab.ModelloAB(cat, profilo, 101, None, step=passo)
    assert ricerca_riparazione.serve(w)
    assert len(w.minimi_proteine) == 7 and set(w.minimi_proteine) <= set(ricerca_riparazione._minimi(w))


def test_chi_non_ripara_lascia_presto_i_processori():
    # BR-A17, seme 202: gli altri gradini tenevano 8 processori su 10 fino in fondo e la riparazione non finiva.
    assert _tentativi(0, False, True, 3) == 3
    assert _tentativi(ab.PASSO_C, False, True, 2) == 2
    assert _tentativi(0, False, False, 3) == TENTATIVI_GRADINI_STRETTI
    assert _tentativi(ab.PASSO_C, True, False, 3) is None and _tentativi(ab.PASSO_C, True, True, 3) is None
