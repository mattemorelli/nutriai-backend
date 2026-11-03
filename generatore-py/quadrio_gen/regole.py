"""Regole del solo blocco 1; non importa configurazioni del giudice."""
from fractions import Fraction

GIORNI = 7  # brief/blocco-1.md, LA GIORNATA SEMPLICE.
PORZIONE_MIN = Fraction(1, 2)  # provvisorio, blocco 1: sostituito nel blocco 2 dai tetti da fonti.
PORZIONE_MAX = Fraction(2)  # provvisorio, blocco 1: sostituito nel blocco 2 dai tetti da fonti.
TOLLERANZA_GIORNO = Fraction(1, 10)  # brief/blocco-1.md, F2.
TOLLERANZA_MEDIA = Fraction(1, 20)  # brief/blocco-1.md, F2.
SLOT = (  # brief/blocco-1.md, LA GIORNATA SEMPLICE: cinque portate obbligatorie, due facoltative.
    ("colazione", "colazione", True),
    ("pranzo", "secondo", True), ("pranzo", "contorno", True),
    ("cena", "secondo", True), ("cena", "contorno", True),
    ("spuntino_1", "spuntino", False), ("spuntino_2", "spuntino", False),
)
WORKERS = 1  # brief/blocco-1.md, TECNOLOGIA.
MAX_DETERMINISTIC_TIME = 0.3  # parametro tecnico di ricerca per giornata; nessun limite legato all'orologio.
PESO_CASUALE = 0.001  # parametro tecnico: piccolo peso casuale richiesto dall'obiettivo nel brief.
BASE_INTERI = 1_000_000  # rappresentazione a cifre per superare int64 senza arrotondare le kcal.
