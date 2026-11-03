# Blocco 3 — resoconto completo

**35 profili PASSANO, 1 IMPOSSIBILE DICHIARATO, zero FALLISCE, zero errori.** I 108 casi sono stati eseguiti con i semi 101, 202 e 303: 105 piani e 3 INFEASIBLE effettivi, tutti di P17. Non ci sono UNKNOWN nella campagna finale. H1–H6 risultano veri nelle prove sotto; la promozione ammette esplicitamente le impossibilità dichiarate, non significa che tutti i 36 profili abbiano un piano.

Branch `generatore-python`, partenza `a8611e4`; codice della campagna `3852c910ccc0a268d89a56c8f99b0d10e1e4f358`. Comando: `npm run banco -- --adattatore python --semi 101,202,303 --catalogo banco/catalogo/2026-11-03-2F.json`. Risultati definitivi: `banco/risultati/2026-11-03-2055`. La precedente esecuzione `banco/risultati/2026-11-03-2026` è INTERMEDIA: era già 35/1/0 ma P30 evitava la categoria pesce senza evitare crostacei/molluschi. È conservata senza alterazioni; non è la fonte delle misure qui riportate.

Nessun SQL né accesso al database. Fotografia 2F identica, SHA-256 `bf1d4b2af99b808ec9622cbdbac6fecc36047940c6d02ec1a4c0e76080dc4240`. Fuori dalle due modifiche autorizzate al giudice e ai suoi test, nessuna modifica ai file JS preesistenti, adattatore incluso, ai profili, al formato, alle fotografie o ai brief precedenti. Dopo il commit 13e53c5 soglie.json e criteri.js sono rimasti identici byte per byte. I 12 file ricette-cook sono invariati e fuori dai commit. Cartella non tracciata 2026-11-03-1447 rimossa come richiesto nel brief originale.

## Parte 1 e fonte CREA

Commit separati, antecedenti al codice: `b9bc036` «Banco 3: tre criteri nuovi» e `13e53c5` «Banco 3b: quote CREA 2018». Il secondo contiene solo banco e il nuovo brief; le modifiche del generatore allora non committate sono rimaste fuori.

Tre criteri nuovi, fonte «decisione di progetto, 3 novembre 2026»:

- `amido_unico`: pranzo/cena, massimo una portata con ruolo base_amidacea o alimento del gruppo pane. A cena il contorno amidaceo può avere amido di pane o patate. Gruppi pane=[pane], patate=[patate]; altri amidacei=[pasta_riso, polenta, farine_cereali, farina_legumi, fette_biscottate, cereali_colazione, biscotti_secchi]. Nessuna estensione di ruolo per nome o intuizione.
- `olio_minimo`: in ciascuna portata con olio, almeno min(5 g, olio della ricetta × fattore). Fattore unico ricavato dai non oli, altrimenti errore esplicito. Restano 15 g/pasto e 37 g/giorno.
- `ingrediente_giornaliero`: ogni food_id al massimo due portate/giorno, inclusi colazione, spuntini e avanzi. Esclusi soltanto gruppi olio e pane e i 39 ID sotto. Una portata conta una volta anche se ripete un ingrediente.

Elenco esplicito delle 39 esclusioni ricavato dalla 2F, congelato in soglie.json:

- `169230`: Aglio.
- `170075`: Erba cipollina disidratata.
- `170917`: Alloro.
- `170923`: Semi di cumino.
- `170929`: Senape in polvere.
- `171315`: Pepe della Giamaica.
- `171321`: Chiodi di garofano.
- `171323`: Semi di finocchio.
- `171328`: Origano secco.
- `171329`: Paprika.
- `173468`: Sale.
- `173471`: Estratto di vaniglia.
- `173475`: Menta verde.
- `aneto_it`: Aneto.
- `anice_stellato_it`: Anice stellato.
- `basilico_it`: Basilico fresco.
- `basilico_thai_it`: Basilico thai.
- `cannella_it`: Cannella.
- `cardamomo_it`: Cardamomo.
- `citronella_it`: Citronella.
- `coriandolo_it`: Coriandolo fresco.
- `curcuma_it`: Curcuma in polvere.
- `curry_it`: Curry in polvere.
- `erba_cipollina_it`: Erba cipollina.
- `estragone_it`: Estragone fresco.
- `kummel_it`: Kümmel (cumino dei prati).
- `limone_it`: Limone.
- `maggiorana_it`: Maggiorana.
- `menta_it`: Menta fresca.
- `noce_moscata_it`: Noce moscata.
- `pepe_nero_it`: Pepe nero.
- `prezzemolo_it`: Prezzemolo.
- `rosmarino_it`: Rosmarino.
- `salvia_it`: Salvia.
- `scorza_limone_it`: Scorza di limone.
- `succo_limone_it`: Succo di limone.
- `timo_it`: Timo fresco.
- `vaniglia_it`: Vaniglia.
- `zenzero_it`: Zenzero fresco.

PDF ufficiale [CREA, Linee guida 2018](https://www.crea.gov.it/documents/59764/0/LINEE-GUIDA+DEFINITIVO.pdf), scaricato e verificato: tabella 9.1, pagine stampate 130–132 (PDF 131–133); testo legumi p. 59, pesce p. 75, uova pp. 75, 87 e 127. Tutti i numeri indicati da Matteo coincidono. Hash del PDF: `9b8bb3efe4a575ca456dd6bc5631dae61c15fba01bd25120539811b61965e991`. Nessuna soglia dedotta arbitrariamente dalla fonte: limiti rigidi e conversione uova/pasto sono le decisioni approvate.

| Gruppo | CREA 1500 / 2000 / 2500 | Rigido pasti/settimana | Consigliata pasti/settimana |
| --- | --- | --- | --- |
| Carne rossa | 1 / 1 / 1 | 0–1 | 1 / 1 / 1 |
| Carne bianca | 1 / 2 / 3 | 1–3 | 1 / 2 / 3 |
| Pesce fresco | 2 / 2 / 3 | 2–4 insieme al conservato | 2 / 3 / 4 insieme |
| Pesce conservato | 0 / 1 / 1 | come sopra | come sopra |
| Uova singole | 2 / 3 / 4 | 1–2 pasti, due uova/pasto | 1 / 1,5 / 2 |
| Legumi | 3 / 3 / 3 | almeno 2, nessun massimo | 3 più sostituzioni dieta |
| Formaggi | 3 / 3 / 3 | 0–3 | 3 / 3 / 3 |

Colonna consigliata: sotto 1750 kcal → 1500; da 1750 a 2250 comprese → 2000; sopra 2250 → 2500. Gruppi esclusi dalla dieta a zero; consigliate di carne/pesce esclusi trasferite ai legumi. Per un intero gruppo non gradito preferibile il minimo è zero, il massimo resta: vale per P30 pesce e P31 legumi; il singolo alimento non azzera il minimo. Un pasto conta una volta per gruppo, dalla principale primo/secondo con ruolo proteina_principale. Formaggi dall’ancora F1 in formaggio_leggero/grasso; latte e yogurt non contano. Il vecchio metadato gruppo_proteico del formato resta compatibile col banco.

**Conteggio formaggi corretto:** nella 2F ci sono 12 primi/secondi con ancora di formaggio; 3 hanno anche ruolo proteina_principale. Nel perimetro italiano sono rispettivamente 5 e 1. Il riepilogo archiviato 3b scrive 3/1: quei numeri sono il sottoinsieme con ruolo proteina_principale, non tutti i primi/secondi con ancora di formaggio. Lo dichiaro qui senza riscrivere l’archivio congelato. Elenco completo in verifiche-blocco-3.json. Quattro dei cinque italiani non sono principali proteiche utilizzabili dai modelli congelati: problema di catalogo registrato in DA-FARE, non corretto.

Rivalutazioni senza rigenerare: `2026-11-03-1516-rivalutazione3`, 216 piani, tutti i 14 criteri originali identici; `2026-11-03-1624-rivalutazione3b`, gli stessi 216 piani, tutti gli altri 16 criteri e le misure non relative alle quote identici. Solo quote cambia: vecchio 2F da 36 a 32 profili con violazioni; Python blocco 2 resta a 36. I test storici 2C/2D esentano soltanto la quota approvata; un test esplicito congela tutti gli altri sedici criteri.

## H1–H6 e test

| Requisito | Esito | Prova |
| --- | --- | --- |
| H1 | VERO | b9bc036 e 13e53c5 prima di 06b2596 e 3852c91; confronti14/16 degli archivi identici. |
| H2 | VERO | 108/108 eseguiti, 105 piani, 3 INFEASIBLE con ricerca_esaurita=true; zero errori/UNKNOWN. |
| H3 | VERO | 35 PASSA sui tre semi e tutti i 17 rigidi; solo P17 IMPOSSIBILE sui tre semi; zero FALLISCE. |
| H4 | VERO | P30 zero gruppo pesce e zero ingredienti pesce/crostacei/molluschi nei tre semi. P31: prova di esclusione assoluta INFEASIBLE per ciascun seme; anche variante più permissiva col minimo mantenuto a zero. |
| H5 | VERO | 17 pytest, 4 test Node, 46 banco, metadati sui 108 esiti, riproducibilità e uint32; massimo finale 7.563215 s ≤10. |
| H6 | VERO | 1 profilo impossibile su 36, soglia di arresto >6 non raggiunta. |

Esecuzioni: `.venv/bin/python -B -m pytest -p no:cacheprovider -q` da generatore-py: **17 passati** (47,45 s nell’ultima esecuzione). `node --test` su adattatore, quote e H4: **4 passati**, zero saltati. `node --test banco/test/*.test.js`: **46 passati**, zero saltati. Test metadati108 sull’archivio finale: **1 passato**. I test di riproducibilità coprono il JSON completo salvo tempo_ms, semi 0/2147483648/4294967295 e seme diverso; rete bloccata, ambiente minimo e indipendenza dal giudice restano verificati. Ripetuti inoltre P07/303 e P34/101 confrontando il JSON con l’archivio finale: identici salvo tempo_ms; prove e hash nel file riproducibilita-blocco-3.json.

Il suggerimento non modifica vincoli, domini, variabili o lista dei candidati: confronto dell’intero modello e di tutti i candidati su P01, P34 e P30. Il test P34 esercita la riparazione a due portate; P30 verifica che aggiungere la preferenza non escluda ricette. CP-SAT resta un unico modello dell’intera settimana; nessun risolutore giornaliero. Le prove d’impossibilità derivano da INFEASIBLE effettivo, mai dal fallimento del suggerimento o dal tempo scaduto.

Indipendenza: nessuna lettura/import di banco, soglie.json o criteri.js durante la generazione. I commenti di regole.py citano le fonti; i test esterni possono leggere la fotografia e confrontarsi col giudice. L’adattatore preesistente non è cambiato. Metadati di ogni portata confrontati con ricostruisci del banco; gruppo delle quote e limiti confrontati separatamente su tutte le ricette e tutti i 36 profili.

## Confronto: profili con almeno una violazione, su 36

Gli impossibili sono non valutabili, non sono promossi fittiziamente su ciascun criterio. La colonna Python 3 comprende i 35 profili con piano; il solo P17 è indicato separatamente. Le prime due colonne usano la rivalutazione a 17 criteri prima della modifica CREA; le due successive gli stessi piani rivalutati con CREA.

| Criterio | Vecchio 2F prima | Python 2 prima | Vecchio 2F CREA | Python 2 CREA | Python 3 |
| --- | --- | --- | --- | --- | --- |
| scelte_utente | 0 | 0 | 0 | 0 | 0 |
| calorie | 0 | 0 | 0 | 0 | 0 |
| proteine_minime | 0 | 0 | 0 | 0 | 0 |
| porzioni | 36 | 0 | 36 | 0 | 0 |
| olio | 36 | 0 | 36 | 0 | 0 |
| pane | 33 | 0 | 33 | 0 | 0 |
| sale | 0 | 0 | 0 | 0 | 0 |
| saturi | 0 | 0 | 0 | 0 | 0 |
| tempo | 30 | 0 | 30 | 0 | 0 |
| ripetizioni | 6 | 36 | 6 | 36 | 0 |
| solo_italia | 0 | 0 | 0 | 0 | 0 |
| quote | 36 | 36 | 32 | 36 | 0 |
| spuntini | 20 | 0 | 20 | 0 | 0 |
| modelli | 35 | 0 | 35 | 0 | 0 |
| amido_unico | 19 | 36 | 19 | 36 | 0 |
| olio_minimo | 0 | 36 | 0 | 36 | 0 |
| ingrediente_giornaliero | 17 | 32 | 17 | 32 | 0 |

Impossibilità definitive:

| Profilo | Seme | Stato | ricerca_esaurita |
| --- | --- | --- | --- |
| P17 | 101 | INFEASIBLE | True |
| P17 | 202 | INFEASIBLE | True |
| P17 | 303 | INFEASIBLE | True |

P17 ha allergia assoluta alle uova: nessun candidato uova, ma la quota congelata impone almeno un pasto di uova agli onnivori. L’azzeramento approvato vale per gruppi esclusi dalla dieta e non graditi interi, non per l’allergia: non ho esteso la regola. Il modello completo certifica INFEASIBLE. Resta una decisione da valutare, senza correzione in questo blocco. Il primo arresto H6 con sette profili sotto le vecchie quote era corretto; la sua prova storica resta conservata come verifica-H6-blocco-3.json, superata dall’autorizzazione CREA.

P31: l’esclusione assoluta dei legumi rende INFEASIBLE tutti e tre i semi. Ho verificato anche la variante assoluta con minimo legumi ancora zero: INFEASIBLE tutti e tre. Il massimo di pasti principali distinti disponibili è 11, inferiore ai 14 richiesti, anche ignorando le altre difficoltà; il vincolo di capacità usato è una conseguenza dei limiti di ripetizione/quote, non un nuovo filtro. farina_ceci_it manca del tag legumi nella 2F: Farinata può sopravvivere all’esclusione per categoria, ma non basta a chiudere la settimana; il difetto è riportato senza correggerlo.

| Profilo/seme | Non graditi registrati dal banco | Quote legumi | Quote pesce |
| --- | --- | --- | --- |
| P30/101 | 0 | 5 | 0 |
| P30/202 | 0 | 6 | 0 |
| P30/303 | 0 | 5 | 0 |
| P31/101 | 4 | 3 | 4 |
| P31/202 | 4 | 1 | 4 |
| P31/303 | 4 | 2 | 4 |

P31 può avere inoltre Farinata del gruppo legumi non intercettata dalla categoria mancante: la preferenza del generatore copre l’intero gruppo anche in questo caso. La prova H4 non dipende dal conteggio incompleto della categoria. Le prove salvano profilo temporaneo completo, risposta del risolutore e hash del codice; nessun profilo persistente modificato.

## Tempi, preferenze e tetti

Tempi dei 108 casi, inclusi gli impossibili: minimo **1.833080 s**, mediana **3.277135 s**, massimo **7.563215 s**. tempo_ms misura preparazione del modello, suggerimento, unica risoluzione e controllo del piano; l’avvio/import del processo resta esterno come nel formato preesistente. I test complessivi durano di più perché generano più piani.

Misure sui 105 piani, 735 giorni, 6184 portate e 18076 ingredienti serviti: obiettivo proteico raggiunto in **435/735 giorni**; fibra sotto max(25 g, kcal effettive ×0,014) in **1/735**. Sono preferenze, non nuovi criteri rigidi.

| Modello pranzo/cena | Pasti |
| --- | --- |
| completo | 56 |
| piatto_unico | 208 |
| secondo_contorno | 1206 |

Stesso modello allo stesso pasto in giorni consecutivi: 905 su 1260 coppie. Portate con olio ridotto rispetto alla ricetta proporzionale: **2733**, riduzione media **7.629914 g**, massima **23.000000 g**. Tutte sopra il minimo prescritto e mai sopra l’olio proporzionale.

Occorrenze esattamente al tetto: confronto razionale tra quantità ricostruita dalla fotografia/fattore e tetto congelato, senza fascia “quasi al tetto”. Ogni riga conta un ingrediente in una portata. Piatti e food_id dettagliati in verifiche-blocco-3.json, utili per scegliere quali ricette aggiungere:

| Gruppo | Occorrenze al tetto |
| --- | --- |
| biscotti_secchi | 1 |
| carne_bianca | 21 |
| carne_rossa | 0 |
| cereali_colazione | 61 |
| cioccolato | 10 |
| crostacei_molluschi | 7 |
| farina_legumi | 0 |
| farine_cereali | 2 |
| fette_biscottate | 10 |
| formaggio_grasso | 0 |
| formaggio_leggero | 0 |
| frutta_essiccata | 11 |
| frutta_fresca | 276 |
| frutta_secca | 288 |
| latte | 15 |
| legumi | 23 |
| marmellata | 6 |
| miele | 3 |
| olio | 20 |
| olive | 0 |
| pane | 196 |
| pasta_riso | 76 |
| patate | 8 |
| pesce_conservato | 0 |
| pesce_fresco | 91 |
| polenta | 0 |
| tofu_tempeh | 0 |
| uova | 1 |
| verdura | 296 |
| yogurt | 198 |
| zucchero | 0 |

Unico giorno sotto il bersaglio fibra: P31, seme 202, giorno 5, 26,702971 g contro 27,1595933 g consigliati. Nessuna bocciatura: è una preferenza misurata.

## Scelte e ricontrollo esatto

Pesi in regole.py, nell’ordine richiesto: non graditi 10^12 per portata; scostamento proteico 10^9 per grammo; fibra 10^6 per grammo; quote consigliate 10^3 per pasto; modello completo/ripetuto 100; health_score 10 per punto; kcal 1, perturbazione casuale dal seme 0,001. Proteine e fibra usano distanza assoluta dal bersaglio, quindi penalizzano anche il superamento: interpretazione di “avvicinarsi”, non nuovi minimi. Le quote delle uova usano mezzi pasti nella sola preferenza. P30 e P31 sono preferenze per gruppo intero, mai esclusioni rigide. Il tempo è soltanto un tetto.

Sono pesi finiti, non una prova di ottimo lessicografico: CP-SAT può restituire FEASIBLE entro il budget, senza dimostrare l’ottimo globale. Il suggerimento iniziale cerca una settimana valida, e il risolutore conserva tutti i candidati e tutte le scelte autorizzate. Nella sola ricerca del suggerimento: pasti completi privilegiati nel weekend per profili calorici, scelte dense per 3400+ kcal, adattamento del bersaglio energetico entro la fascia rigida, tentativi di sostituzione di una/due portate e legumi per avanzi. Non sono regole aggiunte al modello. Budget deterministici e numero di tentativi sono parametri tecnici dichiarati. I tag/ruoli congelati del catalogo non sono reinterpretati per rendere fattibili i casi.

Vincoli ridondanti di capacità aiutano la propagazione: i 14 pasti devono essere coperti dalle quote più i principali non soggetti a quota; una ricetta fresca distinta può coprire un solo pasto. Sono conseguenze dei vincoli esistenti, non nuovi limiti nutrizionali o filtri. Il suggerimento completo comprende anche costanti e variabili ausiliarie; non fissa variabili nel modello.

Ricontrollo esterno su TUTTI i piani: da grammi della ricetta e fattore razionale unico, ciascun non olio è esattamente proporzionale. Solo l’olio può scendere, mai salire; porzione_g è la somma dei grammi reali e resta tra 0,5 e 2 volte il peso base. Nutrienti ricalcolati dalla fotografia con frazioni razionali, non presi dai totali del piano. Verificati sale/saturi per giorno e media settimanale, calorie giorno/media, proteine rigide, olio per portata/pasto/giorno, pane, ogni tetto ingrediente, amido, ingredienti/giorno, ripetizioni, quote, minuti, trasportabilità, avanzi e diete. Risultato: nessuna violazione. Nessun nutriente arrotondato nell’output per ottenere il PASSA.

Restano i margini tecnici del blocco 2 nel solo modello intero: 0,01 kcal, 0,001 g e 0,02 kcal nell’energia dei saturi, per i coefficienti alla scala 10^8; dichiarati in regole.py. Il controllo finale sui valori non arrotondati non usa quei margini per allargare le soglie. L’analisi confronta la somma dei float JSON con porzione_g a 10^-10 g per la sola rappresentazione IEEE; quantità e limiti fisici sono confrontati come frazioni, senza tale tolleranza. Nessuna soglia alimentare cambiata.

## P19: controllo manuale, giorno 1, seme 101

Formula: kcal = somma(grammi realmente serviti × kcal_100g della fotografia / 100). Valori sotto mostrati senza arrotondamento dei grammi; il JSON delle verifiche include anche le frazioni esatte. Nessuna categoria glutine dopo l’espansione delle categorie della fotografia.

| Pasto | Piatto | Calcolo kcal | kcal |
| --- | --- | --- | --- |
| colazione | Crema di riso con frutta | 149.5×89/100 (Banana) + 44.85×378/100 (Crema di riso, in polvere) + 224.25×24/100 (Latte di mandorla) | 356.408 |
| pranzo | Farinata di ceci | 5×884/100 (Olio di oliva) + 49.98×387/100 (Farina di ceci) | 237.6226 |
| pranzo | Gallette di riso al sesamo | 29.9×392/100 (Gallette di riso sesamo) | 117.208 |
| pranzo | Cetrioli in insalata | 5×884/100 (Olio di oliva) + 299.1×15/100 (Cetrioli) | 89.065 |
| cena | Bieta e patate | 199.1×69/100 (Patate bianche) + 5×884/100 (Olio di oliva) + 298.65×19/100 (Bietola) | 238.3225 |
| cena | Platessa con scarola e maggiorana | 5×884/100 (Olio di oliva) + 1.928×271/100 (Maggiorana) + 144.6×91/100 (Platessa) + 96.4×17/100 (Scarola) | 197.39888 |
| spuntino_1 | Yogurt e mela | 140.25×61/100 (Yogurt bianco) + 224.4×52/100 (Mela) | 202.2405 |
| spuntino_2 | Banana e mandorle | 224.16×89/100 (Banana) + 28.02×579/100 (Mandorle) | 361.7382 |

**Totale 1800.00368000 kcal**, frazione esatta 11250023/6250. Un solo amido a pranzo (gallette) e uno a cena (patate nella bieta). La Farinata non ha ruolo base_amidacea nella 2F: non ho aggiunto una classificazione diversa dalla regola approvata.

| Portata con olio | Olio proporzionale g | Minimo g | Olio servito g |
| --- | --- | --- | --- |
| Farinata di ceci | 6.468 | 5.0 | 5.0 |
| Cetrioli in insalata | 19.94 | 5.0 | 5.0 |
| Bieta e patate | 19.91 | 5.0 | 5.0 |
| Platessa con scarola e maggiorana | 9.64 | 5.0 | 5.0 |

Olio pranzo 10 g, cena 10 g, giorno 20 g: sotto 15/37. Gli altri ingredienti di ciascuna portata conservano lo stesso fattore. Unico food_id non esente ripetuto: banana_it, due portate; tutti gli altri al massimo una. Olio ed erbe seguono le esenzioni esplicite.

| Pasto | Minuti | Limite |
| --- | --- | --- |
| colazione | 8 | 15 |
| pranzo | 32 | 40 |
| cena | 22 | 40 |
| spuntino_1 | 0 | 10 |
| spuntino_2 | 0 | 10 |

## Modifiche ai test ed errori risolti

- Banco: aggiunti casi passa/viola per i tre nuovi criteri, legumi senza massimo, formaggi, minimo azzerato per gruppo intero non gradito e gruppo escluso dalla dieta. Vecchi controlli quote 2C/2D aggiornati alla sola eccezione autorizzata; nuovo congelamento degli altri sedici. La fixture formaggio è stata completata con categoria latticini mancante, mantenendo invariata l’aspettativa.
- Adattatore: esteso il controllo dai 14 ai 17 rigidi. Nuovi test quote Python/banco e H4, compresa la prova aggiuntiva P31 col minimo zero. Test del suggerimento esteso a P34 e P30; controlli su modello e candidati rafforzati. Test blocco3 aggiunti per tutte le preferenze e violazioni di olio minimo, proporzionalità e somma porzione. Nessun test su F3/F5, nutrienti, rete o semi è stato allentato.
- Errori di costruzione/avvio risolti autonomamente: percorso pytest dalla cartella corretta, input tecnico senza kcal/protein target adattato al parametro già disponibile; refuso rr nel suggerimento corretto; costanti CP-SAT inizializzate dal loro dominio invece che da zero. Prove preliminari UNKNOWN e prove lente non sono spacciate per impossibilità né per campagna finale. Esperimenti di limiti energetici supplementari sono stati rimossi; non fanno parte del codice conclusivo.
- Il primo giro completo ha evidenziato la distinzione fra categoria pesce e intero gruppo pesce: obiettivo e suggerimento ora considerano il gruppo intero, test P30 rafforzati e tutti i 108 casi rigenerati dopo il commit 3852c91. Nessun cambiamento al giudice per ottenere il risultato.

## File creati o modificati

- `banco/criteri.js`: tre controlli rigidi nuovi e nuove quote approvate; congelato dopo 13e53c5.
- `banco/risultati/2026-11-03-1516-rivalutazione3/confronto14.json`: rivalutazione dei piani storici e prova dei 14 criteri originali.
- `banco/risultati/2026-11-03-1516-rivalutazione3/python-blocco2-rivalutato.json`: rivalutazione dei piani storici e prova dei 14 criteri originali.
- `banco/risultati/2026-11-03-1516-rivalutazione3/riassunto.md`: rivalutazione dei piani storici e prova dei 14 criteri originali.
- `banco/risultati/2026-11-03-1516-rivalutazione3/vecchio-rivalutato.json`: rivalutazione dei piani storici e prova dei 14 criteri originali.
- `banco/risultati/2026-11-03-1624-rivalutazione3b/confronto16.json`: rivalutazione CREA e prova degli altri sedici criteri; riepilogo formaggi chiarito sopra.
- `banco/risultati/2026-11-03-1624-rivalutazione3b/fonte-CREA.json`: rivalutazione CREA e prova degli altri sedici criteri; riepilogo formaggi chiarito sopra.
- `banco/risultati/2026-11-03-1624-rivalutazione3b/python-blocco2-rivalutato.json`: rivalutazione CREA e prova degli altri sedici criteri; riepilogo formaggi chiarito sopra.
- `banco/risultati/2026-11-03-1624-rivalutazione3b/riassunto.md`: rivalutazione CREA e prova degli altri sedici criteri; riepilogo formaggi chiarito sopra.
- `banco/risultati/2026-11-03-1624-rivalutazione3b/vecchio-rivalutato.json`: rivalutazione CREA e prova degli altri sedici criteri; riepilogo formaggi chiarito sopra.
- `banco/risultati/2026-11-03-2026/riassunto.md`: archivio immutato del giro intermedio, non risultato definitivo.
- `banco/risultati/2026-11-03-2026/risultati.json`: archivio immutato del giro intermedio, non risultato definitivo.
- `banco/risultati/2026-11-03-2055/riassunto.md`: archivio definitivo dei 108 casi e riepiloghi automatici.
- `banco/risultati/2026-11-03-2055/risultati.json`: archivio definitivo dei 108 casi e riepiloghi automatici.
- `banco/soglie.json`: fonti, tre regole e quote CREA; congelato dopo 13e53c5.
- `banco/test/2c.test.js`: aggiornato soltanto il confronto della quota autorizzata.
- `banco/test/2d.test.js`: aggiornato soltanto il confronto della quota autorizzata.
- `banco/test/criteri-3.test.js`: casi sintetici per i tre nuovi criteri.
- `banco/test/quote-3b.test.js`: quote CREA e congelamento degli altri sedici criteri.
- `generatore-py/DA-FARE.md`: stato finale e problemi di catalogo lasciati aperti.
- `generatore-py/README.md`: uso e comportamento del blocco 3, Python 3.14 già richiesto.
- `generatore-py/brief/blocco-3-quote.md`: testo di ripresa salvato parola per parola.
- `generatore-py/brief/blocco-3.md`: testo originale salvato senza cambiamenti.
- `generatore-py/quadrio_gen/formato.py`: richiamo del ricontrollo esatto settimanale.
- `generatore-py/quadrio_gen/main.py`: passaggio dell’obiettivo proteico al modello.
- `generatore-py/quadrio_gen/modello.py`: integrazione vincoli, quote, obiettivo e unica risoluzione.
- `generatore-py/quadrio_gen/obiettivo.py`: sette preferenze morbide con pesi dichiarati.
- `generatore-py/quadrio_gen/quote.py`: quote, consigliate, formaggi e interi gruppi non graditi.
- `generatore-py/quadrio_gen/regole.py`: copie offline delle sole regole approvate e parametri tecnici.
- `generatore-py/quadrio_gen/ripara_suggerimento.py`: riparazione del solo punto iniziale con una/due portate.
- `generatore-py/quadrio_gen/suggerimento.py`: suggerimento settimanale completo deterministico.
- `generatore-py/quadrio_gen/verifica_settimana.py`: ricontrollo esatto dei vincoli nuovi e quote.
- `generatore-py/quadrio_gen/vincoli_settimana.py`: vincoli rigidi settimanali e conseguenze ridondanti.
- `generatore-py/resoconti/blocco-3.md`: resoconto o prova ripetibile della verifica indicata nel nome.
- `generatore-py/resoconti/integrita-blocco-3.json`: resoconto o prova ripetibile della verifica indicata nel nome.
- `generatore-py/resoconti/prove-H4-blocco-3.json`: resoconto o prova ripetibile della verifica indicata nel nome.
- `generatore-py/resoconti/riproducibilita-blocco-3.json`: resoconto o prova ripetibile della verifica indicata nel nome.
- `generatore-py/resoconti/verifica-H6-blocco-3.json`: resoconto o prova ripetibile della verifica indicata nel nome.
- `generatore-py/resoconti/verifiche-blocco-3.json`: resoconto o prova ripetibile della verifica indicata nel nome.
- `generatore-py/tests/adattatore.test.cjs`: verifica estesa ai 17 criteri.
- `generatore-py/tests/h4.test.cjs`: P30 intero gruppo e prove P31 per tre semi.
- `generatore-py/tests/quote.test.cjs`: confronto indipendente di quote e classificazione col banco.
- `generatore-py/tests/test_blocco3.py`: nuovi test preferenze e controlli esatti.
- `generatore-py/tests/test_suggerimento.py`: confronto del modello immutato su P01/P34/P30.

Nessun file sperimentale di calcolo energetico aggiuntivo è rimasto nel generatore. Gli script di analisi indipendente e i log di sviluppo sono nel workspace; i risultati e le prove utili sono salvati nel repository. Nessun codice di analisi viene importato durante la generazione.

## Contenuto finale di generatore-py/DA-FARE.md

# Da fare — generatore Python

- Blocco 3 concluso: 108 casi sulla 2F, 35 profili PASSANO, P17 IMPOSSIBILE sui tre semi, zero FALLISCE; H1–H6 verificati. Risultati definitivi in banco/risultati/2026-11-03-2055; massimo 7,563215 s.
- La parte A ha allineato il solo campo testuale unita (mazzo → pezzi); peso_pezzo_g di rape_it resta 300, diverso da rapa_it=150, e va riesaminato nell’unificazione dei doppioni, senza cambiarlo ora.
- formato v2: documentare l'olio adattabile (decisione del 30 ottobre 2026)
- Minimo 0,5 provvisorio: manca la fonte. Nessuna fonte inventata; sostituire solo dopo approvazione.

- Primo arresto H6: superato dalla revisione quote CREA 2018 (commit 13e53c5); non cambiare le regole per aggirare eventuali nuove impossibilità.
- Catalogo 2F: farina_ceci_it non ha categoria legumi. La preferenza/esclusione per categoria non la intercetta; il gruppo proteico della Farinata resta legumi. Da rivedere nel catalogo, senza correzioni in questo blocco.

- Formaggi nella 2F: 12 primi/secondi con ancora di formaggio, 3 con ruolo proteina_principale; nel perimetro italiano 5 e 1. Quattro principali italiani con ancora di formaggio non sono utilizzabili come principale proteica con i modelli congelati. Da riesaminare nel catalogo, senza cambiare ruoli in questo blocco.

## Problemi risolti durante la costruzione

- Blocco 1: avvio pytest dalla cartella corretta, suggerimento CP-SAT completo, ambiente ripulito da __CF_USER_TEXT_ENCODING e vero INFEASIBLE senza candidati obbligatori. Nessun test allentato.
- Blocco 2: chiarimenti ricevuti su olio, pranzi trasportabili e avanzi entro due giorni, registrati in decisioni-blocco-2.md. File del giudice invariati.
- Prestazioni del blocco 2: dopo la prova da 20,015 s, Matteo ha autorizzato un suggerimento deterministico senza fissare variabili o ridurre candidati. Risolto mantenendo un unico modello settimanale; massimo finale 1,417832042 s.
- OR-Tools domain non gestiva l'indice negativo come una lista Python: conversione esplicita in lista nel solo suggerimento, senza modificare il modello.
- generatore-py/dati era ignorata dalla regola dati/ esistente: classificazione.json incluso esplicitamente nel commit, senza cambiare .gitignore.

FINE BLOCCO 3
