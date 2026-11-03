# Chiarimenti approvati da Matteo al blocco 2

Queste decisioni della chat integrano il brief originale, che resta invariato.

## Olio

- Eccezione soltanto per l’olio. Un fattore unico per ogni piatto: tutti gli altri ingredienti sono grammi ricetta × fattore, esattamente proporzionali.
- Ogni olio è fra 0 e grammi olio ricetta × fattore: può solo scendere.
- porzione_g è la somma dei grammi reali, olio ridotto compreso. Nutrienti sui grammi reali.
- Banco invariato. Aggiungere a DA-FARE: "formato v2: documentare l'olio adattabile (decisione del 30 ottobre 2026)".
- Resoconto: numero di portate con olio ridotto, riduzione media e massima.

## P28/P35

Pranzi feriali portati da casa: restano nel piano e contano nell’intero fabbisogno calorico. Solo trasportabile=true. Modelli, tetti e tempi del pranzo feriale invariati. Weekend normale a casa.

## P29

Nei giorni senza cucina (mar/gio/sab/dom), ciascun piatto è pronto o è lo stesso dish_id preparato in un giorno di cucina precedente della stessa settimana, con avanzo=true. Distanza massima 2 giorni, incluso venerdì→domenica. prep_min invariato. Gli avanzi non contano come ripetizioni. Eventuali impossibilità rientrano in G6, senza deroghe.

## Prestazioni e suggerimento

Dopo la misura da 20,015 s, Matteo ha approvato: "Continua a ottimizzare il modello unico entro 10 s, anche con un suggerimento iniziale deterministico, senza fissare variabili o ridurre i candidati."
