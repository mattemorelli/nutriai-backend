# NutriAI — regole per il catalogo piatti

## Come eseguire SQL
`node db.js "SELECT ..."` — esegue qualsiasi query sul database Supabase.
Lavora sul database vero: per scrivere serve l'ok di Matteo.

## Piatti e ricette
Prima di creare o modificare piatti leggi docs/regole-catalogo.md (contiene le regole 2-10).

## Regole non negoziabili
1. **Mai inventare food_id.** Prima di scrivere gli ingredienti, verificare che
   esistano: `node db.js "select id, name_it from foods where lower(name_it) ~ '...'"`.
   Se un ingrediente manca, inserirlo in `foods` con valori USDA o CREA reali.
11. **Mai leggere una tabella via PostgREST (supabase-js `.select()`) per
    un'analisi senza paginazione E senza un ordinamento unico.** PostgREST
    tronca silenziosamente a ~1000 righe di default, senza errore: la query
    torna, sembra valida, ed e' sbagliata. Per una lettura di sola analisi
    (conteggi, audit, verifiche) usare SQL diretto via `node db.js "..."`
    (nessun limite implicito) invece di supabase-js. Non e' pedanteria:
    successo tre volte nella stessa giornata (2026-09-17). 1) l'audit dei
    doppioni di dishes ha rischiato di mancare righe oltre le prime 1000. 2) un
    conteggio d'uso di un ingrediente nei piatti, non paginato, avrebbe
    riportato un numero parziale come se fosse totale. 3) la misura del buco
    di scalamento su plan_items ha riportato "134 giornate reali" quando
    l'utente di test condiviso da solo ne aveva 92.876 - la query aveva letto
    un frammento arbitrario dei primi ~1000 record, quasi tutti rumore di
    verifiche passate, e il numero e' sembrato plausibile finche' un conteggio
    diretto via db.js non l'ha smentito.
12. **Mai cancellare righe da `plans` o `plan_items`** (tranne i piani di prova
    sull'utente di test): la cascata cancella anche `meal_outcomes`, cioe' la
    memoria dei piatti rifiutati. Prima di qualunque archiviazione bisogna
    separare gli esiti dai piani.

## Protezioni
- Un piano non viola mai le allergie e le scelte della persona.
- Niente push o merge su main.

## Stato attuale
Il lancio è solo Italia. Gli altri paesi sono fuori dal lavoro attuale.

## Priorità attuale
- Seguire `/Users/matte/Desktop/claude/02 Aree/Generatore — istruzioni lavoro finale v4.md`; stato in `/Users/matte/Desktop/claude/02 Aree/Generatore — lavoro finale.md`.
- Prima si misura, poi si decide, poi si scrive. Le decisioni di disegno le prende Matteo: chi esegue si ferma e chiede quando un numero non torna.

## Avanzamento del generatore (a fine di ogni lavoro)
Alla fine di ogni lavoro che tocca il generatore: aggiorna la nota "Generatore — avanzamento" nel vault. Chiudi le voci finite solo con una prova (commit o test). Aggiungi una voce nuova per ogni problema nuovo scoperto, anche se fa scendere la percentuale. Lancia strumenti/avanzamento-generatore.js e scrivi una riga nello Storico. Se non riesci a scrivere nel vault, metti l'aggiornamento proposto nel resoconto del lavoro.
- Nota: `/Users/matte/Desktop/claude/02 Aree/Generatore — avanzamento.md`
- Comando (dalla radice del backend): `node strumenti/avanzamento-generatore.js --da "Claude Code"` (o `--da Codex`; `--controlla` stampa la percentuale senza scrivere).
