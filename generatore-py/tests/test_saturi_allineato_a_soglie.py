"""BLOCCO R4 PARTE2: SATURI_MEDIA in regole.py e' copiato a mano da
banco/soglie.json (non letto in diretta - vedi regole.py e
decisioni-notte.md, 6 novembre 2026: una lettura live romperebbe
test_generazione.py::test_f5_assenza_letture_giudice_e_rete_bloccata).
Questo test è il SOLO punto che legge soglie.json per confrontare i due
numeri: se smettono di corrispondere (es. soglie.json cambia di nuovo),
questo test fallisce invece di lasciare il generatore silenziosamente
disallineato come successo in BLOCCO R2/R3.
"""
import json
from fractions import Fraction as F
from pathlib import Path
from quadrio_gen import regole as R

ROOT = Path(__file__).resolve().parents[2]


def test_saturi_media_corrisponde_a_soglie_json():
    soglie = json.loads((ROOT / "banco/soglie.json").read_text())
    valore = soglie["criteri"]["saturi"]["valore"]
    assert set(valore) == {"giorno_frazione_energia"}, (
        "soglie.json ha cambiato forma (campi diversi da giorno_frazione_energia): "
        "ricontrollare a mano la regola decisa, non solo il numero. " + str(valore)
    )
    atteso = F(str(valore["giorno_frazione_energia"]))
    assert R.SATURI_MEDIA == atteso, (
        f"regole.py.SATURI_MEDIA={R.SATURI_MEDIA} non corrisponde piu' a "
        f"soglie.json criteri.saturi.valore.giorno_frazione_energia={atteso}: "
        "aggiornare a mano il numero copiato in regole.py (non una lettura live, vedi docstring)."
    )
    assert R.SATURI_GIORNO == R.SATURI_MEDIA, (
        "SATURI_GIORNO deve restare uguale a SATURI_MEDIA (nessun tetto giornaliero "
        "separato nella regola decisa; serve solo perche' modello.py, motore vecchio, "
        "legge ancora questa costante)."
    )
