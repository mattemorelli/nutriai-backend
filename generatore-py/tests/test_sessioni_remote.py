import os
import subprocess
import sys

import pytest

from quadrio_gen import sessioni_remote


def _figlio(codice):
    return subprocess.Popen([sys.executable, '-c', codice], start_new_session=True)


@pytest.mark.parametrize('errore', [PermissionError(1, 'Operation not permitted'), ProcessLookupError(3, 'No such process')])
def test_killpg_su_gradino_gia_terminato_non_interrompe_la_generazione(monkeypatch, errore):
    figlio = _figlio('pass')
    figlio.wait()

    def killpg(pid, sig):
        raise errore
    monkeypatch.setattr(sessioni_remote.os, 'killpg', killpg)

    sessioni_remote.interrompi(figlio, gruppo=True)
    assert figlio.returncode == 0


def test_killpg_rifiutato_su_processo_ancora_vivo_lo_chiude(monkeypatch):
    figlio = _figlio('import time; time.sleep(60)')

    def killpg(pid, sig):
        raise PermissionError(1, 'Operation not permitted')
    monkeypatch.setattr(sessioni_remote.os, 'killpg', killpg)

    sessioni_remote.interrompi(figlio, gruppo=True)
    assert figlio.returncode is not None


def test_permission_error_fuori_dal_gruppo_resta_un_errore(monkeypatch):
    figlio = _figlio('import time; time.sleep(60)')
    try:
        def kill():
            raise PermissionError(1, 'Operation not permitted')
        monkeypatch.setattr(figlio, 'kill', kill)
        with pytest.raises(PermissionError):
            sessioni_remote.interrompi(figlio)
    finally:
        os.kill(figlio.pid, 9)
        figlio.wait()


def test_killpg_normale_chiude_il_gruppo():
    figlio = _figlio('import time; time.sleep(60)')
    sessioni_remote.interrompi(figlio, gruppo=True)
    assert figlio.wait(timeout=5) != 0
