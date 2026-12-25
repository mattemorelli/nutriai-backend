"""Condizioni comuni dei test."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from quadrio_gen import piatto_normale  # noqa: E402

PANE_SENZA_GLUTINE = {'950107bb-00a2-4b6b-9983-b01e4f8c779e', 'c5f5ece7-1ad9-51cf-b400-27ab28557479'}


@pytest.fixture(autouse=True)
def catalogo_vecchio_senza_filtro(request, monkeypatch):
    """La ricerca a due livelli non è usata dal servizio: si prova su una fotografia di novembre, come quando è nata.

    Il filtro «piatto normale» (25/12) toglie a P01 i piatti di soia di quella fotografia e cambia la settimana trovata.
    """
    if request.module.__name__.rpartition('.')[2].startswith('test_due_livelli'):
        monkeypatch.setattr(piatto_normale, 'piatti_riservati', lambda _: PANE_SENZA_GLUTINE)
