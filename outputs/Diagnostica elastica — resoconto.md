# Diagnostica elastica A–B

**Verifica aritmetica superata. Serie con sorveglianza esterna completata.** Il margine del sale giornaliero è esattamente 0,001 g con `m = 0,000200` e un tetto A–B di 5 g.

Nove corse, tutte `INTERROTTO_ESTERNO`, cinque con arresto rigido e quattro con arresto morbido. Sono stati salvati e recuperati 42 candidati in quattro casi. Cinque casi sono terminati con zero candidati. Nessun candidato recuperato è a zero scarti. Non sono scattati rilanci con hint né giudizi sul piano finito. Tutti i casi restano indecisi. Generazioni in serie, alla corrente, con coperchio aperto e carico a un minuto inferiore a 4 ad ogni avvio.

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
| sale | Massimo giornaliero di 5 g nel contesto A–B e massimo settimanale di 35 g, entrambi con margine. | ab.py:86, modello.py:232, modello.py:243 |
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

## Formule proporzionali prima delle corse

Il fabbisogno più basso fra i nove è quello di BR-E06/C, 2.801 kcal/giorno. Come riferimento prudente per calcolare `m` ho usato il minimo energetico ammesso per un piano conforme, pari a 2.520,90 kcal nel giorno (−10%) e 18.626,65 kcal nella settimana (−5% sulla media giornaliera, concessione `calorie_media`). Ho arrotondato `m` per eccesso a multipli di 0,000001. Nelle formule `E_g` e `E_s` restano le kcal effettive del giorno e della settimana. `Z_g` sono i grammi di zuccheri liberi del giorno e `T_g` e `T_s` i grammi di saturi del giorno e della settimana.

| Vincolo e riga | Riga vecchia, in unità fisiche | `m` e limite da cui deriva | Riga nuova equivalente per CP-SAT, con le grandezze già scalate | Verifica al minimo di BR-E06/C |
| --- | --- | ---: | --- | --- |
| Zuccheri liberi giornalieri, `ab.py:256` | `4 × Z_g ≤ 0,10 × E_g − 0,005 kcal` | 0,000002 su 2.520,90 kcal (soglia del 10% in `ab.py:256`, minimo energetico in `modello.py:230`) | `2_000_000 × Z_g ≤ 49_999 × E_g` | 0,0050418 kcal ≥ 0,005 kcal |
| Saturi giornalieri, `modello.py:234` | `9 × T_g ≤ 0,10 × E_g − 0,02 kcal` | 0,000008 su 2.520,90 kcal (`SATURI_GIORNO` in `ab.py:86`, minimo energetico in `modello.py:230`) | `1_125_000 × T_g ≤ 12_499 × E_g` | 0,0201672 kcal ≥ 0,02 kcal |
| Saturi settimanali, `modello.py:244` | `9 × T_s ≤ 0,10 × E_s − 0,14 kcal` | 0,000008 su 18.626,65 kcal (`SATURI_MEDIA` in `ab.py:86`, −5% in `ab.py:88` e minimo in `modello.py:249`) | `1_125_000 × T_s ≤ 12_499 × E_s` | 0,1490132 kcal ≥ 0,14 kcal |

Ho verificato le disuguaglianze con frazioni esatte. Sottrarre un'unità di arrotondamento da ciascun `m` farebbe scendere il margine nuovo sotto quello vecchio. Le righe omogenee valgono a energia zero e il loro lato destro è non negativo per ogni energia non negativa. Per il calcolo percentuale il denominatore resta `E_g` o `E_s` effettiva. I riferimenti energetici di BR-E06 servono solo a calibrare `m`. Il controllo esatto e il giudice conservano le formule di produzione (`formato.py:63–71`, `banco/criteri-ab.js:195–196`).

## Limiti a zero

| Famiglia | File e riga | Tipo | Unità | Limite | Denominatore |
| --- | --- | --- | --- | --- | --- |
| Amido unico, divieto di selezione | `vincoli_settimana.py:44` | b, regola | portata | 0 | 1 |
| Tecnica nei giorni feriali | `ab.py:238` | b, regola | portata | 0 | 1 |
| Disponibilità del dato sugli zuccheri liberi | `ab.py:240` | b, regola | portata | 0 | 1 |
| Modello del pasto, divieto di selezione in BR-E06/C | `modello.py:187` | b, regola | portata | 0 | 1 |
| Attrezzi e scelte del profilo | `ab.py:239`, `ab.py:261`, `catalogo.py:65–82` | a, scelta dell’utente | portata, spuntino o filtro | 0 per i divieti | Fuori dal calcolo |

Ad esempio, scegliere la Pasta integrale semplice come contorno a cena nel giorno 1 di BR-A09/D vale una portata oltre il limite zero (`vincoli_settimana.py:44`), pari al 100% di scarto. L’inventario precedente nel CSV conserva esempi e conteggi per caso.

## Margini dei vincoli in grammi

Per ogni riga, `L` è la soglia della somma prima del margine. I minimi usano `L + m × L` e i massimi `L − m × L`. Il coefficiente è arrotondato per eccesso al milionesimo. Per il peso della portata il riferimento è il limite corrispondente alla riga stessa. Nei nove modelli, minimo e tetto di peso sono rappresentati esattamente nel proto, perciò non c'è margine da convertire.

| Vincolo e riga | Limite più basso e profilo | `m` arrotondato per eccesso | Margine vecchio | Margine nuovo al limite più basso |
| --- | --- | ---: | ---: | ---: |
| Fibra, `ab.py:254` | 25 g, tutti (`ab.py:254`) | 0,000040 | 0,001 g | 0,001000 g |
| Proteine minime, `modello.py:233` | 67,5 g, E05 e E06 (75 kg × 0,9 g/kg da `ab.py:94`) | 0,000015 | 0,001 g | 0,0010125 g |
| Sale giornaliero, `modello.py:232` | 5 g, tutti (`SALE_GIORNO` in `ab.py:86`) | **0,000200** | 0,001 g | **0,001000 g** |
| Sale settimanale, `modello.py:243` | 35 g, tutti (`SALE_MEDIA` in `ab.py:86` × 7) | 0,000200 | 0,007 g | 0,007000 g |
| Peso minimo della portata, `modello.py:143` | 10 g, fette biscottate in tutti i profili (`modello.py:117`, `regole.py:9`, con la costruzione A–B in `ab.py:180`) | 0 | 0 g | 0 g |
| Tetto del peso della portata, `modello.py:144` | 40 g, fette biscottate in tutti i profili (`modello.py:117`, `regole.py:10`, con la costruzione A–B in `ab.py:180`) | 0 | 0 g | 0 g |

Ho verificato con frazioni esatte che `5 × (200 / 1.000.000) = 1 / 1.000 g`. La differenza dal margine precedente è esattamente zero. Il tetto della regola resta 5 g. Il tetto dopo il margine vale 4,999 g, cioè 499.900.000 nella scala intera del modello. Il calcolo evita l’arrotondamento in virgola mobile.

La prova aritmetica con limite zero restituisce un margine di zero senza eseguire divisioni. Le esclusioni dell’utente sono rigide e fuori dall’obiettivo. Le portate vietate da una regola conservano il denominatore di una portata per calcolare lo scarto percentuale. Ho verificato nei nove modelli che, per ogni termine dei tre vincoli energetici, un coefficiente energetico zero implica anche un coefficiente zero per il nutriente. Quando l’energia effettiva è zero lo scarto è quindi zero e la percentuale si può assegnare direttamente a zero.

## BR-A09/D e i 153 secondi

Nella corsa precedente la preparazione è stata misurata a **10,604 s** e la chiamata a CP-SAT a **153,288 s** a parete, di cui **153,210 s** riportati dal risolutore. I 153 s sono quindi interni a CP-SAT. La corsa precedente non aveva `log_search_progress`, perciò il tempo storico esatto per presolve e ricerca è indisponibile.

Nella ripetizione strumentata la preparazione ha richiesto **10,673 s**. Il log colloca l'inizio del presolve a **0,100 s** dall'ingresso nel risolutore e l'inizio della ricerca a **7,470 s**, quindi circa **7,370 s** di presolve. Dall'inizio della ricerca alla chiamata a `StopSearch` sono trascorsi circa **71,497 s**. Il supervisore ha registrato **INTERROTTO_ESTERNO** dopo **100,068 s** reali con arresto rigido e **0** candidati.

## Esiti della misura richiesta

I tempi reali partono dall’avvio di ogni processo e includono la preparazione. CP-SAT mantiene il limite interno di 90 s, il seme 101 e 10 worker. Il supervisore chiede `StopSearch` a 90 s a parete e termina a 100 s un processo che non ha restituito. L’esito `INTERROTTO_ESTERNO` indica un arresto del supervisore. Il CSV riporta anche lo stato CP-SAT se restituito. Per ciascun candidato completo il callback ha scritto il vettore su disco prima di proseguire. Il conteggio zero è un dato valido.

L’obiettivo minimizza il numero di famiglie con scarto e poi gli scarti normalizzati per riga, arrotondati per eccesso a 0,0001 punti percentuali. I candidati del modello diagnostico mantengono i filtri precedenti al proto. Solo un candidato a zero scarti attiva il rilancio del modello originale con hint e l’eventuale giudizio. Una soluzione positiva senza prova del minimo e qualunque ricerca interrotta restano indecise sulla fattibilità a zero scarti.

| Caso | Gradino | Fase | Esito | Tempo reale (s) | Candidati | Primo (s da CP-SAT) | Famiglie e scarti | Giudice |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| BR-A09/101 | D | elastico | INTERROTTO_ESTERNO (rigido) | 100,068 | 0 | — | — | — |
| BR-A11/101 | D | elastico | INTERROTTO_ESTERNO (rigido) | 100,123 | 5 | 25,875 | 14<br>calorie: 28084,0884 kcal (697,3065% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>calorie_media: 29650,3384 kcal (99,6355% su 1 righe, settimana)<br>fibra: 169,3555 g (677,4220% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>frutta_verdura: 2568,6570 g (642,1626% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>micronutrienti: 5264,7136 mg (297,3184% su 3 righe, settimana)<br>modelli: 15,0000 portate (1500,0000% su 15 righe, g1/cena, g1/pranzo, g2/cena, g2/pranzo, g3/cena, g3/pranzo, g4/cena, g4/pranzo, g5/cena, g5/pranzo, g6/cena, g6/pranzo, g7/cena, g7/pranzo)<br>olio_minimo: 0,1300 g (1,4130% su 13 righe, g1/cena, g2/cena, g2/pranzo, g3/cena, g3/pranzo, g4/cena, g4/pranzo, g5/cena, g5/pranzo, g6/cena, g6/pranzo, g7/cena, g7/pranzo)<br>porzioni: 6646,8100 g (7984,1238% su 80 righe, g1/cena, g1/spuntino_2, g1/spuntino_3, g2/cena, g2/colazione, g2/pranzo, g2/spuntino_1, g2/spuntino_3, g3/cena, g3/colazione, g3/pranzo, g3/spuntino_1, g3/spuntino_2, g3/spuntino_3, g4/cena, g4/colazione, g4/pranzo, g4/spuntino_1, g4/spuntino_2, g4/spuntino_3, g5/cena, g5/colazione, g5/pranzo, g5/spuntino_1, g5/spuntino_2, g5/spuntino_3, g6/cena, g6/colazione, g6/pranzo, g6/spuntino_1, g6/spuntino_2, g6/spuntino_3, g7/cena, g7/colazione, g7/pranzo, g7/spuntino_1, g7/spuntino_2, g7/spuntino_3)<br>proteine_minime: 552,2189 g (697,2461% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>quote: 2,0000 volte (200,0000% su 2 righe, settimana)<br>ripetizioni: 9,0000 volte (300,0000% su 1 righe, settimana)<br>spuntini: 2,0000 portate (200,0000% su 2 righe, g1/spuntino_2, g2/spuntino_3)<br>varieta_giornaliera: 14,0000 volte (1400,0000% su 12 righe, settimana)<br>varieta_settimanale: 20,0000 volte (666,6667% su 3 righe, settimana) | — |
| BR-A13/101 | D | elastico | INTERROTTO_ESTERNO (rigido) | 100,266 | 17 | 15,344 | 10<br>calorie: 23787,9516 kcal (589,5827% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>calorie_media: 25357,0016 kcal (85,0563% su 1 righe, settimana)<br>micronutrienti: 1666,5834 mg (95,1200% su 2 righe, settimana)<br>modelli: 16,0000 portate (1600,0000% su 16 righe, g1/cena, g1/pranzo, g2/cena, g2/pranzo, g3/cena, g3/pranzo, g4/cena, g4/pranzo, g5/cena, g5/pranzo, g6/cena, g6/pranzo, g7/cena, g7/pranzo)<br>olio_minimo: 36,0000 g (391,3043% su 12 righe, g1/cena, g1/pranzo, g2/cena, g2/pranzo, g3/cena, g3/pranzo, g4/cena, g4/pranzo, g5/cena, g5/pranzo, g6/cena, g7/cena)<br>proteine_minime: 471,9541 g (529,6904% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>quote: 2,0000 volte (200,0000% su 2 righe, settimana)<br>spuntini: 3,0000 portate (150,0000% su 3 righe, g3, g4, g6)<br>varieta_giornaliera: 5,0000 volte (500,0000% su 5 righe, settimana)<br>varieta_settimanale: 10,0000 volte (333,3333% su 2 righe, settimana) | — |
| BR-A17/101 | D | elastico | INTERROTTO_ESTERNO (morbido) | 92,135 | 0 | — | — | — |
| BR-A19/101 | D | elastico | INTERROTTO_ESTERNO (morbido) | 92,989 | 0 | — | — | — |
| BR-C17/101 | D | elastico | INTERROTTO_ESTERNO (morbido) | 93,111 | 0 | — | — | — |
| E05/101 | D | elastico | INTERROTTO_ESTERNO (rigido) | 100,091 | 5 | 27,704 | 13<br>calorie: 25198,1045 kcal (699,9454% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>calorie_media: 26598,1045 kcal (99,9926% su 1 righe, settimana)<br>fibra: 174,8413 g (699,3652% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>frutta_verdura: 2794,3570 g (698,5875% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>micronutrienti: 5355,3722 mg (299,8613% su 3 righe, settimana)<br>modelli: 30,0000 portate (3000,0000% su 30 righe, g1/cena, g1/pranzo, g2/cena, g2/pranzo, g3/cena, g3/pranzo, g4/cena, g4/pranzo, g5/cena, g5/pranzo, g6/cena, g6/pranzo, g7/cena, g7/pranzo)<br>olio_minimo: 0,1400 g (1,5217% su 14 righe, g1/cena, g1/pranzo, g2/cena, g2/pranzo, g3/cena, g3/pranzo, g4/cena, g4/pranzo, g5/cena, g5/pranzo, g6/cena, g6/pranzo, g7/cena, g7/pranzo)<br>porzioni: 3978,5600 g (4186,9333% su 42 righe, g1/cena, g1/colazione, g1/pranzo, g2/cena, g2/colazione, g2/pranzo, g3/cena, g3/colazione, g3/pranzo, g4/cena, g4/colazione, g4/pranzo, g5/cena, g5/colazione, g5/pranzo, g6/cena, g6/colazione, g6/pranzo, g7/cena, g7/colazione, g7/pranzo)<br>proteine_minime: 472,4540 g (699,9318% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>quote: 2,0000 volte (200,0000% su 2 righe, settimana)<br>spuntini: 14,0000 portate (700,0000% su 7 righe, g1, g2, g3, g4, g5, g6, g7)<br>varieta_giornaliera: 7,0000 volte (700,0000% su 7 righe, settimana)<br>varieta_settimanale: 12,0000 volte (400,0000% su 2 righe, settimana) | — |
| E06/101 | D | elastico | INTERROTTO_ESTERNO (morbido) | 94,902 | 0 | — | — | — |
| BR-E06/101 | C | elastico | INTERROTTO_ESTERNO (rigido) | 100,064 | 15 | 52,676 | 7<br>amido_unico: 3,0000 portate (300,0000% su 2 righe, g6/cena, g7/pranzo)<br>avanzi_giorni_senza_cucina: 4,0000 portate (400,0000% su 4 righe, g3/cena, g3/pranzo, g5/pranzo)<br>modelli: 19,0000 portate (1900,0000% su 18 righe, g1/cena, g1/pranzo, g3/cena, g3/pranzo, g4/cena, g4/pranzo, g5/cena, g5/pranzo, g6/cena, g6/pranzo, g7/cena, g7/pranzo)<br>porzioni: 34031,8954 g (14123,1393% su 83 righe, g1/colazione, g1/spuntino_2, g2/cena, g2/colazione, g2/pranzo, g2/spuntino_2, g3/cena, g3/colazione, g3/pranzo, g3/spuntino_1, g4/colazione, g4/spuntino_1, g5/colazione, g5/pranzo, g5/spuntino_2, g6/cena, g6/colazione, g6/pranzo, g6/spuntino_2, g7/cena, g7/colazione, g7/pranzo, g7/spuntino_1)<br>ripetizioni: 3,0000 volte (300,0000% su 3 righe, g7/spuntino_2)<br>tempo: 100,0000 min (250,0000% su 4 righe, g6/cena, g7/pranzo)<br>zuccheri_liberi: 1,0000 portate (100,0000% su 1 righe, g2/colazione) | — |

## Problemi aperti

- CP-SAT può superare il proprio limite di tempo (153 s su 90 s); da verificare nel generatore vero rispetto al tetto di 45-60 s della prima settimana.

## Riproduzione e dati conservati

Gli script sono in `diagnostica/corse_elastiche.cjs`, `diagnostica/corse_elastiche.py`, `diagnostica/modello_elastico.py` e `diagnostica/resoconto_elastico.py`. L’archivio `Diagnostica elastica — candidati e log.zip` conserva le richieste, i 42 vettori pubblicati, il log dettagliato di BR-A09, gli istanti di avvio e di stop e i risultati grezzi. Conserva anche la precedente misura fuori protocollo di BR-A09. L’avvio precedente di BR-A11 è escluso dalla nuova serie.

Comandi dalla radice del repository, con le richieste e le porzioni nei percorsi indicati.

```sh
caffeinate -dimsu node diagnostica/corse_elastiche.cjs richieste.json cartella-corse
python3 diagnostica/resoconto_elastico.py cartella-corse outputs
```

**Sintesi.** 9 indeciso per interruzione esterna.
