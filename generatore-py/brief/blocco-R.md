# BLOCCO R — motore di ricerca a due livelli

Decisione in chat del 6 novembre 2026: la misura del banco dei 1000 profili (862/1000
FALLISCE con un solo seme, tutte per lo stesso motivo — ricerca_non_conclusa, zero
violazioni reali quando un piano viene trovato) mostra che il problema è di
architettura, non di parametri. Si interrompe l'ottimizzazione del motore attuale
(un solo modello misto che decide insieme "quali piatti" e "quanti grammi") e si
avvia un motore a due livelli.

## Regole fisse invariate

- Nessuna scrittura nel database.
- `server.js`, `genera.js` e l'app non si toccano.
- `banco/criteri.js`, `banco/soglie.json` e il banco congelati: il banco resta il
  giudice indipendente e NON cambia.
- I 12 file `ricette-cook*` restano fuori dai commit.
- Modalità autonoma con le decisioni registrate in `decisioni-notte.md`.

## Architettura

Modulo nuovo: `generatore-py/quadrio_gen/due_livelli/`. Il motore attuale resta
come percorso di riserva finché il banco non dimostra che il nuovo è migliore;
poi va tolto.

### Livello A — scelta dei piatti (CP-SAT, SOLO variabili booleane, nessuna quantità)

- Quali piatti in quali giorni, pasti e posizioni, e le triplette della colazione
  componibile.
- Vincoli: tutte le regole che non dipendono dai grammi. Dieta, allergie e
  intolleranze, Italia, attrezzi, tempo, trasportabili, avanzi e giorni di
  cucina, ripetizioni, varieta_settimanale e giornaliera, spuntini, modelli
  (compresi completo e freddo_veloce), amido_unico, pane a colazione, tecnica
  feriale, ingrediente_giornaliero, carni trasformate, voto salute, occasionali,
  quote proteiche per pasto, blocchi.
- Condizioni necessarie sui nutrienti, ricavate dai limiti di porzione di ogni
  piatto. Per ogni giorno e per la settimana, la somma dei massimi possibili
  deve arrivare a calorie minime, proteine, fibra, frutta e verdura e AR
  settimanali; la somma dei minimi possibili deve stare sotto sale, saturi,
  zuccheri liberi, pane e olio. Sono vincoli lineari a coefficienti interi
  piccoli: arrotonda in modo che restino necessari, mai più stretti del vero.
- Preferenze discrete nell'obiettivo: non graditi, storico_esiti,
  principali_recenti, frequenze consigliate CREA, alternanza dei modelli,
  stagionalità, health_score, integrali, riuso degli ingredienti (meno
  ingredienti diversi), pesi dal seme.

### Livello B — grammi dei piatti scelti (programmazione lineare, variabili continue; GLOP di OR-Tools o equivalente)

- Variabili: il fattore di ogni piatto scelto, entro 0,5-2 e i tetti per
  ingrediente; l'olio di ogni piatto, fra il minimo attivo e il proporzionale;
  le porzioni dei componenti della colazione entro i loro tetti.
- Vincoli: calorie giornaliere e media settimanale (con il gradino attivo),
  proteine minime, sale, saturi e zuccheri liberi OGNI giorno, fibra, frutta e
  verdura, AR settimanali, pane, olio per pasto e per giorno, tetti.
- Obiettivo continuo: calorie vicine al 100%, obiettivo proteico, PRI.
- Poi arrotonda ai grammi interi e ricontrolla TUTTO con il verificatore esatto
  esistente. Se l'arrotondamento rompe un vincolo, rifai il Livello B con i
  margini stretti dichiarati.

### Ciclo

- Se il Livello B è impossibile, identifica i vincoli che falliscono: LP con
  variabili di scostamento che minimizza la violazione, oppure un insieme
  irriducibile.
- Aggiungi al Livello A un taglio VALIDO:
  - se il vincolo che fallisce è solo giornaliero, escludi la combinazione di
    piatti di quel giorno (o un sottoinsieme che basta a renderlo impossibile);
  - se è settimanale, escludi la combinazione della settimana, o il
    sottoinsieme minimo trovato.
- Ripeti finché trovi un piano o il tempo finisce.
- Impossibile dimostrato: il Livello A diventa INFEASIBLE con soli tagli
  validi e condizioni necessarie. Allora usa la scala di allentamento del
  Livello 3 (sempre con prova), e poi la spiegazione minima con il meccanismo
  esistente, entro 25s.
- Tempo finito senza piano: "ricerca inconclusa", come oggi, mai "impossibile".
- Riproducibilità: stesso seme e stessi dati danno lo stesso piano (CP-SAT
  deterministico come oggi e LP deterministico).

### Funzioni da riportare sul motore nuovo, con i loro test

Blocchi, sostituzione con tre proposte (≤2s; probabilmente basta il Livello B
sul giorno interessato), storico_esiti, principali_recenti, fabbisogno
aggiornato, riuso.

## FATTO QUANDO (blocco R)

- **R1.** Banco standard ed estremi sulla 2H, semi 101, 202, 303: zero errori,
  zero FALLISCE; impossibili solo dimostrati, come E29.
- **R2.** Banco dei 1000 profili, seme 101: almeno il 99% ha un piano o un
  impossibile dimostrato; ricerche inconcluse sotto l'1%; zero violazioni.
- **R3.** Prima settimana ≤10s al 95° percentile e ≤20s al massimo;
  sostituzione ≤2s; impossibile con spiegazione ≤25s.
- **R4.** Varietà fra semi ≥50% di principali diversi e fra settimane;
  riproducibilità; tutti i test delle funzioni passano; il judge del banco
  invariato.
- **R5.** Il motore vecchio va rimosso SOLO dopo R1-R4. Elenca i moduli tolti:
  il codice deve diventare più semplice.

Se un punto non si raggiunge, non allentare nessun criterio: misura, registra
e prosegui con il resto.

## Chiusura

Commit a ogni passo; in `notte.md` cosa è stato fatto, esiti, tempi, decisioni
e cosa resta. Scrivere "FINE BLOCCO R".
