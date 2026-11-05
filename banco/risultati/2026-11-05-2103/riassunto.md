# Banco di prova — 05/11/26, 21:03 (Europe/Rome)

0 profili su 52 passano, 0 impossibili dichiarati, 2 falliscono.
2 profili eseguiti; 50 non eseguiti; 0 con soli semi parziali.
6 generazioni. Adattatore: python. Catalogo SHA-256: a1d9f45b15afe4bb6f344449b5e34f52ef98ac1b80c84659ef0e0ddc1676649e.

PASSA richiede tutti i semi 101, 202, 303. Un profilo è impossibile dichiarato se almeno un seme esaurisce davvero la ricerca e nessun seme fallisce.

| Profilo | Esito | scelte_utente | calorie | proteine_minime | porzioni | olio | pane | sale | saturi | tempo | ripetizioni | solo_italia | quote | spuntini | modelli | fibra | attrezzi | amido_unico | olio_minimo | ingrediente_giornaliero | varieta_settimanale | varieta_giornaliera | calorie_media | frutta_verdura | zuccheri_liberi | carni_trasformate | voto_salute | piatti_occasionali | tecnica_feriali | pane_colazione | trasportabili | avanzi_giorni_senza_cucina | micronutrienti | trasparenza_nutrizionale | concessioni |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E32 | FALLISCE | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | ✗ |
| E34 | FALLISCE | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | N/V | ✗ |

## Esiti per seme

| Profilo | Seme | Esito | Gradino | ms | Violazioni |
|---|---|---|---|---:|---:|
| E32 | 101 | FALLISCE | — | 19765.9 | 1 |
| E32 | 202 | FALLISCE | — | 19759.4 | 1 |
| E32 | 303 | FALLISCE | — | 19759.5 | 1 |
| E34 | 101 | PASSA | AB_0 | 16467.0 | 0 |
| E34 | 202 | FALLISCE | — | 19761.3 | 1 |
| E34 | 303 | PASSA | AB_0 | 14555.7 | 0 |

## Violazioni

| Profilo | Seme | Giorno | Pasto | Criterio | Valore | Limite | Dettaglio |
|---|---|---|---|---|---|---|---|
| E32 | 101 | — | — | ricerca | {"codice":"ricerca_non_conclusa","status":"UNKNOWN","minimo_dimostrato":false,"gruppi":[],"spiegazione":["Il risolutore non ha concluso la ricerca. Non è una prova di impossibilità."]} | esaurimento reale | ricerca_esaurita=false |
| E32 | 101 | — | — | concessioni | null | null | Impossibilità senza tutti i sette allentamenti e nucleo minimo;  |
| E32 | 202 | — | — | ricerca | {"codice":"ricerca_non_conclusa","status":"UNKNOWN","minimo_dimostrato":false,"gruppi":[],"spiegazione":["Il risolutore non ha concluso la ricerca. Non è una prova di impossibilità."]} | esaurimento reale | ricerca_esaurita=false |
| E32 | 202 | — | — | concessioni | null | null | Impossibilità senza tutti i sette allentamenti e nucleo minimo;  |
| E32 | 303 | — | — | ricerca | {"codice":"ricerca_non_conclusa","status":"UNKNOWN","minimo_dimostrato":false,"gruppi":[],"spiegazione":["Il risolutore non ha concluso la ricerca. Non è una prova di impossibilità."]} | esaurimento reale | ricerca_esaurita=false |
| E32 | 303 | — | — | concessioni | null | null | Impossibilità senza tutti i sette allentamenti e nucleo minimo;  |
| E34 | 202 | — | — | ricerca | {"codice":"ricerca_non_conclusa","status":"UNKNOWN","minimo_dimostrato":false,"gruppi":[],"spiegazione":["Il risolutore non ha concluso la ricerca. Non è una prova di impossibilità."]} | esaurimento reale | ricerca_esaurita=false |
| E34 | 202 | — | — | concessioni | null | null | Impossibilità senza tutti i sette allentamenti e nucleo minimo;  |

## Misure senza bocciatura

- E32/101: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- E32/202: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- E32/303: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- E34/101: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- E34/202: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- E34/303: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.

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
