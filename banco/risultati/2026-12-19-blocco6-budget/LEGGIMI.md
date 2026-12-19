# Blocco 6 · budget settimanale

Fotografia `banco/catalogo/2026-12-18-lancio-italia.json` con SHA-256 `12ba6f8c86ed3cbcb75154552eecd922e23ee50200ca83345f8d4ef31bcf8783`. Ramo `quadrio/generatore-lancio`, HEAD di riferimento `d756723`, lavoro locale. Nessuna scrittura su Supabase.

## Listino

La copertura parte da **174/232** e arriva a **227/232**. Delle otto righe stimate in comune con la fotografia di lancio, sette hanno un prezzo osservato per il prodotto e una resta scoperta. Le rilevazioni grezze dei tre aceti e del vino bianco riportano il prezzo al litro. Sono state corrette le etichette delle unità e applicate le densità convenzionali richieste. Il carciofo è stato riprezzato dai cuori freschi in euro/kg. Rimangono cinque alimenti senza prezzo verificabile, con **un piatto su 390** coinvolto dalla mancanza di listino. Fonte, data, unità e ragioni per ogni alimento sono in [generatore-py/dati/budget](../../../generatore-py/dati/budget/FONTI.md).

Il costo considera le quantità effettive di un solo commensale. Le righe di listino preesistenti usano la normalizzazione italiana già applicata nel ramo prezzi. Le nuove osservazioni usano il prezzo al dettaglio esposto dal rivenditore. Per l'isolato di proteine del siero, usato da 17 piani di partenza come componente della colazione, il prezzo di negozio verificato è 58,88 €/kg (nel listino 53,68 €/kg dopo la normalizzazione) da Decathlon Italia. Alcuni piani di partenza ne usano oltre un chilogrammo a settimana. P06 raggiunge 1.440,75 g, pari a circa 77,33 € di isolato (prezzo di listino 0,05367501 €/g = 53,68 €/kg dopo la normalizzazione ×0,9116 del prezzo di negozio 58,88 €/kg; la prima versione del testo diceva 84,83 € senza normalizzare). Questo comportamento preesistente spinge verso l'alto il percentile 90.

## Misura e fasce

Settimana dal 14 dicembre 2026, 36 profili, seme 101, scelta `tutti`. La misura senza tetto ha prodotto **36 piani**. Quattro contengono lenticchie rosse cotte prive di prezzo e restano fuori dai percentili. I 32 costi completi e i costi parziali sono riportati profilo per profilo in [misura-senza-budget.txt](misura-senza-budget.txt). La durata media della misura è 27,081 s a parete, il massimo 57,307 s.

| Percentile | Costo misurato | Tetto proposto per sette giorni |
|---:|---:|---:|
| 0 | 52,84228 € | |
| 10 | 57,34517 € | Bassa 57,35 € |
| 50 | 72,93822 € | Media 72,94 € |
| 90 | 139,86539 € | Alta 139,87 € |
| 100 | 163,36271 € | |

Percentili con interpolazione lineare e tetto arrotondato al centesimo superiore. La verifica riutilizza le fasce di `dati/budget/fasce.json`. Il tetto si scala con la quota calorica scelta. La ricerca usa solo AB_0, aggiunge il vincolo intero di costo al modello ordinario e conserva l'obiettivo di preferenza. La minimizzazione del costo interviene dopo una ricerca con tetto senza piano. Il contratto distingue l'impossibilità dovuta al tetto dall'impossibilità di AB_0 anche senza budget.

## Diagnosi prima dell'integrazione

Il primo banco ha prodotto **46 piani su 108**, 0 violazioni di salute e 0 `BUDGET_TROPPO_BASSO`. Il riepilogo contava 59 inconclusi con stato `UNKNOWN` o `INTERROTTO`. Altri tre esiti, tutti per P31, avevano il codice `ricerca_non_conclusa` e lo stato `INFEASIBLE`. I piani erano 10, 15 e 21 rispettivamente nelle fasce bassa, media e alta. P21, pur avendo usato concessioni nella misura senza tetto, ha trovato un piano AB_0 nelle fasce media e alta. Una soluzione con concessioni nella misura di partenza non dimostra l'impossibilità di AB_0.

Il vecchio ramo lanciava direttamente CP-SAT con 10 worker, l'obiettivo morbido attivo e zero hint. In caso di insuccesso ripartiva da zero con la minimizzazione del costo. Le misure seguenti confrontano il banco iniziale con due solve strumentati sul modello della fascia alta.

| Profilo | Senza budget, AB_0 | Banco iniziale, fascia alta | Prima ricerca con tetto | Minimizzazione senza tetto |
|---|---|---|---|---|
| P02 | 11,643 s, 64,86 € | 57,535 s, `INTERROTTO`. In bassa aveva un piano da 56,29 € in 30,940 s | `FEASIBLE` in 52,669 s su un limite CP-SAT di 27,900 s, 73,99 € | |
| P05 | 31,142 s, 91,64 € | 57,376 s, `UNKNOWN` | `UNKNOWN` in 27,972 s | `UNKNOWN` in 26,942 s |
| P06 | 7,568 s, 147,87 € parziali, lenticchie rosse cotte senza prezzo | 57,368 s, `UNKNOWN` | `UNKNOWN` in 27,983 s | `UNKNOWN` in 26,734 s |

Per P02 e P05 esistevano già testimoni con listino completo sotto 139,87 €. Il problema osservato era di ricerca. In P02 il limite interno di CP-SAT è stato superato di 24,769 s nella replica, pur restando sotto il tetto totale. Per P06 il piano iniziale da solo non prova che la fascia alta sia fattibile. La doppia scadenza senza candidati mostra il costo della ricerca senza suggerimenti e lascia aperta la fattibilità. L'obiettivo morbido era presente anche nella prima ricerca del vecchio ramo. Queste misure non isolano il suo effetto da quello di hint, modalità di ricerca e costo esatto.

## Prova dopo l'integrazione

La scadenza del coordinatore resta a 57,5 s dall'avvio. Il gradino riserva fino a 20 s alla controprova se la ricerca con tetto non restituisce un piano verificato. Quando ci sono esclusioni per prezzi mancanti, fino a 5 s del residuo possono servire alla verifica separata del modello AB_0 senza tetto né esclusioni di listino.

Il banco `--prova` ha completato le 108 corse con seme 101, scelta `tutti` e le fasce già salvate. I piani sono saliti da **46 a 70**, la media a parete è scesa da 48,540 s a 31,076 s. I dettagli profilo per profilo sono nel [riepilogo del banco](riepilogo-prova.txt).

| Fascia | Piani prima → dopo | Inconclusi | AB_0 impossibile senza budget | Budget troppo basso | Minimi dimostrati | Media | Massimo | Violazioni salute |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bassa 57,35 € | 10 → 19 | 16 | 1 | 0 | 0 | 35,578 s | 56,538 s | 0 |
| Media 72,94 € | 15 → 23 | 12 | 1 | 0 | 0 | 31,483 s | 56,536 s | 0 |
| Alta 139,87 € | 21 → 28 | 7 | 1 | 0 | 0 | 26,167 s | 56,520 s | 0 |
| Tutte | 46 → 70 | 35 | 3 | 0 | 0 | 31,076 s | 56,538 s | 0 |

Il banco ha chiuso con zero errori. In fascia alta sono stati recuperati P02, P03, P05, P11, P13, P25 e P33. P06 è l'unico dei profili già risolti in AB_0 nella misura senza budget ancora senza piano in alta. P07, P09, P15, P20, P34 e P35 sono rimasti inconclusi anche in alta. Per P31 l'impossibilità di AB_0 è dimostrata in tutte e tre le fasce. P21 ha un piano AB_0 in alta da 96,23 €, trovato dalla minimizzazione. Rispetto al primo banco, P21 in media e P36 in bassa hanno perso il piano.

Nei 35 esiti inconclusi, 752 dei 786 tentativi ordinari (95,7%) hanno saltato la ricerca integrale per mancanza di un punto iniziale utilizzabile. La minimizzazione è terminata senza costo verificato in 31 casi. Negli altri quattro ha trovato un piano sopra il tetto, con una stima del minimo ancora compatibile con il tetto e nessuna prova di impossibilità nella ricerca con tetto. Le 26 verifiche separate del modello AB_0 privo di esclusioni di listino, eseguite nel tempo residuo di queste 35 corse, sono rimaste `UNKNOWN`.

In fascia alta P02 ha trovato un piano da 63,38 € in 14,199 s e P05 uno da 88,92 € in 30,406 s. P06 è rimasto inconcluso in 56,464 s. Su 15 tentativi, 14 hanno saltato la ricerca integrale per mancanza di un punto iniziale completo e compatibile con i vincoli. L'ultimo tentativo integrale e la minimizzazione senza tetto, durata 13,016 s, sono terminati con `UNKNOWN`. Anche la prova AB_0 senza esclusioni di listino è rimasta inconclusa. Il piano ordinario di P06 richiedeva un cambio del menu o delle porzioni per entrare nella fascia alta con prezzi completi.

Per P31 in fascia bassa, 48 tentativi su 49 sono stati saltati. La prova finale senza tetto è stata risolta in 0,448 s su 34,289 s a parete. Il banco iniziale aveva già uno stato `INFEASIBLE` per P31 in 2,449 s ma lo presentava come `ricerca_non_conclusa`. La pipeline ordinaria ora attribuisce la prova alle regole di AB_0, con maggiore latenza su questo caso.

## Comandi

Dalla radice del backend, con una cartella temporanea fuori dal repository per i JSON pesanti.

```sh
prove=$(mktemp -d /tmp/claude-501/budget.XXXXXX)
caffeinate -dimsu node banco/esegui-budget.js --prova "$prove"
```

Dalla directory `generatore-py`, Q8 ha dato 5 fallimenti e 6 successi sul
ramo budget precedente all'integrazione, poi 11 successi dopo la modifica.
Il caso con piano controlla il passaggio per entrambe le fasi, l'obiettivo
e il tetto. I casi senza piano distinguono minimo ottimo, minimo solo trovato
e impossibilità di AB_0 anche senza esclusioni di listino.

Il numero «44 successi» della prima versione di questo testo non è verificato per la selezione Python: i 44 sono i test Node. Il pytest completo ha dato 396 passati (vedi regressione.txt). I tre test HTTP locali sono passati, compreso il nuovo codice
restituito con 422.

```sh
caffeinate -dimsu .venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_budget.py
caffeinate -dimsu .venv/bin/python -B -m pytest -p no:cacheprovider -v --tb=short
```

Per Node, dalla radice.

```sh
gzip -dc banco/risultati/2026-11-03-2204/risultati.json.gz > "$prove/risultati-metadati.json"
QUADRIO_RISULTATI="$prove/risultati-metadati.json" caffeinate -dimsu node --test --test-concurrency=1 --test-reporter=tap banco/test/*.test.js banco/test/*.test.cjs generatore-py/tests/*.test.cjs test/*.test.js
```
