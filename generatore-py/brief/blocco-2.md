BLOCCO 2 — settimana intera con le regole intoccabili

Prima azione: salva questo brief, parola per parola, in generatore-py/brief/blocco-2.md. Branch: generatore-python, dal commit f541104.

REGOLE (invariate)
R1. Non modificare mai il banco o le regole per far passare qualcosa. Restano intoccabili: banco/soglie.json, banco/criteri.js, banco/profili.json, banco/formato-piano.md, le fotografie, genera.js e i file JS esistenti, i brief. Il tuo codice nuovo in generatore-py e banco/adattatori/python.js lo correggi liberamente finché il "fatto quando" passa. I test che verificano il "fatto quando" non si allentano mai; ogni modifica a un test va elencata nel resoconto con il motivo. Se il banco boccia qualcosa che secondo te è giusto, FERMATI e chiedi.
R2. Problemi nuovi in generatore-py/DA-FARE.md, non risolti al volo, a meno che blocchino questo blocco.
R3. Commit del codice prima dell'esecuzione finale, commit dei risultati alla fine.
R4. Nessuna decisione a metà lavoro: se serve una scelta che il brief non copre, FERMATI e chiedi.
Gli errori di comando, percorso o ambiente li risolvi da solo e li annoti. SQL: nessuno, il blocco lavora solo sulla fotografia 2F. I 12 file ricette-cook non tracciati restano fuori dai commit.

========================================
0. CHIUSURA DEL BLOCCO 1
========================================
- Seme: main.py deve accettare tutto l'intervallo del formato v1, da 0 a 4294967295. Al risolutore passi un seme derivato in modo deterministico (per esempio seme % 2147483648); nell'uscita resta il seme originale. Aggiungi un test con 2147483648 e 4294967295.
- Cancella la cartella non tracciata banco/risultati/2026-11-03-1319 (era il doppione della revisione).

========================================
1. COSA CAMBIA RISPETTO AL BLOCCO 1 (decisioni prese in chat)
========================================
A. Settimana intera. Un solo modello CP-SAT per i 7 giorni, perché sale, saturi e calorie hanno limiti sulla media settimanale: vanno messi come vincoli veri, non controllati dopo. Se il modello settimanale non sta nei 10 s, FERMATI e chiedi prima di spezzarlo.

B. Struttura dei pasti. Pranzo e cena possono essere SOLO i modelli definiti in modelli-pasto.js, con il piatto unico come da decisione 2C (portata principale con proteina e base amidacea; verdura nella portata o in un contorno facoltativo). Pasto completo al massimo 2 volte a settimana. Il pane è una componente che può affiancare pranzo e cena. Colazione: un piatto con meal_slot colazione, come nel blocco 1. Da 0 a 2 spuntini al giorno.
La scelta di QUALE modello usare in base a tempo, attività e giorno NON è questo blocco (blocco 3): qui il risolutore usa liberamente i modelli ammessi.

C. Aritmetica semplificata. Dentro il risolutore i coefficienti nutrizionali sono interi arrotondati (scegli una scala, per esempio millesimi, e dichiarala in regole.py). Togli l'aritmetica a cifre e riporti del blocco 1. Dopo la risoluzione, Python ricontrolla tutto in aritmetica esatta sui grammi reali del piano: calorie, proteine, sale, saturi, olio, pane, porzioni. Se l'arrotondamento può far sforare un limite, usa nei vincoli un piccolo margine di sicurezza dichiarato. Un piano che fallisce il ricontrollo esatto è un errore, mai una risposta.

D. Il servizio deve bastare a sé stesso. Gruppo di ogni ingrediente, gruppo proteico, minuti, componente_pronto e modello del pasto li calcola Python, perché ora tempi e tetti sono vincoli e online il banco non ci sarà. La classificazione resta quella esportata in dati/classificazione-<sha256>.json, rigenerata se serve con strumenti/esporta-classificazione.js. L'adattatore NON completa più nulla con funzioni del banco: passa l'uscita di Python così com'è. Un test confronta i campi calcolati da Python con quelli che il banco ricava (ricostruisci di banco/catalogo.js) su tutti i 108 piani.

========================================
2. REGOLE INTOCCABILI, COME VINCOLI DEL MODELLO
========================================
Ogni valore va in regole.py con la sua fonte. I numeri sono quelli già congelati nel banco (soglie.json e README): riportali, non reinterpretarli. Durante la generazione Python non li legge dal banco (F5 resta valido).
1. Scelte dell'utente: dieta, allergie e intolleranze espanse con categorie_alimenti esattamente come genera.js (righe ~749-851). Un piatto con anche un solo ingrediente escluso non entra nel modello. "Non gradito preferibile" NON esclude niente (blocco 3).
2. Solo Italia: paese italia, oppure paese generico (elenco genera.js:36) con profilo neutro, e mercato it.
3. Porzioni: ogni ingrediente servito sta sotto il tetto del suo gruppo, in ogni portata, senza moltiplicatori (pasta/riso 110 g nel piatto unico, 100 g negli altri modelli; gruppi e tetti 2C/2D). Restano i limiti provvisori 0,5-2 volte il peso base come recinto esterno: dentro, comandano i tetti. Segna in regole.py "minimo 0,5 provvisorio: manca la fonte" e aggiungilo a DA-FARE.md.
4. Olio come condimento adattabile per ricetta (decisione del 30 ottobre 2026): in ogni piatto i grammi d'olio sono una variabile fra 0 e la quantità proporzionale alla porzione, mai sopra. Tutti gli altri ingredienti restano proporzionali. Nell'uscita i grammi degli ingredienti sono quelli reali e porzione_g è la loro somma. Massimo 15 g per pasto e 37 g al giorno. Se pensi che questo contrasti con banco/formato-piano.md, FERMATI e chiedi.
5. Pane: massimo 150 g al giorno, mai a colazione.
6. Sale: media settimanale al massimo 5 g al giorno, nessun giorno sopra 6 g.
7. Saturi: media settimanale al massimo 10% dell'energia (9 × grammi totali / kcal totali), nessun giorno sopra 12%.
8. Calorie: ogni giorno entro ±10% del fabbisogno, media settimanale entro ±5%.
9. Proteine minime: ogni giorno almeno 0,9 g per kg (sopra BMI 30, il peso a BMI 25), come nel banco.
10. Tempo: minuti del pasto intero con la regola "pronti" del banco, e i limiti per pasto esattamente come in soglie.json (decisioni 2C comprese). Pranzo fuori (P28, P35) e giorni di cucina (P29, lun/mer/ven, avanzi con avanzo=true) come li interpreta già il banco. Se per un caso il banco non definisce una regola, FERMATI e chiedi.
11. Spuntini: da 0 a 2 al giorno.
Obiettivo: stare vicino al fabbisogno, più piccoli pesi casuali dal seme per variare fra semi. Nient'altro nell'obiettivo.
Si misurano soltanto, senza ottimizzarli: ripetizioni e quote proteiche (blocco 3), fibra, obiettivo proteico, non graditi.

========================================
3. FATTO QUANDO (blocco 2)
========================================
G1. 108 generazioni sulla fotografia 2F con --adattatore python: zero errori di esecuzione. Ogni esito è "piano", oppure "impossibile" con stato INFEASIBLE e ricerca_esaurita=true.
G2. In tutti i piani prodotti: zero violazioni di scelte_utente, solo_italia, porzioni, olio, pane, sale, saturi, tempo, calorie, proteine_minime, spuntini, modelli.
G3. Stesso seme → stesso JSON (escluso tempo_ms); semi diversi → piani diversi; semi accettati da 0 a 4294967295.
G4. Tempo di generazione massimo ≤ 10 s.
G5. F5 ancora vero; metadati calcolati da Python uguali a quelli del banco su tutti i 108 piani; l'adattatore non usa più funzioni del banco.
G6. Se più di 6 profili su 36 risultano impossibili, FERMATI prima del commit finale e riportami quali e con quale seme: lo decidiamo in chat. La spiegazione di quale regola blocca è il blocco 4: qui riporta solo lo stato del risolutore.

========================================
4. ESECUZIONE
========================================
1. Test: pytest da generatore-py con il suo .venv; node --test generatore-py/tests/adattatore.test.cjs dal backend.
2. Commit del codice (R3).
3. npm run banco -- --adattatore python --semi 101,202,303 --catalogo banco/catalogo/2026-11-03-2F.json
4. Controllo a mano:
   - un giorno di P20 (pescetariano + senza glutine): nessuna carne né glutine, olio per pasto, pane, minuti di ogni pasto, sale;
   - un giorno di P07 (3500 kcal): ogni ingrediente sotto il tetto del suo gruppo, kcal ricalcolate dai grammi.
5. Commit di risultati e resoconto.

RESOCONTO (in italiano semplice, in generatore-py/resoconti/blocco-2.md e in chat)
- punto 0: seme e cartella cancellata;
- file creati o modificati, uno per uno, con una riga ciascuno;
- G1-G6: per ognuno VERO/FALSO con la prova;
- tabella dei profili con violazioni per criterio, tutti i 14 criteri rigidi: vecchio 2F (banco/risultati/2026-11-03-0120), Python blocco 1, Python blocco 2;
- elenco degli impossibili (profilo, seme, stato);
- tempi minimo/mediana/massimo;
- i due controlli a mano;
- il contenuto di DA-FARE.md;
- ogni punto in cui hai dovuto scegliere o interpretare.
Scrivi "FINE BLOCCO 2" e FERMATI.