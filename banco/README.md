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

Senza --profili il comando prepara l'esecuzione di tutti i 36 profili: NON
eseguirlo prima dell'autorizzazione successiva alla 2A. Opzioni disponibili:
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
