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
