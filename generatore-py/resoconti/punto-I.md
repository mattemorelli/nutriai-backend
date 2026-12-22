# Punto I — Revisione finale

Riferimento `cbb6ca5`, ramo `quadrio/generatore-lancio`.

| Punto | Difetto reale | Correzione | Commit | Test prima/dopo |
| --- | --- | --- | --- | --- |
| 1 · Limite intero CP-SAT | Sì, mancava la copertura di `FEASIBLE` e del segno in entrambe le direzioni. Nessun errore di calcolo riprodotto. | Test con massimo e minimo noti, obiettivo con offset oltre 2⁵³ e 0,5 s di tempo. Nei due casi `FEASIBLE` il risolutore si ferma sul primo testimone subottimo. Requisiti commentati con il pin già presente, OR-Tools `9.15.6755`, confermato con `pip show` nella venv. | `b61cbe8` | 4/4 sul codice di calcolo corrente. Su copie temporanee, gli errori introdotti di segno, offset, scala e uso del testimone fanno fallire rispettivamente 2, 3, 2 e 2 casi. |
| 2 · Minimo aritmetico | Sì, l’offset del costo veniva perso. | Somma della costante al limite intero. | `931f488` | 1/3 → 3/3 con offset 0, +7 e −7. |
| 3 · Finestra di calibrazione | Sì, esiti senza correzione ed errori consumavano sette giorni. | Riserva SQLite separata con identificativo, rilasciata al termine. Solo una risposta `CALIBRAZIONE_APPLICATA` aggiorna il momento della correzione. | `9f85275` | 0/5 → 5/5 con due connessioni allo stesso SQLite, dati insufficienti, peso in linea, troppo presto, errore input e servizio Python fallito. Passa anche il confine a sette giorni. |
| 4 · Metadati G5 | Sì, l’ampiezza delle eccezioni ai confronti poteva cambiare senza un fallimento. | Conteggi fissati per il checkpoint G5. Verifiche preesistenti conservate. | `1142325` | Checkpoint originale 1/1 prima e dopo. Copia con una ricerca inconclusa sostituita da un piano 1/1 → 0/1. |
| 5 · Criteri del calendario | No, il target dei pasti scelti è coerente con il modello. | Ricostruita e documentata qui sotto la modifica storica. | `8347dc6` (storico) | Lettura del diff e di `fascia_calorica_pasto`. |
| 6 · HTTP locale | Sì, due stati divergevano dal contratto dell’app. | `errore_input` restituisce 400 e `GRAVE_SOTTOPESO_MEDICO` restituisce 422. | `74a3587` | 4/6 → 6/6 su loopback. Prima i due casi restituivano 200 e 503. |
| 7 · Obiettivo non hashable | Sì, liste e oggetti causavano un `TypeError`. | Alias dentro il `try` per l’esito di calibrazione già previsto. Il servizio JSONL restituisce `errore_input` con il campo `obiettivo` per lista o oggetto. | `2ed5cf2` | 0/4 → 4/4 tra funzione pura e JSONL. |
| 8 · Dati ignorati | No per il lancio, tutti i file letti sono versionati. | Audit di `open`, `Path`, del puntatore al catalogo e dei `COPY` del Dockerfile. | Questo resoconto | `git status --ignored --short`, `git ls-files` e confronto dei digest. Zero file usati dal lancio e ignorati. |
| 9 · Listini omonimi | No nel codice. Mancava l’indicazione esplicita dell’uso del file grezzo. | `FONTI.md` indica le rilevazioni grezze come fonte documentale e il listino con trattino come input del calcolo. | `047e3cd` | Lettura di `budget_ab.py` e controllo delle 205 schede grezze. |

## Criteri del calendario

`git log -S 'targetPasto' -- banco/criteri-calendario.js` identifica `8347dc6`, lo stesso commit che aggiunge i controlli per gli spuntini nei pasti scelti, indicati da `SPUNTINO_AGGIUNTO`. Nei calendari parziali `calorie_pasto` usa il target `p.kcal * pesi[tipo] / 100`, coerente con `fascia_calorica_pasto` del modello, che calcola la quota dal target intero. La tolleranza del giudice è rimasta 0,20. Gli spuntini aggiunti contribuiscono al totale della giornata e hanno controlli sul numero e sui giorni coperti.

## Conteggi G5

Sul checkpoint versionato `banco/risultati/2026-11-06-0033/risultati.json`, 88 delle 108 generazioni hanno un piano e 20 sono ricerche inconcluse. Le eccezioni sono 625 per `minuti` e 625 per `componente_pronto` dei piatti freddi, 20 per i minuti degli avanzi, zero per i due campi dei derivati e 19 per il confronto del modello `freddo_veloce`. I 14.401 confronti del gruppo ingrediente con la classificazione letta da Python hanno zero divergenze rispetto al gruppo calcolato dal banco su questo archivio.

## Dati versionati

I file fissi letti sono `confezioni-riuso.json`, `budget/prezzi-alimenti.json`, `budget/aggiornamenti.json`, `budget/fasce.json`, `sostenibili.json`, `ruoli-colazione.json`, `testo-other.json`, `stagionalita-AB.json` sotto `generatore-py/dati`, più `ricette-fonti/dati/famiglie-ingredienti.csv`. Il Dockerfile copia anche il puntatore `banco/catalogo-corrente.{js,json}` e la fotografia di lancio. La sua classificazione `classificazione-029f6ba91bc5979e824fd16be12038a56900c4f61cad92326a0a4aeae4f68edf.json` è tra le 14 versionate.

Dodici delle quindici fotografie versionate sotto `banco/catalogo` hanno la classificazione corrispondente. Le tre fotografie storiche del 2 novembre (`2026-11-02.json`, `2026-11-02-2C.json`, `2026-11-02-2D.json`) sono prive del file richiesto da `catalogo.carica` se vengono passate esplicitamente. I file delle classificazioni risultano assenti sul disco. Dockerfile, catalogo corrente e checkpoint G5 usano altre fotografie.

## Verifiche mirate

- Pytest **130 passati**, più 2 sottocasi. Escluso il test che esegue il precontrollo sul catalogo reale mentre è in corso la verifica di capacità.
- Node **27 passati**, incluso G5 sull’archivio esistente. Per i test HTTP il servizio Python è simulato.
- Q8 **13 regressioni riprodotte e corrette**. G5 e le quattro mutazioni su copie del limite intero verificano anche la capacità dei test di respingere un dato o un calcolo alterato.
- La riserva SQLite scade dopo due minuti in caso di interruzione. Dopo una sostituzione della riserva, l’identificativo impedisce al tentativo precedente di registrare una correzione. Il rilancio della verifica di capacità finale resta il prossimo passo.
