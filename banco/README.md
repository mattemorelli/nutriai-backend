# Banco di prova Quadrio

Misura le decisioni del 2 novembre 2026, senza correggere il generatore.
Tutti i file nuovi stanno in banco; package.json aggiunge soltanto "banco".

1. `node banco/fotografa-catalogo.js`: operazione ordinaria di lettura del database,
   via db.js e transazione esplicita REPEATABLE READ READ ONLY. Una SELECT
   fotografa tutte le tabelle, in pagine da 500 e ordine verificato univoco.
   Comprende tutto il catalogo, non solo mercato IT. Non sovrascrive foto.
2. `npm run banco -- --profili P04,P19,P24`: prova autorizzata 2A, nove generazioni.
3. `node --test banco/test/*.test.js`: verifiche sintetiche del banco, senza
   generazioni di altri profili e senza database.

Senza --profili il comando esegue tutti i 36 profili (autorizzato nelle PARTI 2B/2C/2D). Opzioni disponibili:
--adattatore vecchio, --profili P01,P05, --semi 101,202,303,
--catalogo banco/catalogo/AAAA-MM-GG.json. Nessun download automatico.
Il codice di uscita è 1 se il generatore fallisce dei criteri o si verifica
un errore; i risultati vengono comunque salvati.

La generazione avviene in processi isolati, privi delle variabili di
credenziali del processo chiamante, con rete bloccata. Il client conosce lo
schema completo del catalogo e uno schema esplicito per i dati sintetici:
tabelle, colonne, metodi e RPC sconosciuti producono errore. Non esistono
metodi di scrittura. La sola RPC ammessa legge la versione dalla fotografia.
Piani, piatti bloccati e storico sono sempre vuoti.

Le soglie sono congelate in soglie.json, con fonte e tipo. All'avvio il banco
controlla che TETTO e QUOTE corrispondano ancora alle fonti; non le aggiorna
per far passare un profilo. Il seme e il budget di passi originario restano
invariati; tempoMassimoMs=Infinity elimina il budget legato all'orologio.
Il caricamento della fotografia controlla gli hash delle quattro fonti
principali. risultati.json conserva anche fotografia/hash, profili, soglie,
risposta originale, log e tutte le misure non giudicanti.

Scelte esplicite: P29 cucina lunedì/mercoledì/venerdì. Pranzo fuori significa
feriali fuori e weekend a casa. Attrezzi conservati ma non rappresentabili
nel vecchio generatore (controllo disattivato). Sesso/età non vengono letti;
peso/altezza/forza determinano il target con proteineTarget senza database.
Frutta a guscio si traduce nella categoria effettiva frutta_guscio.
I generici sono riconoscibili come neutri con dishes.profilo='neutro'.

I tetti per ingrediente si applicano a ciascuna portata, come nel validatore
di riferimento, senza esenzioni per condimenti classificabili. Olio/pane
vengono inoltre sommati per pasto/giorno. Ingredienti non classificabili
sono elencati esplicitamente (nessun massimo inventato). La percentuale
settimanale dei saturi è 9×grammi totali/kcal totali.

Le colonne della tabella profili×criteri aggregano tutti i semi: ✗ se un
seme viola il criterio, ✓ se tutti i semi eseguiti lo rispettano, N/V se
manca un piano; la colonna esito distingue le prove parziali. Nessun profilo
non eseguito viene contato come passato o fallito.

## Telemetria del banco

Il banco registra ogni 1,5 s CPU complessiva, memoria libera e totale in byte
e numero di processi in `stato-sistema.csv`, accanto ai risultati. Il CSV
riporta l’istante e il profilo/seme in corso. La prima riga stabilisce il
riferimento per la CPU. Se `ps` non è disponibile, la colonna dei processi
resta vuota e il CSV riporta l’errore.

Con `--adattatore python-due-fasi`, `risultati.json` e `riassunto.md`
distinguono il tempo dal marcatore di avvio del generatore al primo solve
CP-SAT dal tempo successivo, che comprende ricerca e chiusura. Se il
generatore risponde prima di avviare un solve, l’intera durata tracciata
viene attribuita all’avvio. Il tempo a parete misura la chiamata completa
all’adattatore. Le medie per profilo includono i semi con fasi misurabili.

`--senza-telemetria` disattiva campioni e traccia delle fasi per un confronto
a parità di profili, semi e catalogo. Il tempo a parete resta disponibile.

## Decisioni PARTE 2C — 2 novembre 2026

Il banco riconosce piatto_unico come una portata principale con proteina e
amido: verdura nella portata oppure in un contorno facoltativo. Un ruolo
proteico sul solo contorno non convalida il modello; viene registrato come
etichetta da correggere, senza modificare i ruoli del catalogo. Gli altri
modelli e il conteggio delle quote restano invariati.

Otto food_id ricevono il gruppo approvato in catalogo.js (gallette comprese),
riusando i tetti già congelati; nessun nuovo tetto è applicato a condimenti,
farine, frutta essiccata o dolci ancora in proposta.
Pranzo feriale 40 min; pranzo/cena weekend: cena_min+15, entro [40,60].

La fotografia 2C si crea senza sovrascrivere la precedente:
`node banco/fotografa-catalogo.js --etichetta 2C`.
Esecuzione: `npm run banco -- --adattatore vecchio --semi 101,202,303
--catalogo banco/catalogo/2026-11-02-2C.json`.

Le sole scritture DB approvate sono documentate in operazioni-catalogo-2c.json.
Il backup completo, la transazione SQL e la verifica riga per riga si trovano
in backup/. Non ripetere l'operazione già verificata. I piani del banco
continuano a essere generati senza accesso al database.

## Decisioni PARTE 2D — 2 novembre 2026

Otto nuovi gruppi hanno tetti rigidi per ingrediente nella singola portata:
frutta_essiccata 30 g, farina_legumi 50 g a secco, farine_cereali 80 g a secco,
olive 30 g edibili, marmellata e cioccolato 10 g, miele e zucchero 5 g.
Le fonti puntuali approvate da proposte-tetti.md sono in
soglie.json, criteri.porzioni.fonti_gruppi_2d. Il controllo delle fonti
originali TETTO/QUOTE resta attivo; i nuovi gruppi non riscrivono le costanti
fuori banco. Cacao e condimenti non classificati restano senza tetto.
Le gallette di riso al sesamo passano a fette_biscottate (30 g), anche a colazione.
La classificazione include le varianti esplicite degli stessi alimenti nel
catalogo, senza estendersi a farine di tipi non approvati.

Le sole nuove scritture DB sono le due rimozioni di proteina_principale da
dishes.ruoli_coperti documentate in backup/catalogo-pre-2D.json e nella
verifica riga per riga. Il relativo comando una tantum è catalogo-2d.js;
non ripetere la transazione già verificata. Tutti gli altri campi, incluso
ruolo_primario, e gli ingredienti sono invariati. Il ruolo non viene
sostituito con un ruolo inventato.

La nuova fotografia si crea con `node banco/fotografa-catalogo.js --etichetta 2D`.
Esecuzione completa: `npm run banco -- --adattatore vecchio --semi 101,202,303
--catalogo banco/catalogo/2026-11-02-2D.json`.
revisione-italia.md contiene soltanto proposte per tutti i generici nel
mercato italiano: nessuna riclassificazione culinaria è applicata.


## Blocco A-B —5novembre2026

Giudice attivo:criteri-ab.js,versione4 delle soglie. Ricalcolo indipendente dai grammi e dalla fotografia,attrezzi attivi,limitiOMS giornalieri,micronutrienti come minimi prudenti. I dati ignoti non valgono zero. Fonti e livelli in soglie.json.

Il banco può selezionare una raccolta senza cambiare profili.json:
`node banco/esegui.js --adattatore python --file-profili banco/profili-estremi.json --catalogo banco/catalogo/2026-11-05-2G.json --semi 101,202,303`

La2Gèsolooffline;non usa il database. Le concessioni e le impossibilità richiedono proveINFEASIBLE con nucleo minimo e replay del verificatorePython;un verificatore assente non consente promozioni. La PARTE3deve fornire quel verificatore prima delle esecuzioni definitive.

TestA-B:`node --test banco/test/AB.test.js`. I test storici2B–3b contengono soglie e fixture anteriori alla revisione autorizzata;non sono prove di conformitàA-B. I loro25fallimenti dopo la revisione sono registrati per la migrazione,non nascosti modificando i criteri.

### Realistico con preferenze facoltative

`profili-realistici-non-graditi.json` conserva gli 80 profili D1 con la settimana congelata e aggiunge i 12 casi BR-N01–BR-N12. Ogni nuovo caso indica il profilo di partenza e mantiene le sue esclusioni assolute. La serie completa usa i tre semi 101, 202 e 303 per 276 generazioni.

```sh
npm run banco -- --adattatore python-due-fasi --file-profili banco/profili-realistici-non-graditi.json --catalogo banco/catalogo/2026-11-06-2H.json
```

In A gli ingredienti non graditi sono esclusi. Nei gradini successivi il giudice esige una concessione `non_gradito` per ogni alimento servito, con ID, nome del catalogo e numero di pasti della settimana in cui compare. Una presenza in due portate dello stesso pasto conta una volta. Diete, allergie e altre esclusioni assolute restano vincolanti in tutti i gradini.
