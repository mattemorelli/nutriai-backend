# Piatti mancanti — misura preliminare riproducibile

Fotografia offline `03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6`. Censite esattamente 65,536 combinazioni dieta × sottoinsieme dei6allergeni × sottoinsieme degli8attrezzi. Ogni minuto intero API10–180 è contato per intervalli equivalenti: 11,206,656 casi con il tempo. Le coppie e le terne di questi quattro domini sono quindi incluse nel prodotto completo.

Risultati compressi in copertura-filtri-AB.json.gz: 2016 famiglie con gli stessi candidati. Ogni caso rimanda alla propria famiglia;ogni famiglia conserva tutti i dish_id,i componenti e i conteggi per intervallo. Ricette censite dopo filtri comuni non allentabili: 476.

Le allergie restano assolute. Non si contano piatti sotto6,occasionali,con attrezzi sconosciuti,con zuccheri liberi ignoti o già incompatibili col fattore minimo delle porzioni. Nei conteggi feriali entrano solo tecniche semplici. I minuti sono prep_min interi dichiarati;non sommano ancora un intero pasto.

| Obiettivo | Numero richiesto | Disponibili nel caso più stretto | Mancanti | Dieta | Allergie | Attrezzi | Cena min |
| --- | ---: | ---: | ---: | --- | --- | --- | --- |
| principali | 28 | almeno28 | 0 | tutti | tutte | tutti | tutti |
| principali_cena | 28 | almeno28 | 0 | tutti | tutte | tutti | tutti |
| freddo_veloce | 10 | almeno10 | 0 | tutti | tutte | tutti | tutti |
| trasportabili | 10 | almeno10 | 0 | tutti | tutte | tutti | tutti |
| verdure | 14 | almeno14 | 0 | tutti | tutte | tutti | tutti |
| amidi | 6 | almeno6 | 0 | tutti | tutte | tutti | tutti |
| colazioni | 8 | almeno8 | 0 | tutti | tutte | tutti | tutti |
| spuntini | 8 | almeno8 | 0 | tutti | tutte | tutti | tutti |

## Limite della misura

Questa è la base dellaPARTE4,non il suo completamento. Mancano le coppie con tutte le altre variabili della0.2,le categorie e gli alimenti esclusi tramiteAPI,le intolleranze distinte,le quote coperibili due volte,i calendari di cucina e avanzi,e la verifica AR su settimane reali. Il conteggio di candidati per slot non dimostra una settimana fattibile. Nessuna combinazione è dichiarata impossibile per natura da questo censimento.

Il numero minimo esatto dei piatti nuovi non è ancora calcolato. Le carenze per tipo non vanno sommate:una nuova ricetta può coprire più filtri,freddo,trasportabilità e tempo insieme;un nuovo componente può generare molte colazioni. Serve il modello di copertura e poi la prova con catalogo fittizio prima di dichiarareK6vero.

Audit iniziale: 434piatti distinti con almeno un difetto certo;nessuno ancora corretto. Le segnalazioni semantiche non sono tutte difetti confermati.

Riproduzione: `.venv/bin/python -B strumenti/misura-copertura-AB.py --fotografia ../banco/catalogo/2026-11-06-2H.json`. Nessuna connessione al database.

## Minimo condizionato dei conteggi finiti

Mantenendo invariati gli alimenti, i componenti della colazione e tutte le ricette esistenti, servono esattamente **28 aggiunte** per questi soli conteggi. Il caso vegetariano senza allergie, senza attrezzi opzionali e con cena entro10min richiede26nuovi principali: ne dispone di2contro28richiesti. Un altro caso dispone di6colazioni contro8richieste e ne richiede2nuove. I due insiemi sono disgiunti per meal_slot: almeno26+2=28. I28piatti dei lotti validati raggiungono tutti gli obiettivi in ogni famiglia e intervallo: il limite superiore coincide.

La prova riproducibile è in minimo-condizionato-filtri.json e strumenti/certificato-minimo-filtri.py. Non è il minimo globale del brief: cambiare componenti, aggiungere alimenti o correggere ricette esistenti può cambiare il problema; calendari, quote, AR e le altre variabili restano da verificare. K6 rimane falso.
