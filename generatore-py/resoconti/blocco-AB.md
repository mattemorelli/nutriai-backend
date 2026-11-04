# Blocco A-B — resoconto di arresto alla PARTE 1.1

Decisioni approvate in chat il 4 novembre 2026. Esecuzione proseguita il 5 novembre 2026.

**Stato: interrotto per lo stop esplicito sulla copertura dei micronutrienti inferiore al 90%. Il blocco non è completato.**

## Cosa è stato fatto

### PARTE 0

- Brief originale salvato parola per parola; identità verificata con SHA-256 555c6febd36e8624044f6f93c82625a9746ea330dcc74220dbcce872d7b19988. Correzioni approvate conservate separatamente in brief/blocco-AB-correzioni.md.
- Inventario con 60 regole decisionali, presenza nelle tre implementazioni, livello, fonte dichiarata e decisione; indice di 2296 enunciati e controlli, grafo dei moduli e 65 fonti con codice/hash. I controlli tecnici residui sono classificati come Livello 3 solo misurata; il registro decisionale prevale sull'indice automatico.
- Spazio di 30 gruppi di variabili: valori UI, API e prototipo distinti. Vegano presente. Attrezzi: otto codici nel mockup, non ancora nell'onboarding collegato; fornelli e pentole sono impliciti e non disattivabili. Il profilo completo può avere 16256 calendari UI diversi (128 pranzi ×127 cene).
- Calcolo con il vero preparaTarget di fabbisogno.js su 1056 combinazioni degli estremi ammissibili: minimo 1200, massimo 22804 kcal/giorno nel dominio dell'app. File con gli input riproducibili. Il backend non ha massimo finito perché non limita il numero di sessioni duplicate.
- Lettura diretta del catalogo tramite db.js in READ ONLY, identica riga per riga alla 2F: 487 piatti del perimetro italiano, 215 alimenti distinti. Nessuna scrittura.
- Audit catalogo: 431 piatti con almeno un conteggio dei passi IT/EN fuori 5–8; 131 con conteggi diversi tra lingue; altri sospetti distinti dai difetti certi. Sono inclusi tutti i piatti con ingredienti e passi per il controllo. La scansione semantica non certifica l'assenza di difetti nei piatti non segnalati; i controlli sui tempi non sostituiscono una prova di cucina.
- Commit: aad21ed, "Blocco A-B parte 0: inventario e spazio delle variabili". I 12 ricette-cook restano fuori dai commit.

### PARTE 1

Raccolti e verificati i dati ufficiali USDA SR Legacy e CREA; preparato lo staging con valori, unità, fonte, codice d'origine, stima o motivo della mancanza. Nessuna migrazione avviata: la verifica preliminare è sotto soglia.

| Nutriente | Verificati | Alimenti del perimetro | Copertura | Mancanti | Altri alimenti da documentare per arrivare al 90% |
| --- | --- | --- | --- | --- | --- |
| Calcio | 187 | 215 | 86.98% | 28 | 7 |
| Ferro | 184 | 215 | 85.58% | 31 | 10 |
| Zinco | 172 | 215 | 80.00% | 43 | 22 |
| Folati (DFE) | 157 | 215 | 73.02% | 58 | 37 |

Un secondo controllo indipendente in Node.js ha riconteggiato tutte le righe e confrontato 700 valori obbligatori con le fonti originali. I sei zeri accettati risultano dalle fonti, non da riempimenti automatici. Gli elenchi completi delle lacune sono in fase-A/micronutrienti-mancanti.md; il dettaglio campo per campo è nello staging JSON.

La copertura misura gli abbinamenti verificati in questa esecuzione. Le mancanze comprendono dati non pubblicati nella scheda scelta e collegamenti non ancora risolti; non sono una prova dell'assenza dei nutrienti negli alimenti né dell'assenza di dati in ogni altra fonte. La soglia è rimasta al 90%.

Parti 1.2–1.4 non eseguite; nessuna colonna aggiunta, nessuna transazione, nessuna fotografia 2G. Banco e generatore invariati. Le parti 2–4 non sono state avviate dopo lo stop.

## K1–K6

| Requisito | VERO/FALSO | Prova e limite |
| --- | --- | --- |
| K1 | VERO | Inventario, spazio variabili, catalogo e allegati in fase-A, commit aad21ed. Candidati semantici esplicitamente separati da difetti certi. |
| K2 | FALSO | Copertura sotto 90%; dati soltanto in staging, nessuna migrazione e nessuna 2G. |
| K3 | FALSO | Banco a livelli e almeno 30 profili estremi non implementati. |
| K4 | FALSO | Nessuna esecuzione A-B del banco; impossibilità non certificate. |
| K5 | FALSO | Varietà fra semi/settimane, riproducibilità e tempi A-B non misurati. |
| K6 | FALSO | Minimo esatto dei piatti mancanti e verifica con piatti fittizi non calcolati. |

## Profili, concessioni, avvisi e tempi

Tabella dei criteri per tutti i 36 profili attuali in fase-A/criteri-profili-stop.md: N/V per ogni criterio. Nessun profilo è stato contato come PASSA. Profili estremi A-B non creati. Archivio 2026-11-04-1744 non rivalutato. Nessuna concessione o avviso nutrizionale di un piano generato. Tempi del generatore e percentili non misurati in questa esecuzione.

## Piatti nuovi e correzioni

Numero minimo di piatti nuovi per tipo: non calcolato, non è zero. I difetti e candidati del catalogo esistente sono elencati per dish_id in fase-A/catalogo.md e catalogo-difetti.json; le categorie si sovrappongono, quindi non vanno sommate come piatti distinti. Non è stata dichiarata superata la verifica di controllo.

## Scelte e interpretazioni

- Applicate le correzioni approvate alla classificazione dell'inventario: limiti OMS giornalieri; calorie ±10%, olio15/37g, health_score≥6 e occasionali come decisioni di prodotto al Livello3 senza allentamento. Non sono ancora modifiche al comportamento del banco/generatore, perché la PARTE2 non è stata raggiunta.
- Le altre soglie scientifiche non sono ancora tutte verificate: non attribuire a questa esecuzione una loro validazione conclusa.
- Schermata attrezzi: usati gli otto codici effettivi del prototipo. Non inventati codici piano_cottura/padella/griglia. Solo microonde o assenza di fornelli non sono scelte consentite da quel prototipo.
- Persone in casa: moltiplicatore della spesa, non dell'apporto personale. Domande su account, consenso, notifiche, calendario e aspetto non diventano vincoli nutrizionali. I motivi sono registrati nel DA-FARE.
- Nessuna sostituzione automatica tra un ID FDC e un alimento diverso. La discrepanza pepe nero/poultry seasoning è segnalata; il nuovo dato proposto usa il codice del pepe nero, senza alterare la provenienza storica nel database.
- Fonte e stima sono per singolo campo. NULL resta non verificabile; non sono stati prescritti integratori o inventati micronutrienti per chiudere il modello.

## File creati o modificati

- generatore-py/brief/blocco-AB.md e blocco-AB-correzioni.md.
- generatore-py/fase-A/: inventario.md, spazio.md, catalogo.md, regole.json, variabili.json, fonti-codice.json, dipendenze.json, indice-regole-codice.md, riepilogo.json, alias-categorie.json, fabbisogno-estremi.json, catalogo-difetti.json, catalogo-per-piatto.json, verifica-lettura-catalogo.json.
- generatore-py/fase-A/: micronutrienti-staging.json, micronutrienti-collegamenti.json, copertura-micronutrienti.json, verifica-indipendente-copertura.json, micronutrienti-mancanti.md, criteri-profili-stop.md e fonti-micronutrienti/.
- generatore-py/strumenti/: audit-blocco-AB.py, calcola-estremi-AB.cjs, staging-micronutrienti-AB.py.
- generatore-py/DA-FARE.md e questo resoconto.
- Copie consultabili nella cartella outputs della chat.

Il database, i file del banco e il generatore non sono stati modificati. Non sono stati modificati o inclusi nei commit i 12 file ricette-cook non tracciati.

FINE BLOCCO A-B
