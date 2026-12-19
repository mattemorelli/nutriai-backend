# Verifica del Blocco 5 sgarro

Il banco `node banco/esegui-sgarro.js` usa 12 profili, 3 semi e tre
configurazioni (1, 2 e 3 cene libere), per 108 corse. Il limite è di
60 secondi a parete per corsa.

## Prova manuale prima del banco

Per P01 con seme 101, a partire dallo stesso piano e con martedì fisso
(`oggi: 1`), la cena di domenica (`giorno: 6`) ha prodotto un piano sia
con `imposta_sgarro` sia con `cambia_pasto` a `fuori`. In entrambi i
piani la domenica ha 873,0407 kcal su una quota di 900 kcal (intervallo
873–927 kcal). Piani, conteggi dei piatti e differenza spesa coincidono
una volta uniformati lo stato del pasto e i campi di tempo.

## Controlli del banco

Il banco ricalcola le kcal dagli ingredienti della fotografia. Per ogni
giorno modificabile verifica il ±3% sulla somma delle quote ordinarie dei
pasti rimasti, compresi nel totale gli eventuali spuntini. Verifica
il ±20% sui singoli pasti principali quando il piano di partenza è parziale
o il giorno ha una quota inferiore al 100%. Controlla anche copertura,
giorni fissi, conteggi dei piatti invariati e saldo della spesa.

## Esito

| Cene libere | Piani | Corse |
|---|---:|---:|
| 1 | 36 | 36 |
| 2 | 36 | 36 |
| 3 | 36 | 36 |
| Totale | 108 | 108 |

Tutti i 36 piani di partenza sono stati generati. Nessuna violazione e
nessuna ricerca inconclusa. Massimo a parete di 33,267 s per una
rigenerazione (P05 con seme 202 e una cena libera) e di 49,784 s
per un piano di partenza. Le singole corse sono registrate in
`riepilogo-prova.txt`.

## Prima esecuzione di verifica

La suite Python si è fermata al primo errore con 173 test passati,
1 fallito e i 2 casi lenti esclusi da `pytest.ini`. Il caso
`test_stesso_seme_stesso_piano_in_due_processi[P20-102]` ha prodotto due
piani diversi con lo stesso seme al gradino `AB_2`. La divergenza in questo
caso senza sgarro è già registrata nel vault sotto «P20 con lo stesso seme
restituisce due piani diversi allo stesso gradino».

Al momento dell'arresto, tutti i 26 test esistenti di `cambio_pasto`
erano passati. La suite si è fermata prima di `test_sgarro.py`. I test
Node del banco e il confronto byte per byte con `f0df9e8` restano da
eseguire.

## Ultimo giro di verifiche contro HEAD `f0df9e8`

Le due versioni hanno usato la stessa `.venv` e gli stessi `node_modules`.
Il codice di riferimento era in un worktree temporaneo di HEAD.

| P20-102, rilancio isolato | HEAD | Locale |
|---|---|---|
| 1 | Passa, AB_0 / AB_2 | Fallisce, AB_2 / impossibile |
| 2 | Passa, AB_2 / AB_2 | Passa, AB_2 / AB_2 |
| 3 | Fallisce, AB_2 / AB_2, giorni diversi | Passa, AB_6 / AB_2 |

Il test confronta i giorni quando i due gradini coincidono. La divergenza
con due piani allo stesso gradino è riprodotta su HEAD. In locale il
fallimento isolato è avvenuto prima del confronto dei giorni, perché la
seconda generazione ha restituito `impossibile`.

Pytest completo senza `-x` ha dato **371 passati, 2 falliti e 2 esclusi**
in 44 min 58,59 s. Gli esclusi sono le due parametrizzazioni `lento` di
`test_tutti_due_fasi` (P35 e P28). P20-102, i 26 test esistenti di
`cambio_pasto` e i 18 di `test_sgarro.py` sono passati.

| Test fallito in `tests/test_proiezione.py` | Suite locale | Rilancio su HEAD |
|---|---:|---:|
| `test_impossibili_calorici_minimi_con_testimoni_integrali[P34]` | 34,283 s | 44,354 s, fallito |
| `test_riproducibilita_fra_processi_distinti[P07-101-152-impossibile]` | 32,960 s | 44,797 s, fallito |

Entrambi falliscono sulla rispettiva asserzione del limite di 30 s
anche su HEAD. I valori sono i tempi misurati dalle asserzioni.

Q8 su HEAD ha eseguito tutti i 18 casi di `test_sgarro.py` copiando
soltanto il file di test nel worktree. Tutti sono falliti. In 15 casi
manca il modulo `quadrio_gen.sgarro` al momento dell'import, in 2 il cambio
pasto respinge `libero` e in 1 lo respinge il calendario.
Lo stesso comando nel repo locale ha dato 18 passaggi in 65,31 s.

Node ha dato 164 passaggi su 165. Adattatore, quote e H4 hanno dato 3
passaggi su 4, il banco JS 157 su 157, il banco CJS 3 su 3 e i metadati
del Blocco 4 1 su 1. H4/P31 fallisce anche su HEAD sulla soglia
`piano.tempo_ms <= 30000`. Il controllo metadati ha letto la copia
decompressa di `banco/risultati/2026-11-03-2204/risultati.json.gz`.

### Confronto JSON

Profili P01, P02, P04, P05, P08 e P10, seme 101, fotografia corrente,
settimana dal 14 dicembre 2026. Per ciascun profilo ogni versione ha
generato il proprio piano. Il cambio futuro ha impostato a `fuori` la
cena di domenica (giorno 6, oggi 1). Il confronto ha serializzato
il JSON rimuovendo solo le chiavi `tempo_ms`, a ogni profondità.

| Operazione | Identici byte per byte | Copertura identica e senza `libero` |
|---|---:|---:|
| Generazione | 0/6 | 6/6 |
| Cambio `fuori` futuro sul rispettivo piano | 1/6 (P04) | 6/6 |
| Cambio `fuori` storico sullo stesso piano | 6/6 | 6/6 |

In generazione, P01, P02, P04 e P05 differiscono solo nella diagnostica.
Per P08 e P10 cambiano anche i giorni, come riprodotto ricalcolando
entrambi su HEAD. Ricalcolando tutti e sei su HEAD nessun JSON di
generazione è identico, e per P04, P05, P08 e P10 cambiano i giorni.

Nei cinque cambi futuri difformi, usando lo stesso piano di partenza
l'unica differenza è `piano.diagnostica.settimana[0].tempo_deterministico`.
Anche due esecuzioni su HEAD differiscono nello stesso campo in 2 casi
su 5 (P02 e P08). Il cambio storico ora conserva anche l'ordine originale
delle chiavi JSON.

### Comandi

Preparazione dalla radice del backend.

```sh
headtree=/tmp/claude-501/quadrio-blocco5-head
logs=/tmp/claude-501/blocco5-verifiche.wy3P27
git worktree add --detach "$headtree" HEAD
ln -s "$(readlink node_modules)" "$headtree/node_modules"
ln -s "$(readlink generatore-py/.venv)" "$headtree/generatore-py/.venv"
```

Il primo comando pytest è stato eseguito tre volte da ciascuna cartella
`generatore-py`. Il secondo è la suite locale. Il terzo è stato eseguito
nel repo locale e nel worktree HEAD con la sola copia di `tests/test_sgarro.py`.

```sh
.venv/bin/python -B -m pytest -p no:cacheprovider -q -rA --tb=short 'tests/test_due_fasi_calcio.py::test_stesso_seme_stesso_piano_in_due_processi[P20-102]'
.venv/bin/python -B -m pytest -p no:cacheprovider -v --tb=short
.venv/bin/python -B -m pytest -p no:cacheprovider -v --tb=short tests/test_sgarro.py
```

Rilanci dei due falliti dalla cartella `generatore-py` di HEAD.

```sh
.venv/bin/python -B -m pytest -p no:cacheprovider -v -rA --tb=short 'tests/test_proiezione.py::test_impossibili_calorici_minimi_con_testimoni_integrali[P34]'
.venv/bin/python -B -m pytest -p no:cacheprovider -v -rA --tb=short 'tests/test_proiezione.py::test_riproducibilita_fra_processi_distinti[P07-101-152-impossibile]'
```

Node e confronto eseguiti dalla radice del backend. Il controllo
mirato H4/P31 è stato eseguito dalla radice del worktree HEAD.

```sh
gzip -dc banco/risultati/2026-11-03-2204/risultati.json.gz > "$logs/risultati-blocco4.json"
node --test generatore-py/tests/{adattatore,quote,h4}.test.cjs
node --test --test-reporter=tap banco/test/*.test.js
node --test --test-reporter=tap banco/test/*.test.cjs
QUADRIO_RISULTATI="$logs/risultati-blocco4.json" node --test --test-reporter=tap generatore-py/tests/metadati108.test.cjs
node --test --test-reporter=tap --test-name-pattern='H4: P31' generatore-py/tests/h4.test.cjs
node "$logs/confronto.cjs" "$PWD" "$headtree"
```

Lo script di confronto chiama `.venv/bin/python -B -m quadrio_gen.due_fasi_calcio`
e `.venv/bin/python -B -m quadrio_gen.cambio_pasto` con richieste JSON su
stdin. I log grezzi sono in `/tmp/claude-501/blocco5-verifiche.wy3P27`.
