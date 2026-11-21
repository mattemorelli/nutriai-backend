# Sostituzione — servizio Python locale persistente

Il servizio conserva in memoria il modello della settimana e verifica ogni alternativa sull’intera settimana. Non legge né scrive il database, non apre connessioni di rete e non è collegato all’app. Il nuovo ingresso locale è:

```sh
.venv/bin/python -B -m quadrio_gen.servizio_jsonl
```

Ogni richiesta è una riga JSON; ogni risposta è una riga JSON. Le operazioni vengono eseguite in sequenza. Il vecchio ingresso `quadrio_gen.main`, usato dal banco, resta disponibile.

`operazione: "genera"` accetta la richiesta di generazione esistente e prepara anche la sessione delle sostituzioni. Il piano restituisce `sessione_sostituzioni`. Il chiamante conserva insieme piano e identificativo. Non deve conservare il processo del banco: per l’app futura va tenuto vivo il servizio locale.

`operazione: "sostituisci"` richiede `sessione_sostituzioni`, `piano` e `casella`, con `giorno`, `pasto`, `posizione` a partire da zero nel pasto. Restituisce fino a tre proposte distinte, ciascuna con piatto, settimana completa, nuova sessione e `riequilibri` delle quantità. Le altre ricette restano le stesse. Per mantenere tutti i vincoli possono cambiare le quantità degli altri piatti del medesimo giorno; gli altri giorni restano identici. Questi cambiamenti sono dichiarati nella risposta e vanno mostrati prima che la persona scelga.

I piatti già bloccati mantengono i propri grammi. Una casella bloccata restituisce `casella_bloccata`, senza sbloccarla. Allergie, calendario, attrezzi, limiti nutrizionali e regole settimanali vengono applicati dal modello completo. Amidi e pani sono intercambiabili quando tutte le regole lo consentono; un contorno di verdura conserva la propria funzione. Le colazioni possono essere normali o componibili.

La ricerca ha un budget di1,85s, con un margine prima dei2s per la risposta. Se non ci sono tre alternative confermate, `completo` è falso e vengono restituite soltanto quelle verificate. `INFEASIBLE` in questa ricerca riguarda la sostituzione richiesta con le altre ricette fisse, non l’impossibilità della persona. `UNKNOWN` non autorizza allentamenti.

Se le alternative sono meno di tre, `messaggio` spiega all’utente se la ricerca
ha esaurito le alternative compatibili con i piatti fissi oppure se il tempo
è finito prima della conferma. Una casella bloccata ha il proprio messaggio.
`stati_ricerca` conserva gli stati tecnici quando la ricerca parte.

Il servizio mantiene fino a otto piani o proposte recenti, con identificativi opachi diversi. Un piano modificato dal chiamante non può usare la sessione di un altro piano. Alla scadenza risponde `sessione_scaduta`. Dopo una scelta il chiamante deve usare piano e sessione della proposta selezionata.

Per ricaricare un piano salvato dopo il riavvio del processo esiste `operazione: "prepara_sostituzioni"`. Richiede `piano` e gli stessi campi di profilo, fabbisogno e fotografia della generazione. Verifica i grammi in una copia del modello, senza rigenerarli e senza bloccarli nella sessione finale. Restituisce il piano ricostruito e la nuova sessione: il chiamante usa questi due valori. Questa preparazione va effettuata quando si carica il piano, prima della sostituzione interattiva.

La preparazione di un piano salvato verifica le regole originali, senza attribuirsi allentamenti dai metadati ricevuti. Se il piano non viene confermato, restituisce `piano_non_preparabile` e non inventa una prova di impossibilità. Gli allentamenti dimostrati dal generatore restano utilizzabili nella sua sessione già preparata. È una scelta prudente della prima integrazione, registrata nelle decisioni della notte.

Le misure della preparazione e della sostituzione sono separate. Il limite2s si riferisce alla sostituzione nella sessione pronta; la preparazione comprende lettura e costruzione del modello. La prova funzionale e i limiti misurati sono nel resoconto della notte. Non è stato aggiunto alcun collegamento alla produzione.
