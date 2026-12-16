import json
from itertools import product
from pathlib import Path

import pytest

from quadrio_gen.calendario import Calendario, da_dati_vecchi, da_profilo_banco, genera_piatti
from quadrio_gen.metadati import pranzo_fuori_il

GIORNI = [1, 2, 3, 4, 5, 6, 7]
PASTI = ("colazione", "pranzo", "cena")


def griglia():
    return {str(g): {"pranzo": True, "cena": True} for g in GIORNI}


def settimana():
    return {g: dict.fromkeys(PASTI, "a_casa") for g in GIORNI}


@pytest.mark.parametrize("scelta,richiesti,quota", [
    ("tutti", PASTI, 1),
    ("pranzo_e_cena", ("pranzo", "cena"), .8),
    ("solo_colazione", ("colazione",), .2),
    ("solo_pranzo", ("pranzo",), .4),
    ("solo_cena", ("cena",), .4),
])
def test_scelte(scelta, richiesti, quota):
    cal = da_dati_vecchi(None, None, True, scelta=scelta)
    assert cal.scelta == scelta
    assert set(cal.stati) == set(GIORNI)
    for g in GIORNI:
        assert cal.pasti_richiesti(g) == richiesti
        assert cal.quota_kcal(g) == quota
        for p in PASTI:
            stato = "da_portare" if p == "pranzo" else "a_casa"
            assert cal.stati[g][p] == (stato if p in richiesti else "non_richiesto")


def test_stati_e_quote_per_giorno():
    dati = settimana()
    dati[1].update(colazione="da_portare", pranzo="fuori", cena="non_richiesto")
    dati[2] = dict.fromkeys(PASTI, "fuori")
    cal = Calendario(dati)
    dati[1].clear()
    assert cal.pasti_richiesti(1) == ("colazione",)
    assert cal.quota_kcal(1) == .2
    assert cal.pasti_richiesti(2) == ()
    assert cal.quota_kcal(2) == 0
    assert cal.quota_kcal(3) == 1
    assert cal.campi_profilo()["pranzo_fuori_giorni"] == []


@pytest.mark.parametrize("modifica", [
    lambda d: d.pop(7),
    lambda d: d.update({8: d[1]}),
    lambda d: d.update({True: d.pop(1)}),
    lambda d: d[1].pop("cena"),
    lambda d: d[1].update(spuntino="a_casa"),
    lambda d: d[1].update(pranzo="ignoto"),
])
def test_calendario_non_valido(modifica):
    dati = settimana()
    modifica(dati)
    with pytest.raises(ValueError):
        Calendario(dati, scelta="solo_cena")


def test_valori_non_validi():
    with pytest.raises(ValueError):
        genera_piatti("ignoto")
    with pytest.raises(ValueError):
        Calendario(settimana(), scelta="solo_spuntini")
    with pytest.raises(ValueError):
        Calendario(settimana()).quota_kcal(0)
    with pytest.raises(ValueError):
        da_dati_vecchi(None, None, "false")
    with pytest.raises(ValueError):
        da_profilo_banco({"pranzo_fuori": 1})


@pytest.mark.parametrize("giorni", [[0], [8], [False], [1, 1], ["1"], "12"])
def test_giorni_non_validi(giorni):
    with pytest.raises(ValueError):
        da_dati_vecchi(None, giorni, False)
    with pytest.raises(ValueError):
        da_profilo_banco({"pranzo_fuori_giorni": giorni})
    with pytest.raises(ValueError):
        da_profilo_banco({"pranzo_fuori": True, "giorni_cucina": giorni})


@pytest.mark.parametrize("modifica", [
    lambda d: d.pop("2"),
    lambda d: d.update({2: d.pop("2")}),
    lambda d: d["3"].pop("pranzo"),
    lambda d: d["1"].update(cena=0),
    lambda d: d["7"].update(pranzo=None),
])
def test_griglia_non_valida(modifica):
    dati = griglia()
    modifica(dati)
    with pytest.raises(ValueError):
        da_dati_vecchi(dati, [], False)


def verifica_conversione(cal, pranzi, cucina):
    assert cal.scelta == "tutti"
    assert list(cal.giorni_cucina) == cucina
    profilo = cal.campi_profilo()
    assert profilo["giorni_cucina"] == cucina
    assert profilo["pranzo_fuori_giorni"] == pranzi
    for g in GIORNI:
        assert cal.stati[g] == {
            "colazione": "a_casa", "cena": "a_casa",
            "pranzo": "da_portare" if g in pranzi else "a_casa",
        }
        assert cal.pasti_richiesti(g) == PASTI
        assert pranzo_fuori_il(profilo, g) == (g in pranzi)


@pytest.mark.parametrize("cucina", [None, []])
@pytest.mark.parametrize("flag", [True, False, None])
def test_senza_griglia(cucina, flag):
    verifica_conversione(da_dati_vecchi(None, cucina, flag), GIORNI if flag else [], GIORNI)


def test_griglia_prevale_e_puo_azzerare_la_cucina():
    dati = griglia()
    dati["3"].update(pranzo=False, cena=False)
    verifica_conversione(da_dati_vecchi(dati, [3], False), [3], [])
    verifica_conversione(da_dati_vecchi(dati, [], True), [3], [1, 2, 4, 5, 6, 7])


@pytest.mark.parametrize("flag", [True, False])
def test_ponte_banco(flag):
    base = {"pranzo_fuori": flag, "giorni_cucina": []}
    feriali = [1, 2, 3, 4, 5] if flag else []
    verifica_conversione(da_profilo_banco(base), feriali, [])
    verifica_conversione(da_profilo_banco(dict(base, pranzo_fuori_giorni=None)), feriali, [])
    for maschera in product((False, True), repeat=7):
        giorni = [g for g, attivo in zip(GIORNI, maschera) if attivo]
        originale = dict(base, pranzo_fuori_giorni=giorni)
        cal = da_profilo_banco(originale)
        verifica_conversione(cal, giorni, [])
        assert cal.campi_profilo() == originale
        for g in GIORNI:
            assert pranzo_fuori_il(cal.campi_profilo(), g) == pranzo_fuori_il(originale, g)


def test_banco_solo_lista():
    verifica_conversione(da_profilo_banco({"pranzo_fuori_giorni": [2, 7]}), [2, 7], GIORNI)


ATTESI = {
    "feriali_a_casa_weekend_senza_cena": (1, [], [1, 2, 3, 4, 5]),
    "pranzi_weekend_fuori": (4, [6, 7], GIORNI),
    "tutto_a_casa": (11, [], GIORNI),
    "griglia_nulla_pranzo_fuori_6_giorni_cucina": (1, GIORNI, [1, 2, 3, 4, 5, 6]),
    "griglia_nulla_pranzo_fuori_senza_sabato": (1, GIORNI, [1, 2, 3, 4, 5, 7]),
}


def test_utenti_reali():
    fixture = Path(__file__).with_name("fixture_calendario_utenti_reali.json")
    casi = json.loads(fixture.read_text(encoding="utf-8"))["casi"]
    assert sorted(c["nome"] for c in casi) == sorted(ATTESI)
    for caso in casi:
        n, pranzi, cucina = ATTESI[caso["nome"]]
        assert caso["n"] == n
        cal = da_dati_vecchi(caso["pasti_casa"], caso["cook_days"], caso["lunch_away"])
        verifica_conversione(cal, pranzi, cucina)
