# Correzioni al blocco A-B

Decisione di Matteo in chat, 4 novembre 2026. Integra il brief blocco-AB.md, che resta immutato.

1. Limiti OMS GIORNALIERI, Livello 2, fonte OMS "Healthy diet" (aggiornata il 26 gennaio 2026):
   - sale: meno di 5 g OGNI giorno. Sostituisce media 5 g / tetto 6 g;
   - saturi: non oltre il 10% dell'energia OGNI giorno. Sostituisce media 10% / tetto 12%;
   - zuccheri liberi: meno del 10% dell'energia OGNI giorno; sotto il 5% resta una preferenza.
   Per coerenza, anche fibra (almeno 25 g, EFSA) e frutta e verdura (almeno 400 g, OMS) valgono ogni giorno, perché le fonti le danno al giorno.

2. Vincoli interni, Livello 3 SENZA allentamento, con i valori invariati e la fonte "decisione di progetto" (con la data originale quando esiste):
   - calorie giornaliere ±10%;
   - olio 15 g a pasto e 37 g al giorno;
   - health_score ≥ 6;
   - piatti occasionali fuori dalla rotazione.
   Restano obbligatori come oggi: cambia solo l'etichetta, non il comportamento.

3. Regola generale per tutte le altre soglie del brief, così non serve fermarsi:
   - se una soglia di Livello 2 ha una fonte ufficiale con un valore diverso dal brief, adotta il valore della fonte e registra la differenza nel resoconto;
   - se una soglia non ha una fonte ufficiale, diventa Livello 3 "decisione di progetto", con il valore del brief;
   - FERMATI solo se adottare il valore della fonte rende impossibili più di 3 profili del banco, oppure per gli altri stop già previsti nel brief.

Tutto il resto del brief blocco-AB.md resta valido. Alla fine scrivi "FINE BLOCCO A-B" e FERMATI.


## Decisioni modalità notte — Matteo, chat del 5 novembre 2026

La PARTE 0 non si rifà. Si riprende dalla PARTE 1.1.

- Copertura: almeno 95% dei grammi delle ricette base dei 487 piatti italiani per calcio, ferro, zinco e folati. Valore necessario anche per tutti gli alimenti dei gruppi carne, pesce, crostacei/molluschi, legumi, latte/derivati/alternative vegetali, cereali/pane/sostituti, verdure a foglia e per ciascun alimento che pesa almeno 1% dei grammi totali. La copertura per numero è solo riportata.
- Stime consentite nella stessa categoria e nello stesso stato, stessa specie o famiglia commerciale. Origine, codice, fonte, motivazione e flag per campo obbligatori. Prodotti composti: scheda generica vicina o media dichiarata dei componenti principali. Nessun confronto basato sulla vicinanza numerica.
- CREA senza nutriente: usare USDA dello stesso alimento, verificato se coincidente, stimato se simile. Bevande e yogurt vegetali non arricchiti; avviso vegani: «scegli bevande arricchite in calcio».
- NULL: mai inventare; sommare solo i valori noti come minimo prudente, riportando la percentuale di grammi non verificabile.
- Estremo del blocco: 5000 kcal. Il fabbisogno API/UI da allenamenti non realistici/duplicati resta un bug nel DA-FARE.
- Copertura insufficiente: solo quel nutriente diventa misurato con avviso. Più di tre profili impossibili per un micronutriente, secondo spiegazione minima: quel nutriente passa a preferenza forte con avviso; riprovare.
- Divergenza da fonte ufficiale: adottare la fonte. Contraddizione: scelta più protettiva per salute e sicurezza; nessun indebolimento del Livello 1. Ogni decisione in resoconti/decisioni-notte.md. Nessuna domanda a Matteo durante la notte.
- Vincolo più recente e prevalente: DA ORA NESSUNA SCRITTURA NEL DATABASE. Vietate modifiche a server.js, genera.js e app. Anche la PARTE 1 e la 2G si realizzano offline, con copia di sicurezza e verifica indipendente; nessuna transazione DB.
- Continuazione dopo A-B: lotti da20 di nuovi piatti/correzioni su file, fotografia offline 2026-11-06-2H, banco, funzioni Python (blocchi, sostituzioni, storico, riuso, target aggiornato), solidità su1000 profili e copertura coppie. Le fasi non completate vanno dichiarate senza simulare esiti.
- Commit per parte/lotto/fase, ricette-cook esclusi. Se il tempo/utilizzo termina, commit pulito e punto esatto di ripresa in resoconti/notte.md. Caffeinate avviato all'inizio e chiuso al termine. Chiusura: FINE NOTTE.
