import io
import json
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from quadrio_gen import due_fasi_calcio, main

FILE_PROFILI = Path(__file__).resolve().parents[2] / "banco" / "profili.json"
PROFILI = {p["id"]: p for p in json.loads(FILE_PROFILI.read_text())}


@pytest.fixture(params=[(main, "esegui"), (due_fasi_calcio, "genera_due_fasi")])
def avvia(request, monkeypatch):
    modulo, nome = request.param
    genera = Mock(return_value={})
    monkeypatch.setattr(modulo, nome, genera)
    monkeypatch.setattr(sys, "argv", ["banco"])
    monkeypatch.setattr(main, "blocca_rete", lambda: monkeypatch.delenv(main.ENV_CALENDARIO, raising=False))

    def esegui(profilo, scelta=None, codice=0):
        if scelta is None:
            monkeypatch.delenv(main.ENV_CALENDARIO, raising=False)
        else:
            monkeypatch.setenv(main.ENV_CALENDARIO, scelta)
        dati = json.dumps({"profilo": profilo, "seme": 101})
        monkeypatch.setattr(sys, "stdin", io.StringIO(dati))
        assert modulo.main() == codice
        if codice:
            genera.assert_not_called()
            return
        return genera.call_args.args[0]["profilo"]

    return esegui


def test_senza_variabile(avvia):
    assert avvia(PROFILI["P28"]) == PROFILI["P28"]


@pytest.mark.parametrize("id_profilo", ["P01", "P28"])
def test_tutti(avvia, id_profilo):
    profilo = PROFILI[id_profilo]
    ricevuto = avvia(profilo, "tutti")
    calendario = ricevuto.pop("calendario")
    assert ricevuto == profilo
    assert calendario["scelta"] == "tutti"
    for g in range(1, 8):
        pranzo = "da_portare" if id_profilo == "P28" and g <= 5 else "a_casa"
        assert calendario["stati"][str(g)] == {
            "colazione": "a_casa", "pranzo": pranzo, "cena": "a_casa"
        }


def test_calendario_esistente(avvia):
    profilo = dict(PROFILI["P01"], calendario=avvia(PROFILI["P01"], "solo_cena")["calendario"])
    assert profilo["calendario"]["scelta"] == "solo_cena"
    assert avvia(profilo, "tutti") == profilo


@pytest.mark.parametrize("scelta", ["", "sbagliata"])
def test_scelta_non_valida(avvia, scelta, capsys):
    avvia(PROFILI["P01"], scelta, codice=1)
    errore = capsys.readouterr().err
    assert f"QUADRIO_CALENDARIO_SCELTA={scelta!r}" in errore
    assert "tutti" in errore
