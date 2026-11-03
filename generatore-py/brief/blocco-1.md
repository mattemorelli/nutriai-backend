PARTE 3 — correzione "rape" + generatore Python, BLOCCO 1 (scheletro)

Prima azione: salva questo brief, parola per parola, in generatore-py/brief/blocco-1.md. Il revisore lo userà come riferimento.

Valgono tutte le regole delle parti precedenti, più queste quattro:
R1. Non modificare mai il banco o le regole per far passare qualcosa. Se un test non passa, FERMATI e chiedi.
R2. I problemi nuovi vanno in una lista (generatore-py/DA-FARE.md) e non si risolvono al volo, a meno che blocchino questo blocco.
R3. Un commit git a fine blocco.
R4. Nessuna decisione a metà lavoro: se serve sceglierne una che il brief non copre, FERMATI e chiedi.
SQL solo via db.js (regola 11). I 12 file ricette-cook non tracciati restano fuori dai commit.

========================================
PARTE A — CORREZIONE "RAPE" (scrittura DB approvata)
========================================
Fatti già verificati sulla fotografia 2E, da ricontrollare sul database prima di scrivere. Se anche uno solo non corrisponde, FERMATI:
- foods.rape_it: name_it "Rape", name_en "Turnip greens", sinonimi ["rape","cima di rapa","broccoletto"], valori identici a rapa_it (28 kcal, 0,9 g proteine, 1,8 g fibra: la radice).
- rape_it è usato solo da 3 piatti: Orzo con rape (b1a00001-0000-0000-0000-000000000016, passi "rape a cubetti"), Rape saltate (b3a00001-0000-0000-0000-000000000003), Rape e finocchi (b3a00001-0000-0000-0000-000000000012).
Decisione: rape_it è la radice. I nomi italiani sono corretti; sbagliati sono l'inglese e i sinonimi.

Scritture, e soltanto queste:
1. foods.rape_it: name_en → "Turnips"; sinonimi → ["rape","rapa"]. Valori nutrizionali invariati.
2. Se esiste una colonna di unità/pezzo e rape_it vale "mazzo" (vedi migrazione-unita-pezzo.js:77), allineala al valore di rapa_it. Se non esiste, non creare niente.
3. dishes.name_en: Orzo con rape → "Barley with turnips"; Rape e finocchi → "Turnips and fennel". Rape saltate resta "Pan-tossed Turnips". Nomi italiani, ingredienti, passi, paese e profilo invariati.
Procedura identica alla 2E: backup in banco/backup/catalogo-pre-3A.json, una sola transazione via db.js, verifica indipendente riga per riga. Poi nuova fotografia con node banco/fotografa-catalogo.js --etichetta 2F, senza sovrascrivere le precedenti.

Aggiungi a banco/da-fare.md, senza eseguirle:
- rape_it e rapa_it sono doppioni (stessi valori): da unire come in f4-gemelli.js.
- Rape saltate, Rape e finocchi, Orzo con rape hanno passi di 1-2 righe generiche: violano la regola 6 del CLAUDE.md, da riscrivere.
- Mancano le cime di rapa vere, cucina di casa italiana: alimento da aggiungere con valori CREA.
Commit sul branch banco-di-prova. Se la parte A è pulita, prosegui con la B senza fermarti.

========================================
PARTE B — BLOCCO 1: SCHELETRO PYTHON
========================================
Crea il branch generatore-python da banco-di-prova.

IL PIANO (scrivilo in generatore-py/PIANO.md così com'è)
Il generatore si riscrive in Python come servizio a parte; genera.js non si tocca. Blocchi:
0. Banco di prova in Node sul generatore attuale: FATTO (parti 2A-2E).
1. Scheletro Python: il servizio risponde e compone una giornata semplice che arriva alle calorie.
2. Settimana intera con le regole intoccabili: scelte dell'utente, tetti, porzioni da fonti.
3. Regole preferibili: varietà, modelli di pasto, abbinamenti.
4. Confronto col vecchio generatore sul banco, più la spiegazione di quale regola blocca quando un piano è impossibile.
5. Sostituzione dei piatti, collegamento a Node, messa online.
Ogni blocco ha un "fatto quando" verificabile sul banco, deciso in chat prima di iniziare. Quando è vero, il blocco è chiuso e non si riapre. I piatti mancanti si scrivono in parallelo, quando il banco li fa emergere.

FATTO QUANDO (blocco 1)
F1. Le 108 generazioni con --adattatore python sulla fotografia 2F terminano tutte con esito "piano", zero errori di esecuzione, formato accettato dal banco (versione 1 di banco/formato-piano.md).
F2. Criterio calorie: 0 profili con violazioni (ogni giorno entro ±10% del fabbisogno, media settimanale entro ±5%).
F3. Stesso seme → stesso JSON (escluso tempo_ms); semi diversi → piani diversi.
F4. Tempo di generazione massimo ≤ 10 s.
F5. Durante la generazione il codice Python non legge banco/soglie.json né banco/criteri.js (verificato da un test).
Tutti gli altri criteri del banco in questo blocco si misurano e basta. È previsto che falliscano: NON ottimizzarli e non aggiungere scorciatoie per farli passare.

TECNOLOGIA (decisione presa in chat)
Python 3 (verifica la versione sul Mac, serve ≥ 3.10) + OR-Tools CP-SAT, in un ambiente virtuale generatore-py/.venv messo in .gitignore. requirements.txt con versione di ortools fissata. Riproducibilità: seme = seme del banco, 1 worker, limite max_deterministic_time (non legato all'orologio).
CP-SAT si sceglie ora perché i blocchi 2 e 3 aggiungeranno vincoli allo stesso modello. Se l'installazione non riesce, FERMATI: niente risolutori alternativi senza chiedere.

STRUTTURA
generatore-py/
  README.md, PIANO.md, DA-FARE.md, requirements.txt, brief/blocco-1.md
  quadrio_gen/catalogo.py   legge la fotografia JSON e ne verifica lo SHA-256
  quadrio_gen/regole.py     ogni soglia con la sua fonte scritta accanto
  quadrio_gen/nutrienti.py  grammi serviti e nutrienti, stessa formula di formato-piano.md
  quadrio_gen/modello.py    modello CP-SAT
  quadrio_gen/formato.py    uscita nel formato v1
  quadrio_gen/main.py       legge JSON da stdin, scrive JSON su stdout
  tests/
banco/adattatori/python.js: lancia .venv/bin/python -m quadrio_gen.main con ambiente minimo (PATH e TZ=Europe/Rome, nessuna credenziale). Calcola kcal e protein_g_min con la stessa funzione pura usata da vecchio.js (datiProfilo di client-memoria) e li passa a Python insieme a profilo, seme e percorso della fotografia. main.py blocca la rete all'avvio (socket disattivato). tempo_ms lo misura Python, solo attorno alla generazione.

LA GIORNATA SEMPLICE
- Ogni giorno: colazione (1 piatto con meal_slot colazione), pranzo e cena (ciascuno un secondo + un contorno), da 0 a 2 spuntini.
- I 7 giorni si compongono uno per uno con la stessa logica. Nessuna regola di settimana: ripetizioni, quote e varietà sono blocchi 2-3.
- Porzione di ogni piatto: variabile intera in grammi. Nutrienti = grammi serviti × valore per 100 g / 100, con grammi serviti = grammi ricetta × porzione / somma grammi ricetta, esattamente come in formato-piano.md. Nessun nutriente arrotondato prima dei confronti, nessuno zero implicito.
- Limiti PROVVISORI della porzione: tra 0,5 e 2 volte il peso base della ricetta. In regole.py vanno marcati come "provvisorio, blocco 1: sostituito nel blocco 2 dai tetti da fonti".
- Vincolo: kcal del giorno entro ±10% del fabbisogno e media della settimana entro ±5%. Obiettivo: stare il più vicino possibile al fabbisogno, più piccoli pesi casuali generati dal seme (deterministici) per variare i piatti fra semi diversi.
- Se il risolutore risponde INFEASIBLE: esito "impossibile", ricerca_esaurita=true, e il motivo lo scrivi come lo restituisce il risolutore. Se scade il limite senza soluzione: ricerca_esaurita=false. La spiegazione del vincolo che blocca è il blocco 4: qui niente di più.
- In questo blocco NON si filtrano dieta, allergie, Italia, tetti e tempi: sono il blocco 2. Se ti sembra rischioso, scrivilo in DA-FARE.md, non implementarlo.

TEST (pytest per Python, node --test per l'adattatore)
- lettura della fotografia e verifica dell'hash;
- formula dei nutrienti: un piatto ricalcolato a mano coincide con nutrienti.py;
- uscita valida rispetto al formato v1;
- F3 (riproducibilità) e F5 (nessuna lettura di soglie.json/criteri.js in generazione);
- rete bloccata e nessuna variabile di credenziali nel processo Python.

ESECUZIONE
1. Commit del codice PRIMA dell'esecuzione finale, così codice_commit nei risultati è quello giusto.
2. Riferimento sullo stesso catalogo: npm run banco -- --adattatore vecchio --semi 101,202,303 --catalogo <fotografia 2F>
3. npm run banco -- --adattatore python --semi 101,202,303 --catalogo <fotografia 2F>
4. Controllo a mano: un piano di P07 (3500 kcal, il fabbisogno più alto). Dai grammi degli ingredienti ricalcola le kcal di un giorno e confrontale con il banco.
5. Commit dei risultati e del resoconto (R3).

COSA NON TOCCARE
genera.js e tutti i file JS del backend esistenti, banco/soglie.json, banco/criteri.js, banco/profili.json, banco/formato-piano.md, le fotografie esistenti. In banco aggiungi soltanto adattatori/python.js. Nessuna scrittura nel database nella parte B. Se il banco non riesce a leggere l'uscita Python, FERMATI e chiedi: il giudice non si cambia (R1).

RESOCONTO (in italiano semplice, in generatore-py/resoconti/blocco-1.md e in chat)
- parte A: righe prima/dopo e verifica;
- file creati, uno per uno, con una riga ciascuno;
- F1-F5: per ognuno VERO/FALSO con la prova;
- tabella dei profili con violazioni per criterio, vecchio 2F contro Python 2F, tutti i 14 criteri rigidi;
- tempi minimo/mediana/massimo;
- il controllo a mano di P07;
- il contenuto di DA-FARE.md;
- ogni punto in cui hai dovuto scegliere o interpretare.
Scrivi "FINE BLOCCO 1" e FERMATI.