# PARTE 2D — chiusura del blocco banco di prova

**0 profili promossi su 36**, 36 falliscono, 0 impossibili dichiarati. Eseguite tutte le 108 combinazioni profilo/seme, adattatore vecchio, semi 101/202/303, nuova fotografia 2D. **107 piani prodotti**, nessun errore di esecuzione. P07/202 si ferma al limite di passi, con ricerca_esaurita=false: non è dimostrato impossibile. In 2C il tentativo senza piano era P07/303.

## Modifiche al banco

Otto gruppi diventano rigidi dentro il criterio porzioni, per ingrediente nella singola portata, senza moltiplicatori. Non sono otto nuovi criteri separati: i criteri rigidi complessivi restano 14. Fonti complete e punto preciso in soglie.json, criteri.porzioni.fonti_gruppi_2d, ripresi dal documento proposte-tetti.md conservato senza modifiche.

| Gruppo | Tetto | Violazioni 2D | Profili coinvolti |
|---|---:|---:|---:|
| frutta_essiccata | 30 g | 165 | 36 |
| farina_legumi | 50 g | 27 | 18 |
| farine_cereali | 80 g | 25 | 13 |
| olive | 30 g | 24 | 13 |
| marmellata | 10 g | 101 | 31 |
| cioccolato | 10 g | 167 | 36 |
| miele | 5 g | 14 | 9 |
| zucchero | 5 g | 0 | 0 |

Farine a secco, olive di parte edibile. Cacao amaro in polvere resta senza gruppo e senza tetto, con motivazione in soglie.json: «decisione di progetto: usato come aroma in pochi grammi». Aromi/condimenti non classificati restano senza tetto; il sale continua a contribuire al nutriente sale.

Gallette di riso al sesamo, food_id 167557, ora fette_biscottate con massimo 30 g, ammesse a colazione. Nei piani tutte le sue 26 occorrenze hanno il nuovo gruppo e nessuna viola il criterio pane. Le varianti esplicite degli stessi alimenti nel catalogo sono comprese (datteri Medjool, olive verdi, mais bianco/riso glutinoso, zuccheri semolato/a velo/di canna); farine di altri cereali non sono state aggiunte.

31/31 test passati: soglie al valore esatto e appena sopra, ingredienti in portate distinte senza somma, gallette al sesamo a colazione, cacao senza limite, fonti originali e soglie precedenti invariati. Log completo: test.txt.

## Database: due righe, una transazione

Backup completo prima della scrittura in banco/backup/catalogo-pre-2D.json. Nomi esatti univoci e campo dishes.ruoli_coperti di tipo text[] verificati via db.js; entrambe le righe contenevano soltanto proteina_principale. Una UPDATE in una transazione esplicita, poi verifica indipendente riga per riga: **2/2 corrette**. SQL salvato in banco/backup/applica-catalogo-2D.sql; prova in banco/backup/verifica-catalogo-2D.json.

| dish_id | Nome | ruoli_coperti prima | Dopo |
|---|---|---|---|
| c3000001-0000-0000-0000-000000000006 | Taccole saltate | proteina_principale | [] |
| c3000001-0000-0000-0000-000000000013 | Germogli di soia saltati | proteina_principale | [] |

**Solo ruoli_coperti è cambiato.** Non ho aggiunto verdura né ricalcolato altri ruoli. Il campo distinto ruolo_primario è rimasto proteina_principale su entrambe le righe: incoerenza residua segnalata, fuori dalla rimozione puntuale richiesta. Ingredienti, tutti gli altri campi, tutti gli altri piatti e le altre tabelle del catalogo verificate invariati. La versione interna è salita automaticamente da 39 a 40 per il trigger di catalogo.

Nessun piano o utente scritto. Nessun file fuori banco modificato; fotografie, risultati, backup e proposte 2C restano intatti. I 12 file ricette-cook preesistenti non tracciati sono identici agli hash iniziali e restano esclusi dal commit.

## Profili con violazioni: 2C contro 2D

| Criterio rigido | 2C | 2D |
|---|---:|---:|
| scelte_utente | 0 | 0 |
| calorie | 0 | 0 |
| proteine_minime | 0 | 0 |
| porzioni | 36 | 36 |
| olio | 36 | 36 |
| pane | 34 | 31 |
| sale | 0 | 0 |
| saturi | 0 | 0 |
| tempo | 31 | 30 |
| ripetizioni | 4 | 3 |
| solo_italia | 35 | 35 |
| quote | 36 | 36 |
| spuntini | 26 | 25 |
| modelli | 34 | 35 |

Conteggi su 36, con almeno una violazione in un seme. Un tentativo senza piano resta non valutabile per i singoli criteri; zero violazioni non lo certifica. Le cinque misure registrate (fibra, obiettivo proteico, non graditi, diagnostica, attrezzi) non diventano criteri rigidi; controllo attrezzi ancora disattivato.

Il confronto include nuovi tetti, nuova classificazione delle gallette e piani diversi dopo le due correzioni del catalogo: non misura un singolo cambiamento isolato. Il generatore originale, i 36 profili, i semi, i modelli, i tempi e tutte le altre soglie sono invariati.

Pasti con modello null: 263 ({'pranzo': 255, 'cena': 8}). Alimenti senza gruppo distinti nei piani: 20. Tempi di generazione: minimo 0.173 s, mediana 0.796 s, massimo 8.295 s; incluso il tentativo senza piano.

## Altri contorni con ruolo proteico — solo segnalazioni

Esaminati tutti i 41 contorni residui con proteina_principale in ruoli_coperti, senza filtro di paese/mercato e senza usare categorie allergeniche per attribuire ruoli. I due analoghi diretti sono di soli germogli con aromi/olio: Germogli di soia saltati con zenzero e Kongnamul. Nessuno di questi piatti è stato modificato.

| dish_id | Nome | Ingredienti base | Valutazione | Motivazione |
|---|---|---|---|---|
| b78ef98b-d484-4637-9634-ec7373e4799c | Erbsen und Möhren (piselli e carote alla tedesca) | Piselli 150 g; Carota 100 g; Burro 10 g | Con piselli freschi: da distinguere | Piselli freschi con ortaggi/aromi: possibile contorno da rivedere, ma i piselli sono legumi e possono apportare proteine; non dichiaro errata l’etichetta senza una decisione. |
| a4000001-0000-0000-0000-000000000079 | Germogli di soia saltati con zenzero | Germogli di soia 150 g; Olio di oliva 10 g; Zenzero fresco 5 g | Solo germogli e condimenti | Analogo al caso corretto: il ruolo proteico è assegnato a un contorno di germogli, senza una portata proteica distinta. |
| b6000002-0000-0000-0000-000000000010 | Green bean casserole leggera (Ringraziamento) | Semi di soia germogliati 200 g; Funghi champignon 100 g; Latte parzialmente scremato 80 g | Caso misto, non solo verdure | Il nome dice fagiolini ma gli ingredienti sono semi di soia germogliati, funghi e latte: verificare ricetta ed etichetta; il latte impedisce di definirlo di sole verdure. |
| ab000001-0000-0000-0000-000000000003 | Kongnamul (germogli di soia conditi) | Germogli di soia 200 g; Aglio 5 g; Olio di sesamo 5 g | Solo germogli e condimenti | Analogo al caso corretto: il ruolo proteico è assegnato a un contorno di germogli, senza una portata proteica distinta. |
| 3c06a9c1-4612-468d-895c-c77037ceffe2 | Lattuga brasata ai piselli | Lattuga 300 g; Piselli 150 g; Scalogno 40 g; Olio di oliva 12 g | Con piselli freschi: da distinguere | Piselli freschi con ortaggi/aromi: possibile contorno da rivedere, ma i piselli sono legumi e possono apportare proteine; non dichiaro errata l’etichetta senza una decisione. |
| 9ba2ee59-4a8b-4a4e-acea-4b8288b767e5 | Menestra de verduras | Fagiolini 150 g; Carota 120 g; Piselli 120 g; Olio di oliva 15 g; Aglio 6 g | Con piselli freschi: da distinguere | Piselli freschi con ortaggi/aromi: possibile contorno da rivedere, ma i piselli sono legumi e possono apportare proteine; non dichiaro errata l’etichetta senza una decisione. |
| 75970136-a55f-4d8f-91f3-b43a54e0a61b | Mushy peas (piselli schiacciati all'inglese) | Piselli 250 g; Olio di oliva 8 g | Con piselli freschi: da distinguere | Piselli freschi con ortaggi/aromi: possibile contorno da rivedere, ma i piselli sono legumi e possono apportare proteine; non dichiaro errata l’etichetta senza una decisione. |
| 760822ec-c36a-46cc-ac01-376e1bb2e561 | Piselli al burro con aneto | Piselli 220 g; Burro 10 g; Aneto 3 g | Con piselli freschi: da distinguere | Piselli freschi con ortaggi/aromi: possibile contorno da rivedere, ma i piselli sono legumi e possono apportare proteine; non dichiaro errata l’etichetta senza una decisione. |
| bc226114-b59e-40af-926a-e5892a3691ce | Piselli alla francese | Piselli 300 g; Lattuga 100 g; Cipolle 60 g; Olio di oliva 12 g | Con piselli freschi: da distinguere | Piselli freschi con ortaggi/aromi: possibile contorno da rivedere, ma i piselli sono legumi e possono apportare proteine; non dichiaro errata l’etichetta senza una decisione. |
| 7e0cb517-f8e8-4c87-811f-d07346ae84cf | Piselli alla menta | Piselli 220 g; Burro 10 g; Menta fresca 5 g | Con piselli freschi: da distinguere | Piselli freschi con ortaggi/aromi: possibile contorno da rivedere, ma i piselli sono legumi e possono apportare proteine; non dichiaro errata l’etichetta senza una decisione. |
| ca03706b-426e-421d-ad0c-ab0050594ca8 | Piselli e carote al burro | Piselli 150 g; Carota 100 g; Burro 10 g | Con piselli freschi: da distinguere | Piselli freschi con ortaggi/aromi: possibile contorno da rivedere, ma i piselli sono legumi e possono apportare proteine; non dichiaro errata l’etichetta senza una decisione. |
| ecb48ecd-ca63-422a-896b-6f1516385cbc | Purè di piselli con erba cipollina | Piselli 220 g; Erba cipollina 4 g | Con piselli freschi: da distinguere | Piselli freschi con ortaggi/aromi: possibile contorno da rivedere, ma i piselli sono legumi e possono apportare proteine; non dichiaro errata l’etichetta senza una decisione. |

I nove piatti con piselli freschi sono separati dai due casi diretti: i piselli sono legumi, quindi una etichetta proteica può avere una base reale. Non li dichiaro certamente sbagliati. La Green bean casserole è un ulteriore caso misto da chiarire: contiene latte e una incongruenza fra fagiolini nel nome e semi di soia germogliati negli ingredienti. I restanti 29 contorni hanno legumi/soia non germogliata, uova, latte o altre componenti che non consentono di considerarli di sole verdure.

## Revisione Italia — solo proposte

banco/revisione-italia.md contiene **tutti i 288 piatti** del catalogo con it in mercati e uno dei quattro paesi generici, senza filtrare il profilo: 189 neutri inclusi e 29 con profilo NULL. Tutti i corrispondenti sono attualmente mediterraneo_generico. Controllati insieme degli id e assenza di duplicati. Ordine per slot/nome/id, 12 blocchi numerati: 11 × 25 righe, ultimo da 13. Ogni riga contiene id, nome, paese, profilo, slot, ingredienti principali, proposta e motivazione. Nessuna proposta applicata.

| Proposta | Piatti |
|---|---:|
| ITALIANO DI CASA | 86 |
| NON ITALIANO | 18 |
| NEUTRO | 120 |
| DUBBIO | 64 |

Sono proposte editoriali sulla composizione del catalogo, non una certificazione di origine culinaria. Tofu, tempeh e soia non sono mai ITALIANO DI CASA; il caldo verde è proposto NON ITALIANO nonostante il profilo neutro. I profili NULL sono lasciati dubbi per non considerarli già neutri.

Primi cinque DUBBI nell’ordine del documento:

- Blocco 01, riga 005, Cereali con latte e kiwi (c0000001-0000-0000-0000-000000000007): Sono presenti 10 g di olio insieme a latte, kiwi e cornflakes: chiarire la ricetta prima della destinazione culinaria.
- Blocco 01, riga 011, Fette biscottate con marmellata (c0000001-0000-0000-0000-000000000002): La ricetta aggiunge 10 g di olio alle fette biscottate con marmellata: verificare la preparazione desiderata.
- Blocco 01, riga 014, Latte e cacao con pane (c0000001-0000-0000-0000-000000000003): La colazione con latte e cacao contiene anche 10 g di olio: chiarire la composizione prima di classificarla.
- Blocco 01, riga 016, Pane con crema e albicocche (b4a00001-0000-0000-0000-000000000005): Il nome parla di crema, ma gli ingredienti riportano marmellata: decidere quale ricetta si intende.
- Blocco 02, riga 044, Cavolo e mele (a3900001-0000-0000-0000-000000000011): Cavolo e mela richiamano anche cucine centroeuropee; il nome non chiarisce la destinazione voluta.

## Riproducibilità

Fotografia: banco/catalogo/2026-11-02-2D.json. SHA-256 `37e33b80d389381810e2b8487edb6f659b74a5a9218c540a932fd8b335ad39c2`.

Comando: `npm run banco -- --adattatore vecchio --semi 101,202,303 --catalogo banco/catalogo/2026-11-02-2D.json`. Uscita 1 prevista per violazioni dei criteri; nessun errore di esecuzione.

Il campo codice_commit dei risultati indica il commit 2C di partenza perché la prova precede il commit 2D. Gli hash dei sorgenti, delle soglie e dei risultati e le verifiche di integrità sono in verifica-integrita.json. Codice, fotografia, backup, risultati e revisione vengono inclusi nello stesso commit 2D.
