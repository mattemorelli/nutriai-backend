# Diagnostica elastica A–B

**Arresto alla verifica preliminare.** Nei nove proto originali, alcune famiglie richieste come elastiche includono limiti uguali a zero. Lo scarto assoluto esiste, ma la sua percentuale rispetto al limite non ha un valore finito. Il secondo obiettivo lessicografico richiesto resta quindi indefinito. Ho applicato la regola di arresto prima della costruzione elastica e prima di avviare CP-SAT.

Perimetro `0100b69`, fotografia 2H, seme 101. Ho inventariato otto modelli D e il modello C di BR-E06. Il proto tracciato è stato confrontato con quello costruito senza tracciamento per BR-A09/D e BR-E06/C. I proto coincidono. Gli esiti precedenti `UNKNOWN` rimangono inconclusivi.

## Famiglie del gradino D

Le fonti seguenti sono in `generatore-py/quadrio_gen/`. I nomi sono ricavati dalle righe del proto. Quote proteiche e micronutrienti raggruppano le rispettive regole elementari.

| Famiglia | Vincolo nel modello effettivo | File e riga |
| --- | --- | --- |
| amido_unico | Modello degli amidi nel pasto. In D la concessione ammette l’abbinamento condizionale col pane e resta attivo il divieto su determinati amidacei a cena. | vincoli_settimana.py:44, vincoli_settimana.py:53, vincoli_settimana.py:54 |
| attrezzi | Le ricette incompatibili con gli attrezzi dichiarati sono bloccate. Scelta dell’utente da mantenere rigida. | ab.py:239 |
| calorie | Minimo e massimo giornaliero a ±10%, con il margine del modello. | modello.py:230, modello.py:231 |
| calorie_media | Minimo e massimo calorico della settimana. Con la concessione attiva in D e C, la media è a ±5%. | modello.py:249, modello.py:250 |
| carni_trasformate | Al massimo un pasto alla settimana con carni trasformate. | ab.py:251 |
| fibra | Minimo di fibra quotidiana, 25 g più margine. | ab.py:254 |
| frutta_verdura | Minimo quotidiano di frutta e verdura, 400 g più margine. | ab.py:255 |
| ingrediente_giornaliero | Massimo di portate per ingrediente e giorno. In D e C il massimo attivo è tre, al netto delle eccezioni del modello. | vincoli_settimana.py:65 |
| micronutrienti | Minimi settimanali del calcio, del ferro e dello zinco. Il catalogo 2H marca i folati come soltanto misurati con avviso. | ab.py:265 |
| modelli | Strutture di pranzo e cena e loro composizione. Massimo di tre pasti completi in D e C. Comprende righe di propagazione con porzioni, quote e ripetizioni. | modello.py:59, modello.py:109, modello.py:155, modello.py:186, modello.py:187, modello.py:188, modello.py:189, modello.py:203, modello.py:204, modello.py:207, modello.py:208, modello.py:209, modello.py:210, vincoli_settimana.py:85, vincoli_settimana.py:95, vincoli_settimana.py:104, vincoli_settimana.py:110 |
| olio | Massimo di 15 g per pasto e 37 g al giorno. | ab.py:199, modello.py:212, modello.py:235 |
| olio_minimo | Minimo d’olio della ricetta selezionata, limitato all’olio proporzionale. Il minimo attivo è 3 g in D e C. Include l’inviluppo ridondante. | olio_minimo.py:10, olio_minimo.py:14 |
| pane | Tetto giornaliero del pane. In D è 300 g a 3.300–3.999 kcal e 340 g da 4.000 kcal. Il tetto per singola porzione è nella famiglia porzioni. | modello.py:237 |
| porzioni | Fattore di scala, tetti degli ingredienti e peso effettivo della portata. Il dominio della quantità riprende il tetto applicabile. Il rapporto fra olio e quantità è codificato anche nella definizione della voce. | modello.py:96, modello.py:97, modello.py:109, modello.py:113, modello.py:128, modello.py:135, modello.py:143, modello.py:144 |
| proteine_minime | Minimo proteico giornaliero, calcolato con il profilo effettivo e il relativo margine. | modello.py:233 |
| quote | Minimi e massimi settimanali di carne rossa, carne bianca, pesce, uova, formaggi e minimo dei legumi. Il minimo è quello già applicato dal gradino, con la concessione prevista e le esenzioni del profilo. | vincoli_settimana.py:76, vincoli_settimana.py:77, vincoli_settimana.py:110 |
| ripetizioni | Massimi per ricetta principale o spuntino e conteggio degli avanzi di principali. Include le conseguenze di propagazione comuni alle quote e ai modelli. | vincoli_settimana.py:63, vincoli_settimana.py:64, vincoli_settimana.py:95, vincoli_settimana.py:104, vincoli_settimana.py:110 |
| sale | Massimo giornaliero e settimanale equivalente a 5 g al giorno, con margine. | modello.py:232, modello.py:243 |
| saturi | Limite del 10% dell’energia su giornata e settimana, con margine. | modello.py:234, modello.py:244 |
| scelte_utente | Numero di spuntini richiesto, inclusa la correzione prevista dal profilo ad alta energia. Le esclusioni alimentari agiscono anche come filtro prima di costruire il proto. Scelta da mantenere rigida. | ab.py:261 |
| sicurezza_lino | Massimo quotidiano di 15 g di semi di lino. | sicurezza_alimenti_ab.py:31 |
| spuntini | Al massimo una portata per casella e minimo di due spuntini al giorno da 3.300 kcal. Le caselle disponibili sono due oppure tre, secondo soglia e profilo. | ab.py:259, modello.py:180 |
| tecnica_feriali | Blocco delle preparazioni con tecnica diversa da semplice nei feriali. | ab.py:238 |
| tempo | Minuti di preparazione per pasto e per la colazione. Il limite di durata incide anche sul filtro dei candidati prima del proto. | ab.py:198, ab.py:248, modello.py:211 |
| varieta_giornaliera | Massimo giornaliero di una occorrenza per ricetta, con le esclusioni previste. | varieta.py:14 |
| varieta_settimanale | Massimo settimanale di tre occorrenze per ricetta in D e C. Include il limite sulle combinazioni di colazione. | varieta.py:13, varieta_colazioni.py:32 |
| zuccheri_liberi | Massimo quotidiano al 10% dell’energia con margine e blocco degli ingredienti senza dato necessario sugli zuccheri liberi. | ab.py:240, ab.py:256 |

I filtri che operano prima del proto comprendono esclusioni, allergie, intolleranze, dieta e mercato italiano (`catalogo.py:65–82`), voto salute e piatti occasionali (`ab.py:135–144`), assenza di pane a colazione (`ab.py:178–181`, `modello.py:167`), trasportabilità nei pranzi fuori e filtro iniziale sui minuti (`modello.py:168–169`). Gli eventuali piatti bloccati dall’utente hanno righe in `blocchi_ab.py:98`, `:122`, `:126`, `:141`, `:147`. Nei nove modelli esaminati la famiglia avanzi nei giorni senza cucina compare in BR-E06/C (`modello.py:218–221`).

Il proto contiene anche definizioni e legami tecnici, tra cui quantità proporzionale d’olio, variabili logiche di scelta, codici per i confronti fra colazioni, indicatori delle frequenze e variabili di preferenza. Sono distinti dalle famiglie di regole. Fonti tracciate per queste definizioni ab.py:184, ab.py:196, ab.py:270, ab.py:274, ab.py:278, modello.py:112, modello.py:126, modello.py:239, obiettivo.py:11, obiettivo.py:24, obiettivo.py:33, olio_minimo.py:9, varieta_colazioni.py:15, varieta_colazioni.py:23, varieta_colazioni.py:24, vincoli_settimana.py:29, vincoli_settimana.py:60, vincoli_settimana.py:61.

## Punto di arresto

Per BR-A09/D, la riga 42.280 del proto (indice da zero) impone `s_1_cena_09624782-535f-445a-836c-a34338a2b427 = 0`, per **Pasta integrale semplice**, contorno, cena del giorno 1. Selezionarla richiederebbe uno scarto assoluto di **1 portata**. La richiesta di normalizzare rispetto al limite produce `100 × 1 / 0`. La riga proviene da `vincoli_settimana.py:44` nella famiglia `amido_unico` e non rappresenta un’esclusione del profilo.

Nel gradino D sono presenti 56 uguaglianze booleane a zero di questa famiglia per ciascuno degli otto casi. Nei nove modelli si trovano uguaglianze analoghe per `tecnica_feriali` e per la disponibilità del dato nella famiglia `zuccheri_liberi` (`ab.py:238`, `ab.py:240`). In BR-E06/C sono state rilevate anche cinque uguaglianze booleane a zero nella famiglia `modelli` (`modello.py:187`). Il CSV conserva conteggi ed esempi per caso. Sono limiti del modello originale osservati nell’inventario, non violazioni di una soluzione.

## Esiti della misura richiesta

| Caso | Gradino | Tempo prima soluzione elastica | Famiglie violate | Scarto per famiglia | Rilancio con hint (stato, s) | Giudice |
| --- | --- | --- | --- | --- | --- | --- |
| BR-A09/101 | D | Non eseguita | — | — | Non eseguito | Non applicabile |
| BR-A11/101 | D | Non eseguita | — | — | Non eseguito | Non applicabile |
| BR-A13/101 | D | Non eseguita | — | — | Non eseguito | Non applicabile |
| BR-A17/101 | D | Non eseguita | — | — | Non eseguito | Non applicabile |
| BR-A19/101 | D | Non eseguita | — | — | Non eseguito | Non applicabile |
| BR-C17/101 | D | Non eseguita | — | — | Non eseguito | Non applicabile |
| E05/101 | D | Non eseguita | — | — | Non eseguito | Non applicabile |
| E06/101 | D | Non eseguita | — | — | Non eseguito | Non applicabile |
| BR-E06/101 | C | Non eseguita | — | — | Non eseguito | Non applicabile |

**Sintesi** · 0 casi con piano dimostrato, 0 casi con una regola bloccante dimostrata, 9 casi non classificati.
