# Punto E v3 — Collaudo del Blocco 9

Worktree `nutriai-backend-lancio`, ramo `quadrio/generatore-lancio`. Criteri del punto E fissati prima della prova.

## Backend HTTP con interruttore acceso

`server.js` ed Express hanno ascoltato su `127.0.0.1` con `QUADRIO_GENERATORE_PYTHON=1` e `QUADRIO_GENERATORE_SALVA_LOCALE=1`. I profili sono letti dal file del banco e rappresentati come righe utente, vincoli, pesate, allenamenti e target del database finto. Il servizio Python e la fotografia corrente sono quelli del runtime. L’archivio SQLite è temporaneo. Il trasporto finto ha ricevuto 74 letture e il collaudo ha fatto zero richieste a Supabase reale. L’interprete Other legacy, fuori dalle rotte provate, è disabilitato nella fixture perché manca il suo SDK nel worktree.

I cinque profili hanno un piano promosso nel checkpoint `2026-12-20-blocco7/tutti-riuso-101/risultati.json`. Per P08 c’è anche un piano `pranzo_e_cena` promosso nel checkpoint `calendario-2026-12-20T17-27-13.074Z`. In tutte le richieste di generazione il seme è 101. Il tempo è quello a parete HTTP, con il tempo Python tra parentesi.

| Profilo e input | Esito HTTP | Controlli | Secondi |
| --- | --- | --- | ---: |
| P01, normale, onnivoro, F 34, 55 kg, 160 cm, 1.500 kcal, tutti i pasti | 200 `piano`, AB_0 | 7 giorni, 7 avvisi, 0 concessioni, giudice A–B 0 violazioni | 8,764 (8,687) |
| P19, pescetariana con allergia assoluta al glutine, F 32, 58 kg, 163 cm, 1.800 kcal | 200 `piano`, AB_0 | Dieta e allergia presenti insieme nel JSON effettivo, 7 avvisi, 0 concessioni, giudice A–B 0 violazioni | 9,290 (9,283) |
| P08, vegetariana, F 35, 65 kg, 168 cm, 2.000 kcal, `pranzo_e_cena` | 200 `piano`, AB_0 | 5 avvisi, 0 concessioni, giudice calendario 0 violazioni | 7,705 (7,698) |
| P10, pescetariana, F 40, 63 kg, 166 cm, 2.000 kcal, cena fuori ieri e domani | 200 per la base e per entrambi i cambi | Ieri registrato il pasto e menu identico. Domani assente la cena scelta, 30/30 identità dei piatti modificabili conservate, giorni fissi e saldo della spesa verificati, 0 violazioni. Base con 7 avvisi e 0 concessioni | Base 12,443 (12,436), ieri 0,009 (0,002), domani 2,545 (2,536) |
| P06, onnivoro, M 28, 88 kg, 188 cm, 3.200 kcal, 120 min di forza, `budget_fascia=bassa` | 503 `nessun_piano / ricerca_non_conclusa`, stato `UNKNOWN` | Esito leggibile in IT/EN, prova e chiusura preservate, zero giorni e zero piani salvati. Giudice del piano non applicabile | 56,723 (56,719) |

- Il controllo sullo standard input effettivo di Python ha verificato misure, sesso, età, attrezzi, dieta, vincoli, forza, attività, obiettivo, calendario, seme e opzioni applicabili. Per i cambi ha verificato anche piano originale, giorno, pasto e riferimento temporale. Il JSON emesso da Python è stato confrontato campo per campo con il corpo HTTP, incluse quantità, ingredienti, metadati e diagnostica. I 4 piani del campione e i 2 risultati di cambio sono stati riletti integralmente da SQLite. La replica di P01 è stata confrontata con il primo menu a livello HTTP.
- Un’attività di 999 ore al giorno è arrivata a Python ed è tornata come HTTP 400 `errore_input / INPUT_FUORI_LIMITE`, con motivo bilingue preservato. Tempo a parete 0,002 s.
- P01 ripetuto con il medesimo JSON ha dato HTTP 200 e lo stesso menu completo. SHA-256 dei giorni in entrambe le risposte `c2934fd7b516746e2d6c39eb141e774fb36c72b9a03097cd8b9ab19931123fc9`. Seconda richiesta in 8,717 s.
- Calibrazione con 28 pesate sintetiche. Prima chiamata `CALIBRAZIONE_APPLICATA` in 20 ms. Seconda chiamata, con lo stesso orologio, `NESSUNA_CORREZIONE_TROPPO_PRESTO` in 2 ms. Zero invocazioni di Python e zero scritture nella seconda chiamata, verificate con righe, `PRAGMA data_version` e contenuto binario invariati.

Riproduzione dalla radice con `node generatore-py/strumenti/collaudo-punto-E.cjs /tmp/punto-E-http.jsonl`. Il log contiene richieste e risposte JSONL effettive e confronti. I giudici esistenti sono A–B per «tutti», calendario per la settimana parziale e il controllo del banco cambi per la cena futura.

## Lettura Node e Q8

Prima della correzione, il nuovo test HTTP aveva 1 fallimento. `/piano-corrente` restituiva l’ID legacy dopo il salvataggio del piano Python. Dopo il commit `26f3f31`, 1 test promosso. Il test copre il ripiego su legacy, l’apertura con le due rotte esistenti, una colazione composta con grammi, i campi opzionali mancanti, i giorni vuoti, la proprietà dell’archivio, la rilettura integrale e gli esiti senza piano che lasciano disponibile l’ultimo piano.

La vista compatibile per `/piano/:planId` restituisce `giorni` e `dati` con portate appiattite. Il lettore `/piano-locale/:id` conserva la risposta integrale. I controlli delle schermate sono stati fatti sulle rotte Node che forniscono i dati; la UI client e le azioni che richiedono un `plan_item_id` remoto restano fuori dalla prova.

## Suite Node con interruttore spento

Una sola esecuzione integrale offline con Node 24.20, `QUADRIO_GENERATORE_PYTHON=0`, `QUADRIO_GENERATORE_OMBRA=0` e `node --test --test-concurrency=1`. I 68 file comprendono i test Node della radice, di `test/`, di `banco/test/` e di `generatore-py/tests/`. Connessioni esterne e Postgres bloccati, configurazione dotenv disabilitata. `package.json` non definisce `npm test`. `npm run verifica` comprende controlli sul database reale, anche con scritture, e non è entrato nel collaudo.

**Esito della singola suite** — 745 passati e 26 falliti su 771, 178,000 s. H4/P31 e H4/P30 sono passati. P20-102 appartiene alla suite Pytest.

| Fallimenti | Diagnosi e confronto | Esito |
| --- | --- | --- |
| 17 in `test-aggiornamento-fabbisogno.js` | La VM che estrae l’handler di onboarding ometteva la variabile `generatoreLocale`, presente dal collegamento del Blocco 9 | Nelle fixture il flag spento è rappresentato da `generatoreLocale: null`. Correzione in `c69b1f6`. |
| 8 in `test-ricette-salvate.js` | Stesso difetto nella VM che estrae il lettore del piano. Il ramo appena aggiunto intercettava il riferimento mancante e rispondeva 500 | Stessa correzione in fixture, in `c69b1f6`. |
| 1 in `generatore-py/tests/metadati108.test.cjs` (G5) | Nella suite mancava `QUADRIO_RISULTATI`. Ripetuto col checkpoint tracciato `banco/risultati/2026-11-06-0033/risultati.json`, fallisce allo stesso punto su questo ramo e su `0c2f52a`. Per `farina_ceci_it` il menu storico dichiara `['legumi']`, la fotografia del giudice restituisce `[]`. | Discrepanza storica aperta. |

Il confronto mirato dei due file con il sorgente di `server.js` di `0c2f52a` dà 93/93. Dopo la correzione delle fixture, gli stessi due file passano 93/93 sul ramo corrente. I 25 fallimenti di fixture sono riparati. Rimane il fallimento G5 riprodotto sul riferimento. La suite intera è rimasta a una sola esecuzione.

I 15 script live esclusi sono `test-c6-confronto.js`, `test-c10-registro.js`, `test-c11-dominanza-cucina.js`, `test-c12-alimento-singolo.js`, `test-c16-tetto-alto.js`, `test-calibra-tempi.js`, `test-errori-lettura.js`, `test-fascia-piatto.js`, `test-passob-rapido.js`, `test-seed.js`, `test-sicurezza-input-live.js`, `test-sostituisci-paese.js`, `test-stato-condiviso.js`, `test-varieta-seed.js` e `test-vincoli-categorie.js`. Per includerli servirebbe un backend e un database di prova locali con schema e fixture equivalenti.

## Problemi aperti

- P06 in fascia bassa conferma l’esito storico del punto D per il budget. Il piano esiste nel checkpoint ordinario. La richiesta col tetto in fascia bassa esaurisce la ricerca senza prova di impossibilità. Il backend conserva questa distinzione in HTTP 503. Il giudice non ha un piano da valutare. La ricerca resta aperta.
- La bozza `migrazioni/2026-12-20-piani-python.sql` resta su disco. Descrive un archivio JSON remoto separato con controllo del contesto prima del salvataggio. Per verificare RPC, permessi e persistenza remota servirebbe un database locale con schema equivalente e dati sintetici,.
