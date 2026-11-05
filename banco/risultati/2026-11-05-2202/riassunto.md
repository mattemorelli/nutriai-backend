# Banco di prova — 05/11/26, 22:02 (Europe/Rome)

1 profili su 1 passano, 0 impossibili dichiarati, 0 falliscono.
1 profili eseguiti; 0 non eseguiti; 0 con soli semi parziali.
3 generazioni. Adattatore: python. Catalogo SHA-256: 03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6.

PASSA richiede tutti i semi 101, 202, 303. Un profilo è impossibile dichiarato se almeno un seme esaurisce davvero la ricerca e nessun seme fallisce.

| Profilo | Esito | scelte_utente | calorie | proteine_minime | porzioni | olio | pane | sale | saturi | tempo | ripetizioni | solo_italia | quote | spuntini | modelli | fibra | attrezzi | amido_unico | olio_minimo | ingrediente_giornaliero | varieta_settimanale | varieta_giornaliera | calorie_media | frutta_verdura | zuccheri_liberi | carni_trasformate | voto_salute | piatti_occasionali | tecnica_feriali | pane_colazione | trasportabili | avanzi_giorni_senza_cucina | micronutrienti | trasparenza_nutrizionale | concessioni |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| APP04-storico | PASSA | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

## Esiti per seme

| Profilo | Seme | Esito | Gradino | ms | Violazioni |
|---|---|---|---|---:|---:|
| APP04-storico | 101 | PASSA | AB_0 | 6464.4 | 0 |
| APP04-storico | 202 | PASSA | AB_0 | 6585.6 | 0 |
| APP04-storico | 303 | PASSA | AB_0 | 7542.1 | 0 |

## Violazioni

| Profilo | Seme | Giorno | Pasto | Criterio | Valore | Limite | Dettaglio |
|---|---|---|---|---|---|---|---|

## Misure senza bocciatura

- APP04-storico/101: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- APP04-storico/202: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.
- APP04-storico/303: ingredienti non classificati N/V, non graditi 0, generici N/V, giorni sotto fibra N/V. Attrezzi verificati dalla fotografia.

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
