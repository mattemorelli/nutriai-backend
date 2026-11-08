# Notte — avanzamento del5novembre2026

Il lavoro prosegue. Database mai contattato né scritto in questa modalità;server.js,genera.js eapp invariati. Caffeinate attivo per il lavoro in corso.

- PARTE0già completata,non rifatta.
- PARTE1offline completata:2G,backup e verifica indipendente;calcio/ferro/zinco coperti sul99,98%dei grammi;folati sul99,53%ma solo misurati per due alimenti obbligatori ancora senza dato.
- PARTE2completata:giudice a livelli,52estremi,criteri congelati.
- PARTE3implementata e banco completo264esecuzioni registrato:29/36profili e43/52estremi passano tutti i semi;0errori;28singole ricerche ancora inconcluse. K4FALSO.
- Varietà:P21,E10,E15,E24sotto50%in almeno una coppia di semi. P95circa20,19s,da correggere. K5FALSO.
- PARTE4avviata:65536combinazioni dei filtri finiti e11206656casi con tutti i minuti10–180;2016famiglie e917504relazioni di monotonia verificate. Il minimo esatto dei nuovi piatti e la verifica con catalogo fittizio non sono ancora completati. K6FALSO.
- FASE2preparata soltanto nell'adattatore Cook offline:2test passano usando il validatore originale e0connessioni. Piatti nuovi0,scartati0,correzioni ricette0;2Hnon ancora costruita.
- FASE3su2Hnon eseguita.
- FASE4:documentato il passaggio del fabbisogno aggiornato;blocchi,sostituzioni,storico,riuso e prova di calibrazione ancora da completare.
- FASE5:1000profili casuali riproducibili preparati,seme20261105,data fissa;2test di rappresentabilità e riproducibilità passano. Banco1000e coppie esaustive ancora da eseguire.

Prove mirate:12testPython,9testgiudiceA-B,2testCookoffline,2testprofili casuali passano. I25test storici non ancora migrati restano segnalati;non sono stati nascosti.

Decisioni registrate integralmente in decisioni-notte.md;nel resoconto di chiusura saranno riportate anche qui.

Ripresa operativa attuale:ridurre i timeout senza cambiare i criteri;completare le prove minime per i casi strutturali(E29)e per gli estremi;poi correggere varietà,finirePARTE4e procedere con i lotti offline2H. Le richieste di sviluppo e i dati intermedi restano nello spazio work/della chat.

## Aggiornamento dopo la continuazione

Regressione1328:60esecuzioni,13/20profili passano tutti i semi,7falliscono,0errori. Tutti gli8profili ordinari selezionati passano. E29 è ricontrollato separatamente senza rigenerare:tre prove minime accettate in7,47–7,58s;il precedente archivio mantiene i timeout. Restano E01,E05,E06,E23,E51,E52 da risolvere.

Varietà corretta nei tre casi residui:nel banco1600 tutti e9i piani passano,diversità minima P21=64,3%,E10=50%,E24=50%. Da rifare il banco completo sul codice aggiornato.23test mirati Python passano. La ripetizione isolata dei due test storici falliti per tempo è passata;non equivale a una nuova esecuzione completa della suite storica.

Banco1604 completo sul codice1a7bdb2:33/36profili passano,3falliscono(P05/101,P15/202,P35/202,UNKNOWN),0errori. P95=18,44s,massimo19,79s. Nei33profili riusciti la varietà tra i tre semi è≥50%. ProvaP04 tra settimane:14principali nuovi su14,0ripetuti,tutti i criteri passano. Calibrazione:richiesta2250con vecchio profilo2400,media ottenuta2220,02kcal,criteri passati. Esiti completi conservati.

Preparazione lotti:validatore,backup e costruttore2Hofflinesu file più verifica indipendentePython;12test passano. Nessun piatto effettivo ancora aggiunto,nessuna2Hcreata. La preparazione non concludeFASE2.

## Revisione dei dati del sale

Il banco1649ha concluso36/36profili ordinari con tutti i semi e0errori,sulla vecchia2G. Non lo considero una certificazione sanitaria della revisione:il riesame con i valori corretti trova47giorni con sale noto≥5g e54giorni con sale non verificabile dei lupini.

Nuova fotografia2G-revisione-sale,hasha1d9f45b15afe4bb6f344449b5e34f52ef98ac1b80c84659ef0e0ddc1676649e:sei valori del sale ricalcolati da fontiUSDA,un riferimento del pepe corretto,tre succhi esclusi dai componenti di frutta fresca,sale dei lupini in salamoiaNULLcon sospensione esplicita delle ricette.2Goriginale eR1immutati. Verifica indipendente positiva,28testPython mirati e13test della filiera offline passano. Il banco definitivo deve ripartire da questa revisione.

Il banco sui dati del sale rivisti è completo:1717ordinari34/36con2ricercheUNKNOWN,0errori;1735estremi35/52PASSA,1impossibile dimostrato(E29),16FALLISCE,con2abortC++. P95ordinari15,41s,max19,77s;estremi19,77s,max24,55s(sui154piani restituiti). La regressione2103disattiva repair_hint:0abortsu6prove,restano ricerche inconcluse. Le soglie non sono cambiate.

Preparato il primo lotto reale di20ricette (10fredde,10calde),0scarti,0correzioni di ricette esistenti. Tutte20passano Cook,ruoli,voto econtrolli automatici;nessun alimento nuovo.2Hdi prova SHA d856c58196513c63632aa24d8046327d2132e34a142e7eed41684ba69d894766,verifica indipendente positiva. Rimangono carenze di6principali rapidi e2colazioni nel censimento dei filtri;non è il minimo globale.

## Ripresa 6 novembre 2026 — Claude Code dopo Codex

Ultimo commit letto come punto di partenza: be09ad2 (fase 4d, riuso protetto). Decisioni fino a FASE4d in decisioni-notte.md fino alla riga "pezzi e famiglia", tutte lette.

PASSO0 fatto: volume dati (/System/Volumes/Data) al 100%, circa 1,1-1,2 GB liberi secondo df sia prima sia dopo (la riduzione misurata a livello di file non si riflette in df; nessuna snapshot locale tmutil trovata, causa non accertata, non ho forzato nulla). Compressi gzip-9 i risultati.json di 32 esecuzioni standard del banco (tenute intatte le ultime 3 più le 4 cartelle di rivalutazione, un tipo a parte ciascuna): banco/risultati 916M→502M, verifica integrità con gunzip -t e cmp prima di ogni rm, zero errori. Rimosse 347 cartelle __pycache__/.pytest_cache rigenerabili. Cartelle Codex in ~/Documents/Codex: solo 10MB reali (resto sono file iCloud non scaricati, progetto video "Quadrio" estraneo a nutriai), lasciate intatte perché non pertinenti e di impatto nullo.

Stato ereditato confermato dai file del banco: 2H attuale, banco standard 2203 = 20/36 PASSA, 16 FALLISCE tutti per UNKNOWN a ~19,76s (nessuna impossibilità dimostrata); banco estremi 2223 = 42/52 PASSA, 10 FALLISCE stesso motivo, E29 FALLISCE a 15s (già impossibile dichiarato altrove con prova minima separata, qui il banco completo non lo riconferma come tale). K4 e K5 restano FALSE. 12 file ricette-cook*.json non tracciati in root lasciati fuori da git come da regola.

PASSO2 fatto: risolvi_ab(ab.py) ora usa num_workers=10(tutti i core)+interleave_search=True+share_binary_clauses=False, dimostrato deterministico empiricamente (sat_parameters.proto v9.15: "deterministic independently of num_workers"; stesso piano bit-a-bit su run ripetuti con stesso seme). 120 test pytest passano. Banco standard2H(2026-11-06-0033):21/36PASSA(era20/36),20generazioni fallite su108(erano25),nessuna regressione,p95=19,83s/max=19,92s. Banco estremi(2026-11-06-0057):42/52PASSA(invariato),22generazioni fallite su156(erano23),nessuna regressione. Il parallelismo aiuta ma non risolve i casi più vicini al confine di fattibilità (P11,P14,P25,P35 restano con più semi falliti;E29 resta FALLISCE nel banco perché risolvi_ab va in UNKNOWN prima di arrivare a provare INFEASIBLE,stesso limite già noto,non una regressione). K4/K5 restano FALSE,elenco completo profilo/seme/tempo delle ricerche inconcluse in decisioni-notte.md. Nessun criterio allentato.

Non tentata l'espansione del censimento4.1a giorni_cucina/calendario(PASSO3):non è un'estensione a bitmask semplice come dieta/allergie/attrezzi,perché il calendario interagisce con ripetizioni e avanzi(richiede ragionamento settimanale,non un filtro statico);un'estensione affrettata rischiava di produrre un numero sbagliato,peggio di non averlo. piatti-mancanti.md resta quello di ieri,corretto per il suo perimetro dichiarato;K6resta FALSO con lo stesso motivo già scritto.

PASSO4: il censimento dei quattro domini finiti non ha carenze numeriche (lotto01+02=28,minimo già raggiunto);scrivere altri piatti "mancanti" ora sarebbe lavoro non misurato, contro la regola "prima si misura,poi si decide,poi si scrive" di CLAUDE.md. Il lavoro reale in sospeso è la CORREZIONE di434piatti esistenti con almeno un difetto certo(fase-A/catalogo-difetti.json),zero corretti finora:è un compito distinto,grande,non iniziato stanotte.

PASSO5 parziale fatto: le10settimane leggibili in confronto/ sono rigenerate con gli archivi post-fix (0033standard,0057estremi),stesso codice del passo2,commit19cf565. Riuso ingredienti su P04/P08/P18:confermato75→75,62→62,58→58 anche a budget4x(10sinvece di2,5s,stesso tempo reale~1,5s,stesso esito):non è un problema di tempo o di peso,il minimize raggiunge l'ottimo provato quasi subito dato lo spazio di libertà concesso dai vincoli rigidi che bloccano i principali;nessun parametro cambiato.

Prova mirata di rimozione dei trucchi di suggerimento(punto_iniziale_ab,suggerimento_sat)su15delle20coppie ancora inconcluse del banco standard:14/15invariate,1/15migliorata(P24/101). Segnale troppo debole per una modifica senza banco completo di conferma(rischio sui profili ad alto kcal dove la proiezione fu introdotta apposta);codice non toccato,commite214afe.

In corso: banco dei1000profili casuali(seme20261105della generazione,esecuzione con un solo seme101per limiti di tempo-la metodologia a3semi richiederebbe ore;decisione dichiarata,non è una certificazioneK5)sul catalogo2H,in background,log/tmp/banco-1000-post-fix.log. Risultato e compressione ancora da riportare quando finisce.

Non fatto stanotte,dichiarato piuttosto che simulato:
- Espansione del censimento4.1a giorni_cucina/calendario(PASSO3):valutata,non tentata perché richiede modellare ripetizioni/avanzi,non un filtro statico a bitmask;un tentativo affrettato rischiava un numero sbagliato. piatti-mancanti.md non aggiornato perché nessuna novità reale da riportare;K6resta FALSO con lo stesso motivo di ieri.
- PASSO4"piatti mancanti":il censimento dei quattro domini finiti(dieta×allergie×attrezzi×tempo)non ha più buchi numerici dopo i lotti01+02(28piatti,minimo già raggiunto il5novembre). Scrivere altri piatti ora sarebbe lavoro non misurato,contro "prima si misura" diCLAUDE.md. La correzione dei434piatti esistenti con difetto certo(fase-A/catalogo-difetti.json)resta un compito distinto,grande,zero fatto:non l'ho iniziato perché il brief di stanotte chiedeva piatti MANCANTI,non correzioni,e inventare quel lavoro ora sarebbe scope creep non richiesto.
- Coppie esaustive oltre i4domini e la verificaAR su piani reali del censimento4.1(PARTE4.2ultima frase del brief):non tentate,stesso motivo di cautela sul calendario.

## Continuazione 6 novembre 2026 — misura dei 1000 profili, decisione di architettura, BLOCCO R

Banco dei 1000 profili casuali concluso (seme 20261105 della generazione, esecuzione con un solo seme di ricerca 101, catalogo 2026-11-06-2H, commit 19cf565 per il codice di generazione). Due esecuzioni consecutive per limiti di tempo di una singola sessione: R0001-R0569 (checkpoint banco/risultati/2026-11-06-0138) e R0570-R1000 (checkpoint banco/risultati/2026-11-06-1141), stesso catalogo, stesso codice, nessuna sovrapposizione, 1000/1000 id unici verificati.

Esito aggregato: 862 FALLISCE, 138 PARZIALE, 0 PASSA (0 PASSA è atteso con un solo seme: PASSA richiede tutti e tre i semi 101/202/303, qui ne gira solo uno; non è una certificazione K5). Zero errori di esecuzione.

Scoperta della misura: delle 862 FALLISCE, **tutte e 862** condividono lo stesso identico criterio e lo stesso identico motivo: criterio "concessioni", motivo "ricerca_non_conclusa" (il risolutore CP-SAT restituisce UNKNOWN prima di concludere la ricerca nel tempo concesso; non è una prova di impossibilità). Zero violazioni di qualunque altro criterio rigido (fibra, proteine, sale, saturi, varietà, attrezzi, ecc.) in tutte le 1000 generazioni: quando un piano viene trovato è sempre valido secondo il giudice. Tempo mediano per generazione 19,8s (coincide col muro di tempo già noto); 576/1000 generazioni hanno impiegato ≥19s; massimo 47,6s.

Lettura della misura: sui banchi piccoli e strutturati (36 profili ordinari, 52 estremi) il tasso di FALLISCE per lo stesso motivo era circa 55-60%; su un campione largo e casuale di 1000 profili il tasso è 86,2%. La causa non è mai una violazione di vincolo ma sempre e solo l'esaurimento del tempo prima che il risolutore concluda. K4 e K5 restavano già FALSI; questa misura non li cambia, ma mostra che il problema scala molto peggio del previsto su profili vari, non solo sui casi limite già noti.

**Decisione in chat del 6 novembre 2026 (Matteo): l'ottimizzazione del motore attuale (CP-SAT a variabili intere miste, selezione e grammi nello stesso modello) si interrompe.** La misura mostra un problema di architettura — un solo modello misto che decide insieme "quali piatti" e "quanti grammi" non scala sul tempo concesso su un campione largo e vario — non un problema di parametri, suggerimenti o parallelismo (già tentati: PASSO2 di ieri notte, decisioni-notte.md riga "parallelismo CP-SAT e determinismo"). Si passa al BLOCCO R: motore di ricerca a due livelli (Livello A CP-SAT booleano puro per la scelta dei piatti, Livello B programmazione lineare continua per i grammi), in un modulo nuovo, con il motore attuale mantenuto come percorso di riserva finché il banco non dimostra che il nuovo è migliore. Testo completo del brief in generatore-py/brief/blocco-R.md. Regole fisse invariate: nessuna scrittura DB, server.js/genera.js/app non toccati, banco/criteri.js e banco/soglie.json congelati (giudice indipendente), 12 file ricette-cook fuori commit, modalità autonoma con decisioni in decisioni-notte.md.

PASSO0 (spazio) fatto: `git gc` autorizzato esplicitamente stanotte (ieri era stato solo segnalato, non eseguito, per mancanza di autorizzazione — decisioni-notte.md riga ".git/objects a 281MB sciolti"). .git passato da 293M a 67M (tutti gli oggetti sciolti, 3789/299MB, ora impacchettati in 2 pack da 2772 oggetti/68MB); nessun oggetto tracciato toccato, operazione non distruttiva. df su /System/Volumes/Data passa da 3,0Gi a 3,2Gi liberi (99% pieno in entrambi i casi): il guadagno di spazio del repository non si riflette quasi per nulla a livello di volume, stesso fenomeno già osservato e non spiegato ieri notte (PASSO0, compressione dei risultati del banco) — non indagato oltre, fuori dal perimetro autorizzato stanotte.

## BLOCCO R — motore a due livelli, primo incremento (6 novembre 2026, in chat)

Brief completo in generatore-py/brief/blocco-R.md. Letti integralmente prima di scrivere codice: modello.py, vincoli_settimana.py, varieta.py, obiettivo.py, quote.py, regole.py, catalogo.py, metadati.py, nutrienti.py, formato.py, olio_minimo.py, ab.py (quest'ultimo solo per capire il perimetro, non ancora toccato). Commit 46bc9e5 (Livello A) e 58115ce (Livello B + ciclo).

**Fatto e verificato con test automatici, sul catalogo reale (banco/catalogo/2026-11-03-2F.json) e profili reali (banco/profili.json), motore di BASE (modello.py: non ancora la copertura AB di ab.py — vedi "non fatto"):**

- **Livello A** (`due_livelli/livello_a.py`): CP-SAT a sole variabili booleane. Porta la logica di pasto/modelli/avanzi/ripetizioni/ingrediente_giornaliero/quote/varieta (vincoli_settimana.py, varieta.py) e le preferenze booleane di obiettivo.py (non_graditi, voto_salute, quote_consigliate, alternanza modelli), senza nessuna variabile di quantità. Condizioni necessarie nuove sui nutrienti (calorie, proteine, sale, saturi, pane, per giorno e settimana), con coefficienti arrotondati per eccesso/difetto in modo da restare necessarie senza mai essere più strette del vero (dimostrato con l'algebra delle disuguaglianze nel codice, non solo per analogia col modello esistente). Espone aggiungi_taglio(). 3 test passano: trova una scelta ammissibile, riproducibile a parità di seme, il taglio esclude correttamente la combinazione precedente.
- **Livello B** (`due_livelli/livello_b.py`): LP continuo (OR-Tools GLOP) per i grammi, dato il modello (unico/completo/secondo_contorno) già deciso dal Livello A — questo elimina l'inviluppo "nonhi/z" del modello originale (modello.py righe 100-113), che esisteva solo perché lì il modello non sapeva ancora se il pasto sarebbe stato unico quando decideva i grammi: codice più semplice, non per caso (R5). olio_minimo (un min() di una costante e di una lineare, non esprimibile come singolo vincolo LP) risolto con la soglia nota per ricetta: fattore* = OLIO_MINIMO_G/proporzionale; sopra, basta il minimo costante; sotto (o nel caso misto, raro), fissato alla proporzione — sempre corretto verso criteri.js, a volte rinuncia a un po' di libertà. 2 test passano: il piano arrotondato passa il verificatore esatto esistente (formato.piano, non riscritto) e rispetta olio_minimo su tutte le ricette con olio del profilo di prova.
- **Ciclo** (`due_livelli/ciclo.py`): Livello A → Livello B; se il Livello B fallisce, localizza il taglio al singolo giorno risolvendo ogni giorno in isolamento (con un LivelloB limitato, senza vincoli di settimana), e solo se nessun giorno preso singolarmente è la causa esclude la settimana intera. Livello A INFEASIBLE con soli tagli validi e condizioni necessarie = impossibile dimostrato (la catena logica è nel docstring del modulo); tempo finito senza piano = ricerca inconclusa, mai impossibile. 3 test passano (incluso riproducibilità a parità di seme).
- **Scoperta mentre si misurava la convergenza** (non un bug del Livello B, una condizione necessaria mancante nel Livello A): `_fattori()` non limitava il fattore massimo in base al solo olio del piatto. Un piatto con 15g di olio a fattore 1 eccede il tetto per pasto (15g) anche da solo a fattore 1,11, a prescindere dagli altri piatti dello stesso pasto — misurato su P04/cena/giorno3 (dish Lupini con finocchi, 85e5ecfa…). Corretto: il fattore massimo di ogni piatto con olio è ora limitato anche da OLIO_PASTO/olio_a_fattore_1 e OLIO_GIORNO/olio_a_fattore_1. Dopo la correzione tutti i test restano verdi.

**Misurato, non ancora un banco formale (R1/R2/R3: serve un adattatore collegato al banco congelato, non fatto in questo incremento) — campione di 8 profili (P01-P08/101, catalogo 2026-11-03-2F):** 3/8 (P01,P02,P03) convergono al primo tentativo del Livello A, zero tagli. 5/8 richiedono il ciclo dei tagli; con la correzione dell'olio, P08 non converge in 40s/14 tentativi e P04 non converge nemmeno in 150s/20 tentativi (c.ca 7,5s/tentativo, dominato dal tempo del Livello A). Causa non ancora risolta: ogni taglio esclude UNA combinazione esatta (di un giorno o della settimana); se molte combinazioni diverse soffrono dello stesso motivo di infattibilità ai grammi, il ciclo le scarta una alla volta invece di imparare la causa comune. La correzione dell'olio (sopra) ha già ridotto un caso di questo tipo, ma non basta per i profili più vincolati/ad alto fabbisogno calorico.

**Non fatto in questo incremento, dichiarato non simulato:**
- Nessun banco R1/R2/R3/R4 formale: serve un adattatore `due_livelli` collegato al banco congelato (banco/criteri.js, banco/soglie.json — non toccati, come da regola fissa) per avere numeri comparabili col motore attuale. Senza quello, "FATTO QUANDO" non è misurabile.
- Il livello AB (ab.py e i moduli collegati: sicurezza_alimenti_ab, disponibilita_ab, varieta_colazioni, blocchi_ab, storico_ab, micronutrienti AR/PRI, stagionalità, integrali, carni_trasformate, colazione componibile) non è stato toccato: il Livello A/B di questo incremento copre SOLO il motore di base (modello.py), non le ~15 regole aggiuntive che il banco oggi verifica attraverso l'adattatore python esistente. È il lavoro più grande ancora davanti: ModelloAB eredita da Settimana, quindi l'innesto sul nuovo Livello A è previsto ma non iniziato.
- Le funzioni da riportare elencate dal brief (blocchi, sostituzione, storico_esiti, principali_recenti, fabbisogno aggiornato, riuso) non sono ancora state portate sul motore nuovo.
- La scala di allentamento del Livello 3 e la spiegazione minima dell'impossibilità (quando il Livello A diventa INFEASIBLE) non sono state collegate al meccanismo esistente (conflitti.py) — l'impossibilità dimostrata del ciclo è corretta logicamente ma non è ancora stata osservata in pratica su un caso reale in questo incremento.
- La causa della convergenza lenta su P04/P08 (tagli troppo puntuali) è misurata, non risolta: andrebbe o una diagnosi più ricca dell'infattibilità del Livello B (quale vincolo esatto fallisce, non solo quale giorno) per tagli più informativi, o condizioni necessarie più ricche nel Livello A (sulla falsariga della correzione dell'olio di questa notte).
- Il motore vecchio resta al suo posto: R5 (rimozione) è esplicitamente condizionato a R1-R4, nessuno dei quali è ancora misurato formalmente.

FINE BLOCCO R (per questo incremento; il brief resta aperto, vedi "non fatto" sopra).

## BLOCCO R2 — convergenza e primo collegamento al banco (6 novembre 2026, in chat)

Brief in chat. Commit 64f9542 (PARTE1: nucleo minimo + diagnosi). PARTE3
(adattatore al banco) NON iniziata: fermato dopo la PARTE2 per un difetto
reale trovato in una condizione necessaria, come da regola del brief
("se una condizione esclude anche un solo piano valido, fermati e scrivi il
caso senza correggerla da solo").

### PARTE1 — tagli a nucleo minimo (fatto, con due difetti trovati e corretti)

Implementato in livello_b.py (nucleo_minimo, filtro per rimozione) e
ciclo.py (localizzazione al giorno, poi alla settimana). Due difetti
misurati e corretti nello stesso incremento:
1. Il filtro per rimozione ingenuo trova quasi sempre un nucleo banale di
   dimensione 1 (un piatto solo non basta mai a una giornata): con vincoli
   di minimo E di massimo insieme, rimuovere piatti scivola sempre sotto i
   minimi. Corretto richiedendo che la rimozione lasci scoperta almeno una
   delle cause ORIGINALI diagnosticate (non una qualunque).
2. Il Livello A non aveva stop_after_first_solution: spendeva l'intero
   budget a provare l'ottimalità anche con una buona soluzione già trovata
   in pochi secondi (un profilo restava FEASIBLE 59s su 60). Aggiunto, come
   in ab.py/risolvi_ab.

Punto 3 (certificato di Farkas): verificato che pywraplp/GLOP non lo espone
a questo livello di API (nessun metodo raggio/infeasibility su
Variable/Constraint). Sostituito con una diagnosi per scarti (un vincolo di
aggregato alla volta relassato con uno scarto >=0, minimizzato in somma): i
vincoli con scarto positivo sono quelli coinvolti, registrati nel log di
ogni taglio.

Misura su 8 profili (P01-P08/101, catalogo 2026-11-03-2F, deadline 60s):
P01 (1 tentativo, 0 tagli, 2,5s), P02 (1, 0, 2,6s), P03 (9, 8, 18,5s), P08
(2, 1, 2,3s) convergono. P04, P05, P06 non convergono in 60s (rispettivamente
13/5/3 tagli, sempre su "giorno 1" per P07 — vedi sotto — con la stessa
causa ricorrente: olio di un pasto che limita le calorie raggiungibili,
molte combinazioni distinte da escludere una alla volta). Una prova più
lunga (deadline 600s/profilo) su P04-P07 è rimasta bloccata oltre 23 minuti
sul solo P04 senza stampare un risultato: non root-causata, interrotta
(uccisa) senza indagare oltre — probabile degrado del presolve CP-SAT con
molti vincoli di taglio accumulati, o interazione con il difetto della
PARTE2 sotto. Segnalato, non misurato a fondo: fuori perimetro per oggi.

Incrocio utile: il motore VECCHIO, su P07, dichiara l'INFEASIBLE con nucleo
minimo e prova completa (minimo_dimostrato:true) sulle stesse regole di
base (calorie, porzioni, olio, tempo, ripetizioni, spuntini, modelli,
amido_unico, varieta_settimanale) — coerente con la difficoltà osservata
sul Livello A/B per lo stesso profilo.

### PARTE2 — verifica di validità: UN DIFETTO REALE TROVATO, NON CORRETTO

Fermato qui, come richiesto esplicitamente dal brief.

**Il caso.** La condizione sull'olio per pasto/giorno aggiunta nel primo
incremento di BLOCCO R (ieri notte, commit 46bc9e5, poi confermata in
64f9542) è INVALIDA: esclude piani veri, già verificati dal verificatore
esatto esistente (formato.piano, non toccato).

**Come l'ho trovato.** Presi 8 piani dal motore VECCHIO (modello.py,
stesso seme 101, stessi profili P01-P08), verificati uno per uno con
formato.piano prima di usarli (7/8 passano: P01-P06 e P08; P07 è
INFEASIBLE anche sul motore vecchio, escluso dal confronto). Su questi 7
piani veri ho controllato, piatto per piatto, se il fattore usato dal
motore vecchio sta dentro l'intervallo [lo,hi] che il mio _fattori()
calcola per lo stesso piatto. 53 violazioni su 49 giorni controllati, TUTTE
e sole sulla condizione dell'olio (zero violazioni di qualunque altra
condizione — calorie, proteine, sale, saturi, pane, giorno e settimana —
su nessuno dei 7 piani).

**Causa precisa.** `_fattori()` calcola: `massimo = min(massimo,
OLIO_PASTO/olio_a_fattore_1, OLIO_GIORNO/olio_a_fattore_1)`. Questo
presume che l'olio della ricetta scali proporzionalmente al fattore — ma
non è vero: l'olio può scendere SOTTO la proporzione (nutrienti.py,
"solo l'olio può scendere", e olio_minimo.py lo tratta esplicitamente
come una quantità indipendente, con un proprio minimo). Esempio concreto
verificato: "Broccoli e mandorle" (a3900001-…013, olio 10g a fattore 1),
nel piano vero del motore vecchio per P06 usa fattore=2 (quindi
10g*2=20g proporzionali) con l'olio REALMENTE servito ridotto a 5g — ben
sotto sia la proporzione sia il tetto 15g/pasto. Il mio _fattori() calcola
invece hi=min(2, 15/10)=1,5, cioè vieta proprio quel fattore=2 che il
motore vecchio usa correttamente. La condizione confonde "l'olio
proporzionale di QUESTA ricetta" con "l'olio che DEVE essere servito": il
tetto per pasto/giorno riguarda il secondo (una variabile libera, già
vincolata a parte nel Livello B), non il primo.

**Impatto.** Non solo una perdita di prestazioni (una condizione troppo
stretta che taglia soluzioni valide, rendendo la ricerca più lenta e
probabilmente spiegando parte della lentezza misurata su P04-P07 sopra):
è un rischio di scorrettezza. Una condizione NECESSARIA che esclude un
piano vero può far dichiarare il Livello A INFEASIBLE (quindi
"impossibile_dimostrato" nel ciclo) per una settimana che è davvero
fattibile — l'esatto errore che R1 vieta ("impossibili solo dimostrati").
Non ho controllato se questo è già successo in uno dei tentativi di
P04-P07 sopra; è plausibile.

**Non corretto.** Come richiesto: il caso è scritto qui, il codice di
_fattori() in livello_a.py non è stato toccato. In attesa di decisione: la
correzione più ovvia (rimuovere il limite sull'olio da _fattori(), tornando
alla versione del primo incremento di BLOCCO R, PRIMA di questa aggiunta)
è una possibilità, non l'unica, e la scelta spetta a Matteo.

PARTE3 (adattatore al banco) non iniziata: farla ora userebbe una
condizione nota invalida, rendendo i numeri R1/R2/R3 non attendibili.

## BLOCCO R2 — ripresa dopo decisione di Matteo sulla condizione dell'olio

### PARTE2 corretta (punti 1-3 del nuovo brief)

olio_minimo_raggiungibile(r,lo) sostituisce il legame (sbagliato) fra olio
e fattore massimo in _fattori(): il minimo di olio che QUALUNQUE fattore
ammesso garantisce, preso al punto più basso dell'intervallo (lo), dove
min(OLIO_MINIMO_G,proporzionale*fattore) è più piccolo essendo non
decrescente in fattore. Vincoli separati per pasto (<=15g) e per giorno
(<=37g), nessun legame col fattore massimo del piatto. Regola generale
scritta in decisioni-notte.md (6 novembre): ogni condizione necessaria del
Livello A dai limiti VERI raggiungibili dal Livello B, mai da un valore
proporzionale.

Test permanente aggiunto (test_due_livelli_condizioni_necessarie.py): 7
piani veri del motore vecchio (8 profili meno P07, impossibile anche lì),
tutti riverificati col verificatore esatto prima di essere usati. **0
violazioni su 49 giorni.** Fa parte della suite, gira a ogni esecuzione dei
test.

### PARTE1 rifatta (punto 4): 8 profili con la condizione corretta

| Profilo | Esito | Tentativi | Tagli | Tempo | Nuclei (dimensione) |
|---|---|---|---|---|---|
| P01 | piano | 1 | 0 | 2,9s | — |
| P02 | piano | 2 | 1 | 5,3s | [1] |
| P03 | ricerca_inconclusa | 35 | 35 | 60s | 2,2,2,2,2,1,3,2,1,1,2,1,2,1,2,1,2,2,2,2,2,2,2,2,2,1,2,1,2,2,2,2,2,2,2 |
| P04 | ricerca_inconclusa | 37 | 37 | 60s | per lo più 1-2, due 3 |
| P05 | ricerca_inconclusa | 22 | 22 | 60s | per lo più 1, alcuni 2-3 |
| P06 | ricerca_inconclusa | 14 | 14 | 60s | per lo più 1-2, tre 3 |
| P07 | ricerca_inconclusa | 14 | 14 | 60s | per lo più 1-2 |
| P08 | piano | 18 | 17 | 11,6s | per lo più 1-2, un 3 |

3/8 convergono (P01, P02, P08) contro 4/8 di ieri (con la condizione
INVALIDA): è il prezzo corretto della correzione, non una regressione -
ieri la condizione sbagliata "aiutava" a caso tagliando anche combinazioni
vere. P08 oggi impiega 17 tagli (ieri 1 solo): la condizione invalida gli
evitava per sbaglio quasi tutta la ricerca.

**Diagnosi breve per i 5 che non convergono (P03-P07), tutti con lo stesso
schema:**
- Tutti i tagli sono SEMPRE a livello di giorno, mai di settimana: il
  fallback "tutti i giorni fattibili singolarmente" non si è mai attivato
  nei tentativi osservati.
- La causa più frequente in assoluto, su tutti i 5 profili, è la coppia
  kcal_min_G + proteine_G (quasi sempre insieme, quasi sempre lo stesso
  giorno G): il giorno 1 domina ovunque eccetto P05 (giorno 2 più
  frequente). Il Livello A propone ripetutamente combinazioni per quel
  giorno che, ai grammi, non arrivano al minimo di calorie o proteine.
- La seconda causa più frequente è olio_pasto_1_cena (presente in 4/5
  profili, fino a 14 occorrenze su 35 tagli per P03): la cena del giorno 1
  contiene spesso un piatto il cui olio (ora correttamente NON legato al
  fattore) comunque non basta a stare sotto i 15g/pasto insieme ad altri
  piatti oleosi dello stesso pasto.
- Il tempo va quasi tutto nelle ri-risoluzioni del Livello A (CP-SAT): la
  ricerca del nucleo e la diagnosi sono rapide (millisecondi, misurato nel
  blocco precedente), il numero di tentativi osservato (14-37 in 60s)
  corrisponde a ~1,5-4s per tentativo, compatibile coi soli tempi di
  risoluzione del Livello A già misurati.
- Non corretto nulla su questi, come richiesto: nessuna condizione nuova,
  nessun parametro cambiato per renderli più veloci.

Commit del codice e del test: prima di questa misura. Nessun codice
toccato per ottenere questi numeri (solo esecuzione e osservazione).

### PARTE3 — adattatore al banco congelato, primo collegamento

Nuovo `generatore-py/quadrio_gen/due_livelli/main.py` (stesso protocollo
JSON stdin/stdout di quadrio_gen/main.py, stessa rete disattivata,
deadline 25s per il ciclo A→B come indicato in chat) e nuovo
`banco/adattatori/due_livelli.js` (stesso schema di python.js, spawna
`-m quadrio_gen.due_livelli.main`). Nessun file del banco toccato.

Mappatura degli esiti del ciclo nel formato v1, per distinguere "non
concluso" da "impossibile dimostrato" come richiesto (punto 5): 'piano'
passa tale e quale (già formato.piano); 'impossibile_dimostrato' ->
esito=impossibile, ricerca_esaurita=true; 'ricerca_inconclusa' ->
esito=impossibile, ricerca_esaurita=false. Il giudice (criteri-ab.js:27,
"Impossibilità senza tutti i sette allentamenti e nucleo minimo") tratta
comunque ricerca_esaurita=false come FALLISCE: non esiste una categoria
"non concluso" lato giudice, solo lato nostro resoconto.

**Corsa unica**: 36 profili standard, seme 101 (un solo seme: la
metodologia a 3 semi richiederebbe ~3x il tempo, stessa decisione già
presa per il banco dei 1000 profili), catalogo 2026-11-03-2F, deadline 25s.

| Esito (nostro) | Profili |
|---|---|
| piano (il ciclo converge) | 2 (P23, P32) |
| ricerca_inconclusa (non concluso) | 34 |
| impossibile_dimostrato | 0 |
| errori di esecuzione | 0 |

Tempo: media 24,07s, p95 25,17s, massimo 25,18s (quasi tutti i profili
usano l'intero budget di 25s senza convergere). **Il limite 15-25s del
brief non è rispettato nella sostanza**: il tempo non è "la settimana si
risolve in questo tempo", è "il budget finisce prima di convergere" per
34/36 profili.

**Giudizio del banco sui 2 piani veri** (P23, P32) - nessuno promosso,
entrambi bocciati:

| Profilo | Regole AB non ancora collegate (attese) | Regola NON-AB (inattesa) |
|---|---|---|
| P23 | attrezzi (56), zuccheri_liberi (155), trasparenza_nutrizionale (17) | saturi (1) |
| P32 | attrezzi (37), zuccheri_liberi (120), frutta_verdura (3), piatti_occasionali (1), trasparenza_nutrizionale (17) | saturi (1) |

Le bocciature AB sono quelle attese e dichiarate (livello AB non
collegato): attrezzi (nessun filtro sugli attrezzi posseduti), zuccheri_liberi
(nessun tetto né filtro sui dati mancanti), frutta_verdura/piatti_occasionali
(stesso motivo), trasparenza_nutrizionale (richiede il campo
`piano.micronutrienti`, prodotto solo dal post-processing di
ab.py:metadati_nutrizionali, non ancora portato).

**La bocciatura su "saturi" NON è attesa — fermato, scritto qui, non
corretto:**

Entrambi i piani veri falliscono "saturi" per un MARGINE PICCOLO (P23:
189,9 contro limite 176,6; P32: 186,6 contro 157,2), con il messaggio
esatto "Saturi sopra10% energia" di `criteri-ab.js:133` (per giorno, soglia
**10%** hardcoded lì). Controllato `banco/soglie.json`: `criteri.saturi.valore`
oggi è `{"giorno_frazione_energia": 0.1}` — **10%, non 12%** — e il campo
`media_frazione_energia` (settimana) non esiste più. `regole.py` invece ha
`SATURI_GIORNO=F(12,100)` (12%) con il commento "soglie.json,
criteri.saturi.valore.giorno_frazione_energia" e `SATURI_MEDIA=F(1,10)`
(10%, ancora usata benché il campo sorgente sia stato tolto da soglie.json).
`git log -p` su soglie.json confirma: il valore giornaliero è stato
cambiato da 0,12 a 0,1 (fonte citata: OMS Healthy diet, 26 gennaio 2026) e
il campo settimanale è stato rimosso, probabilmente quando è stato deciso
di tenere solo il limite giornaliero più stringente. **regole.py non è
stato aggiornato.** Questo vale per ENTRAMBI i motori (quello vecchio usa
lo stesso regole.py, non solo il nuovo Livello A/B): non è un difetto
introdotto da BLOCCO R/R2, ma una regola del generatore disallineata dal
giudice congelato, scoperta solo ora perché è la prima volta che un piano
di questo motore arriva davvero al giudice. Come da regola del brief: non
corretto da solo, resta scritto qui in attesa di decisione su regole.py
(e sulla eventuale conseguenza per il motore vecchio, mai misurata finora
perché modello.py non era mai stato confrontato così da vicino con questa
soglia specifica).

## FINE BLOCCO R2

### Risultati per profilo (riepilogo)

8 profili di prova (PARTE1/PARTE2, target proteico di comodo
proteine_minime()): P01, P02, P08 convergono (2,9-11,6s); P03-P07 non
concludono in 60s, causa dominante kcal/proteine del primo giorno più olio
di cena, tutta a livello di giorno (mai di settimana). 36 profili del
banco (PARTE3, target proteico vero da datiProfilo - più severo, es. P01
66g invece dei 49,5g usati in PARTE1/2): 2 convergono (P23, P32) in
5,6-7,4s, 34 non concludono in 25s. 0 impossibile_dimostrato ovunque. 0
errori di esecuzione in tutta la sessione.

### Chiuso in questo blocco

- Taglio a nucleo minimo (Benders) con localizzazione al giorno, e diagnosi
  dei vincoli coinvolti al posto del certificato di Farkas (verificato che
  pywraplp/GLOP non lo espone). Due difetti del filtro trovati e corretti
  nello stesso incremento (nucleo banale di dimensione 1; CP-SAT senza
  stop_after_first_solution).
- Condizione sull'olio per pasto/giorno corretta secondo la regola generale
  decisa da Matteo (ricavata dai limiti veri raggiungibili, non da un
  valore proporzionale). Test permanente che verifica tutte le condizioni
  del Livello A contro piani veri: 0 violazioni.
- Adattatore al banco congelato collegato e fatto girare una volta su tutti
  i 36 profili standard. Nessun file del banco toccato.

### Resta aperto

- **Convergenza**: solo 2/36 sul banco vero (target proteico reale, più
  severo di quello usato nelle prove PARTE1/2). La causa resta quella
  diagnosticata: il Livello A propone ripetutamente combinazioni di un
  giorno (di solito il primo) che ai grammi non arrivano al minimo di
  calorie/proteine o eccedono l'olio di un pasto, e ogni taglio ne esclude
  solo una alla volta. Non tentata in questo blocco: condizioni necessarie
  più ricche (es. un bound congiunto calorie+proteine, non ai due separati)
  o un ordine di ricerca del Livello A che eviti scelte scarse.
- **La soglia saturi disallineata** (regole.py 12%/10%-settimana contro
  soglie.json 10%/senza settimana) - fermata e scritta, non corretta.
  Riguarda anche il motore vecchio, va verificata e decisa da Matteo prima
  di qualunque altro confronto col giudice.
- **Il livello AB non è collegato**: sui 2 piani veri osservati, le
  bocciature AB (attrezzi, zuccheri_liberi, frutta_verdura,
  piatti_occasionali, trasparenza_nutrizionale) sono tutte attese; nessuna
  misura ancora su un campione più ampio perché solo 2 profili hanno
  prodotto un piano.
- R1 (zero FALLISCE sui semi 101/202/303), R2 (99% con piano o impossibile
  dimostrato su 1000 profili), R4 (varietà, riproducibilità) non misurabili
  finché la convergenza resta così bassa.
- R5 (rimozione del motore vecchio): non in discussione, condizionato a
  R1-R4.
- Funzioni ancora da riportare sul motore nuovo (blocchi, sostituzione,
  storico_esiti, principali_recenti, riuso): non toccate.

### Proposta per il blocco successivo

Prima la convergenza, poi le regole AB: un motore che non produce un piano
non può nemmeno arrivare a essere bocciato per le regole AB, quindi
collegarle ora non sposterebbe i numeri di R1/R2. Ordine di ingresso delle
regole AB, quando sarà il momento, per costo crescente (misurato sui 2 casi
osservati, quindi solo un'indicazione, non una misura):

1. **Filtri di ammissione booleani** (attrezzi, voto_salute, piatti_occasionali,
   tecnica_feriali, sicurezza_lino): stesso meccanismo già in Livello A per
   trasportabile/pane_colazione/tempo, nessuna macchina nuova. attrezzi da
   solo spiega la maggioranza delle bocciature osservate (93 su 2 profili).
2. **zuccheri_liberi**: filtro di disponibilità dati (come già per gli
   altri campi) più un vincolo di aggregato giornaliero, stessa forma di
   sale/saturi già in Livello A/B. Seconda causa più frequente osservata
   (275 su 2 profili).
3. **fibra, frutta_verdura**: minimi di aggregato giornaliero, stessa forma
   di calorie/proteine già in Livello A/B.
4. **carni_trasformate**: booleano settimanale, stesso meccanismo di
   ripetizioni/quote già in Livello A.
5. **trasparenza_nutrizionale**: non è una regola nutrizionale a sé, è la
   dichiarazione del campo `piano.micronutrienti` (ab.py:
   metadati_nutrizionali) - va con il punto 6, non prima.
6. **micronutrienti** (AR/PRI calcio/ferro/zinco/folati): stessa forma di
   calorie/proteine, ripetuta su più campi; più lavoro ma nessuna idea
   nuova.
7. **Colazione componibile**: l'unico pezzo strutturalmente nuovo (tre
   scelte separate latte/base/frutta invece di una ricetta sola) - a parte,
   dopo tutto il resto, perché tocca la struttura del Livello A, non solo
   le sue condizioni.
8. **Funzioni** (blocchi, sostituzione, storico_esiti, principali_recenti,
   riuso): dopo le regole rigide, perché R1-R4 dipendono da quelle, non da
   queste.

FINE BLOCCO R2.

## BLOCCO R3 — convergenza del motore a due livelli (6 novembre 2026, in chat)

### PARTE1 — allineamento dei saturi

**Punto 1 fatto, con una deviazione dichiarata (punto 1 della tabella
decisioni-notte.md).** La regola implementata: saturi sotto il 10%
dell'energia, calcolata sulla media settimanale, nessun tetto giornaliero
separato per il motore nuovo. Ma NON letta in diretta da soglie.json:
esiste già `test_generazione.py::test_f5_assenza_letture_giudice_e_rete_bloccata`,
che vieta esplicitamente (audit hook, fallimento garantito) qualunque
lettura di soglie.json/criteri.js dal generatore. Rotto quel test non
l'ho deciso da solo: il numero (0,1) è copiato a mano in regole.py con un
commento che cita la fonte esatta, non letto dal file. Scritto in
decisioni-notte.md, in attesa di decisione.

regole.py: `SATURI_MEDIA=F(1,10)` (copiato da soglie.json, non letto),
`SATURI_GIORNO=SATURI_MEDIA` (stesso valore, solo perché modello.py -
motore vecchio, non toccato - legge ancora questa costante per il suo
controllo di giorno; non è un tetto nuovo). Livello A (`_condizioni_necessarie`)
e Livello B (`_nutrizione`) del motore nuovo: rimosso il vincolo
giornaliero sui saturi, resta solo quello settimanale. Test permanente dei
7 piani veri: ancora verde dopo la modifica (0 violazioni, verificato).
Tutta la suite (129 test) passa dopo la modifica di regole.py (condiviso
col motore vecchio).

**Punto 2 fatto.** `git log --follow -p` su banco/soglie.json: il cambio
(tolto il campo settimanale, giorno da 0,12 a 0,1) è nel commit 0dddf97,
mattemorelli, 5 novembre 2026 01:48, "Blocco A-B parte 2: banco a livelli e
profili estremi". La data "26 gennaio 2026" che non tornava è la data del
documento OMS citato come fonte del numero, non la data della modifica (che
è di ieri notte). Dettaglio in decisioni-notte.md.

**Punto 3 fatto.** Rigenerati P23 e P32 col motore corretto (piani diversi
da ieri: la rimozione del vincolo giornaliero sui saturi e la correzione
dell'olio cambiano la ricerca) e rigiudicati con banco/criteri.js vero:
**"saturi" non compare più tra le bocciature di nessuno dei due.** P23 ora
fallisce fibra, attrezzi, zuccheri_liberi, trasparenza_nutrizionale (fibra
è nuova rispetto a ieri, zuccheri_liberi/attrezzi/trasparenza_nutrizionale
confermate); P32 fallisce attrezzi, zuccheri_liberi, piatti_occasionali,
tecnica_feriali, trasparenza_nutrizionale (tecnica_feriali nuova). Tutte e
sole regole AB non collegate - nessuna regola di base coinvolta. La
bocciatura sui saturi era reale e ora è risolta, nei limiti della
deviazione dichiarata sopra.

### PARTE2 — misura di riferimento ("attuale")

Banco standard, 36 profili, seme 101, 25s/profilo, codice dopo PARTE1
(commit 23d3e1c). Risultati in banco/risultati/2026-11-06-2223.

**4/36 concludono** (producono un piano, poi bocciato dal giudice: nessuno
promosso, atteso con un solo seme), **32/36 non conclusi**, 0 impossibile
dimostrato, 0 errori. Tempo medio 23,2s, massimo 25,23s, 15,17 tentativi
A→B in media. Netto miglioramento rispetto alla corsa di ieri sera
(2/36, prima della correzione dei saturi): rimuovere il tetto giornaliero
sbagliato ha liberato margine reale, non solo tolto un errore.

### PARTE3 — variante "olio a livelli fissi", problema di prestazioni trovato

Implementata come descritto (punto 5): due livelli fissi scelti nel
Livello A con una variabile booleana, costante nel Livello B, tetti esatti.

**Trovato un problema reale durante la prima misura, non un difetto di
correttezza ma di tempo**: la prima corsa dei 36 profili con questa
variante si è bloccata oltre 23 minuti su un singolo profilo, molto oltre
il budget di 25s dichiarato internamente dal ciclo. Causa: la ricerca del
nucleo minimo (filtro per rimozione) per questa variante, quando non si
localizza al giorno, opera sulla settimana intera (fino a ~60-70 piatti) e
ogni rimozione di prova ricostruisce un LivelloB con la logica dei livelli
fissi (incluso il caso limite "nessun fattore valido per questo livello",
gestito con un vincolo contraddittorio apposta) - più lento della
variante di base, e **non misurato da nessun controllo interno al ciclo**
(il controllo del tempo in genera() avviene una volta per iterazione, non
dentro la ricerca del nucleo). Non corretto in ciclo.py: per completare la
misura richiesta, ho imposto dall'esterno un limite di tempo per processo
(35s, in un sottoprocesso separato per profilo) solo nello script di
misura, non nel codice di produzione. Scritto in decisioni-notte.md: va
deciso se e come limitare il tempo della ricerca del nucleo stessa, non
solo del ciclo nel suo complesso.

### PARTE4 — Livello A informato

Implementato come descritto (punto 7): passo 0,25 (PASSO_INFORMATO in
livello_a.py), variabile intera `step` per piatto scelto, vincoli di
giorno/settimana ricostruiti sul fattore discreto con l'errore
d'arrotondamento al passo allargato su ogni limite (dimostrazione della
direzione sicura nel docstring di `_termini`, in livello_a.py).

**Punto 8 fatto: test permanente a 0 violazioni** su 7 piani veri, al passo
più vicino al fattore vero di ciascun piatto (test_nessuna_condizione_informata_esclude_un_piano_vero,
in test_due_livelli_condizioni_necessarie.py). Nessun caso da fermare.

### CONSEGNA — tabella finale (36 profili x 4 colonne, seme 101, 25s/profilo)

| Profilo | attuale | olio a livelli | A informato | entrambe |
|---|---|---|---|---|
| P01 | bocciato(attrezzi,zuccheri_liberi,...) | non concluso | non concluso | bocciato(attrezzi,zuccheri_liberi,...) |
| P02 | bocciato(attrezzi,frutta_verdura,...) | bocciato(attrezzi,zuccheri_liberi,...) | bocciato(attrezzi,zuccheri_liberi,...) | non concluso |
| P03-P07 | non concluso | non concluso | non concluso | non concluso |
| P08 | non concluso | bocciato(attrezzi,zuccheri_liberi,...) | non concluso | bocciato(attrezzi,zuccheri_liberi,...) |
| P09 | non concluso | non concluso | non concluso | non concluso |
| P10 | non concluso | non concluso | non concluso | bocciato(attrezzi,zuccheri_liberi,...) |
| P11-P18 | non concluso | non concluso | non concluso | non concluso |
| P19 | non concluso | non concluso | bocciato(attrezzi,zuccheri_liberi,...) | non concluso |
| P20-P22 | non concluso | non concluso | non concluso | non concluso |
| P23 | bocciato(fibra,attrezzi,...) | non concluso | bocciato(attrezzi,zuccheri_liberi,...) | bocciato(attrezzi,zuccheri_liberi,...) |
| P24-P31 | non concluso | non concluso | non concluso | non concluso |
| P32 | bocciato(attrezzi,zuccheri_liberi,...) | bocciato(attrezzi,zuccheri_liberi,...) | non concluso | bocciato(attrezzi,zuccheri_liberi,...) |
| P33-P36 | non concluso | non concluso | non concluso | non concluso |

Tabella completa riga per riga (36 profili) in
generatore-py/resoconti/blocco-R3-tabella.json; nessun profilo promosso in
nessuna colonna (un solo seme, atteso), nessun impossibile dimostrato in
nessuna colonna.

| Totale | attuale | olio a livelli | A informato | entrambe |
|---|---|---|---|---|
| Concludono | 4/36 | 3/36 | 3/36 | **5/36** |
| Tempo medio | 23,2s | 23,6s | 23,7s | 23,1s |
| Tempo massimo | 25,23s | 25,58s | 25,72s | 25,73s |
| Tentativi medi A→B | 15,17 | 15,94 | **2,17** | **2,06** |

**Nessuna variante raggiunge l'obiettivo** (tutti e 36 entro 25s, zero non
conclusi). La combinazione delle due varianti converge di più (5 contro 4
dell'attuale) con un decimo dei tentativi medi: il Livello A informato
riduce drasticamente quanti tentativi A→B servono (ogni tentativo è più
caro ma molto più spesso quello giusto), ma non basta a cambiare l'ordine
di grandezza del problema.

**Diagnosi dei non conclusi** (controllo mirato su P03, P07, P15 con
entrambe le varianti, log conservato):
- La causa non è cambiata rispetto a BLOCCO R2: kcal_min/proteine dello
  stesso giorno (di solito un giorno singolo, non la settimana) restano la
  causa più frequente nei nuclei trovati, quando se ne trova uno.
- **Il collo di bottiglia si è spostato da "troppi tentativi" a "tentativi
  troppo cari"**: con "informato" i tentativi medi scendono a ~2 (da
  ~15), ma P07 non ne completa NEMMENO UNO in 25s - il primo solve del
  Livello A, con le variabili intere aggiuntive del passo, non torna da
  solo entro il budget. Non è la ricerca del taglio a essere lenta qui, è
  la singola risoluzione CP-SAT del Livello A, resa più grande dal passo
  grosso.
- Nessun profilo osservato ha un nucleo di settimana (sempre di giorno):
  il problema resta concentrato su singoli giorni difficili, non su un
  equilibrio settimanale.

**Proposta (non implementata, in attesa di decisione):**
1. Il collo di bottiglia reale non è il taglio (nucleo minimo: già
   rapido, millisecondi) né la diagnosi: è la risoluzione del Livello A
   stesso, che richiede ripetutamente 15-25s anche per un solo tentativo.
   Prima di provare altre condizioni necessarie, misurerei DOVE va il
   tempo dentro il solve di CP-SAT (presolve, ricerca, propagazione) con
   le statistiche del solver (`solver.response_stats()`), cosa non fatto
   in questo blocco.
2. Se il tempo è nella ricerca (non nel presolve), i parametri del solver
   usati oggi (stop_after_first_solution, interleave_search) sono già gli
   stessi del motore vecchio ottimizzato ieri notte (PASSO2); un passo
   successivo naturale sarebbe un punto iniziale/suggerimento per il
   Livello A stesso (come punto_iniziale_ab.py/suggerimento_sat.py fanno
   per il motore vecchio), mai tentato qui.
3. Il tempo bloccato nella ricerca del nucleo per "olio a livelli" (PARTE3)
   va limitato esplicitamente, non lasciato implicito nel ciclo esterno:
   altrimenti qualunque misura futura su quella variante rischia lo stesso
   blocco trovato oggi.
4. Vale la pena provare un passo più grosso di 0,25 (es. 0,5) per
   "informato": meno variabili intere, condizione meno informata ma un
   solve più rapido - non misurato, è un compromesso diverso, non
   necessariamente migliore.

FINE BLOCCO R3.

## BLOCCO R4 — tempo del Livello A (7 novembre 2026, in chat)

Base di lavoro: variante "entrambe" (olio a livelli + Livello A informato),
come richiesto.

### PARTE1 — scadenza vera (fatto, era un difetto reale)

ciclo.py/livello_a.py/livello_b.py: una sola scadenza assoluta
(time.monotonic()), passata a ogni solve del Livello A, ogni solve del
Livello B (SetTimeLimit su GLOP, prima assente) e alla ricerca del nucleo
minimo (che ora si ferma da sola quando il tempo è vicino a scadere,
invece di continuare a ridurre). **Verificato sul profilo che si era
bloccato oltre 23 minuti (P03, olio_a_livelli=True): ora conclude in
25,01s con "ricerca_inconclusa".** Nessun profilo osservato nelle misure
di questo blocco supera 26s. Test permanente dei 7 piani veri ancora a 0
violazioni.

### PARTE2 — test permanente sui saturi (fatto)

Nuovo test_saturi_allineato_a_soglie.py: confronta SATURI_MEDIA di
regole.py con banco/soglie.json e fallisce se sono diversi. Il generatore
continua a non leggere i file del giudice (test_f5 ancora verde, invariato);
solo questo test nuovo legge soglie.json, e solo per il confronto.

### PARTE3 — dove va il tempo (misura sui 36 profili, seme 101, "entrambe")

Dati completi in generatore-py/resoconti/blocco-R4-parte3-tempi.json.

| Misura | Valore |
|---|---|
| Tempo nel Livello A (media) | 21,86s (di 22-25s totali) |
| Tempo nel Livello B (media) | 0,0073s |
| Tempo nella ricerca dei nuclei (media) | 0,0274s |
| Variabili del modello A (media) | 14.923 (min9415,max17.370) |
| Vincoli del modello A (media) | 17.765 (min12.093,max25.096) |

**Il tempo è quasi tutto nel Livello A; Livello B e ricerca dei nuclei sono
trascurabili** (sotto lo 0,2% del totale in ogni profilo misurato). Questo
chiude la domanda lasciata aperta a FINE BLOCCO R3: il collo di bottiglia
non è (più, con la scadenza vera) il ciclo attorno al Livello A, è il
Livello A stesso.

**Punto 5, risposta netta**: sì, il Livello A ha una funzione obiettivo
(non_graditi, voto_salute, quote consigliate, alternanza modelli,
obiettivo proteico/calorico "informato" quando attivo). **Zero tempo va a
migliorarlo o dimostrare l'ottimo**: su 144 tentativi osservati (36
profili), **0 hanno trovato più di una soluzione** - stop_after_first_solution
funziona esattamente come deve, il solver si ferma all'istante alla prima
soluzione ammissibile. Il tempo "dopo la prima soluzione" è 0,0s in ogni
caso misurato. **113/144 tentativi hanno trovato una prima soluzione** (in
media 6,78s, massimo 19,68s per trovarla); **31/144 (21,5%) non ne hanno
trovata NESSUNA entro il tempo rimasto** (UNKNOWN). Il problema non è mai
"il solver continua a ottimizzare quando dovrebbe fermarsi" - è "trovare
anche una sola soluzione ammissibile è difficile o lento", in più di un
tentativo su cinque impossibile nel tempo dato.

Conseguenza diretta per PARTE4: la leva (a) (tolleranza sull'ottimo invece
di fermarsi alla prima soluzione) non ha nulla da tagliare - il tempo
dopo la prima soluzione è già zero. Misurata comunque sotto, come
richiesto, ma il risultato atteso è "nessun cambiamento o leggero
peggioramento", non un miglioramento.

### PARTE4 — correzioni misurate da sole (36 profili, seme 101, base "entrambe")

Macchina di misura: 10 processori fisici (= logici, sysctl hw.physicalcpu
= hw.logicalcpu = 10; verosimilmente senza hyperthreading).

| Variante | Concludono | Tempo medio | Massimo | Tentativi medi |
|---|---|---|---|---|
| base ("entrambe", 10 worker, prima soluzione) | 5/36 | 22,08s | 25,09s | 2,28 |
| (a) tolleranza 10% sull'ottimo | 2/36 | 24,46s | 25,1s | 1,25 |
| (b1) 1 worker | 5/36 | 23,62s | 25,04s | 1,06 |
| (b4) 4 worker | 4/36 | 22,86s | 25,06s | 2,17 |
| (b8) 8 worker | 5/36 | 22,8s | 25,09s | 2,31 |
| (c) suggerimento dal tentativo precedente | **8/36** | 22,26s | 25,07s | 3,36 |

Dati completi per profilo: blocco-R4-parte4-{a,b1,b4,b8,c}.json.

**(a) tolleranza sull'ottimo (proposta: 10% relativo, relative_gap_limit=0,1)
— peggiora, come previsto da PARTE3**: 2/36 invece di 5/36. Motivo
coerente con la misura di PARTE3: il tempo dopo la prima soluzione era
già zero (stop_after_first_solution funziona), quindi sostituirlo con una
tolleranza non taglia nulla da guadagnare - toglie solo la garanzia di
fermarsi all'istante, e il solver a volte continua a cercare (anche solo
per calcolare/confermare il bound) invece di fermarsi. **Cosa si perderebbe
in qualità se si usasse comunque**: niente di dimostrabile qui - con la
tolleranza il solver non ha mai iterato oltre la prima soluzione nei casi
osservati (stesso schema di PARTE3), quindi la "qualità guadagnata" è
teorica, il costo in tempo è reale e misurato.

**(b) worker: nessun numero batte il default (10, già usato dalla base).**
1 worker pareggia la base in conteggio (5/36) ma su un insieme DIVERSO di
profili (P19 invece di P23) con meno tentativi medi (1,06 contro 2,28) -
segnale che la ricerca a un solo thread, deterministica senza
interleaving, esplora in un ordine diverso, non necessariamente peggiore
caso per caso, ma non chiaramente meglio nel complesso. 4 worker è
strettamente peggiore (4/36). 8 worker pareggia la base. **Il numero già
in uso (10, tutti i core della macchina) resta la scelta migliore misurata
in questo blocco**, non un parametro da cambiare.

**(c) suggerimento dal tentativo precedente — la sola correzione che
migliora davvero: 8/36, con un sovrainsieme ESATTO dei 5 piani della base
più 3 nuovi (P18, P19, P30), zero regressioni.** Tentativi medi quasi
raddoppiati (3,36 contro 2,28): il suggerimento non rende più veloce un
singolo tentativo quanto permette di PROVARNE DI PIÙ nello stesso tempo,
perché ogni nuovo tentativo riparte vicino al precedente invece che da
zero.

**(d) combinazione: suggerimento + 1 worker — peggiora rispetto a (c) da
sola (4/36 contro 8/36), stesso insieme di (b1) meno P19.** Il
suggerimento aiuta MENO con un solo thread che con tutti e 10: la ricerca
a un worker non sfrutta il punto di partenza altrettanto bene (o
l'interleave_search a 10 worker, da solo, già dava un contributo che un
singolo worker non replica). Non è una combinazione che funziona; (c) da
sola resta la scelta migliore misurata in questo blocco.

### CONSEGNA — tabella finale (36 profili x 7 colonne)

Dati completi: generatore-py/resoconti/blocco-R4-tabella-completa.json.
P=piano, I=impossibile dimostrato, -=non concluso.

| Profilo | base | (a) | (b1) | (b4) | (b8) | (c) | (d) |
|---|---|---|---|---|---|---|---|
| P01 | P | P | P | - | - | P | P |
| P02 | - | - | - | - | - | - | - |
| P03-P07 | - | - | - | - | - | - | - |
| P08 | P | - | P | P | P | P | P |
| P09 | - | - | - | - | - | - | - |
| P10 | P | - | P | P | P | P | P |
| P11-P13 | - | - | - | - | - | - | - |
| P14 | - | - | - | P | P | - | - |
| P15-P17 | - | - | - | - | - | - | - |
| P18 | - | - | - | - | - | P | - |
| P19 | - | - | P | - | - | P | - |
| P20-P22 | - | - | - | - | - | - | - |
| P23 | P | - | - | P | P | P | - |
| P24-P29 | - | - | - | - | - | - | - |
| P30 | - | - | - | - | - | P | - |
| P31 | - | - | - | - | - | - | - |
| P32 | P | P | P | - | - | P | P |
| P33-P35 | - | - | - | - | - | - | - |
| P36 | - | - | - | - | P | - | - |

| Totale | base | (a) | (b1) | (b4) | (b8) | (c) | (d) |
|---|---|---|---|---|---|---|---|
| Concludono | 5/36 | 2/36 | 5/36 | 4/36 | 5/36 | **8/36** | 4/36 |
| Tempo medio | 22,08s | 24,46s | 23,62s | 22,86s | 22,8s | 22,26s | 22,3s |
| Tempo massimo | 25,09s | 25,1s | 25,04s | 25,06s | 25,09s | 25,07s | 25,02s |
| Tentativi medi A→B | 2,28 | 1,25 | 1,06 | 2,17 | 2,31 | **3,36** | 0,78 |

**Nessuna impossibile_dimostrato in nessuna colonna, nessun errore, nessun
profilo oltre 26s** (massimo osservato 25,1s): il requisito di PARTE1 è
rispettato ovunque. **L'obiettivo (36/36) non è raggiunto da nessuna
variante**; la migliore è (c), 8/36.

### Confronto a poche kcal: "entrambe" contro "A informato senza olio a livelli"

| Profilo | kcal | entrambe (base) | informato senza olio a livelli |
|---|---|---|---|
| P01 | 1500 | piano | non concluso |
| P32 | 1600 | piano | non concluso |
| P02 | 1800 | non concluso | **piano** |
| P19 | 1800 | non concluso | non concluso |
| P23 | 1800 | piano | piano |
| P08 | 2000 | piano | non concluso |
| P10 | 2000 | piano | non concluso |
| P12 | 2000 | non concluso | non concluso |
| P14 | 2000 | non concluso | non concluso |
| P31 | 2000 | non concluso | non concluso |

**Sì, c'è un profilo concreto perso dai livelli fissi dell'olio: P02**
(1800kcal) converge SENZA olio a livelli e non converge CON. Ma non è una
perdita netta sull'insieme a poche kcal: "entrambe" converge su 5/10,
"informato senza olio a livelli" solo su 2/10 - i livelli fissi aiutano
più di quanto costino, anche qui, ma il caso P02 mostra che il costo non è
zero.

### Diagnosi finale e proposta (non implementata)

**Il problema è l'intera settimana risolta in un colpo solo.** PARTE3 lo
mostra numericamente: un solo modello CP-SAT con ~15.000 variabili e
~18.000 vincoli per TUTTI e 7 i giorni insieme, risolto da zero a ogni
tentativo (anche con il suggerimento, che aiuta ma non cambia la
dimensione del problema). Nessuna correzione di questo blocco cambia
quella dimensione: (a) e (b) non la toccano, (c) la rende solo più
riusabile tentativo su tentativo.

**Come separerei lo scheletro della settimana dalle singole giornate**
(descritto, non costruito):

1. **Scheletro della settimana** = solo i vincoli che accoppiano i
   giorni fra loro: varietà_settimanale, ripetizioni/avanzi (una
   principale non si ripete, salvo avanzo preparato nei 2 giorni prima),
   quote proteiche settimanali, completi_max, calorie/sale/saturi in
   media settimanale. Tutto il resto (modello del pasto, voto salute,
   tempo, trasportabili, amido_unico del singolo pasto, olio per
   pasto/giorno, condizioni necessarie di giorno) non accoppia i giorni:
   può essere deciso un giorno alla volta.
2. **Un Livello A-giorno, per ciascuno dei 7 giorni separatamente**: un
   CP-SAT piccolo (una frazione del modello attuale, solo i vincoli di
   quel giorno) che non trova UNA soluzione ma un piccolo INSIEME di
   candidati validi per quel giorno (es. le prime N soluzioni diverse
   entro un budget breve, o N soluzioni ottenute con semi diversi) - sette
   problemi piccoli e rapidi invece di uno grande e lento, parallelizzabili
   fra loro.
3. **Un Livello A-settimana ("scheletro")**: un modello CP-SAT nuovo e
   molto più piccolo, con UNA variabile booleana per ogni (giorno,
   candidato) - al massimo 7×N variabili, non 15.000 - che impone solo i
   vincoli di accoppiamento del punto 1 sopra i candidati generati, e
   scegli un candidato per giorno. Analogo, un livello più in alto, alla
   stessa idea già provata e funzionante fra Livello A e Livello B
   (decisioni "a grana grossa" seguite da una coordinazione più piccola).
4. **Ciclo**: se lo scheletro non trova una combinazione valida con i
   candidati attuali (es. nessuna combinazione rispetta varietà
   settimanale), si torna al punto 2 per i giorni coinvolti con un
   taglio/richiesta di candidati diversi - lo stesso schema a nucleo
   minimo già costruito fra Livello A e Livello B in BLOCCO R2/R3, non una
   tecnica nuova da inventare.

Non implementato: è un cambiamento di architettura dentro il Livello A
stesso (un terzo livello), non un parametro - la scelta se percorrerlo
spetta a Matteo, come per tutte le varianti di questo blocco.

### Nota a margine: 3 test del motore vecchio sopra la soglia di tempo

Prima di committare, fatta girare tutta la suite (132 test): 3 falliscono,
tutti e soli per un margine di TEMPO (30s), non di correttezza -
l'impossibilità viene comunque dimostrata correttamente in tutti e tre i
casi (`minimo_dimostrato is True`), solo 3-5s più lentamente del limite
del test (test_proiezione.py, profili P07/P34, motore vecchio, mai
toccato in questo blocco). Riproducibile (33,8-35,1s su più esecuzioni
separate).

**Controllato se è colpa della correzione dei saturi di PARTE1**: NO.
Ripristinato localmente SATURI_GIORNO al vecchio 0,12 (senza salvarlo) e
rieseguito P07 da solo: ancora 32,7s, non torna sotto 30s. La correzione
di PARTE1 non è la causa.

**Non corretto, fermato qui**: la causa più probabile è lo stato della
macchina dopo ore di CP-SAT in parallelo per le misure di questo stesso
blocco (decine di sottoprocessi, possibile rallentamento termico/di
carico, non verificabile da dentro questa sessione) - il tempo reale di
CP-SAT non è deterministico quanto il suo risultato. Non è stato
toccato né il test (soglia 30s) né regole.py per questo motivo: va
riprovato a macchina ferma prima di concludere se è un problema vero o
solo la conseguenza di una sessione lunga e intensa. Scritto in
decisioni-notte.md.

FINE BLOCCO R4.

## BLOCCO R5 — settimana divisa in scheletro + giornate (7 novembre 2026, in chat)

Base di lavoro: "entrambe" + suggerimento dal tentativo precedente
(variante c di BLOCCO R4).

### PARTE0 — i 3 test lenti, a macchina ferma

Confermata l'ipotesi di BLOCCO R4: a macchina ferma (nessun altro processo
python/node mio in corso), i 3 test di test_proiezione.py (P07/P34,
motore vecchio) **passano tutti e 4** (compreso quello parametrizzato due
volte), ben sotto i 30s. Non era la correzione dei saturi di PARTE1, era
davvero lo stato della macchina dopo ore di CP-SAT in parallelo. Nessuna
correzione necessaria.

### PARTE1 — progetto (scritto prima del codice)

**Vincoli che legano giorni diversi, nel Livello A di oggi** (letti da
livello_a.py/vincoli_settimana.py, non dal brief a memoria):

1. `completi_max`: somma dei booleani `completo_g` su tutta la settimana
   <=2.
2. `ripetizioni` principali: per ogni food_id usato come principale (non
   avanzo), somma delle occorrenze su tutta la settimana <=1
   (RIPETIZIONI_PRINCIPALI).
3. `ripetizioni` spuntini: per ogni food_id, somma delle occorrenze come
   spuntino su tutta la settimana <=3.
4. `ripetizioni` via "contati/precedenti": l'uso di una principale in un
   giorno SENZA cucina (o come contorno-contato-principale sotto
   "unico") richiede che la STESSA ricetta sia stata preparata in un
   giorno precedente QUALSIASI della stessa settimana (catena cumulativa,
   non solo gli ultimi 2 giorni - copre il caso "contorno diventa
   principale sotto piatto unico", distinto dal punto 5).
5. `avanzi_giorni_senza_cucina`: un piatto scelto in un giorno senza
   cucina (e non pronto) richiede che sia stato preparato in uno dei 2
   giorni PRECEDENTI con cucina (finestra scorrevole di 2 giorni, non
   tutta la settimana).
6. `quota_min`/`quota_max`: per ogni gruppo proteico, somma delle
   occorrenze (una per pasto principale dello stesso gruppo) su tutta la
   settimana dentro [minimo,massimo].
7. `varieta_settimanale`: per ogni dish_id (escluse le ricette pronte "pane
   semplice" dichiarate), occorrenze su tutta la settimana (solo giorni
   con cucina o ricette pronte) <=2.
8. Condizioni necessarie di settimana (calorie media ±3%, sale media
   <=5g×7, saturi ratio <=10% sulla media settimanale): somme dei
   contributi massimi/minimi possibili di OGNI piatto scelto nella
   settimana, confrontate con la soglia settimanale.

**Non legano giorni diversi** (restano dentro un solo giorno, nessuna
divisione necessaria): modello del pasto (unico/completo/secondo_contorno),
condizioni necessarie di GIORNO (calorie ±10%, proteine minime, sale
<=6g, pane <=150g, olio per pasto/giorno), amido_unico, tempo,
trasportabili, ingrediente_giornaliero (la chiave include già il giorno),
varieta_giornaliera (idem).

**Cosa decide lo scheletro.** Non un modello CP-SAT con proprie variabili
di scelta: le scelte restano ai 7 Livelli A-giorno. Lo scheletro è un
COORDINATORE che riceve, da ogni Livello A-giorno già risolto, un
"candidato" - l'insieme dei piatti scelti per quel giorno PIÙ i metadati
che servono solo ai vincoli 1-8 sopra:
- quale food_id è stato usato come principale (non avanzo) e quale come
  avanzo, con il giorno di preparazione se diverso da oggi;
- quali food_id come spuntino;
- quali dish_id (per la varietà) e se avanzo o no;
- a quale gruppo proteico appartiene ogni principale, per le quote;
- il bit completo_g;
- i contributi di quel giorno a calorie_hi/calorie_lo/sale_lo/saturi_lo
  (le STESSE formule già usate oggi per le condizioni necessarie,
  valutate sui soli piatti di quel giorno - nessuna formula nuova).

Il coordinatore VERIFICA i vincoli 1-8 su questi 7 candidati (aritmetica
diretta sui metadati, non un solve); se tutti passano, i piatti scelti
(l'unione dei 7 giorni) vanno al Livello B come oggi, senza modifiche.

**Budget giornalieri come variabili, non numeri fissi (vincolo 8).** Un
errore da evitare: dare a ogni giorno la STESSA soglia ±3% del target
settimanale INDIPENDENTEMENTE applicata giorno per giorno perderebbe
piani veri dove un giorno compensa l'altro (un giorno più leggero, uno
più pesante, media comunque dentro il 3%). La divisione corretta: ogni
Livello A-giorno applica SOLO il proprio vincolo di GIORNO (calorie
±10%, quello che già esiste, indipendente dalla settimana); il vincolo 8
(media settimanale) si verifica SOLO al coordinatore, sommando i
contributi REALI di ciascun candidato - non un budget prefissato uguale
per tutti, il "budget" di ogni giorno è semplicemente quello che il suo
candidato finisce per usare, verificato dopo, non imposto prima.

**Sequenza, non piena indipendenza (vincoli 4 e 5).** Le ripetizioni e gli
avanzi legano un giorno a quelli PRECEDENTI (non simmetricamente a tutta
la settimana vista insieme): il Livello A-giorno per il giorno g riceve,
come INPUT dal coordinatore (non come propria decisione):
- l'insieme dei food_id già usati come principale (non avanzo) nei
  giorni 1..g-1 (vietati come NUOVA principale, RIPETIZIONI_PRINCIPALI=1);
- per ogni food_id, se è stato preparato (principale, giorno con cucina)
  nel giorno g-1 o g-2 specificamente (disponibile come avanzo oggi);
- quante volte ogni food_id è già stato usato come spuntino nei giorni
  1..g-1 (vietato se già a 3);
- quante volte ogni dish_id è già stato usato (cucina/pronto) nei giorni
  1..g-1 (vietato se già a 2, varietà settimanale).
I giorni si risolvono in ORDINE (1,2,...,7): il giorno g non può essere
risolto prima che 1..g-1 lo siano, perché i suoi vincoli dipendono dal
loro esito. Non è una perdita di generalità (ogni combinazione valida ha
comunque UN ordine temporale reale), ma limita il parallelismo fra
giorni - dichiarato, non un difetto nascosto.

**Cosa riceve e restituisce il Livello A-giorno.**
Riceve: g, kcal, profilo, seme, protein_g_min (come oggi); i 4 insiemi
di restrizioni da 1..g-1 sopra; eventuali tagli già accumulati per QUESTO
giorno da tentativi precedenti (stesso meccanismo di aggiungi_taglio di
oggi, ristretto a un giorno).
Restituisce: il candidato (piatti scelti di quel giorno) e i suoi
metadati per il coordinatore, oppure "nessun candidato" (CP-SAT
INFEASIBLE/UNKNOWN per quel giorno con quelle restrizioni).

**Tagli: due livelli, non uno.**
- Se il Livello B fallisce sui grammi (come oggi) e il nucleo minimo si
  localizza a un giorno g, il taglio va SUL Livello A-giorno di g (non
  più sul Livello A unico): si esclude quel nucleo, si ririsolve SOLO il
  giorno g (i giorni ≠g restano fermi al loro candidato), si riverifica
  il coordinatore (aritmetica, istantaneo) e si riprova il Livello B.
- Se il COORDINATORE stesso rifiuta la combinazione (es. due giorni
  hanno scelto la stessa principale), il "nucleo" è la coppia/i giorni in
  conflitto: il taglio va sul giorno PIÙ RECENTE in conflitto (quello che
  ha causato la violazione guardando ai giorni precedenti già fissati),
  si ririsolve solo quello, si riverifica.
- Se un nucleo di Livello B risulta "di settimana" (più giorni insieme,
  raro: mai osservato in BLOCCO R3/R4), si tagliano tutti i giorni
  coinvolti e si ririsolvono in ordine da quello più vecchio in poi (i
  successivi dipendono dal suo nuovo esito).

**Sicurezza (punto 6 del brief): "impossibile dimostrato" resta raro e
prudente.** Un giorno che non trova candidato nel tempo rimasto è
"non concluso", mai "impossibile": un fallimento del Livello A-giorno
CON restrizioni da giorni precedenti non prova che la settimana sia
impossibile, prova solo che QUESTA sequenza di scelte precedenti non
lascia spazio - serve tagliare i giorni precedenti, non dichiarare nulla.
L'unica prova di impossibilità che implemento: se il Livello A-giorno di
g, risolto SENZA nessuna restrizione da altri giorni (il caso più
permissivo possibile), è INFEASIBLE da CP-SAT - allora nessuna sequenza
di giorni precedenti può aiutare, è un'impossibilità vera. Più debole
della prova esauriente di oggi (che richiede di esaurire tutti i tagli
possibili sull'intera settimana), ma sempre e solo una prova vera, mai un
prodotto del tempo scaduto.

### Punto 3 — esattezza, vincolo per vincolo

| Vincolo | Esatto? | Perché |
|---|---|---|
| 1. completi_max | Sì | Somma di un bit per candidato, nota dopo ogni giorno risolto |
| 2. ripetizioni principali | Sì | Somma di un conteggio per food_id per candidato; sequenziale (vietato se già usato prima) |
| 3. ripetizioni spuntini | Sì | Stessa forma del punto2, soglia3 |
| 4. ripetizioni via contati/precedenti | Sì | Stessa forma, catena cumulativa invece di somma pura |
| 5. avanzi (finestra2giorni) | Sì | Stessa forma, finestra invece di somma cumulativa |
| 6. quote proteiche | Sì | Somma di un conteggio per gruppo per candidato |
| 7. varietà settimanale | Sì | Somma di un conteggio per dish_id per candidato |
| 8. calorie media/sale media/saturi media | Sì | Somma dei contributi (stesse formule di oggi) per candidato - nessuna perdita, è la stessa condizione necessaria già provata, solo valutata su 7 numeri invece che su tutti i piatti insieme |

**Nessun vincolo settimanale risulta non divisibile in modo esatto.**
Tutti si riducono alla stessa forma: una proprietà nota e fissa di ogni
candidato giorno, combinata per somma o per catena cumulativa attraverso
i 7 giorni. Procedo con l'implementazione (PARTE2).

### PARTE2 — implementazione

Fatto: `livello_a.py` esteso con `giorni=[g]` + `restrizioni` (limiti
residui invece che totali di settimana) e `metadati_candidato()` (i
contributi del punto8 e i conteggi 1-7, stessa aritmetica di oggi).
Nuovo file `due_livelli/scheletro.py`: coordinatore che risolve i 7
giorni IN ORDINE, verifica i vincoli1-8 sui candidati, e se il Livello B
fallisce sui grammi taglia il Livello A-giorno responsabile (stesso
nucleo minimo di ciclo.py, localizzato al giorno). Variante attivabile a
parte (`scheletro.genera`), non sostituisce `ciclo.genera`. Commit
91e3549.

Test permanente (punto7 del brief): per ognuno dei 7 piani veri, lo
scheletro che corrisponde esattamente al piano vero (restrizioni ricavate
dai giorni PRECEDENTI dello stesso piano vero, non da un solve) è stato
verificato su OGNI giorno - fissando le scelte vere come vincoli e
controllando che il Livello A-giorno resti FEASIBLE. **0 violazioni su
8 profili verificati** (`test_due_livelli_scheletro.py`).

**Bug trovato in PARTE3, non in PARTE2**: vedi sotto.

### PARTE3 — misura

Prima corsa (36 profili, seme101, 25s, con `olio_a_livelli=True,
informato=True` - la base di lavoro richiesta, "entrambe"): **0/36
concludono**, quasi tutti a `ricerca_inconclusa` con 84-200 giri. Numero
che non torna rispetto ai test di PARTE2 (che convergono in <1s senza
flag): fermato, investigato prima di misurare oltre.

**Causa, trovata per isolamento** (giorno1 da solo, con ciascun flag,
converge in0,1-0,3s - il bug non è nella costruzione del Livello
A-giorno):

1. **Suggerimento mai collegato.** Il giro scheletro<->giornate
   ricostruiva un `LivelloA` nuovo di zecca a ogni taglio sullo stesso
   giorno (la base di lavoro "variante c" prevedeva il suggerimento dal
   tentativo precedente, ma non era stato scritto in `scheletro.py`):
   ogni ri-risolvi partiva a freddo. Con `olio_a_livelli`/`informato`
   attivi questo bastava a far esplodere i giri. Le restrizioni di un
   giorno dipendono SOLO dai giorni precedenti (mai dal giorno stesso,
   provato al punto3 sopra): quando l'unica differenza fra un giro e il
   successivo è un taglio in più sullo stesso giorno, si può riusare lo
   stesso oggetto `LivelloA` e il suggerimento dal solver precedente,
   invece di ricostruire da zero. Corretto con una cache per giorno
   (`_ottieni_giorno`).
2. **Un secondo buco, algoritmico non di prestazioni.** La verifica
   finale (medie settimanali, punto8) tagliava SEMPRE e SOLO l'ultimo
   giorno, anche quando la causa del fallimento stava nei giorni
   precedenti: nessun taglio sull'ultimo giorno può risolverlo in quel
   caso, quindi il giro restava bloccato a tagliare lo stesso giorno
   all'infinito (osservato su P01 con `informato`: stesso `causa:
   calorie_media_minimo` ripetuto decine di volte). Corretto con la
   STESSA escalation già usata nel file per il backtrack su giorno
   infeasible e per il fallback "nucleo di settimana" di
   `_taglio_livello_b`: se lo stesso giorno viene tagliato troppe volte
   di fila (soglia25) per questa causa, il taglio si allarga al giorno
   precedente. Non una tecnica nuova.

Dopo i due fix (commit be5bf9a), test permanente e smoke test rifatti
girare: ancora 0 violazioni, 4/4 passati. Rimisurato P01 con `informato`
da solo: converge, ma in39,2s (sopra i25s) - la soglia di escalation25
è un compromesso fra i giri sprecati se troppo bassa e il tempo perso a
insistere sullo stesso giorno se troppo alta; non ritoccata oltre,
perché non è detto che un numero diverso aiuti IN GENERALE e non solo su
questo profilo (decisione di disegno, non mia).

**Misura vera, macchina non ferma** (46 minuti fra le due corse, carico
salito a 5-11 di media durante la corsa scheletro per `corespotlightd`/
`mds` di macOS - verificato con `ps`, non processi lasciati da questa
sessione - sceso a~2 per la corsa base: le due corse NON sono state
fatte a parità di carico, il numero dei GIRI/TENTATIVI non dipende dal
carico ma il TEMPO sì, quindi i tempi sotto sono da leggere con questo
margine di dubbio):

| id | base(c): esito/tentativi/tagli/tempo | scheletro+giornate: esito/giri/tagli/tempo |
|---|---|---|
| P01 | piano 1/0/9,19s | piano 44/44/12,78s |
| P02 | inconclusa 4/4/25,01s | inconclusa 26/26/4,72s |
| P08 | piano 1/0/5,19s | inconclusa 99/99/24,99s |
| P10 | piano 1/0/7,95s | inconclusa 92/92/25,0s |
| P18 | piano 3/2/21,31s | inconclusa 86/86/24,99s |
| P19 | piano 4/3/21,99s | inconclusa 88/88/25,0s |
| P23 | piano 4/3/21,63s | inconclusa 76/76/25,0s |
| P32 | piano 1/0/9,42s | piano 29/29/5,4s |
| tutti gli altri (28 profili) | inconclusa | inconclusa |

**Totali**: base(c) **7/36** concludono (media9,19-25,12s sui tentativi,
media sui SOLO convergenti13,81s, massimo21,99s). scheletro+giornate
**2/36** concludono (media sui convergenti9,09s, massimo12,78s - più
rapido quando converge, ma converge quasi sempre meno spesso). Nessuno
dei due arriva vicino a30/36: salto il rerun a3semi per entrambe le
varianti, come previsto dal punto10 del brief.

**P02 torna a concludere? No, in NESSUNA delle due varianti.** Con
`olio_a_livelli=True, informato=True, usa_suggerimento=True`, base(c)
resta a `ricerca_inconclusa` (4tentativi,25,01s) esattamente come
scheletro+giornate - P02 non è un caso rotto da questo blocco, è un
profilo difficile indipendente dalla scomposizione in giorni.

**Il limite è il motore o il catalogo? Il motore.** Candidati per pasto
(costruzione del Livello A-giorno1, nessun solve, stessi flag):

| id | esito scheletro | variabili | candidati pranzo/cena |
|---|---|---|---|
| P01 | piano | 2448 | 329 |
| P32 | piano | 2448 | 329 |
| P03 | inconclusa | 2448 | 329 |
| P05 | inconclusa | 2448 | 329 |
| P29 | inconclusa | 2448 | 329 |
| P08 | inconclusa | 1622 | 191 |
| P36 | inconclusa | 1493 | 185 |

P01 e P32 (gli unici che concludono) hanno ESATTAMENTE lo stesso numero
di candidati di P03/P05/P29 (che non concludono): il catalogo non è più
povero per i profili che falliscono. P08 e P36 hanno MENO candidati di
P01 eppure falliscono comunque. Il catalogo non è il collo di bottiglia
qui: è la ricerca che deve soddisfare insieme le3condizioni di media
settimanale (punto8) E la fattibilità in grammi al Livello B con
olio/porzioni discretizzate - per la maggioranza dei profili questo
richiede esplorare molte più combinazioni di quante il ciclo
taglio+suggerimento-per-giorno riesca a percorrere in25s (quasi tutti i
casi falliti sono vincolati dal TEMPO, non da `MASSIMO_GIRI=200`: il
massimo osservato è139giri su36profili, mai vicino al tetto).

### Conclusione, non adottata

Il bug del PARTE3 (suggerimento mai collegato + taglio sempre
sull'ultimo giorno) era reale e ora è corretto: senza quel fix la
variante sarebbe stata 0/36 per un difetto di implementazione, non per
un limite intrinseco. Corretto il bug, il limite che resta (2/36 contro
7/36 di base(c), sullo stesso catalogo e la stessa configurazione) è
di ricerca: scomporre la settimana in7problemi piccoli rende OGNI
singolo giorno quasi istantaneo (confermato in PARTE2), ma il
coordinamento fra giorni per soddisfare le medie settimanali costa più
giri di quanti il meccanismo di taglio-e-suggerimento-per-giorno riesca
a esplorare in25s, per la maggioranza dei profili con `olio_a_livelli`
e/o `informato` attivi.

Non adotto questa variante come definitiva: resta un parametro
(`scheletro.genera`, non sostituisce `ciclo.genera`). Si decide in chat.

FINE BLOCCO R5.

## BLOCCO R6 — dove sta il limite + ricerca con obiettivi elastici (7 novembre 2026, in chat)

Base di riferimento: "entrambe" (`olio_a_livelli=True, informato=True`) +
suggerimento dal tentativo precedente (`usa_suggerimento=True`) su
`ciclo.genera` - base(c), stessa configurazione di BLOCCO R5 PARTE3.
scheletro+giornate resta parcheggiato, non toccato in questo blocco.

### PARTE0 — condizioni di misura

Carico prima della corsa di PARTE1: `uptime` → medie1,82/2,60/4,64 (sotto
soglia3 sul minuto). Proseguo senza attesa.

### PARTE1 — scelta degli8profili e perché

Dai29profili che falliscono in base(c) a BLOCCO R5 PARTE3 (25s), scelti
per coprire dimensioni DIVERSE del profilo, non solo kcal diverse:

| id | perché | dimensione coperta |
|---|---|---|
| P02 | 1800kcal - il PIÙ BASSO fra i falliti (P01 a1500 converge) | poche kcal |
| P05 | 2800kcal esatto, onnivoro senza altri vincoli | kcal richiesto dal brief |
| P09 | vegetariano puro, nessun altro vincolo | dieta vegetariana |
| P20 | pescetariano + glutine allergia assoluto, 3200kcal | combinazione richiesta dal brief |
| P24 | cena15min + SENZA forno (unico profilo fallito con attrezzi ridotti) | pochi minuti E pochi attrezzi insieme |
| P14 | lattosio intolleranza assoluto, onnivoro altrimenti semplice | allergia/intolleranza isolata (non glutine, già in P20) |
| P29 | cucina solo3giorni/settimana (lun/mer/ven) invece di7 | avanzi/varietà sotto pressione |
| P28 | pranzo fuori nei feriali | struttura pasti con pranzo esterno |

P24 è l'unico profilo fallito con attrezzi ridotti nel banco, quindi
copre "pochi attrezzi" E "pochi minuti" nello stesso profilo - non
duplico la scelta con un secondo profilo solo-tempo (P26, vegetariano,
avrebbe duplicato la dimensione dietetica già coperta da P09).

Corsa lanciata: 8 profili, base(c), scadenza300s, stessa configurazione
di BLOCCO R5 (seme101). Risultati sotto.

**Risultato (scadenza300s, carico macchina2-5 durante la corsa, dentro
soglia):**

| id | esito | tentativi | tagli | tempo |
|---|---|---|---|---|
| P02 | inconclusa | 63 | 63 | 299,5s |
| P05 | inconclusa | 56 | 56 | 300,1s |
| P09 | inconclusa | 76 | 76 | 300,0s |
| P20 | inconclusa | 53 | 53 | 299,5s |
| P24 | inconclusa | 52 | 52 | 299,8s |
| P14 | **piano** | 27 | 26 | 131,0s |
| P29 | **piano** | 25 | 24 | 171,4s |
| P28 | inconclusa | 45 | 45 | 299,3s |

**2/8 concludono dandogli12× il tempo normale** (P14 a131s, P29 a171s -
entrambi ben sopra i25s standard, ma ben sotto i300s disponibili: più
tempo li avrebbe risolti anche a una scadenza intermedia). **6/8 restano
inconclusi anche a300s** - non è un problema di "pochi secondi in più",
a parità di configurazione16× più tempo non basta. **Nessuno dei8 risulta
`impossibile_dimostrato`**: CP-SAT non prova mai l'impossibilità per
questi casi, semplicemente non trova né una soluzione né una prova in
tutto il tempo dato - la ricerca non converge, non si esaurisce.

Nota: P14 e P29 (gli unici2 che risolvono) sono entrambi fra i profili
con un VINCOLO SPECIFICO isolato (P14 lattosio, P29 cucina limitata a
3giorni) più che per kcal basse o alte - non emerge una correlazione
ovvia con nessuna delle dimensioni scelte al punto2, se non che
ENTRAMBI riducono lo spazio di scelta rispetto al caso generico
(P14: meno ricette ammesse; P29: meno giorni da riempire, 3invece di7).
Osservazione, non una spiegazione provata - da verificare in PARTE2.

### PARTE2 — un gruppo di regole alla volta (solo misura)

**Meccanismo**: nessuna modifica al codice di produzione. Ogni corsa
avviene in un sottoprocesso isolato dove gli attributi di `regole.py`
del gruppo tolto sono sovrascritti (es. `R.SALE_GIORNO=10**6`) prima di
costruire il catalogo/Livello A/B - zero differenze nei file del
motore, verificato (`git diff` vuoto su `quadrio_gen/` dopo la corsa).
Verificato anche che la corsa di controllo ("nessuno") riproduce
l'esito di BLOCCO R5 per gli stessi profili a25s (P02 t=4/25,01s qui
contro t=4/25,01s in BLOCCO R5, P14 t=4/24,6s contro t=4/25,0s, P29
t=3/25,0s contro t=3/25,0s - stesso meccanismo, stessa riproducibilità).

**Gruppi che il brief cita ma che NON ESISTONO nel motore due_livelli**
(verificato con grep su livello_a.py/livello_b.py/regole.py/banco/criteri.js,
non assunto): **fibra** esiste solo come peso morbido nell'obiettivo del
MOTORE VECCHIO (obiettivo.py, `PESI_PREFERENZE['fibra']`) - mai un
vincolo rigido, né nel motore vecchio né in due_livelli; nel verificatore
(banco/criteri.js) è nei "registrati" (solo riportato), non nei criteri
RIGIDI che fanno fallire un piano. **Frutta/verdura400g** e **zuccheri
liberi** non esistono da nessuna parte nel codice (nessun hit). Non
sono stati tolti perché non c'è nulla da togliere - non è un'omissione
di misura, è un fatto sul codice attuale.

**Gruppi usati, 11 (i10 del brief realmente implementati + `tempo`,
aggiunto per completezza):** calorie_media (tolleranza±3% settimanale),
proteine_minime (`protein_g_min=0`), saturi (10%energia, media
settimanale), sale (6g/die e5g media), tetti_porzione (TETTI/PASTA_RISO
per ingrediente), olio (15g/pasto, 37g/giorno, minimo5g), pane
(150g/giorno), quote_proteiche (min/max settimanali per gruppo),
varieta_ripetizioni (varietà giornaliera/settimanale + ripetizioni
principali/spuntini), modelli_pasto (COMPLETI_MAX=2/settimana +
AMIDO_PORTATE_MAX=1/pasto - NON la partizione unico/completo/
secondo_contorno stessa, troppo strutturale per essere "tolta" senza
ridisegnare come i candidati vengono rappresentati), tempo
(minuti_pasto→illimitato).

**Risultato (8 profili × 12 varianti incluso il controllo, 25s):**

| id | sblocca con |
|---|---|
| P02 | saturi, tetti_porzione, olio, quote_proteiche, varieta_ripetizioni, modelli_pasto (6 gruppi diversi) |
| P14 | proteine_minime, saturi, varieta_ripetizioni, modelli_pasto (4 gruppi) |
| P24 | tetti_porzione (1 gruppo) |
| P29 | modelli_pasto (1 gruppo) |
| P05, P09, P20, P28 | NESSUN gruppo tolto da solo basta |

**Quante volte ogni gruppo sblocca (su8profili):** modelli_pasto **3**
(P02,P14,P29) - il più efficace; saturi **2** (P02,P14); varieta_
ripetizioni **2** (P02,P14); tetti_porzione **2** (P02,P24); proteine_
minime, olio, quote_proteiche **1** ciascuno (sempre P02); calorie_media,
sale, pane, tempo: **0**, non sbloccano nessuno degli8 da soli.

**P02 è un caso limite, non un caso duro**: si sblocca con6gruppi
diversi presi singolarmente (quasi la metà dei gruppi provati) - è
vicinissimo al margine su più fronti insieme, non bloccato da UNA regola
specifica. P05/P09/P20/P28 sono l'opposto: nessuna singola regola,
tolta da sola, li sblocca - la causa (se c'è) è nella combinazione, non
in una regola isolata (consistente con PARTE1: questi4 restano
inconclusi anche a300s).

**Risposta alla CONSEGNA (non proporre di allentare, dire cosa manca)**:
`modelli_pasto` è il gruppo più efficace (COMPLETI_MAX+AMIDO_PORTATE_MAX
insieme). Il meccanismo più probabile, dato che COMPLETI_MAX limita a2
i pasti "completo" (secondo+contorno separati) per settimana: se
rilassarlo sblocca P02/P14/P29, l'ipotesi è che il catalogo non abbia
ABBASTANZA piatti "unico" (primo con proteina o secondo con tutto incluso,
senza bisogno del modello "completo") che da soli raggiungono il target
calorico/proteico di questi profili - il motore avrebbe bisogno di più di
2pasti "completo" a settimana per compensare, e il tetto glielo impedisce.
Non verificato con un conteggio diretto dei piatti per modello in questo
blocco (servirebbe un audit separato del catalogo per confermarlo con un
numero, non solo con la meccanica del vincolo) - lo segnalo come ipotesi
dal meccanismo, non come fatto misurato. Lo stesso vale, più debolmente,
per `saturi` e `varieta_ripetizioni`: entrambi tolgono un tetto di
settimana, consistente con "il catalogo ha scelte sufficienti giorno per
giorno ma non abbastanza VARIETÀ nella settimana per restare sotto quei
tetti senza ripetere piatti" - stessa cautela, ipotesi dal meccanismo,
non un conteggio diretto.

Commit a fine PARTE2.

### PARTE3 — variante "obiettivi elastici"

**Disegno (livello_a.py, `elastica=True`, solo settimana_intera - lo
scheletro+giornate resta parcheggiato)**: RIGIDI (invariati) scelte
dell'utente, struttura dei pasti, tetti di porzione, olio, pane; ELASTICI
(scarto>=0 nell'obiettivo invece di un vincolo rigido) calorie giorno e
settimana, proteine giorno, sale giorno e settimana, saturi settimana,
quote proteiche settimanali min e max - esattamente i5gruppi di PARTE2
che riguardano nutrienti/quote, non gli altri6 (rigidi anche qui, per
scelta del brief punto6). Ogni scarto pesato con R.PESO_ELASTICO diviso
la propria soglia (regole.py): sale e saturi più pesanti (rischio
cardiovascolare), poi proteine (soglia di sicurezza), poi calorie
(bilancio energetico), poi le quote (più tollerabili). Suggerimento dal
tentativo precedente mantenuto (`a.imposta_suggerimento`, stesso
meccanismo di BLOCCO R4). Nuova funzione `ciclo.genera_elastico()`: un
candidato con scarto totale>0 NON va al Livello B (la stessa condizione
necessaria che lo ha reso scarto>0 a Livello A vale anche sui grammi
veri, provarlo sarebbe inutile); un piano si promuove SOLO se il
verificatore esatto lo passa con zero violazioni, invariato.

**Bug trovato dal test permanente (punto8), corretto prima di misurare**:
il primo tentativo faceva coesistere l'obiettivo degli scarti con le
preferenze morbide esistenti (PESI_PREFERENZE, la più grande è
non_graditi=1e12), scalando gli scarti abbastanza da dominarle (serviva
un rapporto peso/soglia minimo, quello delle calorie settimanali su un
profilo molto calorico, sopra1e15 - ma il rapporto massimo, una quota con
soglia=1, sarebbe allora arrivato a~1,6e21) - CP-SAT rifiuta qualunque
coefficiente d'obiettivo sopra1e20 (`mip_max_valid_magnitude`):
MODEL_INVALID su **tutti e7** i piani veri del test permanente
(`test_due_livelli_elastica.py`), primo colpo. Non un conflitto di
disegno vero (il brief non chiede di mantenere le preferenze esistenti
insieme agli scarti, dice solo "l'obiettivo del Livello A è minimizzare
la somma pesata degli scarti") - **corretto facendo saltare le preferenze
esistenti quando elastica=True** (`_obiettivo()` ritorna subito): una
volta raggiunto scarto=0 un piano è comunque promosso solo dal
verificatore esatto, quale piatto specifico fra i tanti a scarto=0 non
cambia l'esito, non serve una priorità più fine qui. ELASTICA_SCALA
riportato da1e20 (il tentativo di dominanza) a1e9 (basta a ordinare i5
gruppi fra loro, nessun bisogno di dominare altro). Test permanente
rifatto girare: **0 violazioni su7 piani veri**. Risuite esistenti
(condizioni_necessarie, scheletro, scheletro_ciclo): **6/6 passano**,
nessuna regressione sul comportamento di sempre (elastica=False di
default, invariato).

**Smoke test su P01 (primo disegno, un'unica somma pesata)**: NON
converge, né a25s (4tentativi,3tagli) né a60s (10tentativi,9tagli) -
P01 è TRIVIALE in base(c) (0,7-9s,0tagli). Causa isolata: scartare le
preferenze (per risolvere il MODEL_INVALID sopra) ha un costo reale, non
solo un rischio teorico - senza non_graditi/salute a guidarla, la
ricerca elastica trova scarto=0 su combinazioni "di margine" che il
Livello B rifiuta più spesso (nucleo su giorno6, dimensione1, kcal_min/
proteine, ripetuto). Riportato in chat; Matteo ha chiesto una
ricostruzione a DUE fasi separate, non un'unica somma, invece di
scegliere fra le opzioni proposte.

**Secondo disegno (due fasi per tentativo, non più una somma)**: fase1
(`a1`, elastica=True) minimizza SOLO la somma degli scarti, pesi
d'ordine1 (ELASTICA_SCALA=1, non più1e9: senza le preferenze nello
stesso obiettivo non c'è più nulla da dominare), suggerimento dal
proprio tentativo precedente. Se fase1 trova scarto totale=0: fase2
(`a2`, elastica=False, le preferenze di sempre, intatte) riparte dalla
stessa zona (`_hint_fra_modelli`, suggerimento tradotto per chiave
giorno/pasto/ricetta fra le due istanze - oggetti diversi anche per la
stessa selezione) e cerca una scelta concreta - **garantita FEASIBLE
per costruzione**: la stessa condizione necessaria che a fase1 richiede
scarto=0 vale identica sui vincoli rigidi di fase2 (è la stessa
aritmetica, è esattamente ciò che il test permanente del punto8 prova).
Se il Livello B rifiuta la scelta di fase2, lo stesso nucleo si taglia
su ENTRAMBI i modelli (`_taglia_su_chiavi`, `_nucleo_da_tagliare`
estratto da `_taglio_a_nucleo_minimo` per restituire il nucleo invece
di applicarlo subito a un solo modello).

**Bug trovato nella verifica, corretto subito**: il primo smoke test col
nuovo disegno si fermava con un errore Python (RuntimeError) sul SECONDO
tentativo di P01 - il controllo "fase2 deve sempre riuscire" trattava
UNKNOWN (tempo scaduto su QUESTO tentativo - fase1 di un giro successivo
può consumare gran parte del budget residuo) come se fosse
un'incoerenza vera fra i due modelli. Non lo è: solo INFEASIBLE
proverebbe un'incoerenza (CP-SAT non lo dichiara mai per sola scadenza -
regola già nota, vedi BLOCCO R4). Corretto distinguendo i due casi:
INFEASIBLE resta un errore da fermare e scrivere, UNKNOWN è "non
concluso" come ogni altra scadenza.

**Smoke test, disegno corretto**: P01 **ancora `ricerca_inconclusa`**
a25s (1tentativo,1taglio, tutto il tempo usato) - matematicamente
solido ora (nessun crash, fase2 garantita fattibile quando richiamata),
ma ogni ciclo fase1+fase2 costa ~12-13s (fase1 ~7-8s per ottimizzare
fino a scarto=0, fase2 ~4-5s) contro il sub-secondo tipico di base(c)
per tentativo - **in25s ci stanno solo~2cicli completi**, troppo pochi
per un profilo che base(c) risolve all'istante. P05 e P09 (due dei
profili che NON convergono mai in base(c), nemmeno a300s - PARTE1):
`ricerca_inconclusa` anche con la variante elastica (2e3tentativi),
stesso esito di base(c) - né meglio né peggio su questi.

**Deciso con Matteo: FERMARSI qui** (regola del brief, punto5: "se su
P01 la variante non converge almeno quanto la base(c), fermati"). La
variante elastica, nel disegno a due fasi, è: **uguale a base(c) sui
casi già duri** (P05, P09 - nessun vantaggio, nessun danno) e **peggiore
di base(c) sul caso banale** (P01 - un costo fisso per ciclo, ~12-13s,
che base(c) non ha mai bisogno di pagare). Non misurata sui36profili
per questo motivo - non avrebbe aggiunto informazione: il costo-per-
ciclo è già la spiegazione, non serve vederla ripetuta36volte. Codice
mantenuto come parametro (`ciclo.genera_elastico`, non adottato,
non sostituisce `genera()`), test permanente e suite esistenti intatti.

### CONSEGNA

**Il limite non è lo stesso per tutti i profili - è il motore per
alcuni, regole+catalogo insieme per altri. Non un singolo "è questo".**

**Gruppo1 - P02, P14, P29: il motore (velocità/ricerca), non una
regola specifica.** PARTE1: P14 e P29 concludono a300s (131s e171s),
molto sotto il tetto - più tempo basta, davvero. PARTE2: P02 si sblocca
con**6gruppi diversi** tolti uno alla volta (saturi, tetti_porzione,
olio, quote_proteiche, varieta_ripetizioni, modelli_pasto) - non è
bloccato da UNA regola, è al margine su più fronti insieme: allentare
QUALUNQUE delle tante basta a farlo passare. Stesso per P14 (4gruppi) e
P29 (1gruppo, modelli_pasto). Questo è il profilo di un caso "quasi
ammissibile" dove la ricerca non trova in tempo la combinazione giusta,
non di una regola realmente incompatibile col catalogo.

**Gruppo2 - P05, P09, P20, P28: non una regola isolata, non le5regole
nutrizionali insieme, probabilmente le regole RIGIDE non toccate qui +
il catalogo, o il motore su un problema più duro.** PARTE1: nessuno dei
4 conclude nemmeno a300s (12× il tempo normale) - aspettare non basta.
PARTE2: NESSUN gruppo tolto da solo li sblocca (12varianti provate a
testa). PARTE3: anche rilassando **tutte e5** le regole
nutrizionali/quote CONTEMPORANEAMENTE (non una alla volta, tutte
insieme, nell'obiettivo elastico), lo scarto arriva a0 (quindi quelle
5regole INSIEME non sono la causa - un selezione che le soddisfa tutte
esiste ed è stata trovata) ma il piano non si conclude comunque in25s:
il collo di bottiglia per questi4 non è nell'aritmetica dei nutrienti/
quote, è altrove - nelle regole rimaste rigide anche in PARTE3 (struttura
dei pasti, tetti di porzione, olio, pane, varietà/ripetizioni, tempo,
le scelte dell'utente) insieme al catalogo, o nella velocità del motore
su un problema combinatoriamente più difficile indipendentemente dalle
soglie numeriche. Non distinguibile con le misure fatte in questo
blocco: servirebbe lo stesso esperimento di PARTE2 anche sui6gruppi
rigidi rimasti (non fatto - fuori dal perimetro di PARTE3, che il brief
riserva solo a nutrienti/quote).

**Dove NON proporre di allentare, ma dire cosa manca (CONSEGNA,
istruzione esplicita)**: `modelli_pasto` resta il singolo gruppo più
efficace (3/8). Il meccanismo: COMPLETI_MAX limita a2i pasti "completo"
a settimana; se rilassarlo aiuta, l'ipotesi (dal meccanismo del
vincolo, non da un conteggio diretto - vedi PARTE2) è che manchino
piatti "unico" (un unico secondo/primo con tutto incluso, niente
"completo") sufficientemente sostanziosi da centrare kcal/proteine di
questi profili senza bisogno di un terzo pasto completo nella settimana.
Stessa cautela per `saturi` e `varieta_ripetizioni`: ipotesi che manchi
VARIETÀ sufficiente nel catalogo per restare sotto quei tetti
settimanali senza ripetere piatti - non misurata con un conteggio
diretto dei piatti per modello/categoria in questo blocco.

**Non adottata nessuna variante come definitiva** (scheletro+giornate,
"obiettivi elastici"): entrambe restano parametri sperimentali accanto
al motore di sempre (`ciclo.genera`/`ciclo.genera_elastico`/
`due_livelli.scheletro.genera`). Si decide in chat.

FINE BLOCCO R6.

## BLOCCO R7 — pasti precomposti (7 novembre 2026, in chat)

Base di confronto: "entrambe" + suggerimento (variante c), come R6.
Variante elastica e scheletro+giornate restano parcheggiate.

### PARTE1 — generatore dei pasti validi

Nuovo modulo `due_livelli/pasti.py`: enumerazione (non un solve) delle
combinazioni di piatti valide per una casella, replicando ESATTAMENTE le
regole di singolo pasto di `_pasto()`/`_vincoli_settimana()`
(livello_a.py) - stessa struttura unico/completo/secondo_contorno
(metadati.py/`modello()`), stesso tetto olio15g/pasto, stesso "un solo
amido" (AMIDO_PORTATE_MAX), stessa esclusione cena-specifica su
contorni/pane non-pane/patate, stesso tempo (pronti a0min), stessa
trasportabilità, stessi `catalogo.ammesse()`/`vietati()` (solo Italia,
dieta, allergie - già esistenti, riusati senza duplicare).

**Trovato un buco nei dati, non nel codice, prima di misurare**: il
brief chiede di filtrare per attrezzi, ma **nessuna ricetta del
catalogo ha `attrezzi` popolato** (verificato su tutte le ricette:
sempre `None`). La regola del livello più vecchio che fa questo
controllo (`ab.py`) tratta "nessun dato" come "vietato sempre"
(`isinstance(...,list)` richiesto) - applicata a QUESTO catalogo,
azzererebbe ogni casella per ogni profilo: non può essere il
comportamento inteso. Interpretato "nessun requisito dichiarato" come
"sempre ammesso" (un requisito dichiarato, quando esiste, resta dentro
ciò che il profilo possiede) - la lettura che non inventa un vincolo che
i dati non sostengono.

**Misura sui36profili, seme101** (colazione, spuntino, pranzo feriale,
pranzo portato, pranzo weekend, cena feriale, cena weekend, pranzo/cena
senza cucina -9caselle×36profili):

| casella | esito |
|---|---|
| colazione | OK su **36/36**, 22-43 pasti |
| spuntino | OK su **36/36**, 34-53 pasti |
| pranzo feriale | **supera50.000 su36/36** - sempre |
| pranzo portato da casa | **supera50.000 su36/36** - sempre, anche filtrando per trasportabile |
| pranzo weekend | **supera50.000 su36/36** - sempre |
| cena feriale | supera50.000 su**18/36** (i profili con cena_min generoso); OK sugli altri18 (106-904 pasti, cena_min breve) |
| cena weekend | supera50.000 su**22/36**; OK sugli altri14 (236-1190 pasti) |
| pranzo senza cucina | **0 pasti su36/36** |
| cena senza cucina | **0 pasti su36/36** |

Tempo: sempre <0,3s per casella (il limite si raggiunge quasi
istantaneamente - la combinatoria esplode, non il tempo di calcolo).

**0 pasti, impossibile dimostrato, causa trovata (brief punto3)**:
pranzo/cena "senza cucina" (senza fare leva su un avanzo, che resta
comunque una regola CROSS-pasto, PARTE3 punto6, non precomponibile qui)
sono impossibili per OGNI profilo per la STESSA causa catalogo-wide:
**zero ricette "pronto" con meal_slot primo o secondo** (verificato:
0primi pronti, 0secondi pronti, su tutto il catalogo). Ogni pasto
principale valido richiede un "ancora" (un primo proteico o un secondo)
- senza nessuna ancora pronta, nessun pasto principale può esistere
senza cucinare. Manca: un secondo (o un primo con proteina_principale)
che sia anche "pronto" secondo la stessa regola di `metadati.pronto()`
(solo ingredienti nei gruppi PRONTI_GRUPPI, nessuna parola di cottura
negli step) - es. un secondo a base di affettati/formaggio/uova sode
già pronte, o un primo freddo con legumi in scatola e verdura cruda.

**Supera50.000, fermato, non implementata una riduzione (brief
punto3)**: pranzo (tutte e3le varianti) sempre, cena per metà dei
profili. Causa: la combinatoria di "completo" e "secondo_contorno" è
anchor(secondo, fino a176) × primi_non(fino a40, solo completo) ×
contorno_verdura(0/1 su~74) × contorno_pane(0/1 su~7) - già
anchor×verdura×pane da solo supera50k per "completo" (176×40×75×8≈
4,2milioni prima di qualunque filtro di tempo/attrezzi/dieta).

**Proposte di riduzione (non implementate, per Matteo)**:
1. **Deduplicare per intervallo nutrizionale, non per piatto esatto**: il
   Livello A non ha bisogno di sapere QUALE contorno specifico, solo
   l'intervallo risultante e gli ingredienti (per "max2portate"). Molti
   contorni della stessa categoria producono intervalli quasi identici -
   raggrupparli a scaglioni e tenere un rappresentante per scaglione×
   categoria invece di tutti.
2. **Fissare un contorno rappresentante "dominante" per categoria**
   (quello con l'intervallo più ampio) e lasciare solo l'anchor come
   variabile: drastica riduzione, ma perde la possibilità che il
   Livello A VARI il contorno da un pasto all'altro (varietà settimanale
   dei contorni ne risente).
3. **Scartare le combinazioni dominate** (stesso anchor, intervallo
   contenuto in un'altra, nessun vantaggio di tempo/olio/ingredienti) -
   corretto in principio, ma un ordine parziale multidimensionale non
   banale da implementare in modo efficiente.
4. **Precomporre solo l'ancora, non il contorno**: il generatore
   produce solo le opzioni di anchor (secondo/primo, ~150-200 opzioni,
   dentro il limite), i contorni restano variabili booleane SEPARATE nel
   Livello A come oggi - riduce l'ambito dell'idea originale (non tutte
   le regole del pasto escono dal risolutore, solo quelle sull'ancora),
   ma elimina l'esplosione senza perdere varietà.

**Fermato qui prima di PARTE2/3** (regola del brief: un numero che non
torna si scrive, non si decide da solo). PARTE2 punto4 chiede di
verificare che ogni pasto dei7piani veri compaia nell'elenco generato -
non c'è un elenco per pranzo in NESSUN profilo (sempre superato) e per
metà delle cene, quindi quel test non è eseguibile come scritto per
queste caselle. PARTE3 chiede un booleano per pasto valido - la stessa
assenza di elenco per pranzo lo rende non implementabile come scritto,
per qualunque profilo. Colazione e spuntino restano pienamente
misurabili e implementabili (mai superato, mai zero su36/36) se Matteo
vuole procedere solo su quelle.

### Controllo decisivo: i profili che non concludono sono quelli senza cucina?

Chiesto da Matteo prima di scrivere altro codice. Incrociati i36profili
del banco standard (giorni senza cucina, pranzi fuori, esito base(c)a
25s - BLOCCO R5/R6) con gli8profili di BLOCCO R6 PARTE1 (esito a300s):

| giorni_senza_cucina>0 | pranzi_fuori>0 | profili | esito |
|---|---|---|---|
| Sì (P29, 4giorni) | No | 1/36 | **piano** a300s (via avanzi - il motore reale non ha bisogno della casella "senza cucina" pronto-only, gli avanzi bastano) |
| No | Sì (P28,P35, 5giorni) | 2/36 | inconclusa (ma "pranzo fuori" è trasportabilità, NON la casella "senza cucina" - giorni_cucina resta7/7 per entrambi) |
| No | No | **33/36** | 7piano,26inconclusa |

**Risposta diretta: NO, i profili che non concludono NON sono in
prevalenza quelli senza cucina.** Al contrario: **33dei36profili** non
hanno NESSUN giorno senza cucina e NESSUN pranzo fuori, eppure26di
questi33restano inconclusi in base(c). L'UNICO profilo con giorni senza
cucina (P29) CONVERGE (a300s, non a25s - lento per altre ragioni, ma
non per questa). La scoperta di PARTE1 ("0pasti per la casella senza
cucina, nessun primo/secondo pronto in catalogo") è un difetto di
catalogo VERO e dimostrato, ma **non è la causa prevalente** della
difficoltà di convergenza generale - è irrilevante per33profili su36,
e per il solo profilo che la riguarda il motore reale se la cava comunque
tramite gli avanzi (che restano una regola cross-pasto, mai nella casella
precomposta).

**Difetto di catalogo, registrato (non scritto in dettaglio, come
richiesto)**: manca almeno un primo o un secondo "pronto" (nessuna
cottura, solo ingredienti nei gruppi PRONTI_GRUPPI) nel catalogo
italiano. Tipi di piatto che lo risolverebbero, in linea con la cucina
di casa italiana (categorie, non ricette specifiche): insalate composte
con legumi in scatola o tonno in scatola; affettati magri o formaggi
freschi con verdure crude e pane; uova sode con verdure; hummus o
paté di legumi con verdure crude. Nessuno scritto o inserito in questo
blocco - è una decisione di catalogo, non del generatore.

### PARTE3 (rinominata: riduzione4, "ancora precomposta")

Deciso con Matteo: si procede con la riduzione4 di PARTE1 (non le
opzioni1-3), dato che il controllo sopra non mostra che il blocco sia
tutto nei giorni senza cucina. Il generatore precompone solo
l'**ancora** (il primo proteico o il secondo, col proprio livello
d'olio, tempo, attrezzi, esclusioni - le regole che riguardano SOLO
l'ancora); i contorni restano booleani separati nel Livello A, con la
compatibilità ancora↔contorno espressa come TABELLA PER CATEGORIA
(tipo di ancora×tipo di contorno ammesso), non una regola per coppia di
piatti specifica.

**`pasti.py`, `genera_ancore()` + `CATEGORIA_ANCORA`**: le ancore valide
sono i primi proteici CON base_amidacea (gli altri2/27su P01 non sono
mai utilizzabili come ancora con le regole attuali, scartati - non
sono "zero pasti/impossibile", sono piatti strutturalmente inutilizzabili
in questo ruolo) più TUTTI i secondi (190ancore su P01, ben dentro il
limite - l'esplosione di PARTE1 era nel PRODOTTO ancora×contorni, non
nell'ancora da sola). Tabella per categoria (non per coppia di piatti,
come richiesto): un'ancora già amidacea (proteina_principale+
base_amidacea insieme, "piatto unico" per costruzione - metadati.py)
ammette SOLO verdura come contorno; un'ancora non amidacea ammette
verdura SEMPRE più AL MASSIMO UNO fra {primo non proteico, contorno
base, contorno pane}.

**Livello A (`ancora_precomposta=True`)**: sostituisce, solo per
pranzo/cena, il blocco primi_prot/primi_non/secondi/u/c/ss di `_pasto()`
con `sum(ancora)==1` + `u:=sum(ancora amidacee)`. Tutto il resto
(verdura>=1, un solo amido per pasto, varietà/ripetizioni, avanzi,
quote, olio, tempo, condizioni necessarie) **non cambia**: sono già
generici su `self.pasti[g,p]` (ogni VoceA, ancora compresa, vi passa
dentro come sempre) - nessuna formula duplicata, solo il blocco di
bookkeeping strutturale è stato sostituito. Aggiunto anche il filtro
attrezzi (stessa interpretazione di PARTE1: nessun requisito dichiarato
= sempre ammesso).

**Bug trovato dal primo smoke test, corretto prima di misurare**: P01
(banale in base(c)) falliva SEMPRE con `ancora_precomposta=True`
("Ricontrollo esatto: proteine/sale/saturi", ogni tentativo, nucleo
quasi tutta la settimana) - causa: `u` (piatto unico, letto dal
Livello B per i tetti di porzione pasta_riso) contava solo i primi
proteici amidacei, NON i secondi amidacei (7/176su P01) che per
`metadati.modello()` sono ANCH'ESSI "piatto unico" validi (un principale
solo, proteina_principale+base_amidacea insieme, qualunque slot - non
solo un primo). Corretto: `u := sum(primi_prot amidacei) +
sum(secondi amidacei)`. Dopo la correzione: P01 **piano** (4tentativi,
3tagli,21,9s - non0tagli come in base(c), ma dentro la variabilità
normale già osservata per altri profili in base(c) stessa, es. P18/P19).

**Test permanente nuovo (brief punto7, `test_due_livelli_pasti.py`)**:
per ognuno dei7piani veri, ogni pasto di colazione/spuntino compare
nell'elenco di `genera_pasti()`; per pranzo/cena, l'ancora (primo con
entrambi i ruoli, o secondo) compare in `genera_ancore()` e ogni
accompagnamento è ammesso da `CATEGORIA_ANCORA` - **0mancanti su
8profili verificati**. Test permanente esistente (condizioni_necessarie,
scheletro, scheletro_ciclo, elastica): **7/7 passano**, nessuna
regressione sul comportamento di sempre (`ancora_precomposta=False` di
default, invariato - verificato: stesso numero di variabili/vincoli a
meno di28, il minimo che il bookkeeping sostituito comporta).

### PARTE4 — misura

Banco standard,36profili, seme101,25s, carico macchina1,3-2,8durante
entrambe le corse (quieto, dentro soglia - vedi PARTE0 di R6 per la
regola). base(c) rifatta FRESCA (non riusata da BLOCCO R5/R6) per un
confronto onesto sulla STESSA macchina nello stesso momento.

| id | giorni senza cucina | base(c) | ancora precomposta |
|---|---|---|---|
| P01 | 0 | piano t=1 v=17259 8,8s | piano t=4 v=17259 21,8s |
| P02 | 0 | inconclusa t=4 25,0s | **piano** t=2 12,3s |
| P03 | 0 | inconclusa t=3 25,0s | **piano** t=3 18,2s |
| P08 | 0 | piano t=1 v=11429 4,7s | piano t=5 v=11429 18,8s |
| P10 | 0 | **piano** t=2 v=14741 12,6s | inconclusa t=3 24,9s |
| P19 | 0 | piano t=2 v=12350 9,1s | piano t=2 v=12350 9,3s |
| P32 | 0 | piano t=1 v=17259 9,1s | piano t=2 v=17259 12,3s |
| tutti gli altri29profili | 0 (tranneP29=4) | inconclusa | inconclusa |

**Variabili del modello A: IDENTICHE fra base(c) e ancora precomposta,
profilo per profilo** (es. P019×17259, P08×11429) - confermato quanto
già osservato sul primo smoke test: l'ancora non riduce la DIMENSIONE
del modello (ogni piatto ha comunque la sua VoceA, come prima), riduce
solo il NUMERO di vincoli di bookkeeping (~28in meno, trascurabile).

**Totali: base(c)5/36, ancora precomposta6/36** - P02 e P03 si
sbloccano con l'ancora (nuovi), P10 si blocca (perso), gli altri33
restano identici nell'esito. **Differenza netta: +1profilo, dentro il
rumore** (base(c) stesso, misurato più volte in BLOCCO R5/R6 sulla
stessa configurazione, è oscillato fra5e7/36 a seconda del carico
macchina - +1non è un segnale, è lo stesso ordine di grandezza del
rumore già documentato).

**Sotto30/36: per decisione presa in anticipo, NON si propone un'altra
variante del motore.** Diagnosi dei profili che restano bloccati, sotto.

**I6profili di BLOCCO R6 PARTE1 (P02,P05,P09,P20,P24,P28 - rimasti
senza piano a300s in base(c)), con ancora precomposta, a25s e a300s:**

| id | 25s | 300s |
|---|---|---|
| P02 | **piano** t=2,12,2s | **piano** t=2,12,3s (identico - non serviva più tempo) |
| P05 | inconclusa t=3 | inconclusa t=57,57tagli,299,6s |
| P09 | inconclusa t=5 | inconclusa t=68,68tagli,300,0s |
| P20 | inconclusa t=3 | inconclusa t=56,56tagli,299,5s |
| P24 | inconclusa t=4 | inconclusa t=56,56tagli,299,5s |
| P28 | inconclusa t=3 | inconclusa t=41,41tagli,300,0s |

**Più tempo non aiuta nemmeno con l'ancora precomposta**: P02 (già
sbloccato da questa variante a25s) resta uguale a300s - non era un
problema di tempo. Gli altri5 restano inconclusi anche a12× il tempo
normale, con decine di tagli (41-68) - la stessa firma già vista in
BLOCCO R6 PARTE1 per base(c) sugli stessi identici profili.

**Nessun `impossibile_dimostrato` in tutta PARTE4** (36+36+12corse,
zero): CP-SAT non prova mai l'impossibilità per questi casi, né con
base(c) né con l'ancora - solo "non concluso". L'unico
`impossibile_dimostrato` di questo blocco resta quello di PARTE1 (pranzo/
cena "senza cucina", causa già scritta: zero primi/secondi pronto nel
catalogo).

**Diagnosi dei29profili bloccati in ENTRAMBE le varianti**: nessuna
dimensione singola li distingue dagli altri7che convergono. Coprono
TUTTO l'intervallo di kcal (1800-3500), tutte le diete (onnivoro,
vegetariano, pescetariano), profili CON e SENZA allergie/intolleranze/
non graditi, cena_min sia generoso (40-60min) che stretto (15-25min).
Solo1dei29(P29) ha giorni senza cucina - non è la causa prevalente,
confermando il controllo decisivo già fatto prima di PARTE3. Nessun
pattern chiaro emerge nemmeno incrociando queste dimensioni a coppie.
Consistente con BLOCCO R6: il limite non è una regola isolata né il
catalogo su una dimensione specifica, è il motore/la ricerca su un
problema combinatoriamente duro - l'ancora precomposta semplifica la
STRUTTURA delle regole ma non riduce la DIMENSIONE del modello (stesse
variabili, vedi sopra), quindi non cambia la difficoltà di fondo.

### CONSEGNA

**Risultato netto: 6/36 concludono con l'ancora precomposta, contro
5/36 di base(c) misurata fresca sulla stessa macchina nello stesso
momento.** Una differenza di+1, dentro il rumore già documentato in
BLOCCO R5/R6 (base(c), stessa configurazione, è oscillata fra5e7/36
secondo il carico macchina in corse diverse) - **questo risultato non
dimostra che l'ancora precomposta aiuti**. Sotto la soglia di30/36
decisa in anticipo: niente banco a3semi, nessuna nuova variante
proposta, come da brief.

**Per ogni impossibile dimostrato, il piatto che manca**: in questo
blocco l'unico caso è di PARTE1 (non di PARTE4) - pranzo/cena "senza
cucina" (senza avanzo), per TUTTI i36profili: manca un primo o un
secondo "pronto" (senza cottura) nel catalogo italiano - zero esistono
oggi. Nessun `impossibile_dimostrato` è comparso nella misura di PARTE4
(36+36+12corse): il motore non prova mai l'impossibilità per i profili
che restano bloccati, solo "non concluso" anche a300s.

**Non adottata nessuna variante come definitiva** (ancora precomposta,
né le precedenti scheletro+giornate e obiettivi elastici di BLOCCO
R5/R6): tutte restano parametri sperimentali accanto al motore di
sempre. Si decide in chat.

FINE BLOCCO R7.

## BLOCCO R8 — controllo di validità su Livello B e tagli (7 novembre 2026, in chat)

Base: "entrambe" + suggerimento (variante c). Nessuna nuova variante
del motore - solo verifica di quello che c'è, sui7piani veri
(P01,P02,P03,P04,P05,P06,P08 - P07 non entra, il motore vecchio non
produce un piano per quel profilo, come già noto dai blocchi precedenti).

### PUNTO1 — esito base(c) sui7piani veri, a25s e a300s

| id | 25s | 300s |
|---|---|---|
| P01 | **piano** 8,9s | piano 8,8s (identico) |
| P02 | inconclusa | inconclusa (63tagli,299,2s) |
| P03 | inconclusa | **piano** a300s (6tentativi,5tagli,40,4s) |
| P04 | inconclusa | inconclusa (42tagli,300,0s) |
| P05 | inconclusa | inconclusa (51tagli,299,6s) |
| P06 | inconclusa | inconclusa (46tagli,300,1s) |
| P08 | **piano** 4,7s | piano 4,7s (identico) |

**3/7 concludono** (P01,P08 banali;P03 solo con più tempo),**4/7
no nemmeno a300s** (P02,P04,P05,P06) - stessa firma già vista nei
blocchi precedenti sugli stessi profili.

### PUNTO2/3 — piano vero fissato, solo Livello B (con e senza olio a livelli)

**Metodo**: per ognuno dei7piani veri, fissati ESATTAMENTE i piatti del
Livello A (vincolo rigido per ogni voce), poi solo Livello B (settimana
intera + ogni giornata separata). Con olio a livelli, il livello
(ridotto/normale) va scelto anche lui - non piatto per piatto in
isolamento, ma INSIEME per ogni pasto (vedi sotto il perché), fra i
soli livelli compatibili col fattore vero: "normale" è fisso al
fattore1 (livello_b.py - "l'olio non scala con la porzione"), quindi è
compatibile solo se il fattore vero≥1.

**Primo tentativo (livello scelto piatto per piatto, indipendentemente)
ha dato6violazioni su7**, con le due cause diverse previste dal brief:
- P01 (giorno6) e P02 (giorno1): Livello B infeasible sulla giornata.
- P05 e P06: persino il FISSAGGIO del Livello A risultava infeasible
  (prima ancora di arrivare al Livello B).

**Diagnosi (non un difetto, un artefatto del metodo di test)**: isolato
il colpevole caso per caso (nucleo_minimo + un controllo manuale dei
vincoli rigidi). Per P01/P02 la causa era aver ignorato il vincolo
fattore≥1 per "normale" (corretto, 2casi rientrati). Il residuo
P05/P06 aveva una causa diversa e più istruttiva: nello STESSO pasto
(P05 giorno3 cena) **due piatti con olio**, ciascuno con un livello più
vicino AL PROPRIO valore reale preso da solo, la cui SOMMA supera
OLIO_PASTO=15g (12+5=17g) - un vincolo che lega i DUE piatti dello
stesso pasto, non uno alla volta. Prova diretta che non è un difetto:
lasciando i livelli LIBERI (non fissati) sulla stessa identica selezione
di piatti, il Livello A trova SUBITO (OPTIMAL) una combinazione valida -
la selezione non è mai stata il problema, solo il metodo "un piatto
alla volta" per scegliere il livello da fissare nel test.

**Corretto il metodo di test** (non il motore): i livelli si scelgono
ora INSIEME per ogni pasto, enumerando le combinazioni ammesse (2^n,
n piccolo) e tenendo quella più vicina in somma di distanza assoluta
fra quelle che restano sotto OLIO_PASTO. **Con questa correzione:
0violazioni su7piani veri, sia con olio a livelli sia con olio
continuo** (`test_due_livelli_validita_b.py`, parametrizzato sulle due
varianti).

**Risposta a metà del brief punto3** ("se il piano vero passa senza
livelli ma non con i livelli, i livelli tolgono piani validi"): **NO,
non è così** - passano entrambi, 0violazioni. Il fallimento iniziale
era nel modo di fissare il test (un piatto alla volta), non nella
variante olio a livelli stessa, che resta corretta quando il livello si
sceglie insieme per pasto (esattamente come fa il Livello A quando è
libero di scegliere).

### PUNTO4 — validità dei tagli: **DIFETTO TROVATO, FERMATO QUI**

**Metodo**: base(c) sui7piani veri a300s, `ciclo.nucleo_minimo` tracciato
(ogni chiamata registra il nucleo esatto trovato) senza toccare il
motore. Per ogni nucleo: controllato se le sue chiavi (giorno,pasto,
ricetta_id) sono TUTTE nel piano vero di quel profilo (se sì, il taglio
`sum(scelta)<=len-1` esclude il piano vero, che le ha tutte scelte=1).

**Risultato: 196 tagli totali (P01:0,P02:63,P03:5,P04:41,P05:50,
P06:42,P08:0), 3 INVALIDI** (P04,P05,P06 - uno ciascuno). Non0: **per
la regola del brief, fermato qui, non proseguito a PUNTO5/6 fino a
decisione di Matteo.**

**Il taglio invalido (identico in tutti e3i casi)**: nucleo di
dimensione**1**, giorno1, spuntino_2, piatto **"Uva e mandorle"**
(pronto, uva+mandorle,165g). Causa diagnosticata: `kcal_min_1`,
`proteine_1`.

**Perché è un difetto e non un caso limite legittimo** (verificato
direttamente, non supposto):
- Il giorno1 COMPLETO del piano vero (tutti e8i piatti reali, incluso
  "Uva e mandorle") passa il Livello B **OPTIMAL**, zero cause - il
  piano vero non ha nessun problema di calorie/proteine quel giorno.
- "Uva e mandorle" **da solo** (isolato) non raggiunge mai il minimo di
  calorie/proteine di un giorno intero - ma questo è vero per
  QUALUNQUE spuntino preso da solo, non una proprietà di questo piatto
  specifico. Il nucleo non viene da questa verifica isolata: viene dal
  filtro per rimozione (`nucleo_minimo`) applicato a un candidato
  DIVERSO (peggiore) che il Livello A aveva proposto durante la
  ricerca - un giorno1 sotto-calorico nel suo insieme.

**La causa esatta, nel codice**: `nucleo_minimo` (livello_b.py,
righe339-371) ha GIÀ un commento che descrive esattamente questo
difetto come "noto" e dichiara di averlo corretto in BLOCCO R2 ("su
P05 il filtro ingenuo trovava sempre nuclei di dimensione1 con causa
kcal_min/proteine... un artefatto della rimozione, non la causa
vera"). La correzione (`cause_originali & cause_prova`, tiene un
piatto nel nucleo se togliendolo la causa ORIGINALE resta scoperta)
protegge dal caso "la causa cambia" (deriva), **ma non da questo caso:
per una causa di MINIMO (kcal_min, proteine), togliere QUALUNQUE
piatto non risolve mai il minimo - lo aggrava sempre -, quindi
`cause_originali & cause_prova` resta non vuoto per OGNI piatto, uno
alla volta, e il filtro continua a togliere finché non ne resta
UNO SOLO**, non perché quel piatto specifico sia la causa, ma perché
il ciclo for si ferma solo quando `prova` diventa vuoto (riga366:
`if not prova: continue` - l'ultimo piatto non viene mai testato per la
rimozione, resta per costruzione del ciclo, non per merito). Il
risultato è un "nucleo minimo" di dimensione1 arbitrario (dipende
dall'ordine di iterazione di `list(voci)`, non da quale piatto sia
realmente coinvolto) - e il taglio che ne segue (`scelta==0` per
sempre, su quella voce) può colpire un piatto che non ha nessuna colpa,
incluso - come qui - un piatto che fa parte del piano vero.

**Proposta di correzione (non implementata)**: il filtro per rimozione
è lo strumento giusto per cause di MASSIMO (sale, saturi, olio, pane -
togliere un piatto le allevia sempre) ma strutturalmente SBAGLIATO per
cause di MINIMO (calorie, proteine - togliere un piatto le aggrava
sempre): per queste, "il sottoinsieme minimo che resta impossibile"
degenera quasi sempre a1piatto qualunque, mai un'informazione vera.
Due direzioni possibili, da decidere insieme a Matteo:
1. **Non applicare il filtro per rimozione alle cause di minimo**:
   quando `cause_originali` contiene solo cause di minimo (kcal_min,
   proteine), tagliare l'INTERA combinazione originale (il candidato
   proposto da Livello A quel turno), senza cercare un sotto-nucleo -
   un taglio più largo ma sempre corretto (non esclude mai nulla che
   non fosse già coinvolto), mai un piatto preso a caso.
2. **Correggere il ciclo stesso**: quando `prova` è vuoto, la causa di
   minimo è SEMPRE confermata dalla definizione stessa (nessun piatto
   non può mai bastare) - va trattato come "causa non rimovibile",
   fermando il filtro PRIMA di arrivare a quell'ultimo piatto, non
   lasciandolo come residuo per costruzione del ciclo.

**Portata**: osservato su3dei7piani veri (P04,P05,P06), sempre lo
stesso piatto/slot in questa misura - ma il meccanismo è generale (si
applica a QUALUNQUE causa di minimo isolata su un candidato
sotto-dimensionato), non specifico a questo piatto o a questi profili.
Non misurato quante volte sia accaduto nei blocchi precedenti (R2-R7):
nessuno di quei blocchi aveva ancora controllato un taglio contro un
piano vero.

**Deciso con Matteo: proseguire** (il difetto resta descritto sopra, non
corretto - nessuna delle due proposte autorizzata, "continua" significa
andare avanti con la misura, non correggere).

### PUNTO5 — piano vero come suggerimento (hint, non fissato)

**Metodo**: Livello A libero (nessuna scelta fissata), ma con un hint
completo sul piano vero (scelta, step informato più vicino, livello
olio - stesso criterio fattore≥1 di PUNTO2 - e i bit u/c/ss derivati).
Ciclo A→B identico a `ciclo.genera` (stesso codice riusato, solo con
l'hint iniziale in più), scadenza25s.

| id | esito | tentativi | tagli | tempo | confronto con base(c) |
|---|---|---|---|---|---|
| P01 | piano | 1 | 0 | 7,0s | uguale (già banale) |
| P02 | **piano** | 1 | 0 | 7,0s | **base(c) non conclude mai, nemmeno a300s** |
| P03 | **piano** | 1 | 0 | 7,0s | base(c) serviva40,4s/6tentativi |
| P04 | inconclusa | 4 | 4 | 25,0s | uguale (base(c) non conclude nemmeno a300s) |
| P05 | inconclusa | 4 | 4 | 25,0s | uguale (base(c) non conclude nemmeno a300s) |
| P06 | **piano** | 1 | 0 | 6,9s | **base(c) non conclude mai, nemmeno a300s** |
| P08 | inconclusa | 8 | 8 | 24,6s | **peggio - base(c) banale,4,7s,0tagli** |

**Risultato misto, ma istruttivo**. Per3profili (P02,P03,P06) l'hint
sblocca o accelera drasticamente - **P02 e P06 non concludono MAI in
base(c) nemmeno a300s, ma CONVERGONO in7s con l'hint**: prova diretta
che il piano vero resta raggiungibile, il problema per questi profili
è la ricerca che non lo trova, non un'esclusione. Per P08 (banale senza
hint) l'hint PEGGIORA le cose (8tagli invece di0): verificato che non è
un difetto del test - il Livello A CON l'hint trova comunque una
soluzione FEASIBLE in3,4s (controllato isolatamente) - il peggioramento
è nel Livello B successivo: l'hint guida CP-SAT verso una variante
VICINA al piano vero ma non identica (gli hint sono un suggerimento, non
un vincolo), e quella variante specifica risulta più ostica per il
Livello B di quanto lo sia la soluzione che Level A trova DA SOLO senza
alcun hint. Per P04/P05 l'hint non cambia l'esito (restano inconclusi).

**Lettura**: l'hint non è una garanzia di riprodurre esattamente il
piano vero (è un suggerimento, CP-SAT può deviare), ma QUANDO converge
vicino al piano vero i risultati sono netti (P02,P06: da "mai" a7s).
Conferma, non contraddice, la diagnosi di PARTE1-3: il piano vero è
raggiungibile, il collo di bottiglia è la ricerca.

### PUNTO6 — punti2e4 come test permanenti

- Punto2/3 (`test_livello_b_accetta_i_piani_veri_fissati`, già scritto
  e passante,0violazioni): resta com'è, nessuna modifica necessaria.
- Punto4 (`test_nessun_taglio_esclude_un_piano_vero`, nuovo): stessa
  misura di PUNTO4 (base(c),7piani veri,300s, `nucleo_minimo`
  tracciato), ma come test permanente - marcato **xfail(strict=True)**
  con la diagnosi del difetto come motivazione: oggi FALLISCE per
  costruzione (il difetto è reale e riproducibile), xfail lo rende
  visibile come "difetto noto, tracciato" invece di un rosso ordinario
  - se in futuro `nucleo_minimo` viene corretto, `strict=True` lo
  segnalerà come "inaspettatamente passato", promemoria per togliere il
  marcatore.

### CONSEGNA

**Risposta diretta: i piani veri restano raggiungibili - il problema
PRINCIPALE è la ricerca, non un difetto che toglie piani validi** - con
UN difetto reale trovato e descritto (non corretto), che non è la causa
prevalente della non convergenza.

- **PUNTO1**: 3/7 concludono in base(c) a25s (P01,P08 banali;P03
  lento),4/7 non concludono nemmeno a300s (P02,P04,P05,P06).
- **PUNTO2/3**: **0 difetti nel Livello B**, con e senza olio a
  livelli, quando i livelli si scelgono insieme per pasto (non uno alla
  volta) - i piani veri passano sempre. Il fallimento iniziale (6/7
  violazioni) era un artefatto del metodo di test, non del motore.
- **PUNTO4**: **1 difetto reale trovato** in `nucleo_minimo` (filtro
  per rimozione degenera su cause di minimo - kcal_min, proteine - a un
  nucleo di dimensione1 arbitrario, che può escludere un piatto del
  piano vero). Portata limitata:3tagli invalidi su196totali,3profili
  su7, sempre la stessa dinamica. Non corretto (due proposte scritte,
  decisione di Matteo).
- **PUNTO5**: il suggerimento del piano vero completo sblocca
  ISTANTANEAMENTE2profili che in base(c) non concludono MAI nemmeno a
  300s (P02,P06) - la prova più diretta di questo blocco che il piano
  vero è raggiungibile e il motore, lasciato a sé, semplicemente non lo
  trova in tempo per la maggioranza dei profili.

**Il difetto di PUNTO4 non spiega la non convergenza generale**: è
emerso SOLO su3dei7profili, sempre come SOTTOPRODOTTO di una ricerca
già in difficoltà (un candidato Level A sotto-calorico, non il piano
vero), mai come causa di un fallimento che altrimenti sarebbe riuscito.
PUNTO5 lo conferma indipendentemente: con l'hint (nessuna correzione al
difetto di PUNTO4), P02 e P06 convergono comunque in7s - il difetto non
li blocca quando la ricerca è ben indirizzata.

**Non corretto nessun difetto** (regola del brief): descritto, non
implementato. Non adottata nessuna variante (questo blocco non ne
proponeva). Si decide in chat.

FINE BLOCCO R8.

## BLOCCO R9 — correzione dei tagli + costruttore (7 novembre 2026, in chat)

Base: "entrambe" + suggerimento (c). Nessuna variante nuova del motore
su questo punto - solo una correzione (PARTE1) e uno strumento nuovo
separato (PARTE2, il costruttore).

### PARTE1 — correzione dei tagli (decisione presa)

Classificazione implementata in `livello_b.py` (`tipo_causa`,
`classifica_causa`, `prepara_taglio`): TETTO (kcal massime, sale,
saturi, olio, pane, porzioni massime - ogni limite superiore) o MINIMO
(kcal_min, proteine - ogni limite inferiore); MISTA se entrambe insieme
o se nessuna causa è diagnosticabile (un vincolo rigido, mai
scarto-avvolto - lo stesso caso di BLOCCO R8 PUNTO4). Taglio per tipo:
solo TETTI → filtro per rimozione (invariato); solo MINIMI → taglio di
copertura sulla giornata (`LivelloA.aggiungi_taglio_copertura`, "almeno
un piatto fuori da S"); MISTA → combinazione esatta intera (invariato).
Wired in `ciclo.py` (`_decidi_taglio`, usato da `_taglio_a_nucleo_minimo`
- solo nel percorso di `genera()`/base(c); `genera_elastico()` resta sul
vecchio `_nucleo_da_tagliare`, variante parcheggiata, fuori perimetro).

**Test permanente aggiornato** (`test_nessun_taglio_esclude_un_piano_vero`,
`test_due_livelli_validita_b.py`): due condizioni di invalidità per
tipo (nucleo/combinazione: chiavi tutte nel piano vero; copertura:
piano vero di quel giorno tutto dentro S). **xfail rimosso: PASSA
(0 tagli invalidi su 7 piani veri a 300s)** - il difetto di BLOCCO R8
PUNTO4 è corretto. Regola scritta in `decisioni-notte.md` come
permanente. Suite esistente: 8/8 passano, nessuna regressione.

Commit a fine PARTE1.

### PARTE2 — costruttore

Nuovo modulo `due_livelli/costruttore.py`: compone la settimana giorno
per giorno, casella per casella, in modo GOLOSO - a ogni casella il
piatto e la porzione che avvicinano di più kcal e proteine del giorno
RESIDUO all'obiettivo, senza mai superare i tetti. Riusa
`due_livelli/pasti.py` (BLOCCO R7 - ancore + tabella di compatibilità)
per la struttura del pasto, non una logica nuova. Contatori settimanali
(ripetizioni, completi, quote, avanzi) con gli stessi nomi/soglie di
regole.py.

**Due bug trovati e corretti mentre si costruiva (non nuove decisioni
di disegno, correzioni dirette)**:
1. `pasti.py::_vietato_a_cena` (BLOCCO R7) mancava il controllo "solo
   se il piatto è amido" prima di applicare l'esclusione cena-specifica
   - escludeva per errore ANCHE la verdura (0 contorni verdura
   disponibili a cena su P01, dovrebbero essere72). Confermato contro
   la regola originale (`_vincoli_settimana`, livello_a.py): lì il
   controllo sta DENTRO `if amido:`. Corretto aggiungendo lo stesso
   controllo. Il test permanente di BLOCCO R7
   (`test_due_livelli_pasti.py`) resta a0mancanti dopo la correzione -
   il difetto non intaccava la selezione del Livello A reale (che non
   passa da `_vietato_a_cena`), solo le misure PARTE1 di BLOCCO R7 e
   questo nuovo costruttore.
2. Prima versione: l'olio era accoppiato al fattore con lo stesso tetto
   (`max(lo, min(cap_olio, hi))`) - il minimo di porzione (0,5)
   sovrascriveva il tetto d'olio quando in conflitto, violandolo invece
   di rispettarlo (misurato: OLIO_PASTO 19,75g invece di15g). Il motore
   vero NON accoppia olio e fattore così: "l'olio può solo scendere
   dalla proporzione" (nutrienti.py) - sono decisioni INDIPENDENTI.
   Corretto: `_olio_effettivo()` riduce l'olio reale sotto il residuo
   disponibile SENZA toccare il fattore.

**Limite trovato, non risolto**: il costruttore sovrastima
sistematicamente le kcal del giorno (+15-25% su P01, il profilo a kcal
più basse del banco,1500) - provato non essere rumore casuale (più
tentativi con semi diversi danno lo stesso scostamento). Causa
probabile: con7-8 caselle/giorno e un minimo di porzione (0,5) che non
si può scendere sotto, la SOMMA dei minimi possibili già supera il
target su un profilo a kcal basse - un limite STRUTTURALE dell'euristica
"ogni caselle riceve un piatto", non un parametro da ritoccare (ritoccata
la riserva per i contorni da0,85a0,70senza alcun effetto misurabile,
confermando che il collo di bottiglia è altrove). Non risolto in questo
blocco - segnalato, non corretto da solo (nessuna decisione di design
presa unilateralmente su come cambiarlo).

**Punto7 - come si combina col suggerimento (c)**: "insieme", non "al
posto". `ciclo.genera(usa_costruttore=True)`: il costruttore gira PRIMA
di tutto (budget proprio, default2,5s, dentro la scadenza unica); se la
sua settimana migliore passa già il verificatore esatto, si ritorna
SUBITO come piano, senza toccare Livello A/B (risparmio massimo). Se
no, diventa l'hint INIZIALE del Livello A
(`costruttore.imposta_suggerimento` - stessa traduzione per chiave
usata in BLOCCO R8 PUNTO5, non per identità di variabile, dato che il
costruttore non condivide variabili col Livello A). Dal SECONDO
tentativo in poi (dopo un taglio), il suggerimento (c) prende il
sopravvento (hint dal solver vero, sempre più informato di un'euristica
statica) - i due non competono per lo stesso ruolo: il costruttore
evita di partire a freddo sul primo tentativo, (c) affina i tentativi
successivi.

**Smoke test onesto**: su P01 (banale in base(c), <9s,0tagli), l'hint
del costruttore ha PEGGIORATO l'esito (18,75s,3tentativi,2tagli) - la
stessa dinamica già vista in BLOCCO R8 PUNTO5 (un hint non perfettamente
vicino al vero può sviare la ricerca verso un vicinato più difficile per
il Livello B). Non è una sorpresa data la sovrastima di kcal sopra: un
hint con violazioni stimate (kcal_max su tutti e7i giorni) non è un
punto di partenza neutro. La misura vera (PARTE3, su36profili) dirà se
l'effetto netto è positivo altrove, non solo su un profilo già banale.

**Interruzione di sessione**: la macchina si è riavviata durante la
prima corsa di PARTE3 (risultati in /tmp, persi - PARTE1 e PARTE2 erano
già committate, intatte). Rifatta con risultati nella cartella del
progetto (`misure/r9/`, non committata - sono dati di misura grezzi,
non codice), driver resumable (salta i profili già scritti) e
`caffeinate -dims` per non perdere di nuovo la corsa a metà.

### PARTE3 — misura

Banco standard,36profili, seme101,25s, carico macchina quieto durante
tutte e3le corse (sequenziali, nessuna in parallelo).

**Totali: base(c)5/36, base(c)+tagli corretti6/36, tagli corretti+
costruttore4/36.**

| colonna | concludono | nota |
|---|---|---|
| base (c) | 5/36 | dentro il rumore già documentato (5-7/36 secondo il carico, BLOCCO R5-R8) |
| base (c) + tagli corretti | 6/36 | +1 su base(c) - coerente con PUNTO4 di BLOCCO R8: il difetto riguardava3tagli su196,una correzione STRETTA, non la causa principale della non convergenza |
| tagli corretti + costruttore | 4/36 | **-2 su "tagli corretti" senza costruttore** - il costruttore PEGGIORA il risultato netto |

**Il costruttore non ha mai prodotto un piano promosso direttamente**
(0/36 - nessuna settimana del costruttore passa il verificatore esatto
senza toccare Livello A/B). Come hint, l'effetto è MISTO ma
NETTAMENTE negativo: P03 e P36 si sbloccano (nuovi, non convergevano
senza), ma P08, P10, P19 (banali senza costruttore,<17s) si bloccano
con l'hint - lo stesso meccanismo del piccolo smoke test (BLOCCO R9
PARTE2): un hint con violazioni stimate può sviare la ricerca verso un
vicinato più difficile per il Livello B, più spesso di quanto aiuti.

**Violazioni stimate del costruttore prima del risolutore (36profili,
colonna "costruttore")**: 94violazioni totali, concentrate su**kcal_max**
(53-sovrastima, il limite già visto su P01),**kcal_min**(22-su altri
profili, tipicamente a kcal più alte, l'euristica SOTTOSTIMA invece),
**verdura_assente**(19-lo stesso meccanismo "nessuna verdura entro i
tetti residui" osservato prima della correzione del bug olio/cena, ma
ancora presente in alcuni casi residui). Distribuzione per profilo:
**14/36 hanno0violazioni stimate** (il candidato del costruttore è
"pulito" secondo la propria stima) eppure NESSUNO di questi14passa il
verificatore esatto - la propria stima non basta a predire l'esito
vero, un margine reale fra "sembra a posto" e "è a posto".

**PUNTO10 - i6profili di BLOCCO R6 rimasti senza piano, a25s, tutte e3
le colonne**: NESSUNO dei6(P02,P05,P09,P20,P24,P28) converge in NESSUNA
delle3varianti a25s - stessa firma di sempre (3-7tentativi,
25stutti). Nessuna delle due correzioni di questo blocco li sblocca.

**PUNTO11 - soglia30/36**: nessuna delle3colonne la raggiunge (massimo
6/36) - nessun banco a3semi, come da soglia decisa in anticipo.

Commit a fine PARTE3 (solo codice/notte.md - i file grezzi di
`misure/r9/` non sono tracciati).

### CONSEGNA

**Quanti profili su36 concludono con il costruttore: 4/36** - MENO di
base(c) senza nessuna correzione (5/36) e MENO di base(c)+tagli
corretti (6/36). Il costruttore, nella calibrazione attuale, PEGGIORA
il risultato netto rispetto a non usarlo.

**I profili che restano: il costruttore arriva vicino o lontano?**
Dipende dal profilo, non è uniforme: **14/36 hanno0violazioni stimate**
(vicino, secondo la propria stima) ma NESSUNO di questi passa il
verificatore esatto - quindi anche "vicino" secondo il costruttore non
è "vicino" per il verificatore vero, un segnale che l'euristica non è
una proxy fine abbastanza per distinguere i profili DAVVERO limitati
dal catalogo da quelli limitati dalla ricerca. Per gli altri22/36 (con
violazioni reali, tipicamente kcal_max o kcal_min su più giorni) la
distanza è più chiaramente di CALIBRAZIONE (l'euristica stessa, non il
catalogo: stesso target, stesso catalogo, un algoritmo diverso per
scegliere porzioni troverebbe margine - il limite misurato in PARTE2,
7-8caselle/giorno col minimo di porzione0,5che già supera il target sui
profili a kcal basse, è strutturale all'euristica attuale, non al
catalogo né alla ricerca di Livello A/B).

**Non adottata nessuna variante come definitiva** (tagli corretti
resta la CORREZIONE di un difetto reale, raccomandata di per sé - vedi
PARTE1; il costruttore resta un parametro sperimentale,
`usa_costruttore=False` di default, NON raccomandato nella
calibrazione attuale dato il peggioramento netto misurato). Si decide
in chat.

FINE BLOCCO R9.

## BLOCCO R10 — giorno o settimana? (8 novembre 2026, in chat)

Base: "entrambe" + suggerimento (c) + tagli corretti (PARTE1 di R9,
adottata). Costruttore spento.

### PARTE0 — dato mancante di R9

Il dato ERA salvato (`misure/r9/costruttore.jsonl`, campo
`violazioni_costruttore`, su tutti e36profili) - non serve rifare
nessuna corsa, solo la tabella che in R9 non era stata scritta per
profilo (solo i totali).

| profilo | n.violazioni | regole |
|---|---|---|
| P01 | 8 | kcal_max × 8 (7 giorni + settimana) |
| P02 | 7 | kcal_max × 7 (6 giorni + settimana) |
| P03 | 3 | kcal_max × 3 (2 giorni + settimana) |
| P04 | 0 | — |
| P05 | 0 | — |
| P06 | 2 | kcal_min × 2 (1 giorno + settimana) |
| P07 | 4 | kcal_min × 4 (3 giorni + settimana) |
| P08 | 4 | kcal_max × 4 (3 giorni + settimana) |
| P09 | 0 | — |
| P10 | 3 | kcal_max × 3 (2 giorni + settimana) |
| P11 | 0 | — |
| P12 | 3 | kcal_max × 3 (2 giorni + settimana) |
| P13 | 2 | kcal_min × 2 (1 giorno + settimana) |
| P14 | 2 | kcal_max × 2 (1 giorno + settimana) |
| P15 | 0 | — |
| P16 | 0 | — |
| P17 | 1 | kcal_max × 1 (solo settimana) |
| P18 | 0 | — |
| P19 | 6 | kcal_max × 6 (5 giorni + settimana) |
| P20 | 2 | kcal_min × 2 (1 giorno + settimana) |
| P21 | 0 | — |
| P22 | 0 | — |
| P23 | 8 | verdura_assente_cena × 3 + kcal_max × 5 (4 giorni + settimana) |
| P24 | 3 | verdura_assente_cena × 3 |
| P25 | 7 | verdura_assente_cena × 1 + kcal_min × 6 (5 giorni + settimana) |
| P26 | 3 | verdura_assente_cena × 3 |
| P27 | 0 | — |
| P28 | 0 | — |
| P29 | 8 | verdura_assente (pranzo+cena) × 8 |
| P30 | 0 | — |
| P31 | 3 | kcal_max × 3 (2 giorni + settimana) |
| P32 | 8 | kcal_max × 8 (7 giorni + settimana) |
| P33 | 0 | — |
| P34 | 4 | kcal_min × 4 (3 giorni + settimana) |
| P35 | 3 | verdura_assente_cena × 1 + kcal_min × 2 (1 giorno + settimana) |
| P36 | 0 | — |

Totale94 (kcal_max53, kcal_min22, verdura_assente19) - stessi totali
già scritti in R9, qui spezzati per profilo. Distribuzione:
14profili a0violazioni,1a1,4a2,7a3,3a4,1a6,2a7,4a8. Confermato: nessuno
dei14profili a0violazioni passava il verificatore esatto (vedi CONSEGNA
di R9) - la "pulizia" stimata dal costruttore non predice l'esito vero.

Commit a fine PARTE0.

### PARTE1 — un giorno solo (FERMATO, numero che non torna)

Prima di scrivere il risolutore per giornata isolata, verificato
`regole.py` per la soglia di tolleranza kcal da usare: il brief (punto2)
dice "kcal del giorno entro ±3% dell'obiettivo". Il motore vero ha
**due regole diverse**, non una:
- `TOLLERANZA_GIORNO=F(1,10)` (regole.py riga10) → **±10%**, applicata
  per-giorno in `LivelloA._condizioni_necessarie` e `LivelloB._nutrizione`
  (il vincolo che oggi decide se UN giorno, da solo, è dentro i limiti).
- `TOLLERANZA_MEDIA=F(3,100)` (regole.py riga11, "decisione di progetto,
  3novembre2026") → **±3%**, applicata SOLO alla MEDIA dei7giorni
  (`self.settimana_intera` in entrambi i file) - una regola di
  SETTIMANA, non di giorno.

Il ±3% del brief è il numero della regola settimanale, non di quella
giornaliera. Non è una differenza cosmetica: con ±10% un giorno isolato
ha un intervallo kcal 3,3× più largo di quello con ±3% - usare il
numero sbagliato cambia la risposta stessa di PARTE1 ("quante giornate
isolate si trovano"), non solo la sua precisione.

**Fermato qui, non si decide da solo quale usare.** Due letture
possibili, entrambe legittime:
1. ±10% (TOLLERANZA_GIORNO, la vera regola di giorno già nel motore) -
   PARTE1 misurerebbe "la giornata rispetta le PROPRIE regole di
   giorno", la lettura più coerente con "niente regole settimanali"
   (punto2) visto che ±3% non è mai una regola di giorno nel motore
   vero.
2. ±3% (il numero scritto nel brief, preso alla lettera) - ma allora
   PARTE1 misurerebbe una condizione PIÙ STRETTA di quella che il
   motore vero impone a un giorno qualunque dentro una settimana intera
   (dove ±10% basta, perché ±3% si applica solo alla media) - un test
   che potrebbe fallire giornate che il motore vero accetterebbe
   comunque.

Nessuna corsa lanciata finché Matteo non decide. Commit di questa sola
nota (nessun codice ancora).

**Deciso da Matteo (8novembre2026): ±10% (TOLLERANZA_GIORNO), la vera
regola di giorno.** Il ±3% del brief era un errore: è la regola della
media settimanale, resta solo per la PARTE2 (scelta delle7giornate).
Riprendo PARTE1 con questa correzione.

### PARTE1 — un giorno solo (ripresa)

Nuovo modulo `due_livelli/giorno.py`: stesso motore A+B di
ciclo.genera() (LivelloA/LivelloB con `giorni=[g]`, tagli corretti di
BLOCCO R9 PARTE1 - `prepara_taglio`/`aggiungi_taglio_copertura`), ma
`restrizioni={}` vere (nessun legame con altri giorni, a differenza di
scheletro.py/BLOCCO R5 che incatena i giorni in ordine). "Trovata" =
Livello A+B hanno successo sui grammi reali, riverificati da
`_verifica_giorno` (nuova, dentro giorno.py - NON tocca formato.piano,
che richiede sempre7giorni e non può validare un giorno solo da solo,
vedi docstring del modulo) - le sole regole di GIORNO (struttura pasti,
tetti, olio/pane giorno, ingrediente max2, kcal giorno±10%, proteine
minime, sale giorno, spuntini max2); niente regole di settimana
(completi_max, kcal/sale/saturi media, quote minime) e niente
SATURI_GIORNO (un residuo del motore vecchio che formato.piano applica
per retrocompatibilità ma che LivelloA/B-giorno non modella mai, vedi
livello_a.py riga617 - verificarlo qui controllerebbe una regola che
questo motore non ha mai promesso).

**Classificazione del tipo di giorno** (il brief ne nomina4, non sono
assi indipendenti nel motore - priorità applicata sui7giorni di ogni
profilo): senza_cucina (g non in giorni_cucina) > pranzo_fuori
(pranzo_fuori_il) > weekend (g>5) > feriale. Giorno rappresentante per
tipo = il primo giorno di quel tipo nella settimana. Risultato sui36
profili: 33profili hanno solo {feriale,weekend} (quasi tutti), P28/P35
hanno {pranzo_fuori,weekend} (pranzo_fuori=True copre i giorni1-5),
P29 ha {feriale,senza_cucina} (giorni_cucina=[1,3,5], gli altri4sono
senza_cucina) - **72combinazioni (profilo,tipo) totali**, non 36×4
(quasi nessun profilo ha tutti e4i tipi).

Per "senza_cucina con avanzi disponibili" (solo P29):
`restrizioni['avanzo_disponibile']` = TUTTE le ricette ammesse per il
profilo (`giorno.tutte_le_ricette_ammesse`) - l'ipotesi esplicita del
brief ("con avanzi disponibili"), non una prova che l'avanzo esista
davvero (questione di settimana, parcheggiata in PARTE2).

**Risultato: 65/72 (90%) giornate isolate trovate entro10s**, nessuna
dimostrata impossibile (sempre "ricerca_inconclusa" per le7che restano,
mai "impossibile_dimostrato"). **31/36 profili hanno TUTTI i loro tipi
di giorno trovati** (≥30/36, soglia del brief per procedere a PARTE2).
5profili hanno almeno un tipo non trovato: P05(feriale), P07(feriale
E weekend), P17(feriale), P34(feriale E weekend), P35(pranzo_fuori).

| profilo | feriale | weekend | pranzo_fuori | senza_cucina |
|---|---|---|---|---|
| P01 | trovata, scarto -9,7% | trovata, scarto -9,7% | - | - |
| P02 | trovata, scarto -8,2% | trovata, scarto -9,7% | - | - |
| P03 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P04 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P05 | ricerca_inconclusa (t=30) | trovata, scarto -9,8% | - | - |
| P06 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P07 | ricerca_inconclusa (t=29) | ricerca_inconclusa (t=32) | - | - |
| P08 | trovata, scarto -9,7% | trovata, scarto +0,0% | - | - |
| P09 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P10 | trovata, scarto -9,7% | trovata, scarto -9,7% | - | - |
| P11 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P12 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P13 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P14 | trovata, scarto -9,7% | trovata, scarto -9,8% | - | - |
| P15 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P16 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P17 | ricerca_inconclusa (t=38) | trovata, scarto -9,8% | - | - |
| P18 | trovata, scarto -9,8% | trovata, scarto -4,9% | - | - |
| P19 | trovata, scarto -9,7% | trovata, scarto -9,7% | - | - |
| P20 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P21 | trovata, scarto -9,8% | trovata, scarto -5,1% | - | - |
| P22 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P23 | trovata, scarto -9,7% | trovata, scarto -9,6% | - | - |
| P24 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P25 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P26 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P27 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P28 | - | trovata, scarto -9,8% | trovata, scarto -9,8% | - |
| P29 | trovata, scarto -9,8% | - | - | trovata, scarto -9,8% |
| P30 | trovata, scarto -6,4% | trovata, scarto -9,8% | - | - |
| P31 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P32 | trovata, scarto -9,7% | trovata, scarto -9,7% | - | - |
| P33 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |
| P34 | ricerca_inconclusa (t=37) | ricerca_inconclusa (t=42) | - | - |
| P35 | - | trovata, scarto -9,8% | ricerca_inconclusa (t=42) | - |
| P36 | trovata, scarto -9,8% | trovata, scarto -9,8% | - | - |

**Scoperta non richiesta dal brief ma rilevante per PARTE2: le giornate
trovate si affollano quasi tutte sul bordo BASSO della banda ±10%**
(mediana -9,78%, media -9,41% su65giornate; solo1/65 entro±3%, solo
2/65 entro±5%). Con un seme solo (sempre101, come richiesto), il primo
tentativo di Livello A (stop_after_first_solution) trova quasi sempre
la combinazione "più facile", non quella più vicina al centro - Livello
B poi spinge i grammi verso l'obiettivo DENTRO quella combinazione, ma
se la combinazione scelta non può arrivare più in alto (vedi sotto, il
muro dei tetti di porzione), il risultato resta vicino al minimo
ammesso. Prova rapida (non nel banco standard, solo diagnostica): su
P01/P03 variando il seme (7,42,999,2026) il risultato PUÒ cadere altrove
nella banda (P01 seme999 → -0,0%) ma non in modo affidabile (P03 resta
vicino a -9,8% su tutti e5i semi provati) - un segnale che la "diversità"
richiesta dal brief per PARTE2 punto5 (semi diversi) funziona solo in
parte, da tenere presente quando si genera l'insieme di giornate.

**PARTE1 punto4 - le7combinazioni non trovate, regola per regola.**
Tutte e7mostrano la STESSA causa diagnosticata: `kcal_min` (taglio di
copertura, sempre - vedi livello_b.py/prepara_taglio), tranne P17 dove
il diagnostico non riesce ad attribuire uno scarto a un vincolo preciso
(classificato "combinazione"/MISTA per difetto, non perché la causa sia
diversa - vedi sotto). Tutti e5i profili coinvolti hanno obiettivi kcal
ALTI (P05=2800, P07=3500, P17=2200, P34=3500, P35=2900) - il giorno non
riesce a RAGGIUNGERE il minimo kcal richiesto dalla banda ±10%, non a
superarlo.

Rimozione di una regola alla volta (solo misura, nessuna proposta di
allentamento):
- **OLIO_GIORNO, OLIO_PASTO, PANE_GIORNO, SALE_GIORNO**: rimossi uno
  alla volta, MAI sbloccano nessuno dei7casi.
- **PORZIONE_MAX** (il tetto 2× il peso nominale della ricetta): da
  solo sblocca5dei6casi a causa `kcal_min` (P05, P07_weekend,
  P34_feriale, P34_weekend, P35) con pochi tentativi.
- **P07_feriale (il 6°caso a causa `kcal_min`) e P17 (il caso senza
  causa diagnosticata) restano bloccati anche senza PORZIONE_MAX da
  solo** - sbloccati SOLO rimuovendo ANCHE R.TETTI (i tetti per gruppo
  ingrediente: carne_rossa<=100g, pasta_riso<=100-110g, olio<=15g,
  verdura<=300g, ecc. - soglie.json) insieme a PORZIONE_MAX: con
  entrambi rimossi, P07_feriale trova al tentativo1 (3500,15kcal,
  scarto+0,0%) e P17 trova al tentativo1 (2200,14kcal, scarto+0,0%).

**Quali piatti mancherebbero**: non un TIPO di piatto specifico assente
dal catalogo, ma una densità per porzione che questo catalogo non offre
abbastanza spesso per obiettivi kcal alti (2200-3500): i5pasti fissi di
un giorno (colazione+pranzo+cena+2spuntini), ciascuno capato sia da
PORZIONE_MAX (2×il peso nominale) sia dal tetto per gruppo ingrediente
più basso presente nel piatto, non riescono a somministrare abbastanza
energia nel loro insieme. Servirebbero piatti che combinano PIÙ gruppi
ad alto tetto nello stesso piatto (es. pasta+carne+formaggio+olio
insieme, non uno solo) per accumulare kcal senza toccare nessun tetto
singolo - un problema di DENSITÀ combinata, non di varietà di piatti.

**Esito: la soglia del brief (≥30/36 per procedere a PARTE2) è
raggiunta (31/36).** Si procede a PARTE2.

Commit a fine PARTE1.

### PARTE2 — settimana da giorni già validi

Nuovo modulo `due_livelli/settimana_da_giorni.py`. Due fasi, non un
ciclo (come nel brief): `genera_pool` (insieme di giornate valide per
tipo) poi `_seleziona_settimana` (CP-SAT, una booleana per
(giorno_calendario,candidato), vincoli DI SOLO SETTIMANA) poi
formato.piano (verificatore esatto) sulla settimana assemblata.

**Diversità: tre difetti trovati e corretti misurando, non uno solo.**
Ognuno ha richiesto una correzione diversa, in ordine di scoperta:

1. **Esclusione da sola non diversifica il kcal.** Vietare la
   combinazione appena trovata (`aggiungi_taglio`) a parità di seme fa
   trovare a CP-SAT una soluzione "minimamente diversa" dalla
   precedente, non una lontana - misurato: 15tentativi×6fette tutti
   dentro0,1kcal l'uno dall'altro. Corretto rimescolando anche
   `a.seme` (quindi `solver.parameters.random_seed`) con un rng proprio
   ad ogni tentativo, PIÙ l'esclusione - le due cose insieme, non una
   sola (il seme da solo su30semi trova punti sparsi nella banda ±10%
   ma non sempre; l'esclusione da sola trova piatti diversi ma non kcal
   diversi).
2. **Diversità di kcal non basta se si ripetono le ancore o i
   contorni/spuntini.** Con5giorni feriali da riempire e solo5
   candidati di cui2con la stessa ancora (RIPETIZIONI_PRINCIPALI=1 è di
   SETTIMANA, non di tipo), la selezione era sempre infattibile - solo
   4ancore distinte disponibili per5caselle. Risolto nello stesso
   identico modo per un secondo caso: un contorno/spuntino comune a
   molti candidati (la scelta più facile per il risolutore) finiva
   ripetuto in5-12 degli11 candidati generati, ben oltre
   VARIETA_SETTIMANALE(=2). Corretto con un contatore di stato
   CONDIVISO fra i pool di tipi diversi (`nuovo_stato_settimana`/
   `_confligge`/`_aggiorna_stato`): un candidato in conflitto con
   quanto già accettato (ancora, varietà, spuntini) non si accetta MAI,
   nemmeno come ripiego - un ripiego "quasi senza conflitto" guardato
   solo sulla distanza kcal aveva reso la settimana impossibile per
   costruzione, non solo più difficile (bug trovato e corretto in
   corsa).
3. **COMPLETI_MAX(=2) è di settimana, non di tipo, e la generazione
   per giorno trova quasi sempre il modello "completo"** (primo+secondo,
   il più facile per centrare il kcal) - misurato:6candidati su7per
   un profilo, ben oltre il tetto di2per TUTTA la settimana. Una quota
   SOLO globale lasciava che il tipo generato per primo esaurisse
   l'intera quota, lasciando l'altro tipo senza nessun candidato
   possibile (misurato in entrambe le direzioni, a seconda
   dell'ordine). Corretto con una quota LOCALE per tipo
   (`COMPLETI_MAX // numero di tipi`, qui sempre1dato che ogni profilo
   ha esattamente2tipi) IN PIÙ alla quota globale - entrambe insieme.

**Budget**: fase1 (pool) riceve l'85% della scadenza, diviso in parti
uguali fra i tipi (il tipo con più caselle genera il proprio pool
prima, misurato il motivo al punto3 sopra); ogni pool chiede
caselle_di_quel_tipo+1 candidati (un margine, non di più: un margine
più grande consuma il budget di varietà/completi condiviso senza
guadagno misurabile). Dentro ogni pool,8-20tentativi per "fetta" di
banda kcal (dal bordo basso al bordo alto, come al punto1).

**Onestà sul tipo di prova (brief, CONSEGNA)**: un CP-SAT INFEASIBLE
sulla selezione prova solo che NESSUNA combinazione del POOL generato
soddisfa le regole di settimana - mai una prova di impossibilità vera
(il pool è un sottoinsieme, non tutte le giornate valide possibili).
`genera_settimana` non ritorna mai 'impossibile_dimostrato', solo
'piano' o 'ricerca_inconclusa'.

**Test permanente (punto8)**: i piani veri (stesso fixture di BLOCCO
R8, `_piani_veri` - piatti esatti dal motore vecchio, già passati dal
verificatore esatto), spezzati in giornate, sono tutti giornate valide
secondo `_verifica_giorno` (PARTE1) - **0violazioni**
(`tests/test_due_livelli_giorno_isolato.py`, 1passed). La definizione
di "giornata valida" di PARTE1 non è più stretta del vero verificatore
esatto.

Commit a fine PARTE2.

### PARTE3 — misura

Banco standard,36profili, seme101,25s. Colonna "base (tagli corretti)":
**dati già misurati in BLOCCO R9 PARTE3** (stesso catalogo, stesso
seme, stessa scadenza - `misure/r9/tagli_corretti.jsonl`), non
rifatta. Colonna "settimana da giorni": nuova corsa,
`misure/r10/parte2.jsonl`.

| colonna | concludono | nota |
|---|---|---|
| base (tagli corretti) | 6/36 | dati di BLOCCO R9 PARTE3, non rifatti |
| settimana da giorni | **0/36** | nessun profilo trova una settimana completa entro25s |

**Nessuna settimana ha mai raggiunto formato.piano** (0/36 -
`errore_verificatore` sempre `None`, cioè la selezione CP-SAT stessa
non trova mai un assegnamento che soddisfi le regole di settimana sul
pool generato - il verificatore esatto non viene nemmeno chiamato).
Scomposizione delle36cause:
- **32/36**: il pool stesso resta SOTTO il numero di caselle richieste
  per almeno un tipo (es. P20/P25 arrivano a0candidati feriali) - un
  limite di BUDGET/TEMPO di questo meccanismo (8-20tentativi per fetta,
  85%di25s), non una prova che la settimana sia impossibile.
- **4/36** (P01, P02, P19, P23): il pool è COMPLETO (≥caselle richieste
  per ogni tipo) ma la selezione CP-SAT fallisce comunque. Per P01,
  misurato a mano: la combinazione migliore disponibile nel pool
  arriva a9742,7kcal settimanali su un bersaglio minimo di10185
  (banda±3%) - **8,5kcal totali di distanza** (0,08% della settimana,
  1,2kcal/giorno) - un quasi-centro, non un muro largo.

**PUNTO9 - i6profili di BLOCCO R6, a25s**: anche questi0/6
("settimana da giorni"), stessa firma (pool insufficiente per la
maggior parte, P02 ha pool completo ma selezione fallita comunque -
stesso profilo già nel gruppo dei4sopra).

Commit a fine PARTE3 (solo codice/notte.md - i file grezzi di
`misure/r10/` non sono tracciati).

### CONSEGNA

**Il muro è nella settimana, non nel giorno.** PARTE1: 65/72 (90%)
giornate isolate trovate entro10s, nessuna dimostrata impossibile.
PARTE2: 0/36 settimane complete entro25s con questo meccanismo di
assemblaggio - un salto netto da "quasi sempre facile" (giorno) a
"mai riuscito in questa misura" (settimana).

**Quanti profili concludono con "settimana da giorni": 0/36** (e0/6 sui
profili di BLOCCO R6).

**Quale regola settimanale non si riesce a soddisfare, per chi resta**:
non è UNA regola sola, sono le regole di RIPETIZIONE/STRUTTURA
(RIPETIZIONI_PRINCIPALI, VARIETA_SETTIMANALE, RIPETIZIONI_SPUNTINI,
COMPLETI_MAX) che, essendo CONDIVISE fra tutti i tipi di giorno della
settimana (non per tipo), esauriscono in fretta il "margine" disponibile
nel pool generato entro il budget di tempo - per32/36profili il
sintomo è proprio questo: il pool non arriva nemmeno a contenere
abbastanza candidati compatibili fra loro. Per i4profili con un pool
già completo (P01, P02, P19, P23), la regola che resta scoperta è la
MEDIA kcal settimanale (±3%, TOLLERANZA_MEDIA) - ma di un margine
piccolissimo nel caso misurato (P01, 0,08% della settimana): non "il
catalogo non ha giorni abbastanza energetici", ma "il pool generato in
questo budget di tempo non contiene ancora la combinazione giusta di
giorni alti/bassi che la settimana richiederebbe per centrare la
media".

**Non adottata nessuna variante come definitiva** (il meccanismo di
PARTE2 è sperimentale, con tre difetti di diversità trovati e corretti
in corsa - probabilmente non l'ultimo possibile, vedi i parametri di
budget scelti senza una ricerca esaustiva). Il risultato onesto è che,
ALLO STATO ATTUALE di questa implementazione, "giorno isolato" (PARTE1)
converge quasi sempre mentre "settimana da pool di giorni" (PARTE2) non
converge mai entro25s - un segnale che la vera difficoltà di questo
motore sta nel COORDINARE i giorni (ripetizioni, varietà, completi,
media), non nel costruire un giorno da solo. Si decide in chat se
investire ancora su questo meccanismo (budget più alto, pool più
grandi, un ordine di generazione migliore) o se è già la risposta che
serviva.

#### PARTE0 (ripresa qui, come richiesto): violazioni della settimana del costruttore per profilo e regola

| profilo | n.violazioni | regole |
|---|---|---|
| P01 | 8 | kcal_max × 8 (7 giorni + settimana) |
| P02 | 7 | kcal_max × 7 (6 giorni + settimana) |
| P03 | 3 | kcal_max × 3 (2 giorni + settimana) |
| P04 | 0 | — |
| P05 | 0 | — |
| P06 | 2 | kcal_min × 2 (1 giorno + settimana) |
| P07 | 4 | kcal_min × 4 (3 giorni + settimana) |
| P08 | 4 | kcal_max × 4 (3 giorni + settimana) |
| P09 | 0 | — |
| P10 | 3 | kcal_max × 3 (2 giorni + settimana) |
| P11 | 0 | — |
| P12 | 3 | kcal_max × 3 (2 giorni + settimana) |
| P13 | 2 | kcal_min × 2 (1 giorno + settimana) |
| P14 | 2 | kcal_max × 2 (1 giorno + settimana) |
| P15 | 0 | — |
| P16 | 0 | — |
| P17 | 1 | kcal_max × 1 (solo settimana) |
| P18 | 0 | — |
| P19 | 6 | kcal_max × 6 (5 giorni + settimana) |
| P20 | 2 | kcal_min × 2 (1 giorno + settimana) |
| P21 | 0 | — |
| P22 | 0 | — |
| P23 | 8 | verdura_assente_cena × 3 + kcal_max × 5 (4 giorni + settimana) |
| P24 | 3 | verdura_assente_cena × 3 |
| P25 | 7 | verdura_assente_cena × 1 + kcal_min × 6 (5 giorni + settimana) |
| P26 | 3 | verdura_assente_cena × 3 |
| P27 | 0 | — |
| P28 | 0 | — |
| P29 | 8 | verdura_assente (pranzo+cena) × 8 |
| P30 | 0 | — |
| P31 | 3 | kcal_max × 3 (2 giorni + settimana) |
| P32 | 8 | kcal_max × 8 (7 giorni + settimana) |
| P33 | 0 | — |
| P34 | 4 | kcal_min × 4 (3 giorni + settimana) |
| P35 | 3 | verdura_assente_cena × 1 + kcal_min × 2 (1 giorno + settimana) |
| P36 | 0 | — |

(tabella identica a quella di PARTE0 sopra - riportata qui di nuovo
perché la CONSEGNA finale di BLOCCO R10 la richiede esplicitamente,
brief).

FINE BLOCCO R10.

## BLOCCO R11 — settimana da giorni, grammi sulla settimana (8 novembre 2026, in chat)

Base: "entrambe" + suggerimento (c) + tagli corretti.

### PARTE1 — controllo rapido

Sui4profili di R10 con insieme completo (P01,P02,P19,P23): rigenerati
i pool (stesso meccanismo di R10), selezionata una settimana di
giornate SENZA i vincoli di media (kcal/sale/saturi settimanali - quelli
che R10 non riusciva a soddisfare a grammi fissati, qui non servono
perché i grammi si decidono dopo), poi un `LivelloB` UNICO su tutta la
settimana (`giorni=None`, le stesse regole di giorno±10%+le medie
settimanali già esistenti in livello_b.py - nessuna formula nuova) sui
SOLI piatti scelti (i grammi del pool vengono scartati, come chiede il
brief).

**Primo risultato: 0/4 passano** - tutti e4falliscono per
"Ricontrollo esatto: recinto porzione" (formato.piano). Diagnosticato
piatto per piatto: in tutti i casi la massa reale cade a 0,04-0,16g
SOTTO il minimo di porzione (es. P01 giorno2: massa165,96g contro un
minimo di166g) - un arrotondamento del fattore continuo al millesimo
(R.FATTORE_SCALA) che lo sposta appena sotto un vincolo che l'LP
continuo soddisfa quasi all'esatto limite, senza margine. **Non è un
difetto dell'idea di R11**: è la stessa classe di evento che
ciclo.genera() già gestisce con taglio+ritentativo (il commento di
livello_b.py lo dice esplicitamente: gli altri vincoli hanno già un
margine tecnico - MARGINE_KCAL_B, MARGINE_G_B, MARGINE_PANE_B,
MARGINE_SATURI_B - proprio per questo; SOLO `_massa()` (il recinto di
porzione) non ne ha uno.

**Verificato con un margine di prova** (0,5g, stesso ordine di
grandezza di MARGINE_G_B, applicato SOLO con un override locale nel
nuovo modulo di R11 - non nel file condiviso livello_b.py, usato da R9/
R10): **2/4 passano subito** (P19, P23). I rimanenti2(P01,P02) falliscono
ora per "Ricontrollo esatto: proteine/sale/saturi" - diagnosticato:
proteine e sale sono abbondantemente dentro i limiti su ogni giorno,
**il vero colpevole è SATURI_GIORNO** (P01 giorno3: 9×17,97=161,73 >
kcal×10%=154,8; P02 giorno6: 9×25,3=227,7 > kcal×10%=165,2). Questo è
un vincolo che formato.piano applica PER GIORNO per retrocompatibilità
col motore vecchio (regole.py riga30: "nessun tetto giornaliero
separato nella regola decisa... non è un tetto nuovo, è lo stesso
numero della media, corretto rispetto al12%di prima") - **ma che
Livello A/B di oggi non modella mai per giorno** (solo sulla media
settimanale, BLOCCO R3). In BLOCCO R10 questo gap era stato escluso
deliberatamente da `_verifica_giorno` (giorno.py, "verificherebbe una
regola che A+B-giorno non ha mai modellato") - **per PARTE1 di R11
questo stesso gap torna a mordere**: scegliere i piatti di un giorno
SENZA mai controllare il suo picco di saturi può produrre un giorno
che il verificatore esatto rifiuta, anche se "valido per PARTE1 di
R10".

**Esito: 2/4 passano (non "nessuno"), quindi NIENTE fermo** - ma la
causa dei2rimasti (SATURI_GIORNO) è un gap reale, non un caso isolato:
corretto per PARTE2, aggiungendo il controllo SATURI_GIORNO alla
costruzione delle giornate (vedi sotto) - non nel `_verifica_giorno`
di R10/giorno.py (che resta quello di PARTE1 di R10, frozen per il
test permanente di quel blocco), ma in una verifica NUOVA e più
stretta per R11 (`_verifica_giorno_r11` nel nuovo modulo), perché qui
la domanda cambia: non più "questo giorno rispetta le regole di
giorno del motore attuale" ma "questo giorno, scelto in anticipo,
potrà mai passare il verificatore esatto VERO dentro qualunque
settimana" - e il verificatore vero, a differenza del motore, CONTROLLA
SATURI_GIORNO per davvero.

Si procede a PARTE2 con due correzioni rispetto al meccanismo "nudo":
margine di0,5g sul recinto di porzione (override locale, non nel file
condiviso) e controllo SATURI_GIORNO in più nella verifica di giornata.

**Correzione del punto1 (trovata costruendo PARTE2/3, non in PARTE1):
il margine di0,5g sul recinto di porzione era SBAGLIATO, scartato.**
Il test permanente di PARTE3 punto8 (sotto) l'ha rotto subito: anche
un margine minuscolo (0,05g) rendeva impossibili i piani veri già
validi di P01/P02. Motivo trovato: MOLTE voci (i contorni/spuntini
"secondari", non l'ancora del pasto) stanno ESATTAMENTE al minimo di
porzione per costruzione dell'obiettivo (minimizzare la spesa sulle
voci secondarie) - non è un caso raro vicino al limite, è la norma; un
margine sul vincolo continuo rompe proprio queste voci, la maggioranza
dei casi, non un'eccezione. La vera causa del difetto originale (le
0,04-0,16g sotto il minimo di PARTE1) è che fattore e olio si
arrotondano OGNUNO alla propria griglia (FATTORE_SCALA, SCALA_OLIO)
INDIPENDENTEMENTE - se l'olio arrotonda per difetto mentre il fattore
è già al proprio minimo, la MASSA combinata può cadere sotto il
minimo anche se il fattore da solo è esatto. **Corretto riparando
`_estrai()`** (non il vincolo continuo): se la massa risultante cade
fuori dal recinto, si sposta la differenza sull'olio (ha più margine,
può solo scendere dalla proporzione) in aritmetica ESATTA (nessun
nuovo arrotondamento), rispettando anche OLIO_PASTO/OLIO_GIORNO (un
secondo difetto trovato e corretto nello stesso giro: la prima versione
della riparazione spostava la carenza sull'olio senza controllare i
tetti di pasto/giorno, e rompeva P05 - "Ricontrollo esatto: olio
pasto"). Con questa correzione, SATURI_GIORNO (non il margine) resta
l'unica aggiunta reale rispetto al motore di oggi.

Commit a fine PARTE1.

### PARTE2+3 — insieme "solo piatti", scelta della settimana, LP unico

Nuovo modulo `due_livelli/settimana_lp.py`. Riusa quasi tutto BLOCCO
R10 (`genera_pool`, `metadati_candidato`, i tre meccanismi di
diversità già corretti) - la differenza è SOLO in cosa si tiene di
ogni candidato e in come si decidono i grammi.

**Punto2 (intervalli min-max)**: per ogni candidato, `_intervalli_giorno`
calcola kcal_hi/kcal_lo/sale_lo/sat_lo/prot_hi - stessa aritmetica di
LivelloA._nut_bounds (ceil/floor, oli sottratti per il minimo), ma col
tetto VERO (`_tetto_fattore`, ora che "unico" è noto per pasto) invece
del tetto largo "per sicurezza" di LivelloA. **Scoperto un difetto
mentre si scriveva questa parte**: riusare `metadati_candidato`'s
kcal_hi/kcal_lo (BLOCCO R5) per questo scopo è SBAGLIATO - quei valori
sono legati al passo/variabile "informato" di Livello A (una scelta di
RICERCA, non l'intervallo vero su tutto il fattore ammesso) - misurato:
kcal_hi risultava PIÙ BASSO del kcal REALE poi trovato da Livello B
(1403 contro1451,9) - impossibile per un vero massimo. Corretto con la
formula NON-informato (indipendente dal passo di ricerca).

**Punto3 (tempo medio)**: ~3,7s/giornata (media su4profili, k_max=5,
20tentativi/fetta - P01 3,6s, P08 1,8s, P18 4,1s, P30 5,4s). Il
meccanismo GIÀ riusa i tagli fra una giornata e l'altra dello stesso
profilo (brief, suggerimento esplicito): la stessa istanza di LivelloA
resta viva per tutto il pool di un tipo, i tagli (esclusione+seme)
si accumulano - non si ricostruisce il modello da zero a ogni
giornata. Proposta per generarne di più nel budget (non implementata,
solo proposta): i pool dei DIVERSI TIPI sono fra loro INDIPENDENTI
(LivelloA diversi, nessuna variabile condivisa) - si potrebbero
generare in PARALLELO (un processo/thread per tipo) invece che in
sequenza, dimezzando il tempo totale su un profilo con2tipi (il caso
comune, 33/36 profili).

**Punto4 (selezione CP-SAT)**: `_costruisci_modello` - stessi vincoli
di ripetizione/completi/quote/avanzi di R10 (verbatim), media
settimanale come condizione NECESSARIA sugli intervalli (stessa
formula di LivelloA._condizioni_necessarie/settimana_intera, qui su
candidati fissi).

**Punto5/6/7 (LP unico + taglio+ritentativo)**: `LivelloBMargineSaturi`
(sottoclasse LOCALE di LivelloB, mai nel file condiviso) con
SATURI_GIORNO vero e la riparazione dell'arrotondamento (vedi PARTE1
corretta sopra). Se l'LP fallisce: `_taglio_settimana` generalizza
`prepara_taglio`/la regola permanente di BLOCCO R9 PARTE1 alla
granularità "giorno intero" invece che "piatto singolo" - stessa
diagnosi (tetti/minimi/mista), ma il taglio esclude COMBINAZIONI DI
GIORNI scelti (nucleo→quali giorni coinvolti nella causa; copertura→
almeno un giorno diverso dalla scelta attuale; mista→questa esatta
scelta di7giorni). Mai 'impossibile_dimostrato' (brief punto7):
un'infattibilità di selezione o di LP è sempre relativa al pool
generato, non una prova vera sul problema reale.

**Test permanente (punto8)**: i piani veri (stesso fixture di BLOCCO
R8/R10), presi come scelta di giornate (solo i piatti, grammi
scartati), passano il punto5 - **0violazioni**
(`tests/test_due_livelli_settimana_lp.py`, 1passed, dopo le due
correzioni di PARTE1).

Commit a fine PARTE2+3.

### PARTE4 — misura

Banco standard,36profili, seme101,25s. Colonna "base(tagli corretti)":
dati di BLOCCO R9 PARTE3, non rifatti (stesso catalogo/seme/scadenza).
Colonna "settimana da giorni v2": nuova corsa, `misure/r11/parte4.jsonl`.

| colonna | concludono | nota |
|---|---|---|
| base (tagli corretti) | 6/36 | dati di BLOCCO R9 PARTE3 |
| settimana da giorni v2 | **0/36** | nessun profilo trova una settimana completa entro25s |

**Scomposizione (come R10)**: 27/36 restano con un pool SOTTO il
numero di caselle richieste per almeno un tipo (limite di budget/
tempo, non una prova di impossibilità). **9/36 hanno un pool completo**
(P01,P02,P03,P10,P12,P14,P17,P19,P23) - di questi,5(P01,P02,P10,P12,
P19) raggiungono ALMENO UN tentativo di selezione+LP+taglio (tentativi
10-18, poi il tempo scade prima di convergere); i rimanenti4
(P03,P14,P17,P23) non superano nemmeno la SELEZIONE CP-SAT (tentativi=0).

**PUNTO9 - i6profili di BLOCCO R6, a25s**: 0/6 anche con la v2
("settimana da giorni"), stessa firma (pool insufficiente per5dei6,
P02 ha pool completo ma non converge - stesso profilo già nel gruppo
dei9sopra).

**PUNTO10 - quale regola, tolta da sola, sblocca quanti profili** (solo
misura, a livello di SELEZIONE CP-SAT - non il punto5 completo con LP+
verificatore esatto, per limiti di tempo di questa misura notturna;
campione: i9profili con pool completo, dove il test è significativo -
per i27con pool insufficiente togliere una regola di settimana non
cambia il vero collo di bottiglia, che è upstream, nella generazione
del pool):

| regola tolta | profili sbloccati (su6 bloccati in selezione) |
|---|---|
| quote proteiche | **5** |
| ripetizioni_principali (stesso piatto max2) | 1 |
| pasto completo max2 | 0 |
| avanzi | 0 |
| media kcal ±3% | 0 |
| sale medio | 0 |
| saturi medi | 0 |

3/9 profili (P01,P12,P19) passano GIÀ la selezione senza togliere
nulla - il loro blocco è più a valle (LP+taglio+ritentativo, non
ancora diagnosticato riga per riga in questa misura). Per i6profili
bloccati IN selezione,**le quote proteiche (min/max per gruppo) sono
di gran lunga la regola più vincolante** - 5/6 si sbloccano togliendo
solo quella. Con un pool di7-9candidati per tipo, centrare ESATTAMENTE
una distribuzione di quote (es. legumi≥2, carne_rossa≤1, uova1-2) è
più difficile che centrare la media dei nutrienti (kcal/sale/saturi
non hanno MAI sbloccato nessuno dei6, in questo campione).

Commit a fine PARTE4.

### CONSEGNA

**Quanti profili su36 concludono con la v2: 0/36** (e0/6 sui profili
di BLOCCO R6) - sotto la soglia di30/36 decisa in anticipo.

**Nessuna nuova variante del motore** (come da soglia): tagli corretti
(R9 PARTE1) resta l'unica correzione adottata di per sé; "giorno
isolato" (R10 PARTE1) e "settimana da giorni"/"v2 con grammi sulla
settimana" (R10/R11) restano sperimentali, nessuna sostituisce il
motore attuale.

**La tabella del punto10 è la base per la decisione di Matteo sulle
regole settimanali**: nel campione misurato (i9profili con pool
completo), la regola che da sola blocca più spesso la scelta della
settimana è **quote proteiche** (5/6 dei casi bloccati in selezione),
non le medie nutrizionali (kcal/sale/saturi, mai la causa in questo
campione) né le ripetizioni (completi, avanzi - mai la causa). Questo
è coerente col quadro emerso in R9/R10: il problema non è più "il
giorno" (R10 PARTE1, 90% dei casi) né principalmente "le medie
settimanali" (R11 non le trova quasi mai bloccanti quando il pool è
completo) - è la combinazione fra un pool di generazione COSTOSO (27/36
non arrivano nemmeno ad avere pool completo entro25s) e, quando il pool
C'È, le QUOTE PROTEICHE a bloccare la scelta.

**Non adottata nessuna variante come definitiva.** Si decide in chat:
se investire sul rendere la generazione del pool più rapida (es. la
parallelizzazione per tipo proposta in PARTE2 punto3) per arrivare a
pool completi più spesso, o se le quote proteiche (la regola che la
tabella del punto10 indica come la più vincolante) vanno riviste.

FINE BLOCCO R11.

## BLOCCO R12 — minimi delle quote proteiche come obiettivo forte (8 novembre 2026, in chat)

Base: motore base "entrambe"+suggerimento(c)+tagli corretti. Decisione
di Matteo scritta in decisioni-notte.md con data e motivo (vedi riga
"8novembre / BLOCCO R12").

### PARTE1 — verificatore e banco (solo questa regola)

**Modificato esattamente questo, niente altro**:
1. `quadrio_gen/verifica_settimana.py`, funzione `verifica()`: la riga
   `if freq[gr]<lo or hi is not None and freq[gr]>hi:raise ValueError(...)`
   diventa `if hi is not None and freq[gr]>hi:raise ValueError(...)` (il
   MASSIMO resta una bocciatura, invariato) PIÙ un nuovo valore di
   ritorno `{gr:{'atteso':lo,'nel_piano':freq[gr]} for gr,(lo,hi) in
   limiti.items() if lo>0}` (prima la funzione non ritornava nulla) -
   la metrica richiesta dal brief (gruppo, pasti attesi, pasti nel
   piano), SOLO per i gruppi con un minimo>0 (carne_bianca,pesce,uova,
   legumi - carne_rossa e formaggi hanno minimo0, non interessante).
2. `quadrio_gen/formato.py`, fine di `piano()`: `verifica(...)` (il
   valore ignorato) diventa `out['quote_minimi']=verifica(...)` - la
   metrica entra nell'output del verificatore esatto.
3. **"Nel banco" non tocca `banco/criteri.js`/`banco/criteri-ab.js`**
   (il banco JS del motore misto vecchio, mai usato da BLOCCO R9/R10/
   R11 - quei blocchi hanno sempre misurato chiamando `ciclo.genera()`
   e `formato.piano()` direttamente da script Python, non il banco
   JS): "il banco" qui è lo stesso banco Python di R9-R11
   (`misure/r12/*.py`), che userà `out['quote_minimi']` per riportare
   la metrica invece di un pass/fail. Nessun file JS toccato -
   scelta di perimetro, dichiarata qui per trasparenza, non
   un'interpretazione nascosta.

Nessun'altra regola cambiata: `_vincoli_settimana`/`livello_a.py` non
tocca ancora nulla in questa PARTE (è PARTE2); i massimi, le altre
regole di ripetizione/varietà/olio/pane/sale/saturi/calorie, tutto
invariato.

Commit a fine PARTE1.

### PARTE2 — motore

**Punto2**: `due_livelli/livello_a.py` - nuovo parametro
`quote_minime_morbide=False` (default: comportamento invariato per
R9/R10/R11, che non lo passano mai). Nuovo attributo
`self.scarti_quota_min={}` e un nuovo metodo `_scarto_quota_min(gr_nome,
lo)` - INDIPENDENTE da `elastica` (che governa un insieme diverso e più
ampio di vincoli, BLOCCO R6, e qui resta sempre False nel motore base):
senza `quote_minime_morbide`, IntVar fissata a0 (rigido, invariato);
con, una IntVar libera0..lo. Il MASSIMO delle quote resta sul vecchio
`_scarto` (sempre rigido quando `elastica=False`, mai toccato).

**Punto2 (scelta del meccanismo)**: **due passi, non un peso limitato**.
Motivo: `R.PESI_PREFERENZE` arriva già a1e12 (`non_graditi`) - un peso
che debba dominare ANCHE quello (la priorità chiesta: i minimi PRIMA
di tutte le preferenze esistenti, non solo di alcune) dovrebbe essere
più grande ancora, la stessa fragilità che BLOCCO R6 PARTE3 aveva già
incontrato e scartato esplicitamente (oltre1e20, MODEL_INVALID).
"Pesi limitati" avrebbe richiesto un numero STRETTO fra1e12e il tetto
di CP-SAT - un margine stretto e arbitrario, non "limitato" in alcun
senso utile. Due passi non introducono NESSUN coefficiente nuovo.

Nuova funzione `ciclo.genera_quote_morbide()`: fase1 (`a1`,
`quote_minime_morbide=True`, obiettivo SOSTITUITO - minimizza SOLO la
somma degli scarti) trova il miglior scarto raggiungibile S* per
questo tentativo; fase2 (`a2`) usa l'obiettivo di sempre (preferenze)
PIÙ il vincolo rigido `sum(scarti)<=S*`. `a2` è RICOSTRUITA ad ogni
tentativo (a differenza di `genera_elastico`, che mantiene viva la sua
fase2): lo scarto ottimo di fase1 non è mai decrescente nei tentativi
successivi (un taglio toglie opzioni, mai ne aggiunge) - un vincolo
`<=S*` scritto una volta e lasciato attivo per sempre diventerebbe
troppo stretto se un taglio successivo peggiora S*, dichiarando
INFEASIBLE per errore una fase2 che ha solo bisogno di un tetto più
alto (CP-SAT non permette di rimuovere un vincolo già scritto). Lo
storico dei tagli (oggetti di `a1`, persistente) si riapplica per
chiave a ogni `a2` nuova - stesso meccanismo (`_taglia_su_chiavi`) già
usato altrove per lo stesso motivo. Nuovo `_copertura_su_chiavi`
(generalizzazione dello stesso meccanismo per il taglio di copertura
di BLOCCO R9 PARTE1).

**Difetto trovato e corretto misurando**: fase1 con `informato=True`
(il parametro del chiamante) non trovava NEMMENO UNA soluzione in8s
(P01, UNKNOWN) - le variabili "step" (pensate per guidare la ricerca
quando l'obiettivo riguarda i grammi, BLOCCO R3 PARTE4) non aiutano
affatto un obiettivo che è SOLO sulla scelta booleana delle ancore,
anzi gonfiano lo spazio di ricerca senza motivo. Corretto: fase1 usa
SEMPRE `informato=False` (indipendentemente dal parametro del
chiamante) - su P01,2,6s OPTIMAL invece di8s UNKNOWN. Fase2 (il
candidato reale per Livello B) resta su `informato` come richiesto dal
chiamante.

**Punto3 (tempo)**: nessuna divisione fissa a priori. Ogni tentativo fa
SEMPRE fase1 (il miglior S* raggiungibile ORA) poi fase2 (il piano
concreto per quel S*): se S*=0 al primo tentativo, nessun tempo
sprecato a "migliorare" un piano già all'optimum. Se S*>0, il ciclo
continua (ogni taglio da un fallimento di Livello B può cambiare lo
spazio e quindi S*) finché S*=0 o la scadenza di25s non lascia più
tempo - "migliorare" non è una fase con un proprio budget, è il
risultato di fase1 ricalcolato a ogni giro con tutto quello che si è
imparato (tagli) nei giri precedenti. **Misurato un costo reale di
questa scelta**: ogni tentativo completo (fase1+costruzione fase2+
fase2+Livello B) costa ~10s su P01/P08 (fase1~2,6s, costruzione
fase2~0,2s, fase2~7s, Livello B istantaneo) - solo2-5tentativi entro
25s, molto meno dei10-40 che il motore base usa talvolta (dati R9).
Questo è un limite REALE della scelta a due passi (ogni tentativo
costa il doppio di un solve Livello A solo) - dichiarato qui, non
nascosto, e misurato di nuovo in PARTE4.

**Punto4 (test permanenti)**: i7piani veri restano ammessi con
0violazioni - garanzia STRUTTURALE, non da verificare con un nuovo
test: `quote_minime_morbide=True` rende il vincolo di minimo PIÙ
LARGO (uno scarto libero invece di una IntVar fissata a0), non più
stretto - nessuna combinazione che era ammissibile prima può diventare
inammissibile dopo (un vincolo rilassato non esclude mai nulla che
includeva già). I test esistenti (mai passano `quote_minime_morbide`)
restano bit-a-bit invariati per costruzione (il parametro è additivo,
default False).

Commit a fine PARTE2.

### PARTE3 — piatti adatti per gruppo

Metodologia: per ogni profilo, `pasti.genera_ancore()` (la STESSA
funzione di ammissione usata dal motore - scelte utente, tempo,
attrezzi, trasportabilità - nessuna formula nuova) su pranzo+cena,
feriale+weekend+pranzo_fuori (se presente), unione dei dish_id
distinti, classificati per gruppo quota (`quote.gruppo`).

| profilo | carne_rossa | carne_bianca | pesce | legumi | uova | formaggi |
|---|---|---|---|---|---|---|
| P01 | 20* | 41 | 82 | 31 | 17 | 1* |
| P02 | 20* | 41 | 82 | 31 | 17 | 1* |
| P03 | 20* | 41 | 82 | 31 | 17 | 1* |
| P04 | 20* | 41 | 82 | 31 | 17 | 1* |
| P05 | 20* | 41 | 82 | 31 | 17 | 1* |
| P06 | 20* | 41 | 82 | 31 | 17 | 1* |
| P07 | 20* | 41 | 82 | 31 | 17 | 1* |
| P08 | 0* | 0* | 0* | 32 | 17 | 1* |
| P09 | 0* | 0* | 0* | 32 | 17 | 1* |
| P10 | 0* | 0* | 82 | 31 | 17 | 1* |
| P11 | 0* | 0* | 82 | 31 | 17 | 1* |
| P12 | 20* | 36 | 72 | 27 | 17 | 1* |
| P13 | 20* | 36 | 72 | 27 | 17 | 1* |
| P14 | 20* | 40 | 82 | 30 | 14 | 0* |
| P15 | 20* | 40 | 82 | 30 | 14 | 0* |
| P16 | 20* | 41 | 82 | 31 | 17 | 1* |
| P17 | 20* | 41 | 82 | 31 | 0* | 1* |
| P18 | 20* | 41 | 10* | 31 | 17 | 1* |
| P19 | 0* | 0* | 72 | 27 | 17 | 1* |
| P20 | 0* | 0* | 72 | 27 | 17 | 1* |
| P21 | 0* | 0* | 0* | 28 | 17 | 1* |
| P22 | 0* | 0* | 0* | 31 | 14 | 0* |
| P23 | 20* | 40 | 79 | 31 | 17 | 1* |
| P24 | 20* | 40 | 79 | 31 | 17 | 1* |
| P25 | 20* | 40 | 79 | 31 | 17 | 1* |
| P26 | 0* | 0* | 0* | 32 | 17 | 1* |
| P27 | 20* | 41 | 82 | 32 | 18 | 1* |
| P28 | 20* | 41 | 82 | 31 | 17 | 1* |
| P29 | 20* | 41 | 82 | 31 | 17 | 1* |
| P30 | 20* | 41 | 82* | 31 | 17 | 1* |
| P31 | 20* | 41 | 82 | 31* | 17 | 1* |
| P32 | 20* | 41 | 82 | 31 | 17 | 1* |
| P33 | 20* | 41 | 82 | 31 | 17 | 1* |
| P34 | 0* | 0* | 82 | 31 | 17 | 1* |
| P35 | 20* | 40 | 79 | 31 | 17 | 1* |
| P36 | 0* | 0* | 0* | 32 | 17 | 1* |

`*` = minimo di quel gruppo GIÀ azzerato per quel profilo (dieta o
vincolo) - il conteggio sotto non è un gap anche se basso/zero,
coerente con l'invariante di Matteo ("minimo azzerato per gruppo
escluso dall'utente").

**Punto6 - casi con piatti adatti sotto il necessario**: necessario =
⌈minimo/2⌉ (rispettando "stesso piatto max2" - il minimo più alto,
legumi/pesce=2, richiede solo1piatto distinto se riusato come avanzo).
**Nessun caso trovato** - 0/36×6. Anche con una soglia più severa
(≥3piatti distinti, per una varietà reale, non solo il minimo
aritmetico): ancora0casi. Ogni gruppo non azzerato ha SEMPRE almeno
14piatti ammessi (il minimo osservato, P14/P15/P22 su uova/formaggi).

**FERMATO - un numero non torna rispetto alla decisione di Matteo.**
Il motivo dichiarato nella decisione (decisioni-notte.md) per declassare
i minimi è "R11 ha mostrato che sono la regola settimanale più
vincolante, IN BUONA PARTE PER MANCANZA DI PIATTI ADATTI NEL
CATALOGO". Questa misura (PARTE3, la stessa funzione di ammissione del
motore, nessuna semplificazione) **non trova nessuna mancanza di
piatti ammessi** per nessun profilo su nessun gruppo non azzerato - il
catalogo ha ampia scelta (14-82piatti) ovunque serva un minimo. La
causa misurata in BLOCCO R11 (PARTE4 punto10) era la SELEZIONE
CP-SAT su un POOL di giornate GENERATO (piccolo, 7-9 candidati,
limitato dal budget di25s) - non il catalogo: un pool piccolo può
mancare la combinazione giusta di quote anche se il catalogo ne offre
decine, esattamente come la stessa misura aveva già mostrato per il
kcal (R10/R11: i candidati trovati con un seme solo si ammassavano sul
bordo basso della banda, non perché il catalogo non avesse piatti più
calorici). Non correggo da solo la frase della decisione (non è il
mio compito deciderlo), la scrivo qui perché chi deciderà la lista di
piatti nuovi (PARTE3 punto6 + la proposta D1 più sotto) deve sapere che
**la scarsità non è nel catalogo attuale misurata in questo modo** -
se la lista di piatti nuovi si basasse SOLO su questo conteggio,
sarebbe vuota. La sezione D1 più sotto usa invece i "buchi già noti"
nominati esplicitamente dal brief (uova, pesce veloce, no-cucina,
kcal alti) - buchi diversi e più specifici (tempo+kcal+caso d'uso,
non un conteggio grezzo per gruppo), non contraddetti da questa misura.

**Osservazione incidentale (non un difetto di questo blocco, invariante
non toccato)**: per P18 (allergia assoluta a pesce+crostacei, non a
molluschi), il conteggio "pesce" mostra10piatti ammessi (seppie,
vongole, cozze - tutti molluschi, sicuri per P18) nonostante il minimo
sia azzerato dalla regola esistente di `quote.assetto()` (zera TUTTO
il gruppo quota se ANCHE SOLO UNA delle sue sotto-categorie - pesce,
crostacei, molluschi, collassate in un unico bucket per le quote CREA
- è allergica). La regola di zeroing di oggi non distingue "la
sottocategoria allergica" da "l'intero bucket quota" - P18 potrebbe
in teoria soddisfare il minimo "pesce" solo con molluschi, in sicurezza,
ma oggi non gli viene nemmeno chiesto. Decisione di Matteo per questo
blocco: "minimo azzerato per gruppo escluso dall'utente" resta
INVARIATO - non è stato toccato, solo notato per completezza.

Commit a fine PARTE3.

### PARTE4 — misura

Banco standard,36profili, seme101,25s. Colonna "base(tagli corretti)":
dati di BLOCCO R9 PARTE3 (6/36: P01,P08,P10,P19,P27,P32). Colonna
"minimi quote come obiettivo": nuova corsa, `misure/r12/parte4.jsonl`,
usando `ciclo.genera_quote_morbide()`.

| colonna | concludono | scarto zero |
|---|---|---|
| base (tagli corretti) | 6/36 | n/d (minimi ancora rigidi in questa colonna) |
| minimi quote come obiettivo | **0/36** | n/d (nessun piano concluso) |

**0/36 concludono entro25s con la nuova colonna** - anche i4profili
che il motore base risolve in1tentativo (P01,P08,P19,P32) qui
restano a "ricerca_inconclusa", con solo2-9tentativi completati
(contro1-2del motore base) prima dello scadere del tempo. Causa
misurata direttamente (non supposta): ogni tentativo a due passi costa
~10s (fase1~2,6s+costruzione fase2~0,2s+fase2~7s, misurato su P01/P08)
contro~1satentativo del motore base a una fase sola - un costo reale
della scelta "due passi" (dichiarato in PARTE2), non un difetto nuovo
di questa misura.

**PUNTO9 - i6profili di BLOCCO R6, a25s**: 0/6 anche con "minimi quote
come obiettivo" (stessa firma,2-4tentativi, scadenza raggiunta).

**PUNTO8 (3semi,108corse) NON eseguito**: sotto la soglia di30/36
(0/36), come dichiarato nel brief stesso ("solo se arrivi ad almeno
30/36").

Commit a fine PARTE4.

### CONSEGNA

**Quanti profili concludono: 0/36.** Zero, quindi la domanda "quanti
di questi rispettano anche tutti i minimi" non si pone (nessun piano
concluso da cui leggere lo scarto).

**Sotto30/36 - bisezione sul motore base** (brief, CONSEGNA): per i
30profili che il motore base NON risolve (R9, tagli corretti), tolta
UNA regola alla volta (solo misura, monkeypatch su `regole.py`,
motore a UNA fase - `ciclo.genera()`, non il nuovo a due fasi):

| regola tolta | sblocchi su30(10s) | sblocchi su30(25s, solo quote) |
|---|---|---|
| completi (COMPLETI_MAX) | 2 | n/d |
| varietà settimanale (stesso piatto max2) | 0 | n/d |
| quote massime | 0 | **0** |
| quote minime | 0 | **0** |
| media kcal settimanale | 0 | n/d |
| sale medio | 0 | n/d |
| saturi medi | 0 | n/d |

**Nessuna regola, tolta da sola, sblocca più di2/30profili** - nemmeno
le quote (ri-testate alla scadenza piena di25s, non solo10s di
diagnostica rapida, proprio perché sono il tema di questo blocco):
**0/30 si sbloccano togliendo quote minime O massime**, sul motore
base, a parità di tempo. Questo è un segnale diverso da BLOCCO R11
(dove le quote erano LA regola più vincolante, 5/6 casi): lì il
collo di bottiglia era la SELEZIONE su un pool di giornate piccolo e
GENERATO (R11); qui, sul motore a una fase che genera direttamente
sull'intera settimana, questi30profili non si sbloccano isolando
nessuna singola regola - la difficoltà è più diffusa (serve più
tempo/tentativi in generale, non l'assenza di una regola specifica).

**La lista dei piatti da scrivere (PARTE3 punto6)**: **vuota** - PARTE3
non ha trovato nessun caso di piatti ammessi insufficienti per nessun
gruppo/profilo (vedi sopra, con la nota sul "numero non torna" rispetto
alla decisione di Matteo).

**Non adottato niente come definitivo oltre alla decisione di Matteo**
(già scritta in decisioni-notte.md). Il meccanismo a due passi
(PARTE2) è corretto per costruzione (verificato: non rompe i piani
veri, rispetta la priorità richiesta) ma troppo lento per convergere
nel budget di25s su QUALUNQUE dei36profili misurati - un costo reale,
non un difetto di implementazione, dichiarato e misurato, non
nascosto. Si decide in chat se il meccanismo a due passi va mantenuto
con un budget diverso, sostituito, o se le quote minime restano
softte solo "sulla carta" (verificatore/banco) senza che il motore le
cerchi attivamente per ora.

FINE BLOCCO R12.

## PROPOSTA D1 — piatti nuovi (preparazione, nessun inserimento)

Nessun piatto è stato inserito nel database. Lista di proposta, da
approvare in chat prima di qualunque inserimento.

Partendo dai "buchi già noti" nominati dal brief (non dal conteggio
grezzo di PARTE3, che non ne trova - vedi sopra, "numero non torna"):
1. secondi di uova veloci (sotto20min, senza forno) - per i pasti
   feriali dove il tempo cena è stretto, su TUTTI i profili non
   esenti da uova (35/36 - solo P17 è esente per allergia assoluta).
2. secondi di pesce veloci - stesso motivo, su tutti i profili non
   esenti da pesce (24/36 - esenti: P08,P09,P10,P11,P19,P20,P21,P22,
   P26,P34,P36, più il parziale di P18 già notato).
3. piatti pronti senza cucina - rilevante solo per P29 (unico profilo
   con giorni senza cucina, 4/7giorni) ma utile per qualunque profilo
   futuro con la stessa scelta.
4. piatti di casa più ricchi per fabbisogni sopra2400kcal - su13
   profili (P05,P06,P07,P09,P11,P13,P15,P20,P21,P25,P33,P34,P35) -
   combinano PIÙ gruppi ad alto tetto nello stesso piatto (misurato in
   BLOCCO R9/R10: un problema di densità combinata, non di varietà).

Tutte ricette di casa italiana quotidiana, nessun abbinamento insolito,
porzioni dentro i tetti CREA/SINU già usati dal catalogo (R.TETTI).

### Buco1 — secondi di uova veloci

**U1. Uova strapazzate con zucchine**
- Ingredienti/porzione: uova100g (~2uova), zucchine150g, olio
  extravergine10g, sale/pepe qb.
- Gruppo proteico: uova. Casella: cena (anche pranzo). Modello:
  secondo_contorno (contorno verdura integrato nella stessa
  preparazione, oppure servito con un contorno verdura separato - da
  decidere in fase di scrittura). Tempo:12min. Attrezzi: piano cottura.
  Trasportabile: no (si consuma caldo).
- Copre: buco1, tutti i profili non esenti uova.

**U2. Frittata di spinaci in padella**
- Ingredienti/porzione: uova100g, spinaci150g, olio extravergine10g,
  sale qb.
- Gruppo: uova. Casella: cena/pranzo. Modello: secondo_contorno.
  Tempo:15min (nessun forno). Attrezzi: piano cottura. Trasportabile:
  sì (fredda, tipica per pranzo portato da casa).
- Copre: buco1 + pranzo portato da casa (trasportabile).

**U3. Uova in camicia con pomodorini e rucola**
- Ingredienti/porzione: uova100g, pomodorini150g, rucola50g, olio
  extravergine10g.
- Gruppo: uova. Casella: cena. Modello: secondo_contorno. Tempo:
  10min. Attrezzi: piano cottura. Trasportabile: no.
- Copre: buco1, varietà (terzo piatto distinto per il gruppo uova).

### Buco2 — secondi di pesce veloci

**P1. Platessa in padella con limone e prezzemolo**
- Ingredienti/porzione: platessa (filetto)150g, olio extravergine10g,
  limone qb, prezzemolo qb.
- Gruppo: pesce. Casella: cena/pranzo. Modello: secondo_contorno
  (con un contorno verdura). Tempo:12min. Attrezzi: piano cottura.
  Trasportabile: no.
- Copre: buco2, tutti i profili non esenti pesce.

**P2. Merluzzo al vapore con prezzemolo e olio**
- Ingredienti/porzione: merluzzo150g, olio extravergine10g,
  prezzemolo/limone qb.
- Gruppo: pesce. Casella: cena. Modello: secondo_contorno. Tempo:
  15min. Attrezzi: piano cottura (vaporiera o pentola con cestello).
  Trasportabile: no.
- Copre: buco2, varietà.

**P3. Tonno scottato con rucola e pomodorini**
- Ingredienti/porzione: tonno fresco150g, rucola50g, pomodorini100g,
  olio extravergine10g.
- Gruppo: pesce. Casella: cena/pranzo. Modello: secondo_contorno.
  Tempo:10min. Attrezzi: piano cottura. Trasportabile: sì (a
  temperatura ambiente).
- Copre: buco2 + pranzo portato da casa.

### Buco3 — piatti pronti senza cucina (nessuna cottura)

**SC1. Insalata di tonno, fagioli e pomodorini**
- Ingredienti/porzione: tonno in scatola (sgocciolato)100g, fagioli
  cannellini (scatola, scolati)150g, pomodorini100g, olio
  extravergine10g.
- Gruppo: pesce (ancora proteica maggiore per grammi di proteina reale
  - regola9) - copre ANCHE legumi come contorno/secondo anchor
  secondario. Casella: giorno senza cucina (pranzo o cena). Modello:
  secondo_contorno. Tempo:0min (nessuna cottura - "pronto"). Attrezzi:
  nessuno. Trasportabile: sì.
- Copre: buco3 (P29), gruppo pesce E legumi nello stesso piatto.

**SC2. Hummus di ceci con carote e sedano**
- Ingredienti/porzione: hummus di ceci (pronto, confezionato)150g,
  carote100g, sedano50g.
- Gruppo: legumi. Casella: giorno senza cucina. Modello:
  secondo_contorno. Tempo:0min. Attrezzi: nessuno. Trasportabile: sì.
- Copre: buco3 (P29), gruppo legumi.

**SC3. Bresaola, grana e rucola**
- Ingredienti/porzione: bresaola80g, grana padano30g, rucola50g, olio
  extravergine5g.
- Gruppo: carne_bianca/rossa (bresaola è carne bovina magra - da
  classificare in fase di scrittura, probabilmente carne_rossa data la
  materia prima, anche se magra). Casella: giorno senza cucina.
  Modello: secondo_contorno. Tempo:0min. Attrezzi: nessuno.
  Trasportabile: sì.
- Copre: buco3 (P29), varietà per un giorno senza cucina.

### Buco4 — piatti di casa più ricchi (fabbisogni sopra2400kcal)

**R1. Pasta e ceci con olio e parmigiano**
- Ingredienti/porzione: pasta formato corto100g, ceci (cotti)150g,
  olio extravergine15g, parmigiano20g, rosmarino/aglio qb.
- Gruppo: legumi (base_amidacea+proteina_principale - piatto unico).
  Casella: pranzo/cena. Modello: piatto_unico. Tempo:20min. Attrezzi:
  piano cottura. Trasportabile: sì.
- Copre: buco4 - combina pasta+legumi+formaggio+olio, più denso del
  solo "pasta e ceci" semplice.

**R2. Polpette di manzo con purè di patate**
- Ingredienti/porzione: manzo macinato130g, patate250g, pane
  grattugiato15g, uovo (legante,~25g), olio extravergine10g, latte
  (per il purè)50g.
- Gruppo: carne_rossa. Casella: cena. Modello: secondo_contorno
  (patate come contorno base_amidacea). Tempo:25min. Attrezzi: piano
  cottura+forno (se le polpette si rosolano in forno) o solo piano
  cottura (in padella) - da decidere in fase di scrittura. Trasportabile:
  no.
- Copre: buco4 - carne+patate+pane(legante)+olio combinati.

**R3. Baccalà in umido con patate e olive**
- Ingredienti/porzione: baccalà (ammollato)180g, patate200g, olive30g,
  pomodoro100g, olio extravergine15g.
- Gruppo: pesce. Casella: cena. Modello: secondo_contorno. Tempo:
  25min. Attrezzi: piano cottura. Trasportabile: no.
- Copre: buco4 - pesce+patate+olive+olio, tetti multipli vicini al
  massimo per densità energetica.

**R4. Farro con legumi misti, formaggio e noci**
- Ingredienti/porzione: farro100g, legumi misti (cotti)150g,
  formaggio a cubetti40g, noci15g, olio extravergine10g.
- Gruppo: legumi (piatto_unico). Casella: pranzo. Modello:
  piatto_unico. Tempo:20min (farro perlato, non il chicco integro che
  richiede più tempo - verificare in fase di scrittura). Attrezzi:
  piano cottura. Trasportabile: sì.
- Copre: buco4 - cereale+legumi+formaggio+frutta secca, combinazione
  ad alta densità.

### Totale proposto

| casella | n.piatti |
|---|---|
| cena/pranzo (cucina) | 10 (U1-U3,P1-P3,R1-R4) |
| giorno senza cucina | 3 (SC1-SC3) |
| **totale** | **13** |

| gruppo proteico (ancora) | n.piatti |
|---|---|
| uova | 3 |
| pesce | 5 (P1-P3+SC1+R3) |
| legumi | 3 (R1+SC2+R4) |
| carne_rossa | 2 (R2+SC3) |

Nessun piatto scritto nel database. In attesa dell'approvazione di
Matteo in chat prima di procedere.




