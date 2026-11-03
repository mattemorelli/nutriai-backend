# Generatore Python — blocco 1

Il servizio richiede **Python 3.14**. Il Mac usa normalmente Python 3.15,
per cui OR-Tools 9.15.6755 non distribuisce wheel macOS arm64. Python 3.14
è installato affiancato con Homebrew; il 3.15 rimane invariato.
Riferimento: https://pypi.org/project/ortools/9.15.6755/ .

Ambiente locale: `python3.14 -m venv generatore-py/.venv`, quindi
`generatore-py/.venv/bin/python -m pip install -r generatore-py/requirements.txt`.
I requisiti fissano OR-Tools e pytest. Ambiente e cache sono esclusi da Git.

Dal backend: `npm run banco -- --adattatore python --semi 101,202,303 --catalogo banco/catalogo/2026-11-03-2F.json`.
Dal servizio: `.venv/bin/python -B -m quadrio_gen.main`, JSON da stdin,
un JSON v1 su stdout; errori su stderr e uscita 1. Richiesta con profilo,
seme, kcal, protein_g_min, fotografia e fotografia_sha256.

Test: da generatore-py `.venv/bin/python -B -m pytest -p no:cacheprovider`;
dal backend `node --test generatore-py/tests/adattatore.test.cjs`.

Il catalogo è completo per i quattro slot prescritti, inclusi tutti i paesi,
diete, voti e tempi. Nessuna regola di settimana oltre all'energia. Cinque
portate obbligatorie e fino a due spuntini ogni giorno; porzioni intere tra
metà e doppio del peso base, provvisorie per il solo blocco 1.

Le kcal sono frazioni esatte. Il loro denominatore comune supera int64:
il modello usa cifre intere con riporti, senza arrotondamenti nei vincoli.
L'obiettivo floating point di CP-SAT minimizza lo scarto calorico con piccoli
pesi casuali; non viene usato per verificare i limiti nutrizionali.
Sette risoluzioni giornaliere con la stessa logica, un worker, seme del banco,
max_deterministic_time=0.3 per giornata. Nessun budget dipendente dall'orologio.
Il vincolo sull'energia media lascia alle giornate successive l'intervallo
residuo ammesso. Un suggerimento energetico deterministico completa anche i riporti interi;
CP-SAT deve convalidarlo e può scegliere fra tutti i candidati originali.
Nessuna variabile viene fissata al suggerimento e nessun piano viene
restituito senza status FEASIBLE/OPTIMAL. La soluzione precedente può
essere riusata come suggerimento se ancora compatibile, senza obblighi
di ripetizione o varietà.

Python calcola e conserva grammi e nutrienti. Dopo la ricerca l'adattatore
Node completa i soli metadati descrittivi con le stesse funzioni comuni del
vecchio adattatore: gruppi degli alimenti, gruppo proteico, tempi pronti e
modello effettivo. Confronta tutti i grammi e nutrienti con la ricostruzione
comune e li conserva: nessuna correzione di calorie o porzioni nell'adattatore.
I gruppi non determinano la ricerca. Python non apre configurazioni del giudice.

La rete è disattivata prima di caricare il generatore; il processo riceve solo
PATH e TZ=Europe/Rome, oltre a eventuale LC_CTYPE introdotto da Python.
tempo_ms copre lettura catalogo, costruzione, risoluzione e formato Python;
esclude importazione delle librerie, avvio del processo e valutazione Node.
