# Grammi degli ingredienti del piano — fase preparatoria

Data: 30 ottobre 2026. Nessun push o deploy. La fase 4 non e' inclusa.

## Proposta e contratto

Una colonna nullable `public.plan_items.ingredient_grams`, JSONB:

```json
{"food_id_del_riso":225,"food_id_dell_olio":10,"food_id_delle_noci":5}
```

Sono grammi per **una persona, della singola portata**. Non sono grammi
per famiglia e non sono i grammi della ricetta base. Tutti i food_id della
ricetta devono essere presenti una sola volta, senza estranei. Zero e'
ammesso esplicitamente; i lettori non lo trasformano in un acquisto.
Somma e `portion_g` coincidono, senza arrotondare gli ingredienti prima
del calcolo. La tolleranza aritmetica di 0,000001 g non e' un tetto alimentare.

La migrazione aggiunge la colonna, un vincolo e le funzioni/trigger privati
necessari. Non cancella/rinomina colonne e non riscrive piani, ricette,
ingredienti o soglie. Nessun backfill: NULL/colonna assente nel codice
indica il calcolo attuale `portion_g / grammi_base`. Un oggetto presente
ma vuoto, incompleto o incoerente viene rifiutato, mai sostituito con un
calcolo silenzioso.

## Tutti i lettori

| Lettore | Nuovi grammi | Piani precedenti |
| --- | --- | --- |
| `ricette-salvate.js` | Validazione completa e composizione per riga; metadati/nutrienti dalla copia della ricetta | Stessa copia base e scalatura uniforme |
| `spesa.js`, lista e impatto | Somma per alimento dai grammi della riga, poi moltiplica una volta per famiglia; include avanzi ed esclude saltati | Calcolo da `portion_g` |
| `spesa.js`, `ingredientiPiatto` | Ingredienti effettivi di una persona, ordinati per peso effettivo | Calcolo da `portion_g` |
| `ingredienti-piano.js` | Quantita' giornaliere, grassi e frutta secca dai grammi specifici | Calcolo da `portion_g` |
| `quantita-modifiche.js` | Legge la composizione effettiva nei controlli gia' esistenti, senza cambiare soglie | Calcolo precedente |
| `server.js`, `/piano/:id` | Carboidrati, zuccheri e grassi dalla composizione; origine e impronta delle quantita' | Calcolo e valori precedenti |
| `server.js`, `/piatto/:id` | Passa la composizione al lettore ingredienti dopo controllo proprietario/Pro | Calcolo precedente |
| App `Cook` e riepilogo `Settimana` | Mostrano i grammi ricevuti, senza scalare nuovamente; ricaricano se cambia l'impronta | Stessa API; supporto anche alle vecchie etichette |
| App `Spesa` | Mantiene confezioni/pezzi calcolati dal server sui grammi effettivi | Stesse etichette precedenti |

La cache della ricetta base resta condivisa; la composizione viene
applicata **dopo** la cache, separatamente a ogni portata. Due righe con
stesso dish_id e snapshot possono avere grammi diversi senza contaminarsi.

## Proprieta' e compatibilita' delle modifiche

La colonna eredita RLS e permessi di `plan_items`: accesso diretto negato
ad anon/authenticated, come prima. Nessun nuovo GRANT pubblico o client.
I lettori del backend verificano `plans.user_id` prima di restituire
ingredienti, ricette e lista; le RPC esistenti ripetono il controllo in
scrittura. Il service role resta solo sul backend. Non serve una nuova
tabella con una proprieta' separata da sincronizzare.

Giorno, Keep, salto e ripristino conservano i grammi. Un writer precedente
che sostituisce ricetta o porzione senza conoscere il nuovo campo ne
annulla il contenuto, evitando dati obsoleti. Anche `conPiatto()` azzera
la composizione nella simulazione di una ricetta nuova. Non viene collegato
`porziona()` allo Swap, ne' il nuovo validatore al salvataggio.

## Backup, applicazione e rollback

Prima della migrazione:

```sh
node scripts/backup-grammi-ingredienti.js /percorso/assoluto/nuovo-backup-grammi
```

Lo script esegue soltanto letture, con uno snapshot coerente: schema e
archivio custom di plans/plan_items/recipe_snapshots, manifest con SHA256
e prova di lettura tramite pg_restore. Directory 0700, file 0600; i dump
contengono dati personali e devono restare fuori dal repository. Non e'
un backup completo di Auth o di tutto il catalogo; non sostituisce il
backup generale del progetto. Non ripristinare automaticamente altre tabelle.

Applicare il file `supabase/migrations/20261030114516_grammi_ingredienti_piano.sql`
in transazione, dopo il backup verificato, con lock_timeout breve. Prima
del COMMIT verificare che i piani precedenti siano identici salvo la nuova
colonna NULL e che i permessi non siano cambiati.

Rollback dedicato: `migrazioni/rollback-grammi-ingredienti.sql`. Ripristinare
prima il codice precedente. Il file blocca la tabella e si ferma se esiste
anche una composizione salvata, per evitare di cancellarla. Quando sono
tutte NULL, rimuove solo gli oggetti aggiunti. Se in futuro ci sono dati,
il rollback del codice puo' lasciare la colonna in posto; l'eventuale
rimozione e il ripristino dei dati richiedono una decisione separata e un
backup verificato. Nessun rollback automatico su piani degli utenti.

## Verifiche e limite di questa fase

- Test equivalenza completa della spesa: piano precedente e composizione
  esplicita coincidente, sia con sia senza snapshot.
- Test grammi non uniformi, famiglia/avanzi/salti, nutrienti, cache per
  portata, dati incompleti e accessi di un altro proprietario.
- Test PostgreSQL locale isolato su vincoli, permessi, compatibilita',
  applicazione/rollback e arresto del rollback in presenza di dati.
- Test app e compilazione Babel dei lettori modificati; controlli completi
  `npm run verifica` prima dei commit.

Il generatore continua a scrivere come prima, lasciando il nuovo campo a
NULL. Solo la fase 4 scrivera' i grammi da porziona(). Questa preparazione
non dimostra ancora gli obiettivi della fotografia v3, della matrice 768
o delle fasi 5/6; non modifica nessun tetto alimentare.

## Esito dell'esecuzione del 30 ottobre 2026

- Schema applicato dopo backup coerente verificato: 7 controlli prima del
  COMMIT, 9.982 righe preesistenti identiche, campo nuovo sempre NULL.
- 81 test mirati sui lettori/compatibilita' superati; anche i test isolati
  di porziona, gruppi e validatore esistenti sono verdi.
- 26 prove SQL su PostgreSQL locale isolato superate, incluso il rollback
  e il suo rifiuto quando ci sono grammi salvati. DB temporaneo rimosso.
- App sdk-57: 22 controlli grammi/Babel, 9 azioni piano e 22 Keep, tutti
  superati (53 complessivi). Le modifiche preesistenti a app.json e
  package.json sono conservate e non fanno parte del commit.
- npm run verifica finale: 22/22. Il primo giro aveva 21/22 per timeout
  di una chiamata a /profilo online; stessa prova ripetuta senza modificare
  timeout o soglie: 39/39, poi intero comando nuovamente verde.
- Avvisi Supabase: zero ERROR, sette WARN preesistenti; nessun nuovo avviso.
- Backup persistente protetto nella cartella di lavoro grammi-ingredienti,
  separato dal repository e dai documenti pubblicabili.

Fase 4 ancora da iniziare: la RPC attuale non scrive ingredient_grams. Il
nuovo writer dovra' salvare atomicamente composizione, portion_g, nutrienti
e riferimento finale alla ricetta. Il trigger di compatibilita' annulla
i grammi se un writer cambia ricetta o porzione senza sostituirli. Non
collegare il writer al campo prima di gestire insieme questi dati.

Nessun tetto, formula di porziona, algoritmo di ricerca o Swap modificato.
Nessun push, deploy, aggiornamento App Store o modifica del catalogo.
