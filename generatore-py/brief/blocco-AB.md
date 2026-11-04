BLOCCO A-B — regole complete, dati, tutte le variabili dell'app e misura esatta dei piatti mancanti

Prima azione: salva questo brief, parola per parola, in generatore-py/brief/blocco-AB.md. Branch: generatore-python, dal commit d0abb5f.

OBIETTIVO DI PRODOTTO (decisione di Matteo, 4 novembre 2026)
Il generatore deve essere il più completo, il più sano e il più vario possibile, adatto alla persona, senza imporre regole di stile a scapito della persona, e coprire TUTTE le combinazioni di risposte possibili nell'app. Ogni regola ha un livello:
- Livello 1, mai derogabile: allergie, intolleranze, dieta, scelte dichiarate dall'utente (tempi, pranzo fuori, giorni di cucina, attrezzi), sicurezza degli avanzi (massimo 2 giorni), perimetro Italia.
- Livello 2, obbligatorio, con fonte ufficiale: regole di salute.
- Livello 3, scelte di prodotto: rispettate sempre quando possibile. Si allentano una alla volta, nell'ordine stabilito sotto, SOLO quando il risolutore dimostra (INFEASIBLE con insieme minimo) che altrimenti non esiste un piano. Ogni allentamento va in "concessioni" del formato v1, con una frase in italiano.

REGOLE DI LAVORO
R1: banco e regole non si cambiano per far passare qualcosa. Questo brief AUTORIZZA le modifiche al banco della PARTE 2; dopo il loro commit criteri e soglie tornano intoccabili.
R2: i problemi nuovi vanno in DA-FARE.md.
R3: commit a fine di ogni parte.
R4: FERMATI e chiedi SOLO se una fonte ufficiale non si trova o non coincide con i valori qui sotto, se due regole del brief si contraddicono, o se uno degli stop del brief lo richiede. Tutte le altre scelte tecniche le fai tu e le dichiari.
Scritture nel database consentite solo nella PARTE 1, con backup, una sola transazione e verifica indipendente come nella 2E. I 12 file ricette-cook restano fuori dai commit.

========================================
PARTE 0 — INVENTARIO E SPAZIO DELLE VARIABILI (sola lettura) → generatore-py/fase-A/
========================================
0.1 inventario.md
TUTTE le regole di:
- genera.js e dei moduli che usa (soglia del voto salute e gradini, occasione, tecnica nei feriali, famiglie di sapori, salse industriali, stagionalità, meal_outcomes, piatti bloccati, household_size, pasti_casa, avanzi);
- sostituisci.js;
- banco/soglie.json, criteri.js, README.md;
- i brief in generatore-py/brief/;
- generatore-py/quadrio_gen;
- CLAUDE.md.
Per ogni regola: descrizione, file e riga, presente o assente in genera.js/banco/Python, livello, fonte, decisione presa da questo brief. Le regole non nominate dal brief vanno al Livello 3 "solo misurata", elencate a parte.

0.2 spazio.md
TUTTE le variabili che l'utente può impostare, leggendo il codice vero dell'app (~/Progetti/nutriai-app, comprese la schermata "Cosa hai in cucina" e le domande sui tempi) e del backend (onboarding.js, validazione-profilo.js, fabbisogno.js, server.js):
- diete (indica se esiste "vegano");
- allergie e intolleranze;
- non graditi;
- obiettivi, attività e allenamenti;
- sesso, età, peso, altezza;
- tempi per ogni pasto;
- pranzo fuori;
- giorni di cucina;
- persone in casa;
- elenco esatto degli attrezzi;
- ogni altra domanda.
Per ognuna: valori possibili, file e riga, e come la usano oggi genera.js e il Python.
Calcola con fabbisogno.js il fabbisogno minimo e massimo possibile dentro i limiti approvati (età 18-100, peso 40-220 kg, altezza 140-210 cm), con gli input che li producono.

0.3 catalogo.md
Difetti del perimetro italiano, con l'elenco dei piatti:
- passi IT/EN fuori da 5-8 o in numero diverso, passi generici;
- ingrediente del titolo assente;
- prep_min implausibile;
- campi mancanti;
- piatti non di casa italiana nel perimetro (es. "Tofu in padella con zucchine");
- piatti base usati come portata ("Pasta integrale" in bianco, "Farinata di ceci" come proteina);
- sale nei passi ma non negli ingredienti;
- più i problemi già in DA-FARE.md.
Commit "Blocco A-B parte 0: inventario e spazio delle variabili".

========================================
PARTE 1 — DATI NEL DATABASE (scrittura autorizzata)
========================================
1.1 Micronutrienti
Calcio (mg), ferro (mg), zinco (mg), folati (µg DFE), vitamina B12 (µg), iodio (µg), vitamina D (µg), EPA+DHA (mg), più gli zuccheri liberi.
- Fonti, in ordine: USDA SR Legacy / FoodData Central per gli id USDA e per gli alimenti collegabili con certezza; Banca dati CREA per gli alimenti italiani. Mai valori inventati.
- Colonne nuove in foods con unità nel nome (es. calcium_mg_100g), con fonte e codice di origine di ogni valore. Convenzione <campo>_stimato=true quando il valore viene da un alimento simile.
- Zuccheri liberi dai gruppi: zucchero, miele, sciroppi, marmellata, succhi e bevande dolci al 100% dei loro zuccheri; frutta intera, latte e yogurt bianco a 0. Dichiara come tratti dolci e prodotti composti.
- Un valore non trovato resta NULL, mai 0: per il generatore è "non verificabile".
- STOP: se la copertura sugli alimenti del perimetro italiano è sotto il 90% per calcio, ferro, zinco o folati, FERMATI e riportami cosa manca.

1.2 Attrezzi dei piatti
- Colonna dishes.attrezzi (elenco), con gli STESSI valori dell'elenco della schermata "Cosa hai in cucina" trovato in 0.2.
- Ricavala in automatico per ogni piatto dai passi IT/EN (forno, padella/piano cottura, friggitrice ad aria, frullatore, microonde, griglia, ecc.).
- Segna attrezzi_stimato=true e produci in fase-A/attrezzi-da-controllare.md l'elenco dei casi dubbi (passi generici, nessun attrezzo riconosciuto).

1.3 Freddo e veloce (decisione del 29 ottobre 2026)
- Colonna dishes.freddo (booleano): vero se il piatto si assembla senza cottura al momento del pasto (gli ingredienti già cotti e conservati, come i legumi in scatola o il tonno, sono ammessi) e richiede al massimo 10 minuti.
- Ricavala dai passi e dagli ingredienti, con freddo_stimato=true e l'elenco dei casi dubbi.

1.4 Componenti della colazione componibile (decisione del 30 ottobre 2026)
- Individua gli alimenti di foods che servono da componenti: latte e alternative (anche vegetali fortificate e delattosato), yogurt e alternative, basi secche ammesse (cereali e fiocchi d'avena, fette biscottate, biscotti secchi, gallette di riso), frutta fresca. Marmellata e miele sono accessori con tetto.
- Elencali in fase-A/colazione.md, per dieta e allergene. Senza scritture, salvo il campo booleano foods.componente_colazione.

Procedura 2E per tutte le scritture: backup in banco/backup/, una transazione via db.js, verifica riga per riga. Poi nuova fotografia: node banco/fotografa-catalogo.js --etichetta 2G.
Commit "Blocco A-B parte 1: dati e fotografia 2G".

========================================
PARTE 2 — REGOLE DECISE NEL BANCO (modifica autorizzata)
========================================
In banco/soglie.json e banco/criteri.js ogni criterio prende il campo "livello" (1/2/3) e la sua fonte. Verifica tu ogni numero sulla fonte; se non coincide, FERMATI.

LIVELLO 1
Invariati: scelte_utente, solo_italia, tempo, trasportabili, avanzi entro 2 giorni.
Nuovo: attrezzi. Un piatto è ammesso solo se i suoi attrezzi sono tutti fra quelli dell'utente. Il controllo, oggi disattivato, diventa attivo.

LIVELLO 2, con i valori esistenti invariati
- calorie giornaliere ±10%;
- proteine minime 0,9 g/kg (LARN);
- porzioni (tetti CREA/SINU);
- olio 15 g a pasto e 37 g al giorno;
- sale (OMS);
- saturi;
- quote proteiche (CREA 2018).

LIVELLO 2, nuovi
- pane: il tetto giornaliero segue il CREA 2018, tabella pp. 130-132, porzione 50 g, colonna più vicina alle kcal (sotto 1750 → 125 g, da 1750 a 2250 → 175 g, sopra 2250 → 225 g). Sostituisce i 150 g fissi.
- frutta_verdura: frutta fresca più verdura almeno 400 g al giorno, patate escluse (OMS, fact sheet "Healthy diet").
- zuccheri_liberi: media settimanale sotto il 10% dell'energia, nessun giorno sopra il 12% (OMS). Sotto il 5% è una preferenza.
- fibra: media settimanale almeno 25 g al giorno (EFSA 2017, AI adulti).
- carni_trasformate: al massimo 1 pasto a settimana con carne_processata (CREA 2018, "consumo occasionale").
- voto_salute: nessun piatto con health_score sotto 6 (CLAUDE.md).
- piatti_occasionali: occasione='occasionale' fuori dalla rotazione quotidiana.
- micronutrienti obbligatori. Media settimanale almeno l'AR dell'EFSA (Dietary Reference Values for nutrients, Summary report, 2017, tabelle 4, 6, 8, 10), per sesso ed età del profilo:
  - calcio: AR 860 mg (18-24 anni) o 750 mg (dai 25);
  - ferro: AR 6 mg (uomini; donne in menopausa, da considerare tali dai 50 anni) o 7 mg (donne in età fertile);
  - zinco: AR per livello di fitati 600 mg/die per onnivori e pescetariani, 900 mg/die per vegetariani e vegani. Uomini 9,3 / 11,0 mg; donne 7,6 / 8,9 mg;
  - folati: AR 250 µg DFE.
  Le PRI della stessa fonte sono una preferenza: calcio 1000/950 mg, ferro 11 mg uomini e menopausa, 16 mg donne fertili, zinco secondo tabella, folati 330 µg.
  STOP: se le regole sui micronutrienti rendono impossibili più di 3 profili del banco, FERMATI prima di proseguire e riportami quali nutrienti mancano e a chi.
- micronutrienti con AI (solo obiettivo e avviso, MAI vincolo): B12 4 µg, iodio 150 µg, vitamina D 15 µg, EPA+DHA 250 mg (EFSA 2017). Sotto l'AI il piano registra un avviso in italiano, con la ragione dalla fonte:
  - vitamina D: la produce la pelle con il sole;
  - iodio: dipende dal sale iodato;
  - B12 per i vegani: serve integrazione.
  Valore NULL: "non verificabile", registrato, non boccia e non vale zero.

LIVELLO 3, con ordine di allentamento (si allenta il primo; se non basta, anche il secondo, e così via)
1. calorie, media settimanale: ±3% → ±5%;
2. varieta_settimanale: 2 → 3 preparazioni;
3. spuntini: 2 → 3 al giorno, solo sopra 2800 kcal;
4. amido_unico: il pane è ammesso accanto a un primo o a un piatto unico;
5. olio_minimo: 5 g → 3 g;
6. pasto completo: massimo 2 → 3 a settimana;
7. ingrediente_giornaliero: 2 → 3 portate.
Livello 3 senza allentamento: varieta_giornaliera, ripetizioni dei principali, modelli, pane a colazione vietato, tecnica semplice nei feriali (regola di genera.js da ripristinare).
Il banco accetta un allentamento solo se il piano lo dichiara e il risolutore ha dimostrato che senza di esso il problema è INFEASIBLE. Il banco lo ricontrolla.

MODELLI DI PASTO
- Nuovo modello freddo_veloce per pranzo e cena: una portata principale con dishes.freddo=true che porta proteina, più amido (anche pane) e verdura, nella stessa portata o in contorni anch'essi freddi; tempo del pasto al massimo 10 minuti.
- Colazione componibile: la colazione può essere un piatto del catalogo OPPURE la composizione latte o yogurt (o alternative ammesse) + una base secca ammessa + frutta, con porzioni nei tetti CREA/SINU. Il pane a colazione resta vietato.

PROFILI
Aggiungi banco/profili-estremi.json, senza toccare profili.json, generato da 0.2 per coprire:
- il fabbisogno minimo e massimo possibile, più 1200, 4000 e 5000 kcal;
- ogni dieta (vegano compreso, se esiste);
- ogni allergia e intolleranza dell'app, da sola e nelle combinazioni più strette;
- ogni tempo minimo per pasto;
- pranzo fuori con il minimo dei giorni di cucina;
- solo piano cottura, solo microonde e nessun attrezzo, se l'app lo permette;
- donne in età fertile, uomini, 18 e 100 anni;
- non graditi su interi gruppi.
Almeno 30 profili, ognuno con la motivazione.
Rivaluta senza rigenerare l'archivio Python 2026-11-04-1744 e riporta cosa cambia criterio per criterio.
Commit "Blocco A-B parte 2: banco a livelli e profili estremi".

========================================
PARTE 3 — GENERATORE
========================================
- Tutti i criteri della PARTE 2 come vincoli, con il loro livello. I Livello 3 attivabili da interruttori.
- Colazione componibile e modello freddo_veloce, come definiti sopra.
- Scala di allentamento: risolvi con tutti i Livello 3 attivi; se INFEASIBLE, allenta il primo della lista e riprova, e così via. Con tutto il Livello 3 allentato e ancora INFEASIBLE, risposta "impossibile" con spiegazione minima, come nel blocco 4. Ogni allentamento va in concessioni, con frase in italiano. Ogni avviso sui micronutrienti con AI va nel piano, con frase in italiano.
- Preferenze nell'obiettivo, dalla più forte:
  1. non graditi;
  2. obiettivo proteico;
  3. PRI dei micronutrienti obbligatori, poi AI degli altri;
  4. fibra e zuccheri liberi sotto il 5%;
  5. frequenze consigliate CREA (per gli onnivori, la carne bianca vicina alla consigliata);
  6. cereali integrali almeno metà delle porzioni di cereali;
  7. stagionalità degli ingredienti per il mese di inizio settimana (corpus esistente, zona centro come predefinita);
  8. alternanza dei modelli, compreso freddo_veloce quando il tempo è breve;
  9. health_score;
  10. calorie vicine al 100%;
  11. pesi casuali dal seme.
- Ogni domanda dell'onboarding trovata in 0.2 che il generatore non usa: o la usi, o scrivi in DA-FARE.md perché non serve al generatore (es. solo per la spesa).
- Varietà fra rigenerazioni: il seme deve cambiare davvero il menu, compreso il punto di partenza (togli il seme tecnico 0). Test: per ogni profilo, i semi 101, 202 e 303 danno almeno il 50% di principali diversi.
- Varietà fra settimane: campo facoltativo in ingresso "principali_recenti" (dish_id della settimana precedente), da evitare come preferenza forte. Test dedicato.
- Tempi: la prima settimana ha un budget fino a 20 secondi. Usalo per cercare meglio e per togliere le scorciatoie che non servono più; semplifica il codice dove puoi. Risposta impossibile, spiegazione compresa, entro 25 secondi.
Commit del codice, poi le esecuzioni del banco su 2G con profili.json e con profili-estremi.json, semi 101, 202, 303.

========================================
PARTE 4 — MISURA ESATTA DEI PIATTI MANCANTI → generatore-py/fase-A/piatti-mancanti.md
========================================
Usa le regole finali e la fotografia 2G.

4.1 Le combinazioni da coprire
Costruisci un insieme di combinazioni che copra:
- tutte le coppie di valori di TUTTE le variabili di 0.2;
- tutte le terne fra dieta, allergie e intolleranze, tempo di cena e attrezzi;
- gli estremi.

4.2 Conteggio e obiettivi minimi
Per ognuna conta i piatti e i componenti distinti ammessi per casella, con tutti i filtri di Livello 1 e 2 (attrezzi compresi). Obiettivi minimi per combinazione:
- piatti principali proteici (pranzo + cena) 28, cioè due settimane senza ripetizioni, distribuiti in modo che le quote CREA siano coperibili due volte;
- per ogni tempo di cena, 28 principali entro quel tempo;
- piatti freddo_veloce 10;
- piatti trasportabili 10 per chi pranza fuori;
- contorni di verdura 14;
- amidi a parte 6;
- colazioni: componenti sufficienti per 8 colazioni diverse, oppure 8 piatti;
- spuntini 8.
Più: la combinazione deve poter raggiungere, con piani reali, l'AR dei micronutrienti obbligatori per sesso ed età. Verificalo facendo girare il generatore su un campione che comprenda tutte le combinazioni più strette.
Per ogni combinazione sotto obiettivo: quanti piatti mancano e di che tipo (casella, gruppo proteico, nutrienti da coprire, vincoli da rispettare: dieta, allergeni, tempo, attrezzi, trasportabile, freddo).

4.3 Il piano di scrittura minimo
Unisci i fabbisogni: un piatto copre tutte le combinazioni che lo ammettono. Calcola il numero minimo di piatti nuovi con un modello di copertura (anche CP-SAT) e riporta:
- il totale;
- il numero per tipo, con le caratteristiche precise che ogni piatto deve avere;
- quante combinazioni restano impossibili per natura anche con piatti nuovi, e perché.
Aggiungi i piatti esistenti da correggere (da 0.3), con il loro numero.

4.4 Verifica di controllo
Aggiungi al catalogo, solo in memoria e non nel database, piatti fittizi con esattamente le caratteristiche del piano e valori nutrizionali plausibili presi da piatti reali simili. Rifai girare il banco con profili ed estremi e riporta se tutto passa. È la prova che il numero basta.

========================================
FATTO QUANDO
========================================
K1. Parte 0 completa: ogni regola ha livello e decisione, ogni variabile dell'app è elencata.
K2. Micronutrienti, attrezzi, freddo e componenti della colazione nel database, con fonte o stima dichiarata; copertura ≥ 90% sui nutrienti obbligatori; 2G creata.
K3. Banco a livelli committato prima del generatore; almeno 30 profili estremi.
K4. Banco su 2G: zero errori e zero FALLISCE su profili.json e su profili-estremi.json. Un impossibile è ammesso solo con tutto il Livello 3 allentato e insieme minimo dimostrato; elenca ognuno con il motivo.
K5. Varietà fra semi (≥ 50% di principali diversi) e fra settimane verificate da test. Prima settimana ≤ 20 s al 95° percentile e ≤ 25 s al massimo. Riproducibilità, indipendenza dal giudice e metadati come nei blocchi precedenti.
K6. piatti-mancanti.md con il numero minimo esatto per tipo e la verifica di controllo superata.

RESOCONTO (italiano semplice, in generatore-py/resoconti/blocco-AB.md e in chat)
- cosa è stato fatto in ogni parte;
- K1-K6 VERO/FALSO con prova;
- tabella dei criteri per i 36 profili e per gli estremi;
- concessioni e avvisi usati (quali profili, quale regola);
- tempi;
- il numero di piatti da scrivere per tipo, più quelli da correggere;
- file creati o modificati;
- DA-FARE.md;
- scelte e interpretazioni.
Scrivi "FINE BLOCCO A-B" e FERMATI.