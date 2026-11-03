# Generatore Python — blocco 2

Python 3.14, OR-Tools 9.15.6755 e pytest fissati in requirements.txt. Python 3.15 del Mac resta invariato: il .venv usa la wheel macOS arm64 cp314. Il brief originale e i chiarimenti sono in brief/blocco-2.md e decisioni-blocco-2.md; il resoconto finale riporterà lo stato G1–G6.

Un solo modello CP-SAT contiene tutti i 7 giorni, comprese medie settimanali di calorie, sale e saturi. Regole e fonti in quadrio_gen/regole.py. Dieta, vincoli assoluti e Italia/mercato filtrano gli ingredienti incompatibili; tutte le scelte compatibili restano nel modello. Ripetizioni, quote, fibra, obiettivo proteico e non graditi non sono ottimizzati.

Il fattore di ogni piatto è una variabile intera in millesimi; tutti i non oli sono esattamente proporzionali. L’olio è in mg e può soltanto scendere. porzione_g è la somma reale, con recinto esterno 0,5–2 volte il peso base. Coefficienti nutrizionali interi arrotondati a scala 100000000; margini tecnici dichiarati. Prima di rispondere Python ricontrolla tutte le regole sui grammi reali in frazioni esatte: non restituisce piani che falliscono tale verifica.

Un suggerimento iniziale deterministico, autorizzato da Matteo, fornisce un punto iniziale completo. Non modifica candidati, domini, vincoli o obiettivo; nessuna variabile fissata. Il suggerimento usa soltanto l’energia come criterio di vicinanza e le condizioni di ammissibilità. Sui fabbisogni da 2800 kcal parte vicino al 97% del target per trovare rapidamente un punto interno alla tolleranza, mentre l’obiettivo CP-SAT resta il target completo. Gli altri criteri non diventano obiettivi. Il risolutore deve comunque accettare l’intera settimana con status FEASIBLE/OPTIMAL. Non si dichiara ottimalità per una risposta FEASIBLE.

Un worker, seme originale uint32 nel JSON, seme CP-SAT modulo 2147483648. Budget deterministico 0,1 con suggerimento completo, 3 senza suggerimento; nessun limite di ricerca legato all’orologio. Senza suggerimento resta il medesimo modello completo. UNKNOWN non dimostra impossibilità. Nessuna decomposizione della settimana.

Classificazione offline: node generatore-py/strumenti/esporta-classificazione.js. Legge soltanto 2F e le funzioni di classificazione esistenti e scrive dati/classificazione.json, legato allo SHA della fotografia. In generazione si leggono soltanto fotografia e classificazione locale, non il giudice. Python calcola gruppo proteico, pronto/minuti e modello. L’adattatore usa la funzione pura datiProfilo per i target richiesti, poi passa il JSON Python senza completamenti.

Da generatore-py: .venv/bin/python -B -m pytest -p no:cacheprovider. Dal backend: node --test generatore-py/tests/adattatore.test.cjs. Dopo il banco: QUADRIO_RISULTATI=<risultati.json> node --test generatore-py/tests/metadati108.test.cjs.

Banco: npm run banco -- --adattatore python --semi 101,202,303 --catalogo banco/catalogo/2026-11-03-2F.json.

Rete bloccata all’avvio; ambiente del figlio PATH e TZ=Europe/Rome. tempo_ms include caricamento/hash, costruzione, suggerimento, unica risoluzione, formato e ricontrolli; esclude import delle librerie, avvio processo e giudice Node.
