# Quadrio — resoconto PARTE 2A

Banco costruito sul branch banco-di-prova. Nessun file preesistente modificato salvo l’aggiunta dello script banco in package.json; i 12 file locali non tracciati preesistenti restano fuori dal commit. Nessuna scrittura nel database.

## File per file

Repository: `/Users/matte/Progetti/nutriai-backend`. I percorsi seguenti sono relativi a questa cartella.

| File | Contenuto |
|---|---|
| banco/fotografa-catalogo.js | Fotografia completa con SQL diretto via db.js, pagine da 500, ordinamento univoco e conteggi verificati in una sola fotografia consistente. |
| banco/sola-lettura.cjs | Apre esplicitamente una transazione REPEATABLE READ READ ONLY prima della SELECT di db.js; il file db.js resta intatto. |
| banco/catalogo/2026-11-02.json | Fotografia congelata di otto tabelle, schema e dati completi, versione catalogo, data e hash delle fonti. |
| banco/client-memoria.js | Profilo sintetico e catalogo locale; tabelle, colonne, metodi e RPC sconosciuti danno errore. Storico, piani e blocchi sempre vuoti. |
| banco/catalogo.js | Classificazione ingredienti riusata da gruppi-porzioni.js, ruoli dei modelli, grammi e nutrienti ricostruiti; gruppi proteici con la funzione originale. |
| banco/adattatori/vecchio.js | Genera in un processo senza credenziali d’ambiente e con rete bloccata. Sempre salva:false, dettagli:true, seme esplicito, tempoMassimoMs:Infinity, passi invariati. Traduce i due gradini 5 in etichette distinte. |
| banco/formato-piano.md | Contratto comune indipendente dal generatore, utilizzabile dal futuro adattatore Python. |
| banco/profili.json | Tutti e 36 i profili richiesti, campi espliciti e vincoli tradotti nei codici reali. |
| banco/soglie.json | Tutte le soglie rigide e registrate, valori, fonti e tipo, più le convenzioni esplicite. Nessun aggiustamento per promuovere i profili. |
| banco/criteri.js | Valutazione dei 14 criteri rigidi, misure registrate, controllo del formato e verifica che TETTO e QUOTE non siano cambiati silenziosamente. |
| banco/esegui.js | Comando con selezione adattatore/profili/semi/catalogo, avanzamento e risultati completi; il profilo passa soltanto con tutti e tre i semi fissi. |
| banco/util.js | Date e cartelle in Europe/Rome, lettura JSON e impronte SHA-256. |
| banco/test/banco.test.js | 19 verifiche sintetiche: criteri, medie, limiti, client rigoroso, rete vietata, ricerca esaurita e classificazione proteica. Non genera altri profili. |
| banco/decisioni-progetto.txt | Testo integrale della richiesta PARTE 2, fonte delle decisioni di progetto del 2 novembre 2026. |
| banco/README.md | Istruzioni, convenzioni, limiti e fermata esplicita prima di eseguire i 33 profili rimanenti. |
| package.json | Unica modifica a un file preesistente: aggiunto lo script npm banco. |
| banco/risultati/2026-11-02-1909/risultati.json | Piani comuni completi, grammi, nutrienti, violazioni, soglie, dati originali del generatore, log e provenienza. |
| banco/risultati/2026-11-02-1909/riassunto.md | Tabella profili × criteri, esiti per seme e ogni violazione con giorno/pasto/valore/limite. |
| banco/risultati/2026-11-02-1909/controllo-manuale.md | Ricalcolo indipendente, ingrediente per ingrediente, di P04/seme 101/giorno 3. |
| banco/risultati/2026-11-02-1909/verifiche.json | Esito dei controlli: ripetibilità delle nove risposte, confronto dei gruppi proteici con la fonte e assenza di accessi al database durante la generazione. |
| banco/risultati/2026-11-02-1909/resoconto-parte2a.md | Questo resoconto conclusivo. |

## Fotografia del catalogo

| Tabella | Righe |
|---|---:|
| foods | 580 |
| dishes | 2181 |
| categorie | 17 |
| alias_categoria | 95 |
| dish_ingredients | 8909 |
| tag_nutrizionali | 88 |
| categorie_alimenti | 440 |
| quadrio_internal.catalogo_versione | 1 |

SHA-256 della fotografia: `482ba68eea06cd49612662540bb3fc4efa15adafb1a774d3f76c7595a1ba0a13`.
Il pooler non applicava l’impostazione iniziale PGOPTIONS della connessione. Il banco verifica transaction_read_only=on dopo avere aperto una transazione esplicita di sola lettura. Acquisizione effettuata con SELECT; nessun dato utente scaricato.

## Risultati dei soli tre profili autorizzati

0 profili su 36 passano, 0 impossibili dichiarati, 3 falliscono. I restanti 33 non sono stati eseguiti. Tutte le nove combinazioni hanno prodotto un piano; nessun errore di esecuzione e nessuna risposta di impossibilità.

| Profilo | Seme 101 | Seme 202 | Seme 303 | Esito profilo |
|---|---|---|---|---|
| P04 | FALLISCE (70 violazioni) | FALLISCE (63 violazioni) | FALLISCE (68 violazioni) | FALLISCE |
| P19 | FALLISCE (47 violazioni) | FALLISCE (45 violazioni) | FALLISCE (55 violazioni) | FALLISCE |
| P24 | FALLISCE (63 violazioni) | FALLISCE (77 violazioni) | FALLISCE (84 violazioni) | FALLISCE |

Sono violazioni puntuali, non il numero di criteri diversi. Uno stesso criterio può fallire in più giorni o ingredienti.

In questi campioni passano scelte assolute/dieta/allergie, calorie giornaliere e medie, minimo proteico dal peso, sale, saturi e ripetizioni. Falliscono porzioni, olio, pane, tempi, perimetro Italia, quote e modelli. Il massimo di due spuntini è violato in almeno un seme di P04 e P19; P24 lo rispetta nei tre semi. Le misure non giudicanti sono riportate integralmente nel JSON.

Le nove combinazioni sono state ripetute per verificare la riproducibilità: 18 chiamate complessive, sempre e soltanto P04/P19/P24. Le nove risposte originali del generatore coincidono tra le due esecuzioni. Nessun altro profilo è stato generato. Il resoconto mostra le ultime nove risposte; la traduzione finale e i criteri sono stati verificati nuovamente sui dati salvati, senza nuove generazioni.

Verifiche del banco: 19/19 test sintetici superati. Per ogni piatto servito, il gruppo proteico dell’adattatore coincide con arricchisciPiattiDaCache del generatore originale.

## Controllo manuale

P04, seme 101, giorno 3. Ho rifatto il calcolo dalle quantità base e da portion_g, senza usare i grammi ricostruiti o le funzioni di somma del banco. La tabella completa di tutte le moltiplicazioni è in controllo-manuale.md.

| Grandezza | Ricalcolo indipendente | Confronto col banco e regola |
|---|---:|---|
| Calorie | 2399,899202586 kcal | Coincide; dentro 2160–2640 kcal |
| Olio | 42,090909091 g | Coincide; supera 37 g/giorno |
| Pane | 46,896551724 g | Coincide; sotto 150 g/giorno ma tutto a colazione, vietato |
| Sale | 1,010986732 g | Coincide; sotto 6 g/giorno |

Olio a pranzo 15,363636364 g e a cena 26,727272727 g: entrambi oltre 15 g/pasto. Il banco registra esattamente le quattro violazioni attese di olio/pane in quel giorno. Gli scarti delle somme indipendenti sono inferiori a 10⁻⁸, solo per rappresentazione numerica; nessuna soglia è stata allargata.

## Scelte e rappresentazione

- P29: cucina lunedì, mercoledì e venerdì, perché la richiesta non specifica quali tre giorni.
- Pranzo fuori: feriali fuori, weekend a casa, usando pasti_casa. Nessuna modifica alle kcal dichiarate.
- Attrezzi: conservati per tutti i profili; il vecchio generatore non li legge. Il controllo resta disattivato, anche per P24 senza forno, come richiesto.
- Sesso ed età sono conservati ma non letti dal generatore. Peso, altezza e forza servono a proteineTarget, riusata senza database. Frutta a guscio si traduce in frutta_guscio.
- Componenti pronti: elenco esplicito in soglie.json; zero minuti soltanto quando tutti gli ingredienti sono pronti e i passi non richiedono cottura. Nessuna parallelizzazione. Per gli avanzi non è inventato un tempo di riscaldamento: resta prep_min, salvo componente già pronto.
- Porzioni: massimo per ingrediente della singola portata, anche se condimento classificabile; pasta/riso 110 g nel piatto unico e 100 g negli altri contesti. Olio e pane sono inoltre sommati a livello di pasto/giorno.
- Ingredienti non classificabili: elencati con grammi, alimento, piatto, giorno e pasto; nessun tetto inventato. Non diventano un nuovo criterio rigido non autorizzato.
- Generici neutri: riconoscibili usando dishes.profilo=neutro. Un generico non neutro fallisce; tutti i generici presenti sono comunque registrati.
- Saturi settimanali: 9 × grammi totali / kcal totali, cioè quota dell’energia dell’intera settimana.
- Quote: una presenza per gruppo e pasto, su pranzo e cena, usando la classificazione originale della ricetta. Solo le esclusioni della dieta azzerano le quote; non si cancellano minimi perché il catalogo è povero.
- Modelli: derivati dalla struttura effettiva e dai ruoli, non soltanto dalle etichette di trasformazione restituite dal generatore. Una struttura non riconosciuta viene segnalata e bocciata.
- Impossibilità: non si scambia il limite dei passi con una prova di impossibilità. Serve esaurimento reale dei tentativi finali; diagnosi mancanti o ambigue non vengono promosse.
- Un profilo passa solo con 101, 202 e 303. Se si seleziona un sottoinsieme, un esito altrimenti positivo resta PARZIALE.

Il comando pronto per questa selezione è `npm run banco -- --profili P04,P19,P24`. L’esecuzione completa dei 36 profili resta in attesa del via libera successivo.

FINE PARTE 2A
