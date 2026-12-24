"""Un avanzo si scalda: i minuti di preparazione contano solo il giorno in cui si cucina (come nel giudice)."""
from types import SimpleNamespace

from quadrio_gen.formato import minuti_da_cucinare
from quadrio_gen.modello import Settimana


def test_minuti_di_un_avanzo():
    m = SimpleNamespace(cucina={1, 2, 3, 4, 6, 7})
    lungo = SimpleNamespace(pronto=False, riga={'prep_min': 30})
    pronto = SimpleNamespace(pronto=True, riga={'prep_min': 15})
    assert Settimana.minuti(m, lungo, 4) == 30
    assert Settimana.minuti(m, lungo, 5) == 0
    assert Settimana.minuti(m, pronto, 4) == 0


def test_il_ricontrollo_finale_conta_gli_avanzi_come_il_modello():
    # BR-E14, seme 101: la settimana trovata veniva buttata perché qui l'avanzo contava ancora 20 minuti.
    piatti = [{'minuti': 20, 'avanzo': True}, {'minuti': 10, 'avanzo': False}]
    assert minuti_da_cucinare(piatti) == 10
