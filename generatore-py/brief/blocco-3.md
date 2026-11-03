BLOCCO 3 — il banco promuove tutti i profili

Prima azione: salva questo brief, parola per parola, in generatore-py/brief/blocco-3.md. Branch: generatore-python, dal commit a8611e4. Cancella la cartella non tracciata banco/risultati/2026-11-03-1447 (doppione della revisione).

REGOLE: R1-R4 come nel blocco 2, con UNA eccezione autorizzata e limitata alla PARTE 1 qui sotto. Dopo il commit della PARTE 1, banco/criteri.js e banco/soglie.json tornano intoccabili. Nessun SQL, si lavora sulla fotografia 2F. I 12 file ricette-cook restano fuori dai commit.

========================================
PARTE 1 — TRE CRITERI NUOVI NEL BANCO (decisi in chat il 3 novembre 2026)
========================================
Aggiungi a banco/criteri.js e banco/soglie.json tre criteri RIGIDI. Fonte di ciascuno: "decisione di progetto, 3 novembre 2026". I 14 criteri esistenti non si toccano: né valori, né codice, né ordine.

15. amido_unico
- Si valuta su pranzo e cena; colazione e spuntini sono esclusi.
- Portata amidacea = ruoli_coperti contiene base_amidacea, oppure contiene un ingrediente del gruppo pane.
- In ogni pranzo e cena al massimo UNA portata amidacea. Il pane si aggiunge quindi solo dove non c'è già un altro amido: mai accanto a primi, piatti unici, polenta o patate.
- In più, solo a cena (decisione di ottobre 2026: "l'amido si alterna fra pane e patate"): se la portata amidacea ha slot contorno o è il pane, il suo amido deve essere pane o patate. Niente riso, couscous, farro, orzo o polenta scondita accanto al secondo.
- Scrivi in soglie.json l'elenco esatto dei gruppi trattati come "patate" e "pane".

16. olio_minimo
- Vale per ogni portata la cui ricetta contiene olio (gruppo olio).
- Grammi d'olio serviti ≥ minimo fra 5 g e l'olio proporzionale (grammi olio ricetta × fattore).
- Il fattore è grammi serviti / grammi ricetta di un ingrediente non olio. Se gli ingredienti non olio danno fattori diversi è un errore esplicito, non una violazione.
- I tetti di 15 g a pasto e 37 g al giorno restano invariati.

17. ingrediente_giornaliero
- In ogni giorno, ogni food_id compare in al massimo 2 portate (colazione e spuntini compresi; un avanzo conta come portata).
- Esclusi solo: il gruppo olio, il gruppo pane, e i food_id di sale, aglio, limone, spezie ed erbe aromatiche.
- Questi food_id li ricavi dalla fotografia 2F e li scrivi in un elenco esplicito in soglie.json. Nessun'altra esclusione.

Poi:
- test sintetici in banco/test per ciascun criterio, con un caso che passa e uno che viola;
- RIVALUTA senza rigenerare i piani archiviati di vecchio 2F (banco/risultati/2026-11-03-0120) e Python blocco 2 (banco/risultati/2026-11-03-1428). Metti i risultati in una nuova cartella. I conteggi dei 14 criteri originali devono restare IDENTICI agli archivi; se cambiano, FERMATI;
- commit "Banco 3: tre criteri nuovi" PRIMA di qualunque modifica al generatore.

========================================
PARTE 2 — IL GENERATORE
========================================
Vincoli rigidi da aggiungere al modello CP-SAT, con le regole esattamente come le valuta il banco:
- ripetizioni: primi, secondi e piatti unici mai ripetuti nella settimana, salvo avanzi dichiarati; colazioni in rotazione ammesse; spuntini al massimo 3 volte per ricetta;
- quote proteiche settimanali: conteggio per pasto come in criteri.js, valori di soglie.json, gruppi esclusi dalla dieta a 0;
- i tre criteri nuovi della PARTE 1. L'olio minimo diventa il limite inferiore della variabile olio.
Tutti i vincoli del blocco 2 restano.

Preferenze nella funzione obiettivo. Non sono vincoli. Priorità dalla più alta alla più bassa; scegli tu i pesi numerici rispettando quest'ordine e dichiarali in regole.py:
1. non graditi preferibili: evitarli;
2. obiettivo proteico (protein_g_min): avvicinarsi;
3. fibra: avvicinarsi a max(25 g, kcal × 0,014);
4. quote proteiche: dentro min-max, avvicinarsi alla frequenza consigliata CREA (genera.js / QUOTE; se il valore consigliato non esiste nel codice, FERMATI e chiedi);
5. modelli di pasto: il pasto completo è raro, quindi va penalizzato; penalizzato anche lo stesso modello allo stesso pasto in due giorni consecutivi. Il tempo resta solo un tetto;
6. health_score più alto;
7. calorie vicine al fabbisogno, più i piccoli pesi casuali dal seme.

========================================
FATTO QUANDO (blocco 3)
========================================
H1. PARTE 1 committata prima del generatore; rivalutazione degli archivi con i 14 criteri originali identici.
H2. 108 generazioni Python sulla 2F: zero errori; ogni esito è "piano", oppure "impossibile" con INFEASIBLE e ricerca_esaurita=true.
H3. Ognuno dei 36 profili PASSA con tutti e tre i semi su tutti i 17 criteri rigidi, oppure è IMPOSSIBILE DICHIARATO. Zero profili FALLISCE.
H4. P30 (pesce non gradito) e P31 (legumi non graditi): zero piatti non graditi nei piani. Oppure, per ogni seme che li contiene, la prova che senza di essi non c'è piano: stesso profilo con il non gradito trasformato in esclusione assoluta → INFEASIBLE.
H5. Restano veri G3, G4 e G5 del blocco 2: riproducibilità e semi uint32, tempo massimo ≤ 10 s, indipendenza dal giudice, metadati uguali al banco su tutti i 108 piani.
H6. Se più di 6 profili su 36 risultano impossibili, FERMATI prima del commit finale e riportami quali e con quale seme.

========================================
ESECUZIONE E RESOCONTO
========================================
1. Test: pytest da generatore-py con il suo .venv, node --test per adattatore, metadati e banco/test.
2. Commit del codice.
3. npm run banco -- --adattatore python --semi 101,202,303 --catalogo banco/catalogo/2026-11-03-2F.json
4. Controllo a mano su un giorno di P19 (pescetariano + senza glutine, 1800 kcal): amido per pasto, olio di ogni portata contro il minimo, food_id ripetuti, kcal ricalcolate.
5. Commit di risultati e resoconto.

Resoconto in italiano semplice, in generatore-py/resoconti/blocco-3.md e in chat:
- PARTE 1: definizioni implementate, elenchi di gruppi e food_id esclusi, esito della rivalutazione;
- file creati o modificati, una riga ciascuno;
- H1-H6: per ognuno VERO/FALSO con la prova;
- tabella dei profili con violazioni sui 17 criteri: vecchio 2F rivalutato, Python blocco 2 rivalutato, Python blocco 3;
- impossibili: profilo, seme, stato;
- tempi minimo/mediana/massimo;
- misure delle preferenze: giorni con obiettivo proteico raggiunto, giorni con fibra sotto il pavimento, distribuzione dei modelli di pasto, portate con olio ridotto, quante volte un ingrediente è esattamente al tetto e di quale gruppo (serve per la lista dei piatti da scrivere);
- il controllo a mano di P19;
- il contenuto di DA-FARE.md;
- ogni scelta o interpretazione.
Scrivi "FINE BLOCCO 3" e FERMATI.