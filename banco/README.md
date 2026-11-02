# Banco di prova Quadrio

Misura le decisioni del 2 novembre 2026, senza correggere il generatore.
Tutti i file nuovi stanno in banco; package.json aggiunge soltanto "banco".

1. `node banco/fotografa-catalogo.js`: unica operazione che legge il database,
   via db.js e transazione esplicita REPEATABLE READ READ ONLY. Una SELECT
   fotografa tutte le tabelle, in pagine da 500 e ordine verificato univoco.
   Comprende tutto il catalogo, non solo mercato IT. Non sovrascrive foto.
2. `npm run banco -- --profili P04,P19,P24`: prova autorizzata 2A, nove generazioni.
3. `node --test banco/test/*.test.js`: verifiche sintetiche del banco, senza
   generazioni di altri profili e senza database.

Senza --profili il comando esegue tutti i 36 profili (autorizzato nelle PARTI 2B/2C). Opzioni disponibili:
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
