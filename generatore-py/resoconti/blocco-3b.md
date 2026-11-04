# Resoconto completo — BLOCCO 3b, varietà del menu

34 profili su 36 PASSANO con tutti e tre i semi; P07 e P34 sono IMPOSSIBILI DICHIARATI sui tre semi, con spiegazione minima dimostrata. Zero FALLISCE e zero errori. Sono 102 piani promossi e 6 risposte impossibili, per 108 generazioni effettive.

Branch `generatore-python`; partenza `96a3cbc`. PARTE 0 `d065cce2117193b2ad4313ba946405fca754d8c1`; codice `7c3fe058bd5a93a2f95518763c18097a2f221ab1`. Il commit dei risultati e del presente resoconto segue quello del codice, come richiesto. La fotografia resta la 2F, SHA-256 `bf1d4b2af99b808ec9622cbdbac6fecc36047940c6d02ec1a4c0e76080dc4240`. Nessuna lettura SQL, nessuna scrittura nel database, nessuna nuova fotografia.

## PARTE 0 — banco

Implementati i criteri rigidi varieta_settimanale (massimo due preparazioni per dish_id, avanzi esclusi) e varieta_giornaliera (massimo una presenza per dish_id, avanzi compresi). Restano i limiti precedenti per primi, secondi e piatti unici. Media calorica portata da ±5% a ±3%; giorno invariato a ±10%. Fonte di queste sole modifiche: decisione di progetto, 3 novembre 2026.

Soltanto questi cinque piatti di pane semplice sono esclusi dai due nuovi criteri:

| dish_id | Nome nella 2F |
| --- | --- |
| 310c3710-c4ed-44eb-930d-e9de7413d218 | Pane integrale |
| 3831a467-9568-4f68-9a3d-0dd610a80ab3 | Pane integrale |
| 40cc7014-35fb-4703-8e72-dd0a67d7488e | Pane |
| 950107bb-00a2-4b6b-9983-b01e4f8c779e | Pane senza glutine |
| bbbbbbbb-0000-0000-0000-000000000001 | Pane comune |

Pane carasau, pane di segale, friselle, gallette e simili restano soggetti alla varietà. I tetti degli ingredienti e il divieto del gruppo pane a colazione restano quelli congelati.

Rivalutati senza generare nuovamente i 216 piani degli archivi vecchio 2026-11-03-2200 e Python blocco 4 2026-11-03-2204. Gli altri 16 criteri conservano identici esiti, violazioni e misure; nessun grammo o piano è cambiato. Il vecchio viola la nuova varietà settimanale in 36 profili e quella giornaliera in zero. Python 4 viola la media calorica in 29 profili, la varietà settimanale in 35 e quella giornaliera in 32; con il nuovo giudice passa un solo profilo. Prova: confronto16.json e test storico della varietà.

## J1–J5

- **J1 VERO.** Il commit della PARTE 0 precede il commit del generatore e contiene soltanto banco e brief. Rivalutazione degli altri 16 criteri identica. Il giudice del banco è invariato dal commit d065cce.
- **J2 VERO.** 36 profili × 3 semi, senza salti o duplicati: 102 piani PASSANO tutti i 19 criteri; 6 risposte impossibili hanno minimo dimostrato. Ogni profilo mantiene lo stesso tipo di esito sui tre semi.
- **J3 VERO.** 37 test pytest passati, 4 test Node passati, 59 test del banco passati; verifica metadati su tutte le 108 generazioni passata. Riproducibilità dei JSON completi, escluso soltanto tempo_ms, su P01, P20, P25, P07, P34, P17 e sul P31 temporaneo assoluto; semi uint32 0, 2147483648 e 4294967295 verificati. Rete bloccata, ambiente ripulito, nessuna lettura runtime del giudice. Sei conflitti storici ancora impossibili e minimi, con ogni assegnamento delle controprove controllato integralmente. Anche i nuovi conflitti P07/P34 hanno testimoni per ogni rimozione, controllati vincolo per vincolo e sui nutrienti dalla fotografia.
- **J4 VERO per confronto e misure su tutti i piani effettivamente prodotti.** Rigenerati README e settimane complete P04, P08, P20, P07, P18, seme 101. Le misure coprono 102 piani, non 105+: due profili impossibili ammessi da J2/J5 producono sei spiegazioni anziché menu. Nessun piano è stato inventato per raggiungere il numero ipotizzato nel brief.
- **J5 VERO.** I profili impossibili sono due, P07 e P34, quindi non si supera la soglia di arresto di più di tre.

I sei conflitti temporanei conservati sono: P17 con vecchio minimo uova 1 e allergia alle uova; P31 con legumi assoluti; cena di 5 minuti; 200 kcal con peso 120 kg; vegetariano con glutine, lattosio, frutta a guscio e legumi esclusi; sette pranzi fuori e un solo giorno di cucina. Restano fattibili i controlli positivi da 1200 kcal/120 kg e vegetariano con tre restrizioni senza esclusione dei legumi.

## Punteggio per criterio

Numero di profili, su 36, con almeno una violazione sui tre semi. I due profili impossibili sono NON VALUTABILI: gli zero della nuova colonna si riferiscono ai 34 profili con piano.

| Criterio rigido | Vecchio rivalutato | Python 4 rivalutato | Python 3b |
| --- | --- | --- | --- |
| scelte_utente | 0 | 0 | 0 |
| calorie | 0 | 29 | 0 |
| proteine_minime | 0 | 0 | 0 |
| porzioni | 36 | 0 | 0 |
| olio | 36 | 0 | 0 |
| pane | 33 | 0 | 0 |
| sale | 0 | 0 | 0 |
| saturi | 0 | 0 | 0 |
| tempo | 30 | 0 | 0 |
| ripetizioni | 6 | 0 | 0 |
| solo_italia | 0 | 0 | 0 |
| quote | 32 | 0 | 0 |
| spuntini | 20 | 0 | 0 |
| modelli | 35 | 0 | 0 |
| amido_unico | 19 | 0 | 0 |
| olio_minimo | 0 | 0 | 0 |
| ingrediente_giornaliero | 17 | 0 | 0 |
| varieta_settimanale | 36 | 35 | 0 |
| varieta_giornaliera | 0 | 32 | 0 |

## Perché P07 e P34 sono impossibili

Entrambi richiedono 3500 kcal. Il nuovo minimo della media è 3395 kcal. Una maggiorazione energetica ricavata dagli stessi ingredienti, tetti, tempi e disponibilità dà già non più di 3381,1523 kcal medie con le sue premesse: è un limite superiore, non un massimo trovato per tentativi. Il CP-SAT completo conferma INFEASIBLE. La riduzione del nucleo dimostra inoltre che il massimo del pesce non serve al conflitto.

Il nucleo minimo finale, uguale nei sei casi, contiene: `solo_italia`, `porzioni`, `olio`, `calorie`, `tempo`, `ripetizioni`, `spuntini`, `modelli`, `amido_unico`, `varieta_settimanale`. Togliendo ciascuno dei dieci gruppi esiste una settimana: i test ne controllano l’intero assegnamento e ricalcolano i nutrienti dalla 2F. UNKNOWN non viene contato come prova.

## Varietà e calorie

Presenze: tutte le portate servite, compresi avanzi e pane semplice. Preparazioni controllate: esclusi soltanto avanzi e i cinque pani semplici. I limiti precedenti delle portate principali restano attivi.

| Slot | Presenze massime vecchio | Python 4 | Python 3b | Preparazioni controllate Python 3b |
| --- | --- | --- | --- | --- |
| colazione | 7 | 7 | 4 | 2 |
| primo | 1 | 3 | 3 | 1 |
| secondo | 3 | 4 | 3 | 1 |
| contorno | 1 | 10 | 6 | 2 |
| spuntino | 3 | 3 | 2 | 2 |

| Misura | Vecchio | Python 4 | Python 3b |
| --- | --- | --- | --- |
| Piatti diversi medi per settimana | 38.815 | 39.556 | 43.304 |
| Media kcal / fabbisogno: minimo | 98.4186% | 95.0009% | 97.2369% |
| Media kcal / fabbisogno: mediana | 99.8373% | 96.5971% | 99.5282% |
| Media kcal / fabbisogno: massimo | 100.1175% | 99.8524% | 100.0040% |

I massimi oltre due hanno la causa prevista: Yogurt con cereali e banana compare quattro volte in P29/101, con due preparazioni e due avanzi; primi e secondi arrivano a tre con una preparazione e due avanzi. Il contorno massimo è Pane senza glutine, sei volte in P13/303, uno dei cinque pani esenti.
I piatti distinti sono contati per dish_id. Le percentuali sono prima mediate sui tre semi di ogni profilo; minimo, mediana e massimo sono poi calcolati fra i profili con piano. Tutti i valori dei nutrienti nei controlli provengono dai grammi reali e dai valori della fotografia; gli arrotondamenti qui e nei menu sono soltanto di presentazione.

| dish_id | Piatto | Slot | Presenze |
| --- | --- | --- | --- |
| 0e1b7e2e-769e-4dbb-aded-fee28989712f | Polenta | contorno | 186 |
| c0000003-0000-0000-0000-000000000001 | Banana e mandorle | spuntino | 175 |
| c6059f08-b918-4137-9e01-d167c0d66e42 | Macedonia con yogurt di soia | colazione | 173 |
| b5a00001-0000-0000-0000-000000000012 | Frutta secca mista (mandorle e noci) | spuntino | 169 |
| f3000001-0000-0000-0000-000000000007 | Insalata di carote e arance | contorno | 169 |
| f5000001-0000-0000-0000-000000000006 | Banana e noci | spuntino | 166 |
| 64be79c2-797d-45be-b728-cc9896e46c73 | Pane carasau | contorno | 161 |
| 5c26e1c4-ebd3-4777-841a-21c6d4dd66f2 | Couscous integrale | contorno | 159 |
| a3900001-0000-0000-0000-000000000013 | Broccoli e mandorle | contorno | 154 |
| a5900001-0000-0000-0000-000000000006 | Cachi e noci | spuntino | 153 |

## Tempi

Minimo / mediana / massimo in secondi; tempo_ms include fotografia e hash, costruzione, suggerimenti, risoluzioni, eventuale spiegazione, formato e ricontrollo. Sono esclusi avvio/import del processo e giudizio Node, come negli archivi precedenti.

| Insieme | Minimo / mediana / massimo (s) |
| --- | --- |
| 108 casi Python 3b | 1.329803/2.374208/27.158072 |
| 102 piani Python 3b | 1.329803/2.303704/4.007605 |
| 6 impossibili Python 3b | 26.966438/27.086042/27.158072 |
| 108 casi vecchio | 0.215025/0.828325/6.192709 |

## Ricontrolli e scelte di implementazione

Le proteine minime rigide passano in tutti i 714 giorni. L’obiettivo proteico preferito più alto è raggiunto in 473 giorni; in 3 giorni la fibra resta sotto il consiglio registrato. Sono preferenze e misure non rigide, con pesi invariati; una soluzione FEASIBLE non è una prova di ottimo globale. Il controllo storico degli attrezzi resta registrato e disattivato: nessun nuovo criterio è stato spento.

Ricontrollati indipendentemente tutti i 102 piani, 714 giorni, 6030 portate e 18311 ingredienti. Formula proporzionale per ogni ingrediente non olio, unico fattore per portata; olio mai sopra il proporzionale; massa reale entro metà e due volte il peso base; somma grammi uguale alla porzione. Ricalcolati tutti i nutrienti dalla fotografia, verificati tetti, pane, olio minimo/per pasto/per giorno, sale e saturi giorno/settimana, proteine, quote, modelli, tempi, trasporto, avanzi, ripetizioni, varietà e ingredienti per giorno.

Olio ridotto in 2800 portate; riduzione media 7.934371 g e massima 23.000000 g. Nessuna riduzione o aumento indipendente degli altri ingredienti.

- Il punto iniziale mira al 100%, con riequilibrio fra giorni e preparazioni per gli avanzi. Preferenze e pesi restano esattamente quelli precedenti; i premi usati per cercare un suggerimento non diventano vincoli o pesi nuovi del modello integrale.
- Resta un modello integrale per l’intera settimana. Le proiezioni necessarie sono aiuti al suggerimento e alle controprove; non restituiscono piani al posto del modello integrale. Tutte le scelte e quantità ammissibili restano libere. Nelle controprove si possono eliminare soltanto zeri già obbligatori per i gruppi attivi, e si impostano soltanto gli interruttori delle regole come richiesto dal controllo.
- Una risposta SAT di una proiezione non basta: il testimone passa il modello integrale. Le conseguenze di impossibilità sono dimostrate e riconfermate sul modello completo. I coefficienti maggiorati delle proiezioni non vengono mai scritti come nutrienti del piano.
- La proiezione del suggerimento usa seme tecnico 0; il modello completo riceve il seme richiesto. Nei casi calorici stretti menu di semi diversi possono coincidere. La varietà richiesta riguarda la singola settimana; non è stata inventata una regola fra esecuzioni.
- Letture e coefficienti sono memorizzati per evitare calcoli ripetuti. L’indice dei vincoli booleani produce un proto identico alla classe OR-Tools originale, verificato con test. Le letture per indice evitano il costo delle eccezioni di fine sequenza nei vettori nativi.
- Le sole durate diagnostiche sono esposte al millesimo per eliminare differenze dei contatori di circa 1e-7 fra processi. La prima prova mostrava differenze di circa 1e-16; la successiva ha mostrato che nove decimali non bastavano per P25. I budget usano i valori nativi; tempo_ms resta misurato. Le due campagne preliminari sono conservate nella cartella di lavoro; quella definitiva è stata rieseguita dopo la correzione. Nutrienti e grammi non vengono arrotondati da questa modifica.
- I budget dei tentativi diagnostici sono dichiarati: 1 per la verifica integrale, 2 per la ricerca automatica necessaria e 4 per quella lineare. Nessun limite nutrizionale è stato ricavato da questi numeri tecnici. I tempi complessivi restano quelli misurati sopra.
- Nessun file JS esistente del backend fuori da banco/, profilo, formato, fotografia o brief precedente modificato. Verificati 376 file protetti e i 12 ricette-cook, invariati e fuori dai commit. Criteri e soglie del giudice restano congelati dopo la PARTE 0.

## Test modificati, errori e correzioni durante il lavoro

- Banco: i test storici 2C/2D ora attendono ±3%, come approvato. Il vecchio test delle quote esclude dal confronto la sola nuova modifica calorica autorizzata; il nuovo test di varietà confronta invece esplicitamente tutti gli altri 16 criteri, quote comprese, sui due archivi. Aggiunti casi che passano e violano le nuove regole, gli avanzi e l’esenzione dei soli cinque pani.
- Adattatore: il caso positivo passa da P07 a P20 perché P07 è ora un conflitto reale. L’asserzione copre tutti i 19 criteri. P07 non perde copertura: ha un nuovo test forte del conflitto minimo e di ogni testimone.
- test_generazione: intervallo della media P01 da 1425–1575 a 1455–1545, cioè il nuovo ±3%. Riproducibilità, formula nutrizionale, rete bloccata e semi uint32 invariati.
- Nuovo test fra processi distinti per il conflitto P07 e il piano P25: confronto di tutti i campi escluso soltanto tempo_ms. Nessun campo diagnostico viene rimosso dal test.
- test_conflitti: tutte le verifiche e i sei casi storici conservati; resa più veloce soltanto la lettura dei vettori, aggiunti controlli indipendenti delle due varietà. Nuovi test per varietà, proto identico e i due conflitti calorici, con limite aritmetico confrontato con testimoni reali. Nessun test di accettazione allentato.
- Le prove di costruzione hanno trovato UNKNOWN, tempi eccessivi e suggerimenti non validi: non sono mai stati trasformati in promozioni o in prove di impossibilità. Una prova delle quantità con rapporti uguali ha prodotto divisione per zero; quel tentativo è stato rimosso. Il test da 1200 kcal ha individuato la causa: un confronto con None premiava il gruppo nullo quando mancava un suggerimento di calendario; corretto il controllo della presenza della chiave. La controprova con olio rilassato è stata portata al medesimo percorso di completamento e verifica integrale.
- Corretti autonomamente percorsi di log cercati dalla cartella sbagliata, uno script con enum OR-Tools non serializzabile e una riga vuota finale segnalata da git diff --check. Una ricerca ha inizialmente usato il nome cli.js, mentre il comando effettivo è esegui.js; corretto il riferimento. Nessun errore di comando è stato considerato un test fallito da ignorare; i test finali sono passati.

## File nel repository

- `banco/criteri.js`: due criteri di varietà; media calorica letta dalla soglia approvata.
- `banco/risultati/2026-11-03-2311-rivalutazione3b-varieta/confronto16.json`: prova di identità dei 16 criteri.
- `banco/risultati/2026-11-03-2311-rivalutazione3b-varieta/python4-rivalutato.json`: archivio rivalutato, con piani originali invariati.
- `banco/risultati/2026-11-03-2311-rivalutazione3b-varieta/riassunto.md`: riepilogo delle rivalutazioni.
- `banco/risultati/2026-11-03-2311-rivalutazione3b-varieta/vecchio-rivalutato.json`: archivio rivalutato, con piani originali invariati.
- `banco/risultati/2026-11-04-1744/confronto-precisione.json`: identità di piani e giudizi fra i commit, escluse soltanto le durate.
- `banco/risultati/2026-11-04-1744/esecuzione.log`: comando completo e avanzamento dei 108 casi.
- `banco/risultati/2026-11-04-1744/integrita.json`: hash dei 376 file protetti, dei 12 cook e del codice.
- `banco/risultati/2026-11-04-1744/misure-confronto.json`: conteggi dei criteri e misure complete di varietà, calorie e tempi.
- `banco/risultati/2026-11-04-1744/pytest.log`: esito dei 37 test Python.
- `banco/risultati/2026-11-04-1744/riassunto.md`: tabella completa dei profili e dei semi.
- `banco/risultati/2026-11-04-1744/riproducibilita.json`: prove del JSON identico escluso soltanto tempo_ms.
- `banco/risultati/2026-11-04-1744/risultati.json`: risultati effettivi delle 108 generazioni.
- `banco/risultati/2026-11-04-1744/test-banco.log`: esito dei 59 test del banco.
- `banco/risultati/2026-11-04-1744/test-metadati108.log`: uguaglianza dei metadati in tutte le 108 generazioni.
- `banco/risultati/2026-11-04-1744/test-node.log`: esito dei quattro test Node richiesti.
- `banco/risultati/2026-11-04-1744/verifiche-piani.json`: ricontrollo indipendente di tutti i grammi e nutrienti.
- `banco/soglie.json`: massimi 2/1, cinque esenzioni e media ±3%, con fonte della decisione.
- `banco/test/2c.test.js`: aspettativa calorica aggiornata alla decisione approvata.
- `banco/test/2d.test.js`: aspettativa calorica aggiornata alla decisione approvata.
- `banco/test/quote-3b.test.js`: confronto storico compatibile con la sola nuova modifica calorica autorizzata.
- `banco/test/varieta-3b.test.js`: casi sintetici, pani esenti e identità degli altri 16 criteri.
- `generatore-py/DA-FARE.md`: stato conclusivo del blocco e problemi precedenti conservati.
- `generatore-py/README.md`: regole, suggerimenti, prove e budget del blocco 3b.
- `generatore-py/brief/blocco-3b.md`: brief salvato parola per parola prima delle modifiche.
- `generatore-py/confronto/P04.md`: settimana completa vecchio/Python, seme 101.
- `generatore-py/confronto/P07.md`: settimana completa vecchio/Python, seme 101.
- `generatore-py/confronto/P08.md`: settimana completa vecchio/Python, seme 101.
- `generatore-py/confronto/P18.md`: settimana completa vecchio/Python, seme 101.
- `generatore-py/confronto/P20.md`: settimana completa vecchio/Python, seme 101.
- `generatore-py/confronto/README.md`: confronto e misure complessive.
- `generatore-py/quadrio_gen/bilancia_suggerimento.py`: scambi fra giorni nel solo punto iniziale.
- `generatore-py/quadrio_gen/certificato_energia.py`: maggiorazioni matematiche necessarie dell’energia.
- `generatore-py/quadrio_gen/conflitti.py`: riduzione del nucleo e controprove integrali con proiezione necessaria.
- `generatore-py/quadrio_gen/energia_disponibile.py`: limiti energetici necessari per il suggerimento.
- `generatore-py/quadrio_gen/modello.py`: varietà, calorie, inviluppi equivalenti e percorso di soluzione.
- `generatore-py/quadrio_gen/modello_cp.py`: indice tecnico dei soli vincoli booleani, proto invariato.
- `generatore-py/quadrio_gen/obiettivo.py`: memorizzazione dei limiti dei termini, preferenze e pesi invariati.
- `generatore-py/quadrio_gen/quantita_suggerimento.py`: completamento aritmetico delle quantità proposte, senza fissarle.
- `generatore-py/quadrio_gen/regole.py`: decisione di varietà, fonte, target 100% e budget tecnici dichiarati.
- `generatore-py/quadrio_gen/rilassamento_conflitti.py`: proiezione necessaria dei vincoli booleani della settimana.
- `generatore-py/quadrio_gen/ripara_suggerimento.py`: riparazioni e ricostruzione completa del punto iniziale.
- `generatore-py/quadrio_gen/suggerimento.py`: target 100%, varietà e pianificazione delle quote degli avanzi.
- `generatore-py/quadrio_gen/suggerimento_conflitti.py`: suggerimenti rispettando i soli gruppi attivi della controprova.
- `generatore-py/quadrio_gen/suggerimento_sat.py`: suggerimento globale deterministico; tutte le decisioni integrali libere.
- `generatore-py/quadrio_gen/varieta.py`: vincoli settimanali/giornalieri e ricontrollo esatto.
- `generatore-py/quadrio_gen/verifica_settimana.py`: aggiunge il ricontrollo delle due varietà.
- `generatore-py/quadrio_gen/vincoli_settimana.py`: letture tecniche e ausiliari diagnostici, regole precedenti conservate.
- `generatore-py/resoconti/blocco-3b.md`: presente resoconto completo.
- `generatore-py/tests/adattatore.test.cjs`: caso positivo P20 e asserzione di tutti i 19 criteri.
- `generatore-py/tests/test_conflitti.py`: controllo integrale più rapido e verifiche aggiuntive di varietà.
- `generatore-py/tests/test_generazione.py`: nuova media ±3%, altri controlli invariati.
- `generatore-py/tests/test_proiezione.py`: proto identico, minimi P07/P34 con testimoni e riproducibilità P07/P25 fra processi.
- `generatore-py/tests/test_varieta.py`: casi di varietà, esenzioni, avanzi, fonte e pesi invariati.

Gli script e gli esperimenti intermedi sono rimasti nella cartella di lavoro esterna al repository. I 12 ricette-cook non sono inclusi.

## Contenuto completo di DA-FARE.md

```markdown
# Da fare — generatore Python

- Blocco 3b concluso: 108 casi Python sulla 2F; 34 profili PASSANO sui tre semi, P07 e P34 IMPOSSIBILI con minimo dimostrato sui tre semi, zero FALLISCE ed errori. Varietà settimanale e giornaliera, media calorica ±3%, suggerimento al 100%. Risultati banco/risultati/2026-11-04-1744; massimo piani 4,007605 s, impossibili con spiegazione 27,158072 s. Confronto e prove J1–J5 nel resoconto del blocco 3b.

- Esito storico del blocco 4: 108 casi Python sulla 2F, tutti i 36 profili PASSANO, zero impossibili e zero FALLISCE; sei conflitti temporanei con minimo dimostrato. Confronto con i 108 casi vecchi in generatore-py/confronto. Risultati Python banco/risultati/2026-11-03-2204, massimo 7,490907 s.

- Esito storico del blocco 3: 108 casi sulla 2F, 35 profili PASSANO, P17 IMPOSSIBILE sui tre semi, zero FALLISCE; H1–H6 verificati. Risultati definitivi in banco/risultati/2026-11-03-2055; massimo 7,563215 s.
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
```

Risultati definitivi: `banco/risultati/2026-11-04-1744`. Confronto: `generatore-py/confronto/README.md` e i cinque menu. Prove numeriche complete negli allegati JSON della cartella di esecuzione.

FINE BLOCCO 3b
