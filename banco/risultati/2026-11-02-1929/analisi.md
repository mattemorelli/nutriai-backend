# Quadrio — analisi della PARTE 2B

Esecuzione iniziata il 02/11/2026 alle 19:29 (Europe/Rome), adattatore `vecchio`, semi 101, 202, 303.
36 profili eseguiti, 108 combinazioni: **0 profili su 36 passano, 0 impossibili dichiarati, 36 falliscono**. Sono stati prodotti 104 piani, equivalenti a 728 giornate e 1.456 pranzi/cene; quattro risposte senza piano non dimostrano l’impossibilità perché hanno raggiunto il limite dei passi. Nessun errore di esecuzione.

Fotografia invariata: `banco/catalogo/2026-11-02.json`, SHA-256 `482ba68eea06cd49612662540bb3fc4efa15adafb1a774d3f76c7595a1ba0a13`. Codice di partenza: `6168e92f9cbd578856df9f520995e639a56a54f3`. Questa analisi legge soltanto risultati e fotografia; non modifica codice, soglie, criteri, etichette o dati del catalogo. Nessun accesso al database in questa fase.

## a. Criteri rigidi: profili coinvolti e cause più frequenti

Un profilo viene contato una sola volta per criterio se almeno un seme presenta una violazione. Le frequenze delle cause contano invece le singole segnalazioni su tutti i semi: possono sovrapporsi fra criteri (per esempio olio nel tetto per ingrediente e nel budget del pasto). “Causa” qui indica il sottotipo osservato, il gruppo o la ricetta coinvolta, non una prova automatica della causa nel codice. Dove esistono meno di tre cause le riporto tutte, senza inventarne altre.

**Non valutabilità:** P34 non ha un piano in nessuno dei tre semi; P07 ne ha due su tre. Di conseguenza uno zero nella tabella significa “nessuna violazione osservata sui piani disponibili”, non “tutti i 36 profili certificati su tutti i semi”. P34 è non valutabile per tutti i criteri rigidi.

| Criterio | Profili con violazione /36 | Generazioni con violazione /108 | Segnalazioni | Prime tre cause osservate, con frequenza |
|---|---:|---:|---:|---|
| Scelte dell’utente | 0 | 0 | 0 | Nessuna violazione osservata |
| Calorie | 0 | 0 | 0 | Nessuna violazione osservata |
| Proteine minime dal peso | 0 | 0 | 0 | Nessuna violazione osservata |
| Porzioni per ingrediente | 35 | 104 | 3882 | olio oltre il massimo per ingrediente: **1103**; pasta_riso oltre il massimo per ingrediente: **675**; frutta_fresca oltre il massimo per ingrediente: **522** |
| Olio | 35 | 104 | 1654 | Olio oltre il massimo per pasto: **1085**; Olio oltre il massimo giornaliero: **569** |
| Pane | 34 | 84 | 243 | Pane a colazione: Pane: **145**; Pane oltre il massimo giornaliero: **38**; Pane a colazione: Gallette di riso: **35** |
| Sale | 0 | 0 | 0 | Nessuna violazione osservata |
| Saturi | 0 | 0 | 0 | Nessuna violazione osservata |
| Tempo del pasto | 35 | 102 | 367 | pranzo feriale oltre il budget: **321**; cena feriale oltre il budget: **45**; cena nel weekend oltre il budget: **1** |
| Ripetizioni | 4 | 4 | 4 | Portata principale ripetuta: **4** |
| Solo Italia | 35 | 104 | 317 | Lupini con finocchi, arancia e aceto (generico non neutro): **57**; Farro con soia e verdure (generico non neutro): **54**; Cannellini all'aceto rosso con cipolla e pomodorini (generico non neutro): **32** |
| Frequenze proteiche | 35 | 93 | 139 | pesce: sopra il massimo: **60**; legumi: sopra il massimo: **34**; uova: sotto il minimo: **29** |
| Numero di spuntini | 20 | 33 | 60 | Troppi spuntini: **60** |
| Modelli di pasto | 35 | 99 | 295 | Modello null: contorno + primo: **215**; Troppi pasti completi nella settimana: **26**; Modello null: contorno + primo proteico: **22** |

Totale: **6961 segnalazioni** sui 104 piani. I 35 profili con almeno un piano violano tutti porzioni, olio e perimetro Italia; il mancato riconoscimento di alcuni modelli non è quindi l’unico motivo dello zero complessivo.

## b. Pasti con modello null: composizione effettiva

I raggruppamenti seguenti descrivono slot, ingredienti e ruoli_coperti della fotografia. “Primo proteico” significa slot primo con ruolo proteina_principale; “[piatto unico nei ruoli]” significa che lo stesso piatto copre proteina, amido e verdura. Pane e altre basi vengono distinti usando ingredienti e ruoli: per esempio le patate non diventano verdura solo perché occupano lo slot contorno. Non ricavo ruoli dalle categorie allergeniche.

**269 pasti null**: 258 pranzi e 11 cene. Gli altri 1.187 pranzi/cene hanno un modello riconosciuto. Il criterio modelli ha 295 segnalazioni: 269 per questi null e 26 per troppi pasti completi nella settimana.

| Composizione | Occorrenze | Lettura dei ruoli | Due esempi con i nomi dei piatti |
|---|---:|---|---|
| contorno + primo | 215 | Manca il ruolo proteina_principale nel pasto | P01, seme 101, giorno 7, pranzo: Couscous con verdure miste + Insalata di carote e arance; P01, seme 303, giorno 4, pranzo: Riso con zucca e funghi + Zucchine e carote julienne |
| contorno + primo proteico | 22 | Proteina + base amidacea + verdura sono presenti nel pasto | P02, seme 101, giorno 5, pranzo: Pasta con scampi + Rape rosse e finocchi; P02, seme 303, giorno 6, pranzo: Orzo con taccole + Cavolo saltato |
| contorno + primo proteico [piatto unico nei ruoli] | 17 | Proteina + base amidacea + verdura sono presenti nel pasto | P04, seme 303, giorno 6, pranzo: Orzo con funghi e piselli + Cavolo e mele; P05, seme 202, giorno 2, pranzo: Salmorejo (crema fredda di pomodoro spagnola) + Broccoli al vapore |
| pane + secondo | 10 | Manca il ruolo verdura nel pasto | P23, seme 101, giorno 1, cena: Fettine di maiale in padella con salvia + Pane di segale; P23, seme 101, giorno 4, cena: Fettine di tacchino ai ferri + Gallette di riso al sesamo |
| contorno proteico + primo | 3 | Proteina + base amidacea + verdura sono presenti nel pasto | P13, seme 303, giorno 5, pranzo: Miglio con cavolo verza + Germogli di soia saltati; P19, seme 303, giorno 6, pranzo: Riso con spinaci e parmigiano + Taccole saltate |
| base amidacea + secondo | 1 | Manca il ruolo verdura nel pasto | P24, seme 202, giorno 2, cena: Filetti di nasello in padella al limone + Patate al forno; seconda occorrenza assente: non invento un secondo esempio |
| contorno + pane + primo proteico | 1 | Proteina + base amidacea + verdura sono presenti nel pasto | P25, seme 303, giorno 5, pranzo: Lenticchie in umido con carote + Rucola e pomodorini + Gallette di riso al sesamo; seconda occorrenza assente: non invento un secondo esempio |

### Primo già proteico + contorno

Ci sono **40 pranzi in 27 profili** di questo tipo: 39 hanno esattamente due portate, uno aggiunge una base di pane/gallette. Tutti e 40 hanno modello null e tutti coprono proteina_principale, base_amidacea e verdura nel pasto. Di questi, 17 hanno già tutti e tre i ruoli nella prima portata; 22 completano il primo proteico con la verdura del contorno; uno completa con contorno e base.

**Il file attuale modelli-pasto.js non prevede un ramo o un nome per “primo già proteico + contorno”.** Il ramo `piatto_unico` passa una sola ricetta (`[p]`, riga 137); `secondo_contorno` richiede una ricetta dello slot secondo (righe 138–143); `completo` parte espressamente da primi senza il ruolo proteina_principale (righe 146–150). Il normalizzatore del banco riproduce questa restrizione: piatto_unico solo con una portata e secondo_contorno solo con un secondo, in `banco/catalogo.js:14–22`.

Questo è un disallineamento rispetto alla struttura ammessa che indichi come decisa il 29 ottobre 2026, non la prova che quei 40 pranzi siano sbagliati. Non ho cambiato il criterio, rinominato i pasti o ricalcolato il punteggio.

Un riferimento locale aiuta a distinguere progetto e implementazione: `/Users/matte/Progetti/progetto-modelli-pasto.md:20–23` descrive PIATTO UNICO come carboidrati e proteine insieme **più verdura o frutta**. Lo script di misura `scripts/fotografia-strutture.js:256–260` chiama già `piatto_unico` il principale con amido e proteina, anche quando esistono contorni; è uno script di analisi, non il ramo operativo di modelli-pasto.js. Il documento trovato reca data 25 ottobre; la data della decisione del 29 è quella indicata nella tua richiesta.

Fra gli altri 229 pasti null, 226 mancano di un ruolo necessario secondo i dati registrati: 215 senza proteina_principale e 11 senza verdura. Restano tre pranzi con primo non proteico e contorno marcato proteico (germogli di soia o taccole): coprono i tre ruoli nei dati, ma non corrispondono a uno dei modelli riconosciuti. Queste sono etichette di ruolo del catalogo, non una certificazione della composizione nutrizionale e non le ho riassegnate.

## c. Ingredienti senza gruppo: elenco unico e proposte non applicate

**41 alimenti distinti**, 2368 presenze nelle portate. “Piatti distinti” conta dish_id unici, non le ripetizioni fra profili e semi. Riporto anche le presenze complessive. Il massimo è la quantità effettiva in una singola portata, non la somma giornaliera. Le proposte sono ipotesi di classificazione: nessuna categoria allergenica, nessun ruolo e nessun tetto vengono cambiati.

Fonte dei gruppi e dei casi intenzionalmente esclusi: `gruppi-porzioni.js:22–85`, `:117–159`, `:167–192`. Per frutta essiccata, farine, condimenti, aromi e bevande senza equivalenza non forzo un gruppo esistente. La presenza di Sale senza gruppo non lo esclude dal calcolo di sale_g: i nutrienti di tutti gli ingredienti restano sommati.

| food_id | Alimento | Piatti distinti | Presenze | Massimo g/portata | Gruppo proposto | Motivazione |
|---|---|---:|---:|---:|---|---|
| aceto_vino_it | Aceto di vino | 6 | 100 | 19,337 | nessun gruppo adatto | Condimento acido; non corrisponde a una porzione di frutta, verdura o altro gruppo presente. |
| 172240 | Aceto di vino rosso | 1 | 32 | 14,288 | nessun gruppo adatto | Aceto usato da condimento; manca un gruppo specifico per aceti e condimenti. |
| 169230 | Aglio | 51 | 304 | 10,804 | nessun gruppo adatto | Aglio usato come aroma in piccole dosi; il gruppo verdura descrive porzioni di ortaggi, non questi condimenti. |
| albicocche_secche_it | Albicocche secche | 1 | 23 | 80,000 | nessun gruppo adatto | Frutta essiccata: frutta_secca qui indica guscio/semi, mentre frutta_fresca ha una porzione di riferimento diversa. |
| basilico_it | Basilico fresco | 8 | 30 | 9,007 | nessun gruppo adatto | Erba aromatica; manca un gruppo per aromi, e verdura non è un equivalente di porzione. |
| bietola_it | Bietola | 1 | 4 | 214,038 | verdura | Ortaggio a foglia, analogo agli spinaci già riconosciuti; il nome bietola non è intercettato dal classificatore. |
| cacao_it | Cacao in polvere | 2 | 22 | 10,000 | nessun gruppo adatto | Polvere aromatica da colazione: non è cereale, frutta a guscio o un altro gruppo esistente. |
| caffe_it | Caffè espresso | 1 | 1 | 60,000 | nessun gruppo adatto | Bevanda; non va trasformata in una porzione di alimento per darle un tetto inesistente. |
| cannella_it | Cannella | 1 | 2 | 0,745 | nessun gruppo adatto | Spezia, senza un gruppo dedicato nel classificatore attuale. |
| cioccolato_fondente_it | Cioccolato fondente | 9 | 219 | 20,000 | nessun gruppo adatto | Dolce a base di cacao: non equivale ai biscotti secchi o alla frutta a guscio. |
| crema_riso_it | Crema di riso, in polvere | 1 | 27 | 52,071 | cereali_colazione (da confermare) | Compare come base di una colazione; è una polvere di cereale, ma il codice la esclude esplicitamente da pasta_riso: l'estensione ai cereali da colazione richiede una scelta, non una correzione automatica. |
| datteri_it | Datteri | 1 | 69 | 120,000 | nessun gruppo adatto | Frutta essiccata, non frutta a guscio; manca un gruppo con una porzione coerente per questo prodotto. |
| farina_00_it | Farina 00 | 1 | 4 | 15,027 | nessun gruppo adatto | Farina usata nella ricetta: nessun gruppo specifico per farine; non equiparo automaticamente la farina alla pasta. |
| farina_ceci_it | Farina di ceci | 4 | 85 | 127,500 | nessun gruppo adatto | Farina di legume secco; legumi ha come riferimento il prodotto cotto/scatola e non è direttamente equivalente. |
| farina_mais_it | Farina di mais | 1 | 11 | 144,000 | nessun gruppo adatto | Farina secca: polenta è definito per il prodotto cotto e pasta_riso esclude espressamente questa farina. |
| polenta_taragna_it | Farina di mais per polenta | 1 | 4 | 144,000 | nessun gruppo adatto | Farina per polenta ancora secca; assegnarla a polenta cotta mescolerebbe stati e porzioni differenti. |
| farina_riso_it | Farina di riso | 1 | 5 | 120,000 | nessun gruppo adatto | Farina secca, esclusa esplicitamente da pasta_riso; manca un gruppo per farine. |
| fichi_secchi_it | Fichi secchi | 1 | 38 | 100,000 | nessun gruppo adatto | Frutta essiccata, diversa dal gruppo di frutta a guscio/semi e dalla frutta fresca. |
| grano_saraceno_it | Grano saraceno | 3 | 23 | 144,000 | pasta_riso | Pseudocereale in chicco usato da base amidacea, analogo agli altri chicchi che il gruppo già raccoglie. |
| latte_mandorla_it | Latte di mandorla | 3 | 40 | 394,783 | latte (da confermare) | Bevanda usata come latte nella colazione; il codice ammette esplicitamente solo alcune bevande vegetali e lascia fuori questa, quindi serve una decisione di estensione. Le categorie allergeniche restano distinte. |
| limone_it | Limone | 25 | 122 | 54,000 | frutta_fresca (da confermare) | È un frutto fresco, ma nei piatti osservati serve soprattutto da condimento: non ne farei derivare una porzione minima di frutta. |
| maggiorana_it | Maggiorana | 3 | 33 | 3,000 | nessun gruppo adatto | Erba aromatica in grammi da condimento; manca un gruppo per aromi. |
| marmellata_it | Marmellata | 6 | 117 | 40,000 | nessun gruppo adatto | Preparazione zuccherata: non è una porzione di frutta fresca né un biscotto. |
| menta_it | Menta fresca | 1 | 15 | 9,010 | nessun gruppo adatto | Erba aromatica, non una portata di verdura. |
| miele_it | Miele | 3 | 18 | 27,750 | nessun gruppo adatto | Dolcificante, senza un gruppo specifico nel file attuale. |
| miglio_it | Miglio | 2 | 13 | 144,000 | pasta_riso | Cereale in chicco impiegato come riso/farro; manca il riconoscimento del nome. |
| 169094 | Olive | 2 | 50 | 40,895 | nessun gruppo adatto | Olive: manca un gruppo per questi frutti oleosi; non sono olio né frutta a guscio. |
| 171328 | Origano secco | 2 | 49 | 2,000 | nessun gruppo adatto | Erba aromatica essiccata, senza un gruppo di porzione adatto. |
| pastinaca_it | Pastinaca | 2 | 15 | 360,000 | verdura | Ortaggio a radice servito come contorno, analogo alle altre radici riconosciute; manca il nome nella classificazione. |
| pepe_nero_it | Pepe nero | 4 | 113 | 1,502 | nessun gruppo adatto | Spezia: nessun gruppo di porzione esistente è pertinente. |
| prezzemolo_it | Prezzemolo | 15 | 319 | 12,000 | nessun gruppo adatto | Erba aromatica usata da condimento; non una normale porzione di verdura. |
| rosmarino_it | Rosmarino | 10 | 32 | 4,350 | nessun gruppo adatto | Erba aromatica, per cui non esiste un gruppo di porzione dedicato. |
| 173468 | Sale | 3 | 56 | 1,502 | nessun gruppo adatto | Sale da condimento: va comunque incluso nei nutrienti e nei limiti del sale, senza inventare un gruppo di porzione. |
| salvia_it | Salvia | 8 | 85 | 3,006 | nessun gruppo adatto | Erba aromatica usata per insaporire; nessun gruppo adatto nel file. |
| scorza_limone_it | Scorza di limone | 1 | 15 | 3,003 | nessun gruppo adatto | Scorza aromatica, diversa dal consumo di frutta fresca intera. |
| senape_it | Senape | 1 | 9 | 7,567 | nessun gruppo adatto | Condimento/salsa: non equivale a una porzione di semi o di verdura. |
| 169745 | Spelta | 6 | 83 | 144,000 | pasta_riso | Spelta è il chicco di farro/spelta usato come base amidacea; il gruppo già include farro, ma il nome Spelta non viene riconosciuto. |
| succo_limone_it | Succo di limone | 6 | 126 | 22,541 | nessun gruppo adatto | Succo usato da condimento, non frutta fresca intera; manca un gruppo per succhi/condimenti. |
| timo_it | Timo fresco | 4 | 20 | 3,000 | nessun gruppo adatto | Erba aromatica, senza un gruppo di porzione dedicato. |
| uvetta_it | Uvetta | 2 | 33 | 60,000 | nessun gruppo adatto | Frutta essiccata: non la assimilerei alla frutta a guscio del gruppo frutta_secca. |
| zucchero_it | Zucchero | 1 | 2 | 4,382 | nessun gruppo adatto | Dolcificante: nessun gruppo di porzione appropriato presente nel file. |

Per latte di mandorla e crema di riso l’esclusione è esplicita nel codice, non necessariamente una svista. Per il limone resta da distinguere il frutto come alimento dall’uso da condimento. Le assegnazioni proposte non autorizzano nuove porzioni minime o massime.

## d. Alimenti che hanno fatto scattare pane a colazione

Il criterio ha prodotto **205 segnalazioni a colazione**. Sono questi quattro alimenti; tutti risultano oggi nel gruppo pane. Altre 38 segnalazioni del criterio pane riguardano il tetto giornaliero, non il divieto della colazione.

| food_id | Alimento | Gruppo attuale | Presenze a colazione che scattano | Profili coinvolti | Massimo g |
|---|---|---|---:|---:|---:|
| pane_comune_crea | Pane | pane | 145 | 29 | 92,500 |
| gallette_riso_it | Gallette di riso | pane | 35 | 16 | 26,552 |
| pane_integrale_it | Pane integrale | pane | 20 | 8 | 100,000 |
| pane_senza_glutine_it | Pane senza glutine | pane | 5 | 3 | 117,000 |

**Gallette di riso:** scattano 35 volte perché oggi classificate pane. **Friselle:** compaiono a colazione 17 volte, ma risultano fette_biscottate e non fanno scattare il divieto. **Pane carasau:** non compare nelle colazioni di questa esecuzione, quindi non ha causato segnalazioni. La precedenza `categorie_alimenti.pane` prima della regex per fette/friselle è visibile in `gruppi-porzioni.js:169–188`; non cambio tale precedenza.

## e. Piatti fuori dal perimetro Solo Italia

**33 ricette distinte, 317 presenze**. Tutte hanno paese mediterraneo_generico e profilo diverso da neutro: sono fuori dal perimetro deciso indipendentemente dal mio giudizio sulla ricetta. Le presenze contano ogni portata servita, comprese le ripetizioni fra profili e semi.

I giudizi seguenti sono inferenze da nome, ingredienti e passi della fotografia, non verifiche storiche dell’origine né correzioni del catalogo. “Italiano domestico plausibile” significa possibile etichetta troppo generica da rivedere, non origine dimostrata. Tofu/tempeh, soia e halibut richiedono in particolare una decisione editoriale: un ingrediente o una tecnica da soli non provano l’italianità.

| dish_id | Nome | Paese | Profilo | Presenze | Valutazione proposta | Motivazione |
|---|---|---|---|---:|---|---|
| 85e5ecfa-f2c7-4f03-9ada-8bc932e5b0fa | Lupini con finocchi, arancia e aceto | mediterraneo_generico | europeo-leggero | 57 | Italiano domestico plausibile; etichetta generica da rivedere | Lupini, finocchio, arancia e olio in insalata sono una combinazione domestica plausibile, senza condimenti che indichino un'altra cucina. |
| c1000001-0000-0000-0000-000000000006 | Farro con soia e verdure | mediterraneo_generico | mediterraneo | 54 | Italiano domestico plausibile, con dubbio | Farro, carota e olio hanno una struttura da insalata di cereali; la soia cotta è un adattamento vegetale e non basta da sola a decidere l'origine. |
| e63b3c63-6e30-483b-b1c4-52a0c26bd687 | Cannellini all'aceto rosso con cipolla e pomodorini | mediterraneo_generico | europeo-leggero | 32 | Italiano domestico plausibile; etichetta generica da rivedere | Cannellini, cipolla, pomodorini, aceto e origano compongono una normale insalata di fagioli compatibile con la cucina di casa. |
| c2000001-0000-0000-0000-000000000046 | Platessa con scarola e maggiorana | mediterraneo_generico | mediterraneo | 31 | Italiano domestico plausibile; etichetta generica da rivedere | Pesce con scarola, olio e maggiorana: preparazione semplice, senza elementi che la rendano specificamente straniera. |
| fd453211-c2cf-4ab4-bc0f-eda592f03d3f | Fave e piselli alla menta con aceto bianco | mediterraneo_generico | europeo-leggero | 15 | Italiano domestico plausibile; etichetta generica da rivedere | Fave, piselli, cipollotto e menta sono una combinazione primaverile domestica plausibile; l'aceto non ne prova una provenienza estera. |
| fe51cad8-5beb-4cfc-8a69-12974154ddc7 | Uova e asparagi in padella | mediterraneo_generico | mediterraneo | 14 | Italiano domestico plausibile, ma dati incoerenti | Uova e verdure in padella sono domestici; la ricetta fotografata contiene broccoli, non gli asparagi del nome: incoerenza distinta dal paese. |
| c2000001-0000-0000-0000-000000000067 | Merluzzo con scarola e timo | mediterraneo_generico | mediterraneo | 12 | Italiano domestico plausibile; etichetta generica da rivedere | Merluzzo, scarola e timo con olio: combinazione semplice compatibile con una preparazione casalinga italiana. |
| a070a043-a86b-4f04-a723-19f3e89cf47b | Merluzzo in padella al limone | mediterraneo_generico | mediterraneo | 12 | Italiano domestico plausibile; etichetta generica da rivedere | Merluzzo in padella, aglio, limone, olio e spinaci: nessun tratto della ricetta suggerisce una cucina estera specifica. |
| c2000001-0000-0000-0000-000000000017 | Cinghiale in umido | mediterraneo_generico | mediterraneo | 10 | Italiano domestico plausibile; etichetta generica da rivedere | Cinghiale al pomodoro in umido: nome, ingredienti e tecnica sono compatibili con una preparazione italiana. |
| 29902941-37b1-4ad2-8eac-e2e6e371fb74 | Tofu all'aceto di mele con erba cipollina e mela | mediterraneo_generico | europeo-leggero | 9 | Più probabilmente proposta internazionale non italiana; dubbio | Tofu con mela, aceto e senape sembra una proposta vegetale internazionale; può essere un adattamento domestico, ma non ho elementi per chiamarla ricetta italiana. |
| 759d8f87-e0f8-4ed1-8ac5-eba765226014 | Tempeh alle erbe in padella | mediterraneo_generico | mediterraneo | 8 | Più probabilmente proposta internazionale non italiana; dubbio | La ricetta è centrata sul tempeh, sbollentato e rosolato; aglio e rosmarino ne avvicinano il gusto, senza provarne l'appartenenza alla cucina italiana. |
| 69f80bbd-ae77-4348-822c-310bd9285ca9 | Gamberi aglio e prezzemolo | mediterraneo_generico | mediterraneo | 7 | Italiano domestico plausibile; etichetta generica da rivedere | Gamberi con aglio, prezzemolo, limone e verdure sono compatibili con una preparazione italiana semplice. |
| fdc0cd6b-53f1-4fb0-966f-8728c33fa23b | Frittata di spinaci e cipolla | mediterraneo_generico | mediterraneo | 7 | Italiano domestico plausibile; etichetta generica da rivedere | Una frittata di uova, spinaci e cipolla è coerente con la cucina di casa italiana. |
| f27a67f4-1547-4455-8e6d-07b33f2ed596 | Pollo al limone e spinaci | mediterraneo_generico | mediterraneo | 6 | Italiano domestico plausibile; etichetta generica da rivedere | Pollo con aglio, limone, spinaci e olio: ingredienti e tecnica non presentano marcatori di un'altra cucina. |
| c2000001-0000-0000-0000-000000000005 | Rombo al cartoccio | mediterraneo_generico | mediterraneo | 6 | Italiano domestico plausibile; etichetta generica da rivedere | Rombo al cartoccio con carota, zucchina, olio e limone: preparazione domestica plausibile. |
| 53fa0f8f-8079-4ba0-b64a-9ba3aa3f18d9 | Petto di tacchino al timo | mediterraneo_generico | mediterraneo | 6 | Italiano domestico plausibile; etichetta generica da rivedere | Tacchino, carota e timo con olio compongono una preparazione semplice compatibile con la cucina casalinga. |
| c2000001-0000-0000-0000-000000000066 | Halibut con indivia e rosmarino | mediterraneo_generico | mediterraneo | 5 | Italiano domestico plausibile, con dubbio | La ricetta usa una semplice cottura in padella con indivia e rosmarino; l'halibut è meno caratterizzante e non basta a provare un'origine straniera. |
| 95167b59-8550-4b85-95b9-0b3d34a437ea | Pollo alla griglia con rosmarino | mediterraneo_generico | mediterraneo | 3 | Italiano domestico plausibile; etichetta generica da rivedere | Pollo alla griglia con rosmarino, limone e zucchina: preparazione compatibile con una cena italiana di casa. |
| 8aff5843-2bf3-4f78-acc3-49d05945d35d | Spinaci e uova in padella | mediterraneo_generico | mediterraneo | 3 | Italiano domestico plausibile; etichetta generica da rivedere | Spinaci e uova con aglio e olio in padella sono una preparazione casalinga plausibile. |
| b2a00001-0000-0000-0000-000000000010 | Tempeh con peperoni | mediterraneo_generico | mediterraneo | 2 | Più probabilmente proposta internazionale non italiana; dubbio | Tempeh e peperoni saltati: il piatto è un adattamento vegetale internazionale; il solo uso della padella non ne stabilisce l'italianità. |
| 2945e33c-a52f-42e4-b11a-846aa53a46c3 | Insalata di uova e verdure | mediterraneo_generico | mediterraneo | 2 | Italiano domestico plausibile; etichetta generica da rivedere | Uova con cetrioli, pomodoro, rucola, olio e limone hanno una struttura da insalata domestica. |
| 1c7fce71-8b53-4e58-83aa-3ac4d12e7317 | Lenticchie in umido veloci | mediterraneo_generico | mediterraneo | 2 | Italiano domestico plausibile; etichetta generica da rivedere | Lenticchie in umido con carota, cipolla, aglio e pomodoro sono coerenti con una preparazione di casa. |
| a2900001-0000-0000-0000-000000000003 | Seppie con piselli | mediterraneo_generico | mediterraneo | 2 | Italiano domestico plausibile; etichetta generica da rivedere | Seppie con piselli e olio: combinazione esplicitamente compatibile con la cucina italiana, pur etichettata generica. |
| 7b13a60b-59b2-49ba-8abe-dd5c6444b399 | Tonno e fagioli con rucola | mediterraneo_generico | mediterraneo | 2 | Italiano domestico plausibile; etichetta generica da rivedere | Tonno e fagioli in insalata con cipolla, rucola, olio e limone sono una combinazione domestica plausibile. |
| d4a4ccda-9773-4393-a4a4-5d9225a0258c | Gamberi e zucchine in padella | mediterraneo_generico | mediterraneo | 2 | Italiano domestico plausibile; etichetta generica da rivedere | Gamberi e zucchine con aglio, olio e limone in padella: nessun elemento indica una provenienza estera specifica. |
| c2000001-0000-0000-0000-000000000042 | Platessa con crescione e maggiorana | mediterraneo_generico | mediterraneo | 1 | Italiano domestico plausibile; etichetta generica da rivedere | Platessa, crescione e maggiorana con olio: preparazione semplice plausibile nella cucina domestica. |
| c2000001-0000-0000-0000-000000000009 | Gamberetti in insalata | mediterraneo_generico | mediterraneo | 1 | Italiano domestico plausibile; etichetta generica da rivedere | Gamberetti in insalata con cetriolo, rucola, olio e limone sono compatibili con un piatto freddo domestico. |
| 4d4581d4-1903-453a-a460-941ba99f4b3b | Uova e peperoni in padella | mediterraneo_generico | mediterraneo | 1 | Italiano domestico plausibile; etichetta generica da rivedere | Uova, peperone, cipolla e pomodoro in padella sono ingredienti e tecnica da cucina di casa. |
| c2000001-0000-0000-0000-000000000058 | Merluzzo con indivia e timo | mediterraneo_generico | mediterraneo | 1 | Italiano domestico plausibile; etichetta generica da rivedere | Merluzzo con indivia, timo e olio: nessun condimento o tecnica che lo renda specificamente non italiano. |
| 7c2eee64-043b-459d-bdaa-85f6e4da55e5 | Tacchino e verza in padella | mediterraneo_generico | mediterraneo | 1 | Italiano domestico plausibile; etichetta generica da rivedere | Tacchino con verza, aglio e olio in padella è una preparazione casalinga plausibile. |
| c3000001-0000-0000-0000-000000000013 | Germogli di soia saltati | mediterraneo_generico | mediterraneo | 1 | Italiano domestico plausibile, con dubbio | I passi indicano soltanto germogli e olio, a crudo o con cottura leggera: ricetta troppo generica per provare un'altra cucina; possibile contorno domestico moderno. |
| ecddb9b8-6aaf-44de-aebc-fee009e7a509 | Lenticchie e spinaci in padella | mediterraneo_generico | mediterraneo | 1 | Italiano domestico plausibile; etichetta generica da rivedere | Lenticchie con spinaci, pomodoro, carota, cipolla e olio hanno una struttura da preparazione domestica italiana. |
| f2000001-0000-0000-0000-000000000003 | Tonno con fagioli | mediterraneo_generico | mediterraneo | 1 | Italiano domestico plausibile; etichetta generica da rivedere | Tonno e fagioli con olio sono una combinazione semplice plausibile nella cucina di casa. |

Dubbio aggiuntivo sulle etichette: “Salmorejo (crema fredda di pomodoro spagnola)” (`b3000002-0000-0000-0000-000000000008`) compare nei piani ed è mediterraneo_generico + neutro. Perciò è **ammesso dalla regola attuale** e non figura nei 33 piatti sopra, anche se il nome stesso dichiara una provenienza spagnola. Il criterio misura paese/profilo secondo la decisione fissata; la neutralità del profilo non certifica che la ricetta sia italiana. Nessuna riclassificazione effettuata.

## f. Impossibilità e tempi di generazione

**Nessun profilo IMPOSSIBILE DICHIARATO.** Ci sono invece quattro risposte piano_impossibile con ricerca_esaurita=false: il banco le conta come FALLISCE e non come impossibilità provate. Il vincolo_bloccante è non_identificato; tutti i tentativi finali raggiungono il tetto dei passi. Non attribuisco una causa alimentare specifica che la ricerca non ha dimostrato.

| Profilo | Seme | Tempo s | Esito del generatore | Ricerca esaurita | Motivo verificabile | Esito banco |
|---|---:|---:|---|---|---|---|
| P07 | 303 | 9,165 | piano_impossibile / non_identificato | false | Limite dei passi raggiunto nei tentativi finali | FALLISCE |
| P34 | 101 | 5,569 | piano_impossibile / non_identificato | false | Limite dei passi raggiunto nei tentativi finali | FALLISCE |
| P34 | 202 | 5,573 | piano_impossibile / non_identificato | false | Limite dei passi raggiunto nei tentativi finali | FALLISCE |
| P34 | 303 | 7,247 | piano_impossibile / non_identificato | false | Limite dei passi raggiunto nei tentativi finali | FALLISCE |

P07 è il profilo da 3.500 kcal e 95 kg con forza 180 min/settimana: gli altri due semi producono un piano. P34 è pescetariano, 3.500 kcal, 90 kg con forza 120 min/settimana: nessuno dei tre semi trova un piano entro il budget. Non ne segue che il piano non esista.

### Tempi su tutte le 108 chiamate

- Minimo: **0,223 s** — P25, seme 303.
- Mediana: **0,765 s** — media dei due valori centrali.
- Massimo: **9,165 s** — P07, seme 303.

I tempi sono locali e includono solo la chiamata del generatore, con dati in memoria; escludono avvio del processo, lettura della fotografia e valutazione dei criteri. Comprendono anche le quattro chiamate senza piano. Non sono tempi di produzione con database.

| Profilo | Minimo s | Mediana s | Massimo s | Piani prodotti /3 |
|---|---:|---:|---:|---:|
| P01 | 1,004 | 1,731 | 1,911 | 3 |
| P02 | 1,292 | 1,690 | 1,937 | 3 |
| P03 | 1,118 | 1,266 | 1,953 | 3 |
| P04 | 0,475 | 0,608 | 1,040 | 3 |
| P05 | 1,981 | 6,440 | 8,103 | 3 |
| P06 | 4,973 | 6,747 | 7,239 | 3 |
| P07 | 7,697 | 7,778 | 9,165 | 2 |
| P08 | 0,643 | 3,559 | 3,716 | 3 |
| P09 | 0,288 | 0,319 | 0,623 | 3 |
| P10 | 0,308 | 0,599 | 1,073 | 3 |
| P11 | 0,289 | 0,385 | 0,852 | 3 |
| P12 | 0,437 | 0,493 | 0,501 | 3 |
| P13 | 0,503 | 0,509 | 0,742 | 3 |
| P14 | 0,858 | 0,976 | 1,008 | 3 |
| P15 | 0,251 | 0,690 | 1,162 | 3 |
| P16 | 0,453 | 0,651 | 0,897 | 3 |
| P17 | 0,564 | 0,612 | 1,764 | 3 |
| P18 | 0,284 | 0,665 | 1,475 | 3 |
| P19 | 1,402 | 2,120 | 5,325 | 3 |
| P20 | 0,287 | 0,453 | 1,748 | 3 |
| P21 | 0,287 | 0,333 | 0,509 | 3 |
| P22 | 0,273 | 0,517 | 0,795 | 3 |
| P23 | 0,233 | 1,254 | 1,586 | 3 |
| P24 | 0,239 | 0,620 | 0,986 | 3 |
| P25 | 0,223 | 0,788 | 2,963 | 3 |
| P26 | 0,292 | 0,340 | 1,126 | 3 |
| P27 | 0,979 | 1,166 | 1,421 | 3 |
| P28 | 0,344 | 1,061 | 1,199 | 3 |
| P29 | 0,362 | 0,385 | 0,612 | 3 |
| P30 | 0,572 | 0,845 | 4,030 | 3 |
| P31 | 0,319 | 0,351 | 0,426 | 3 |
| P32 | 0,296 | 0,484 | 0,835 | 3 |
| P33 | 0,254 | 0,540 | 0,956 | 3 |
| P34 | 5,569 | 5,573 | 7,247 | 0 |
| P35 | 0,281 | 0,572 | 0,588 | 3 |
| P36 | 0,369 | 0,559 | 2,543 | 3 |

## Integrità e limiti dell’analisi

Controllati gli hash di tutti i **383 file tracciati preesistenti**: nessun contenuto modificato. Soglie dell’esecuzione identiche a banco/soglie.json, stessa fotografia della PARTE 2A. Tutte le 108 chiamate riportano rete bloccata. Sono stati aggiunti soltanto i nuovi risultati, questa analisi e la verifica di integrità nella cartella della nuova esecuzione. I 12 file locali non tracciati preesistenti restano fuori dal commit.

Le proposte sui gruppi e sull’italianità non sono applicate e non cambiano gli esiti. I modelli null includono sia strutture prive di ruoli necessari secondo il catalogo, sia la struttura primo proteico + contorno ammessa nel progetto ma non riconosciuta dal codice. Attrezzi restano registrati e disattivati, come nella PARTE 2A.
