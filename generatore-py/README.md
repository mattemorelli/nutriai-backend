# Generatore Python — blocco 3b, varietà del menu

Il servizio richiede Python 3.14: OR-Tools 9.15.6755 dispone della wheel macOS arm64 cp314 usata dal .venv; il Python 3.15 del Mac resta al suo posto. Versioni fissate in requirements.txt. Brief in brief/blocco-3.md e brief/blocco-3-quote.md; decisioni precedenti in brief/blocco-2.md e decisioni-blocco-2.md.

Un solo modello CP-SAT integrale per tutti i sette giorni contiene i vincoli del blocco 2 e aggiunge ripetizioni, quote CREA 2018, amido unico, olio minimo e limite giornaliero per ingrediente. Regole e fonti sono copie offline in quadrio_gen/regole.py. Le quote dei legumi non hanno massimo; i formaggi sono distinti da latte e yogurt tramite l'ancora proteica della ricetta base. Il minimo di un intero gruppo non gradito preferibile è zero. Tutti i candidati compatibili con le regole restano nel modello.

La funzione obiettivo aggiunge, nell'ordine: evitare non graditi, distanza dall'obiettivo proteico, distanza dalla fibra, distanza dalle frequenze consigliate, modelli e alternanza, health_score, calorie e piccolo peso casuale. Pesi dichiarati in regole.py. La preferenza dichiarata per un gruppo intero penalizza anche crostacei/molluschi nel gruppo pesce e ogni portata classificata nel gruppo; tutti restano candidati del modello. Proteine e fibra usano lo scostamento assoluto; la fibra segue max(25 g, energia reale × 0,014). Sono preferenze, non nuovi vincoli.

Un suggerimento deterministico costruisce il punto iniziale dell'intera settimana, ribilancia le quantità nei limiti ammessi e può sostituire una o due portate compatibili. Non modifica candidati, domini, vincoli o obiettivo e non fissa variabili. La scelta di gruppi, giorni e piatti nel suggerimento non diventa una regola del modello. CP-SAT deve comunque accettare tutto il piano. Le risposte FEASIBLE non certificano l'ottimo globale delle preferenze.

Un solo fattore per tutti gli ingredienti non olio, in millesimi. Olio in milligrammi, fra il minimo prescritto e la quantità proporzionale; mai sopra. porzione_g è la somma dei grammi reali, entro 0,5–2 volte il peso base. Coefficienti nutrizionali a scala 100000000, con margini tecnici dichiarati. Dopo il solve tutti i vincoli sono ricontrollati sui grammi reali con frazioni esatte. Nessun piano che fallisce il ricontrollo viene restituito.

Un worker, seme uint32 originale nel JSON e seme CP-SAT modulo 2147483648. Budget deterministico 0,1 con punto ammissibile, 2 per ripararlo, 3 senza suggerimento; nessuna scomposizione della settimana. UNKNOWN non prova impossibilità: ricerca_esaurita è vero soltanto per INFEASIBLE.

Durante la generazione si leggono soltanto fotografia e classificazione locale legata al suo SHA-256, mai soglie o criteri del giudice. Metadati calcolati da Python. L'adattatore passa il JSON senza completamenti, con ambiente del figlio PATH e TZ; la rete è bloccata all'avvio.

Test da generatore-py: .venv/bin/python -B -m pytest -p no:cacheprovider. Dal backend: node --test generatore-py/tests/adattatore.test.cjs generatore-py/tests/quote.test.cjs generatore-py/tests/h4.test.cjs e node --test banco/test/*.test.js. Dopo il banco: QUADRIO_RISULTATI=<risultati.json> node --test generatore-py/tests/metadati108.test.cjs.

Esecuzione: npm run banco -- --adattatore python --semi 101,202,303 --catalogo banco/catalogo/2026-11-03-2F.json.

Il tempo_ms include lettura/hash, costruzione, suggerimento, tutte le risoluzioni necessarie della stessa settimana, formato e ricontrolli; esclude import delle librerie, avvio del processo e valutazione Node. Il resoconto finale documenta H1–H6, tempi, preferenze e controllo manuale.

## Blocco 4

Il minimo di una quota è zero per qualunque scelta sulla categoria omonima, di qualunque severità; alimento singolo e soli crostacei/molluschi non azzerano pesce. Allergie e intolleranze trasferiscono la consigliata ai legumi. Massimi, divieti e tutti gli altri criteri restano invariati. Fonte: brief/blocco-4.md, decisione di progetto del 3 novembre 2026.

Quando il modello completo è INFEASIBLE, viene ricostruito lo stesso sistema di regole con tutti i candidati strutturalmente compatibili della fotografia, incluse le ricette escluse dai filtri di scelte, Italia, tempo, pane e trasportabilità. Ogni regola è allora attivata da un'assumption. Il percorso ordinario mantiene i filtri equivalenti con tutte le regole attive, per rispettare il limite dei piani. I test confrontano le regole e controllano l'intero assegnamento delle controprove.

Il nucleo sufficiente restituito da CP-SAT viene ridotto per inclusione: i gruppi esterni al nucleo sono spenti, poi si toglie ciascun gruppo e si ricontrolla. Ogni controllo usa lo stesso budget deterministico di 1,0, un worker e nessun obiettivo; con calorie attive viene usata la linearizzazione del risolutore; non si confonde UNKNOWN con impossibilità. In caso di UNKNOWN il gruppo rimane e minimo_dimostrato è false. Quando è true, ogni gruppo è necessario al nucleo, senza pretendere il numero minimo di gruppi fra tutti i nuclei possibili.

Il motivo v1 ha codice vincoli_in_conflitto, gruppi, minimo_dimostrato e spiegazione, con frasi italiane da regole.py. Nessuna modifica al formato congelato del banco. I limiti massimi vengono separati dai minimi per ogni quota. La struttura obbligatoria dei pasti resta sempre attiva. Nelle sole controprove senza il gruppo porzioni il fattore ha dominio tecnico fino a 100, mentre nei piani restano 0,5–2 e tutti i tetti approvati. Le accelerazioni diagnostiche sono conseguenze dei coefficienti e della disponibilità, guardate dalle assumptions da cui dipendono.

I sei casi I3 sono temporanei nei test; profili.json resta invariato. Il calendario opzionale pranzo_fuori_giorni consente il caso temporaneo di sette pranzi fuori; senza questo campo il booleano conserva i soli feriali. I piani ordinari devono restare entro 10 s, le risposte impossibili con spiegazione entro 30 s nelle verifiche del brief.


## Varietà del menu — blocco 3b

Fonte: brief/blocco-3b.md e decisione di progetto del 3 novembre 2026. Ogni piatto compare al massimo due volte per preparazione nella settimana e una volta nel giorno. Gli avanzi non contano come preparazioni, ma contano nel giorno. Restano i limiti precedenti per le portate principali. Sono esclusi soltanto i cinque dish_id di pane semplice esplicitati in regole.py. La media calorica è entro il 3%, il giorno entro il 10%. Preferenze e pesi del blocco 3 restano invariati.

Il suggerimento aritmetico mira al 100% e pianifica anche le quote dei pasti avanzati. Per i cataloghi con poco margine energetico, una proiezione necessaria della stessa settimana suggerisce soltanto le scelte: conserva tutti i candidati ammessi, usa un seme tecnico fisso 0 e un budget deterministico 4. Il modello integrale conserva il seme richiesto, tutte le quantità e le scelte libere e l'obiettivo originale. Nessuna soluzione della proiezione è restituita come piano: deve passare il CP-SAT integrale e il ricontrollo sui grammi reali. Se una maggiorazione matematica dimostra che il 100% non è raggiungibile, massimizzare l'energia avvicina a quel target; non viene imposto un target inferiore.

Le maggiorazioni energetiche sono intere e arrotondate soltanto verso l'alto: non sono i nutrienti del piano. Un certificato aritmetico può aggiungere al CP-SAT solo una conseguenza necessaria, guardata da tutte le sue premesse. UNKNOWN conserva sempre il suo significato di ricerca non conclusa. Nessuna soglia nutrizionale viene aggiunta o cambiata da questi calcoli.

Nelle controprove si possono propagare gli zeri già imposti dai gruppi attivi: non si esclude una ricetta ammissibile. Il completamento aritmetico delle quantità è un suggerimento, mai un vincolo. Ogni testimone SAT viene confermato sul modello integrale originale, con tutte le scelte e quantità libere. Una proiezione INFEASIBLE fornisce una conseguenza dimostrata, riconfermata sul modello integrale. I soli interruttori dei gruppi sono impostati come richiesto dalla controprova.

Ogni controprova ha budget deterministico 1 per il modello integrale e, quando necessario, 2 per la ricerca automatica della proiezione più 4 per quella lineare. L'ordine dei due tentativi dipende dal tipo di gruppo rilassato; i budget sono gli stessi. Le quote si controllano prima per ridurre il nucleo. Il limite di tempo complessivo della risposta impossibile resta 30 secondi; i piani restano entro 10 secondi.

ModelloCP registra soltanto gli indici dei vincoli booleani per leggerli più velocemente; un test confronta il proto con la classe OR-Tools originale, identico vincolo per vincolo. I vettori nativi vengono letti per indice per evitare il costo dell'eccezione di fine sequenza. I risultati e le prove definitive di J1–J5 sono nel resoconto del blocco 3b.

Le sole durate deterministiche nella diagnostica sono esposte al millesimo: i contatori di OR-Tools possono variare di circa 1e-7 fra processi distinti. I budget usano i valori nativi; tempo_ms rimane quello misurato. Grammi e nutrienti conservano il ricontrollo con frazioni esatte. Un test ripete anche il conflitto P07 e il piano P25 in due processi e confronta tutti i campi, escluso soltanto tempo_ms.


## ServizioA-B offline

Le fotografie con origine_offline passano da quadrio_gen.servizio_ab e quadrio_gen.ab;il percorso2Fstorico resta separato. Classificazione perSHA256della fotografia in dati/classificazione-SHA.json. Nessun accesso al banco durante la generazione;il replay delle prove è un programma distinto richiamato dal giudice.

Le stime micronutrienti eNULLvengono dalla fotografia;nel piano si riportano minimi noti e percentuale di grammi ignoti. UNKNOWN non viene presentato come impossibilità dimostrata:ricerca_esaurita=false e il banco non promuove il risultato.

La colazione componibile usa ingredienti noti,scelte separate e porzioni reali;il formato unisce latte/yogurt,base efrutta in una colazione con componenti_colazione. Gli attrezzi sono gli opzionali dellaUI;fornelli/pentole restano impliciti.

Per A-B un timeout o una prova incompleta restituisce stato_ricerca=ricerca_inconclusa,ricerca_esaurita=false. Il protocollo v1 congelato ammette solo piano/impossibile e conserva il contenitore negativo esito=impossibile;questo non dimostra impossibilità. Solo otto passi consecutivi con prove INFEASIBLE e nuclei minimi autorizzano stato_ricerca=impossibilita_dimostrata. Il banco resta congelato e boccia ogni ricerca inconclusa.
