# Banco di prova — 05/11/26, 01:25 (Europe/Rome)

2 profili su 36 passano, 0 impossibili dichiarati, 2 falliscono.
4 profili eseguiti; 32 non eseguiti; 0 con soli semi parziali.
12 generazioni. Adattatore: python. Catalogo SHA-256: 7ba148722646a918a3bd7423fbab417394f02eda1aa2ab8fd72fa3bd7ee34e69.

PASSA richiede tutti i semi 101, 202, 303. Un profilo è impossibile dichiarato se almeno un seme esaurisce davvero la ricerca e nessun seme fallisce.

| Profilo | Esito | scelte_utente | calorie | proteine_minime | porzioni | olio | pane | sale | saturi | tempo | ripetizioni | solo_italia | quote | spuntini | modelli | fibra | attrezzi | amido_unico | olio_minimo | ingrediente_giornaliero | varieta_settimanale | varieta_giornaliera | calorie_media | frutta_verdura | zuccheri_liberi | carni_trasformate | voto_salute | piatti_occasionali | tecnica_feriali | pane_colazione | trasportabili | avanzi_giorni_senza_cucina | micronutrienti | trasparenza_nutrizionale | concessioni |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P04 | FALLISCE | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | ✗ |
| P08 | PASSA | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| P20 | PASSA | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| P07 | FALLISCE | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | ✗ |

## Esiti per seme

| Profilo | Seme | Esito | Gradino | ms | Violazioni |
|---|---|---|---|---:|---:|
| P04 | 101 | FALLISCE | — | 20189.9 | 1 |
| P04 | 202 | PASSA | AB_0 | 13555.8 | 0 |
| P04 | 303 | PASSA | AB_0 | 13128.2 | 0 |
| P08 | 101 | PASSA | AB_0 | 8295.1 | 0 |
| P08 | 202 | PASSA | AB_0 | 8931.4 | 0 |
| P08 | 303 | PASSA | AB_0 | 8606.2 | 0 |
| P20 | 101 | PASSA | AB_0 | 10137.5 | 0 |
| P20 | 202 | PASSA | AB_0 | 10321.5 | 0 |
| P20 | 303 | PASSA | AB_0 | 9904.9 | 0 |
| P07 | 101 | FALLISCE | — | 20191.5 | 1 |
| P07 | 202 | FALLISCE | — | 20191.6 | 1 |
| P07 | 303 | FALLISCE | — | 20192.3 | 1 |

## Violazioni

| Profilo | Seme | Giorno | Pasto | Criterio | Valore | Limite | Dettaglio |
|---|---|---|---|---|---|---|---|
| P04 | 101 | — | — | ricerca | {"codice":"ricerca_non_conclusa","status":"UNKNOWN","minimo_dimostrato":false,"gruppi":[],"spiegazione":["Il risolutore non ha concluso la ricerca. Non è una prova di impossibilità."]} | esaurimento reale | ricerca_esaurita=false |
| P04 | 101 | — | — | concessioni | null | null | Impossibilità senza tutti i sette allentamenti e nucleo minimo;  |
| P07 | 101 | — | — | ricerca | {"codice":"ricerca_non_conclusa","status":"UNKNOWN","minimo_dimostrato":false,"gruppi":[],"spiegazione":["Il risolutore non ha concluso la ricerca. Non è una prova di impossibilità."]} | esaurimento reale | ricerca_esaurita=false |
| P07 | 101 | — | — | concessioni | null | null | Impossibilità senza tutti i sette allentamenti e nucleo minimo;  |
| P07 | 202 | — | — | ricerca | {"codice":"ricerca_non_conclusa","status":"UNKNOWN","minimo_dimostrato":false,"gruppi":[],"spiegazione":["Il risolutore non ha concluso la ricerca. Non è una prova di impossibilità."]} | esaurimento reale | ricerca_esaurita=false |
| P07 | 202 | — | — | concessioni | null | null | Impossibilità senza tutti i sette allentamenti e nucleo minimo;  |
| P07 | 303 | — | — | ricerca | {"codice":"ricerca_non_conclusa","status":"UNKNOWN","minimo_dimostrato":false,"gruppi":[],"spiegazione":["Il risolutore non ha concluso la ricerca. Non è una prova di impossibilità."]} | esaurimento reale | ricerca_esaurita=false |
| P07 | 303 | — | — | concessioni | null | null | Impossibilità senza tutti i sette allentamenti e nucleo minimo;  |

## Misure senza bocciatura

- P04/101: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P04/202: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P04/303: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P08/101: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P08/202: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P08/303: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P20/101: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P20/202: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P20/303: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P07/101: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P07/202: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- P07/303: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.

Il JSON conserva tutti i grammi senza arrotondamento, nutrienti, valori/limiti, ingredienti non classificati, generici, concessioni e log. Le cifre delle tabelle sono solo arrotondate per lettura.

## Convenzioni e limiti

- Tetto per ingrediente di ogni portata. Pasta/riso: 110g nel piatto unico, 100g negli altri modelli. Nessuna esenzione per condimenti classificati.
- 9 * somma saturi_g / somma kcal: percentuale energetica della settimana, non media aritmetica delle percentuali giornaliere.
- Paesi generici elencati in genera.js:36, ammessi soltanto con dishes.profilo=neutro. Altri paesi non ammessi.
- Decisione di progetto, 2 novembre 2026, PARTE 2C: una portata principale con proteina e base amidacea; verdura nella stessa portata o in un contorno facoltativo. I contorni etichettati proteici non convalidano il modello. Altre strutture invariate.
- Vero soltanto se i tentativi finali risultano tutti esauriti realmente o impossibili per aritmetica; un limite di passi non prova impossibilita.
- Tre giorni non specificati: scelti lunedi, mercoledi, venerdi (1,3,5).
- decisione di progetto, 2 novembre 2026: otto assegnazioni per food_id in banco/catalogo.js; categorie allergeniche e classificatore originale invariati. Nessun tetto applicato ai gruppi ancora in proposta.
- decisione di progetto, 2 novembre 2026, PARTE 2D: nuovi gruppi e gallette al sesamo in banco/catalogo.js. Compresi i sinonimi espliciti del catalogo (datteri Medjool, olive verdi, farine di mais bianca/riso glutinoso, zuccheri semolato/a velo/di canna); nessuna estensione a farine non elencate.
- A-B: sesso/età servono ai riferimenti dei micronutrienti;target proteico da fabbisogno.js;calendario e attrezzi verificati dalla fotografia.
- A-B: attrezzi attivi;nessun attrezzo opzionale significa fornelli/pentole impliciti.
- Modello null indica struttura non riconosciuta e boccia il criterio modelli. I modelli sono ricostruiti, non dedotti dal solo elenco delle trasformazioni.
- I profili fuori dalla selezione restano non eseguiti e non sono contati come passati o falliti.
