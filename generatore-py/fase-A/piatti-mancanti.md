# Piatti mancanti — misura preliminare riproducibile

Fotografia2G `a1d9f45b15afe4bb6f344449b5e34f52ef98ac1b80c84659ef0e0ddc1676649e`. Censite esattamente 65,536 combinazioni dieta × sottoinsieme dei6allergeni × sottoinsieme degli8attrezzi. Ogni minuto intero API10–180 è contato per intervalli equivalenti: 11,206,656 casi con il tempo. Le coppie e le terne di questi quattro domini sono quindi incluse nel prodotto completo.

Risultati compressi in copertura-filtri-AB.json.gz: 2016 famiglie con gli stessi candidati. Ogni caso rimanda alla propria famiglia;ogni famiglia conserva tutti i dish_id,i componenti e i conteggi per intervallo. Ricette censite dopo filtri comuni non allentabili: 448.

Le allergie restano assolute. Non si contano piatti sotto6,occasionali,con attrezzi sconosciuti,con zuccheri liberi ignoti o già incompatibili col fattore minimo delle porzioni. Nei conteggi feriali entrano solo tecniche semplici. I minuti sono prep_min interi dichiarati;non sommano ancora un intero pasto.

| Obiettivo | Numero richiesto | Disponibili nel caso più stretto | Mancanti | Dieta | Allergie | Attrezzi | Cena min |
| --- | ---: | ---: | ---: | --- | --- | --- | --- |
| principali | 28 | 22 | 6 | vegetariano | glutine, uova, soia | nessun opzionale | [10, 10] |
| principali_cena | 28 | 2 | 26 | vegetariano | nessuna | nessun opzionale | [10, 10] |
| freddo_veloce | 10 | 0 | 10 | vegetariano | nessuna | nessun opzionale | [10, 10] |
| trasportabili | 10 | almeno10 | 0 | tutti | tutte | tutti | tutti |
| verdure | 14 | almeno14 | 0 | tutti | tutte | tutti | tutti |
| amidi | 6 | almeno6 | 0 | tutti | tutte | tutti | tutti |
| colazioni | 8 | 6 | 2 | onnivoro | glutine, lattosio, frutta_guscio, soia | nessun opzionale | [10, 10] |
| spuntini | 8 | almeno8 | 0 | tutti | tutte | tutti | tutti |

## Limite della misura

Questa è la base dellaPARTE4,non il suo completamento. Mancano le coppie con tutte le altre variabili della0.2,le categorie e gli alimenti esclusi tramiteAPI,le intolleranze distinte,le quote coperibili due volte,i calendari di cucina e avanzi,e la verifica AR su settimane reali. Il conteggio di candidati per slot non dimostra una settimana fattibile. Nessuna combinazione è dichiarata impossibile per natura da questo censimento.

Il numero minimo esatto dei piatti nuovi non è ancora calcolato. Le carenze per tipo non vanno sommate:una nuova ricetta può coprire più filtri,freddo,trasportabilità e tempo insieme;un nuovo componente può generare molte colazioni. Serve il modello di copertura e poi la prova con catalogo fittizio prima di dichiarareK6vero.

Audit iniziale: 434piatti distinti con almeno un difetto certo;nessuno ancora corretto. Le segnalazioni semantiche non sono tutte difetti confermati.

Riproduzione: `.venv/bin/python -B strumenti/misura-copertura-AB.py --fotografia ../banco/catalogo/2026-11-05-2G-revisione-sale.json`. Nessuna connessione al database.
