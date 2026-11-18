# Diagnostica A–B, scala rigida per gruppi

Aggiornamento 18 novembre: [confronto fra scala e produzione](#confronto-scala-rigida-e-produzione--18-novembre-2026), tre nuove tabelle in fondo. I quattro menu sono confermati nel modello originale; tempo+hint recupera BR-A19, con sola violazione del tempo di consegna. Gli altri tre non sono recuperati.

Nove casi, 112 solve rigidi, seme 101, 10 worker, prima soluzione e 60 s per solve.
Il registro contiene 79 passi di scala e 33 controprove. Tutte le 33 coppie sono TROVATO.
Esiti 4 RISOLVIBILE, 5 NON TROVATO in 60 s.
I 4 piani completi sono salvati e approvati dal giudice con zero violazioni.
La serie è stata eseguita da un unico script in background. Tutte le partenze sono alla corrente, con coperchio aperto e carico a un minuto sotto 4.
Il supervisore richiede StopSearch a 60 s reali e termina a 70 s un processo ancora vivo. I candidati pubblicati sono salvati e ricontrollati integralmente prima di segnare TROVATO.

## Gruppi e famiglie

| Gruppo | Famiglie di tipo b |
| --- | --- |
| energia — Calorie e media settimanale | calorie, calorie_media |
| struttura — Struttura dei pasti e piatti ammessi | modelli, spuntini, amido_unico, avanzi_giorni_senza_cucina, solo_italia |
| porzioni — Porzioni, pane e olio | porzioni, pane, olio, olio_minimo |
| quote — Quote proteiche | quote |
| minimi — Minimi nutrizionali e qualità | fibra, frutta_verdura, micronutrienti, proteine_minime, voto_salute |
| massimi — Tetti nutrizionali e sicurezza | sale, saturi, zuccheri_liberi, carni_trasformate, sicurezza_lino |
| varieta — Varietà, ripetizioni e occasioni | ingrediente_giornaliero, ripetizioni, varieta_giornaliera, varieta_settimanale, piatti_occasionali |
| tempo — Tempo e tecnica | tempo, tecnica_feriali |

Ogni famiglia appartiene a un solo gruppo. L’ordine della tabella è comune; per ogni caso i gruppi sospetti sono spostati in fondo mantenendo l’ordine relativo. I sospetti provengono dai vincoli del candidato migliore della serie del commit 53c39a8, fase B del CSV.

## Tabella finale

| Caso | Ultimo gradino trovato | Gruppo che blocca | Esito | Coppie in conflitto | Gruppi sospetti |
| --- | --- | --- | --- | --- | --- |
| BR-A09/101 | 08-varieta | — | RISOLVIBILE | — | energia, quote, minimi, varieta |
| BR-A11/101 | 08-varieta | — | RISOLVIBILE | — | energia, struttura, porzioni, minimi, varieta |
| BR-A13/101 | 07-minimi | varieta | NON TROVATO in 60 s | Il conflitto osservato coinvolge più di due gruppi; tutte le coppie provate sono TROVATO. | energia, struttura, porzioni, minimi, varieta |
| BR-A17/101 | 06-struttura | porzioni | NON TROVATO in 60 s | Il conflitto osservato coinvolge più di due gruppi; tutte le coppie provate sono TROVATO. | struttura, porzioni, massimi |
| BR-A19/101 | 08-massimi | — | RISOLVIBILE | — | struttura, porzioni, massimi |
| BR-C17/101 | 07-minimi | varieta | NON TROVATO in 60 s | Il conflitto osservato coinvolge più di due gruppi; tutte le coppie provate sono TROVATO. | energia, quote, minimi, varieta |
| E05/101 | 08-varieta | — | RISOLVIBILE | — | energia, struttura, porzioni, quote, minimi, varieta |
| E06/101 | 06-struttura | porzioni | NON TROVATO in 60 s | Il conflitto osservato coinvolge più di due gruppi; tutte le coppie provate sono TROVATO. | struttura, porzioni, massimi |
| BR-E06/101 | 07-porzioni | varieta | NON TROVATO in 60 s | Il conflitto osservato coinvolge più di due gruppi; tutte le coppie provate sono TROVATO. | struttura, porzioni, varieta |

Le chiusure NON TROVATO in 60 s restano inconclusive. La dicitura IMPOSSIBILE DIMOSTRATO richiede INFEASIBLE sul modello rigido della prova. L’annotazione sul conflitto fra più di due gruppi descrive il risultato della scala e delle coppie provate.

## Modelli e tempi

Ogni caso costruisce una volta il modello con gli stessi limiti e concessioni del suo gradino D, oppure C per BR-E06. Le copie mantengono rigidi dieta, allergie, esclusioni, strumenti e trasportabilità. Il tipo a del numero di spuntini è quello effettivo del generatore, compresa la correzione già prevista alle calorie alte. La base usa il candidato 0 esistente come hint, proiettato per nome delle variabili. Ogni passo successivo usa la soluzione del precedente. Le coppie usano la soluzione dell’ultimo passo trovato.

I filtri originali su cucina italiana, voto salute e piatti occasionali sono vincoli espliciti dei gruppi indicati. Lo stesso vale per i filtri iniziali sul tempo e sul pane a colazione. Le definizioni dei conteggi di colazione sono associate alla struttura, quelle delle quote alle quote e i codici delle colazioni alla varietà. Le definizioni algebriche restano nel modello. Le righe di propagazione dipendono da tutte le loro premesse. I domini che incorporano i tetti di porzione vengono liberati quando quel gruppo è spento e ripristinati all’attivazione. Si usano i limiti originali rigidi e i margini del generatore.

Costruzione, clonazione ed esportazione precedono il timer del processo di solve. Il CSV delle prove registra tempi reali, tempi CP-SAT, arrivo del primo candidato, stato nativo e arresto esterno per ogni passo e coppia. Se tutti gli otto gruppi vengono trovati, il piano del solve finale passa dal controllo esatto e dal giudice esistente, con il tempo di quel solve e del ricontrollo. Il tempo cumulato della scala è nel riepilogo CSV.

## Piani completi verificati

| Caso | Gradino del piano | Tempo reale del solve finale (s) | Primo candidato CP-SAT (s) | Giudice | Violazioni |
| --- | --- | ---: | ---: | --- | ---: |
| BR-A09/101 | AB_7 | 48.951 | 47.873 | PASSA | 0 |
| BR-A11/101 | AB_7 | 56.384 | 55.219 | PASSA | 0 |
| BR-A19/101 | AB_7 | 54.536 | 53.361 | PASSA | 0 |
| E05/101 | AB_7 | 48.477 | 47.348 | PASSA | 0 |

Per i modelli con porzioni spente il dominio tecnico è quello già definito in `regole.DIAGNOSI_FATTORE_DOMINIO`, 100.000 millesimi di fattore, pari a 100 volte la ricetta. Con porzioni attive sono ripristinati i domini originali.

## Script e dati

Gli script sono `diagnostica/gruppi_rigidi.py`, `diagnostica/scala_gruppi.py`, `diagnostica/report_gruppi.py` e `diagnostica/giudica_gruppi.cjs`. Il CSV principale riporta i nove casi. `Diagnostica gruppi — prove.csv` contiene ogni solve e ogni coppia. L’archivio dei candidati e log conserva anche configurazione, risultati e candidati di questa serie.

```sh
generatore-py/.venv/bin/python -B diagnostica/scala_gruppi.py setup cartella-gruppi --precedente serie-300 --vincoli "outputs/Diagnostica elastica — vincoli.csv"
caffeinate -dimsu generatore-py/.venv/bin/python -B diagnostica/scala_gruppi.py serie cartella-gruppi
generatore-py/.venv/bin/python -B diagnostica/report_gruppi.py cartella-gruppi outputs
```

## Resoconto delle misure precedenti

# Diagnostica elastica A–B

Serie da 300 s con candidato iniziale salvato prima di ogni avvio, seme 101 e 10 worker.
Nove casi, 260 candidati pubblicati dal callback, oltre ai nove candidati iniziali.
Classificazioni ANCORA INDECISO 9.
La classe IMPOSSIBILE DIMOSTRATO si riferisce al modello diagnostico a zero scarti, con i margini proporzionali documentati sotto.
CP-SAT ha ricevuto un hint completo e verificato contro ogni vincolo del proto. I tempi reali includono l’avvio e la rilettura del modello già preparato.

In tutti i nove log CP-SAT riconosce esplicitamente l’hint come completo e fattibile entro 0,147 s dall’inizio del solve.

La serie unica è durata circa 66 minuti, incluse le attese del carico sotto 4 fra le corse. Tutti gli avvii sono avvenuti alla corrente e con coperchio aperto. Sette processi hanno restituito dopo StopSearch e due hanno richiesto la terminazione rigida. I due arresti rigidi riguardano BR-A11 ed E05.

## Parte A, candidati della serie precedente

La selezione minimizza il primo obiettivo, cioè il numero di famiglie con scarto. A parità usa la somma degli scarti normalizzati. Il controllo ha letto tutti i 42 candidati della serie a 90 s, senza nuove corse.

| Caso | Candidato | Primo obiettivo |
| --- | --- | ---: |
| BR-A11/101 | candidato-00005.json | 14 |
| BR-A13/101 | candidato-00017.json | 10 |
| E05/101 | candidato-00005.json | 13 |
| BR-E06/101 | candidato-00015.json | 7 |

Per BR-A09 il miglior limite inferiore leggibile nel log è **0**.

Le tabelle aggregano le righe con la stessa famiglia, origine e unità. Gli scarti e le percentuali sono sommati sulle righe indicate. Il CSV dei vincoli conserva ogni riga individuale con giorno, pasto e piatto. Tutti gli sforamenti osservati sono di tipo b. Le scelte utente di tipo a restano rigide.

### BR-A11/101

| Famiglia | File e riga | Tipo | Righe | Scarto assoluto | Scarto percentuale |
| --- | --- | --- | ---: | ---: | ---: |
| calorie | modello.py:230 | b | 7 | 28084,088400 kcal | 697,306485% |
| calorie_media | modello.py:249 | b | 1 | 29650,338400 kcal | 99,635464% |
| fibra | ab.py:254 | b | 7 | 169,355490 g | 677,421960% |
| frutta_verdura | ab.py:255 | b | 7 | 2568,657000 g | 642,162645% |
| micronutrienti | ab.py:265 | b | 3 | 5264,713603 mg | 297,318421% |
| modelli | modello.py:189 | b | 14 | 14,000000 portate | 1400,000000% |
| modelli | modello.py:209 | b | 1 | 1,000000 portate | 100,000000% |
| olio_minimo | olio_minimo.py:10 | b | 13 | 0,130000 g | 1,413043% |
| porzioni | modello.py:143 | b | 40 | 3323,470000 g | 3992,123810% |
| porzioni | modello.py:96 | b | 40 | 3323,340000 g | 3992,000000% |
| proteine_minime | modello.py:233 | b | 7 | 552,218936 g | 697,246131% |
| quote | vincoli_settimana.py:76 | b | 2 | 2,000000 volte | 200,000000% |
| ripetizioni | vincoli_settimana.py:64 | b | 1 | 9,000000 volte | 300,000000% |
| spuntini | modello.py:180 | b | 2 | 2,000000 portate | 200,000000% |
| varieta_giornaliera | varieta.py:14 | b | 12 | 14,000000 volte | 1400,000000% |
| varieta_settimanale | varieta.py:13 | b | 3 | 20,000000 volte | 666,666667% |

### BR-A13/101

| Famiglia | File e riga | Tipo | Righe | Scarto assoluto | Scarto percentuale |
| --- | --- | --- | ---: | ---: | ---: |
| calorie | modello.py:230 | b | 7 | 23787,951550 kcal | 589,582685% |
| calorie_media | modello.py:249 | b | 1 | 25357,001550 kcal | 85,056301% |
| micronutrienti | ab.py:265 | b | 2 | 1666,583390 mg | 95,120003% |
| modelli | modello.py:189 | b | 14 | 14,000000 portate | 1400,000000% |
| modelli | modello.py:209 | b | 2 | 2,000000 portate | 200,000000% |
| olio_minimo | olio_minimo.py:10 | b | 12 | 36,000000 g | 391,304348% |
| proteine_minime | modello.py:233 | b | 7 | 471,954124 g | 529,690375% |
| quote | vincoli_settimana.py:76 | b | 2 | 2,000000 volte | 200,000000% |
| spuntini | ab.py:259 | b | 3 | 3,000000 portate | 150,000000% |
| varieta_giornaliera | varieta.py:14 | b | 5 | 5,000000 volte | 500,000000% |
| varieta_settimanale | varieta.py:13 | b | 2 | 10,000000 volte | 333,333333% |

### E05/101

| Famiglia | File e riga | Tipo | Righe | Scarto assoluto | Scarto percentuale |
| --- | --- | --- | ---: | ---: | ---: |
| calorie | modello.py:230 | b | 7 | 25198,104500 kcal | 699,945403% |
| calorie_media | modello.py:249 | b | 1 | 26598,104500 kcal | 99,992611% |
| fibra | ab.py:254 | b | 7 | 174,841300 g | 699,365200% |
| frutta_verdura | ab.py:255 | b | 7 | 2794,357000 g | 698,587504% |
| micronutrienti | ab.py:265 | b | 3 | 5355,372185 mg | 299,861347% |
| modelli | modello.py:155 | b | 9 | 9,000000 portate | 900,000000% |
| modelli | modello.py:187 | b | 3 | 3,000000 portate | 300,000000% |
| modelli | modello.py:189 | b | 14 | 14,000000 portate | 1400,000000% |
| modelli | modello.py:203 | b | 1 | 1,000000 portate | 100,000000% |
| modelli | modello.py:210 | b | 3 | 3,000000 portate | 300,000000% |
| olio_minimo | olio_minimo.py:10 | b | 14 | 0,140000 g | 1,521739% |
| porzioni | modello.py:143 | b | 21 | 1989,350000 g | 2093,533333% |
| porzioni | modello.py:96 | b | 21 | 1989,210000 g | 2093,400000% |
| proteine_minime | modello.py:233 | b | 7 | 472,453998 g | 699,931848% |
| quote | vincoli_settimana.py:76 | b | 2 | 2,000000 volte | 200,000000% |
| spuntini | ab.py:259 | b | 7 | 14,000000 portate | 700,000000% |
| varieta_giornaliera | varieta.py:14 | b | 7 | 7,000000 volte | 700,000000% |
| varieta_settimanale | varieta.py:13 | b | 2 | 12,000000 volte | 400,000000% |

### BR-E06/101

| Famiglia | File e riga | Tipo | Righe | Scarto assoluto | Scarto percentuale |
| --- | --- | --- | ---: | ---: | ---: |
| amido_unico | vincoli_settimana.py:56 | b | 2 | 3,000000 portate | 300,000000% |
| avanzi_giorni_senza_cucina | modello.py:221 | b | 4 | 4,000000 portate | 400,000000% |
| modelli | modello.py:186 | b | 1 | 1,000000 portate | 100,000000% |
| modelli | modello.py:187 | b | 2 | 3,000000 portate | 300,000000% |
| modelli | modello.py:188 | b | 1 | 1,000000 portate | 100,000000% |
| modelli | modello.py:189 | b | 9 | 9,000000 portate | 900,000000% |
| modelli | modello.py:203 | b | 1 | 1,000000 portate | 100,000000% |
| modelli | modello.py:209 | b | 4 | 4,000000 portate | 400,000000% |
| porzioni | modello.py:113 | b | 6 | 4434,386000 g | 1426,152727% |
| porzioni | modello.py:135 | b | 5 | 1095,680000 g | 1095,680000% |
| porzioni | modello.py:143 | b | 25 | 939,417500 g | 1374,856338% |
| porzioni | modello.py:144 | b | 11 | 12224,442700 g | 3429,113062% |
| porzioni | modello.py:96 | b | 25 | 937,542500 g | 1373,800000% |
| porzioni | modello.py:97 | b | 11 | 14400,426700 g | 5423,537150% |
| ripetizioni | vincoli_settimana.py:74 | b | 3 | 3,000000 volte | 300,000000% |
| tempo | ab.py:248 | b | 2 | 50,000000 min | 125,000000% |
| tempo | modello.py:211 | b | 2 | 50,000000 min | 125,000000% |
| zuccheri_liberi | ab.py:240 | b | 1 | 1,000000 portate | 100,000000% |

## Parte B, serie con candidato iniziale

| Caso | Gradino | Classificazione | Esito | Tempo reale (s) | Candidato 0 | Nuovi candidati | Famiglie iniziali → migliori | Miglior obiettivo | Miglior bound |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BR-A09/101 | D | ANCORA INDECISO | INTERROTTO_ESTERNO (morbido) | 301,723 | 1 | 5 | 9 → 9 | 763400700919439 | 0 |
| BR-A11/101 | D | ANCORA INDECISO | INTERROTTO_ESTERNO (rigido) | 310,207 | 1 | 25 | 14 → 8 | 586749508343233 | 0 |
| BR-A13/101 | D | ANCORA INDECISO | INTERROTTO_ESTERNO (morbido) | 301,138 | 1 | 26 | 10 → 8 | 539460295705043 | 0 |
| BR-A17/101 | D | ANCORA INDECISO | INTERROTTO_ESTERNO (morbido) | 301,173 | 1 | 28 | 8 → 3 | 219968477388745 | 0 |
| BR-A19/101 | D | ANCORA INDECISO | INTERROTTO_ESTERNO (morbido) | 301,386 | 1 | 25 | 8 → 3 | 220043153870863 | 0 |
| BR-C17/101 | D | ANCORA INDECISO | INTERROTTO_ESTERNO (morbido) | 301,166 | 1 | 24 | 8 → 8 | 679127973291893 | 0 |
| E05/101 | D | ANCORA INDECISO | INTERROTTO_ESTERNO (rigido) | 310,202 | 1 | 4 | 13 → 13 | 953321809560907 | 0 |
| E06/101 | D | ANCORA INDECISO | INTERROTTO_ESTERNO (morbido) | 302,273 | 1 | 32 | 8 → 3 | 219966541308408 | 0 |
| BR-E06/101 | C | ANCORA INDECISO | INTERROTTO_ESTERNO (morbido) | 300,759 | 1 | 91 | 7 → 3 | 143909924572478 | 0 |

I nove candidati zero sono disponibili dall’avvio. Per i cinque casi senza candidati precedenti, il punto iniziale usa un piatto ammesso per casella e fattore di porzione 1 rispetto alla ricetta. Gli spuntini rispettano il numero effettivo imposto dalle scelte del profilo nel modello. Il punto è verificato contro tutte le righe elastiche prima di diventare hint. Nella verifica finale tutti gli obiettivi sono ricalcolati dal vettore restituito. Il candidato iniziale e il candidato migliore sono inoltre ricontrollati integralmente contro ogni dominio e ogni vincolo del proto. Ogni candidato migliorativo è salvato con il vettore completo e il suo obiettivo ricalcolato. I bound sono salvati durante la ricerca, anche se occorre terminare il processo.

Il limite interno della diagnostica è 300 s. Il supervisore richiede StopSearch a 300 s reali e termina a 310 s il processo ancora vivo. Una ricerca interrotta con bound zero resta ANCORA INDECISO.

La preparazione dei modelli e dei candidati iniziali è stata completata prima del timer delle corse. Per i quattro candidati importati, il campo `secondi` nel file originale conserva il tempo della precedente pubblicazione. Nella nuova serie questi candidati sono disponibili dall’avvio come candidato 0. Il CSV distingue il candidato iniziale dalle nuove pubblicazioni del callback e riporta anche l’istante effettivo di StopSearch misurato dall’inizio del solve.

## Problemi aperti

- CP-SAT può superare il proprio limite di tempo (153 s su 90 s); da verificare nel generatore vero rispetto al tetto di 45-60 s della prima settimana.
- In 5 corse su 9 CP-SAT non si è fermato entro 10 s dalla richiesta di arresto (fino a 100,3 s con limite a 90 s).

## Dati e riproduzione

`Diagnostica elastica — risultati.csv` contiene una riga per corsa. `Diagnostica elastica — vincoli.csv` conserva ogni vincolo sforato dei candidati migliori delle parti A e B, con tipo, famiglia, file e riga, giorno, pasto, piatto, unità e scarti. L’archivio `Diagnostica elastica — candidati e log.zip` conserva le due serie, i vettori dei candidati, i log dettagliati, i bound pubblicati e gli hash dei proto preparati.

Le verifiche finali hanno ricalcolato gli obiettivi dei 269 candidati della nuova serie, inclusi i nove iniziali, e hanno controllato integralmente il candidato iniziale e il migliore di ciascun caso contro ogni dominio e vincolo del modello. La prova aritmetica del verificatore comprende divisione intera negativa, prodotti, massimi e guardie booleane.

Comandi dalla radice del repository, dopo aver estratto le richieste e la serie precedente dall’archivio.

```sh
generatore-py/.venv/bin/python -B diagnostica/prepara_serie_300.py richieste.json corse serie-300
caffeinate -dimsu generatore-py/.venv/bin/python -B diagnostica/serie_elastica_300.py serie serie-300
generatore-py/.venv/bin/python -B diagnostica/report_serie_300.py serie-300 outputs
```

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


**Sintesi.** 9 ANCORA INDECISO.

## Scala rigida a gruppi, preparazione senza corse

Le famiglie sono assegnate una sola volta. L’ordine comune è quello della tabella. Ogni caso conserva questo ordine relativo e sposta in fondo i suoi gruppi sospetti, ricavati dalla fase B del CSV del commit 53c39a8.

| Gruppo | Famiglie di tipo b |
| --- | --- |
| energia — Calorie e media settimanale | calorie, calorie_media |
| struttura — Struttura dei pasti e piatti ammessi | modelli, spuntini, amido_unico, avanzi_giorni_senza_cucina, solo_italia |
| porzioni — Porzioni, pane e olio | porzioni, pane, olio, olio_minimo |
| quote — Quote proteiche | quote |
| minimi — Minimi nutrizionali e qualità | fibra, frutta_verdura, micronutrienti, proteine_minime, voto_salute |
| massimi — Tetti nutrizionali e sicurezza | sale, saturi, zuccheri_liberi, carni_trasformate, sicurezza_lino |
| varieta — Varietà, ripetizioni e occasioni | ingrediente_giornaliero, ripetizioni, varieta_giornaliera, varieta_settimanale, piatti_occasionali |
| tempo — Tempo e tecnica | tempo, tecnica_feriali |

I filtri su Italia, voto salute e piatti occasionali diventano vincoli espliciti della copia diagnostica. Il filtro sul tempo e il divieto del pane a colazione sono associati ai rispettivi gruppi. La costruzione conserva dieta, esclusioni, allergie, trasportabilità e strumenti dell’utente. I conteggi di colazione e componenti entrano con struttura, i codici di varietà con varietà e le definizioni delle quote con quote. Le altre definizioni algebriche della rappresentazione rimangono presenti.

| Caso | Famiglie sforate dal candidato migliore | Gruppi sospetti | Ordine della scala |
| --- | --- | --- | --- |
| BR-A09/101 | calorie, calorie_media, fibra, micronutrienti, proteine_minime, quote, ripetizioni, varieta_giornaliera, varieta_settimanale | energia, quote, minimi, varieta | struttura → porzioni → massimi → tempo → energia → quote → minimi → varieta |
| BR-A11/101 | calorie, calorie_media, modelli, olio_minimo, porzioni, proteine_minime, varieta_giornaliera, varieta_settimanale | energia, struttura, porzioni, minimi, varieta | quote → massimi → tempo → energia → struttura → porzioni → minimi → varieta |
| BR-A13/101 | calorie, calorie_media, micronutrienti, modelli, olio_minimo, proteine_minime, varieta_giornaliera, varieta_settimanale | energia, struttura, porzioni, minimi, varieta | quote → massimi → tempo → energia → struttura → porzioni → minimi → varieta |
| BR-A17/101 | modelli, porzioni, saturi | struttura, porzioni, massimi | energia → quote → minimi → varieta → tempo → struttura → porzioni → massimi |
| BR-A19/101 | modelli, porzioni, saturi | struttura, porzioni, massimi | energia → quote → minimi → varieta → tempo → struttura → porzioni → massimi |
| BR-C17/101 | calorie, calorie_media, fibra, micronutrienti, quote, ripetizioni, varieta_giornaliera, varieta_settimanale | energia, quote, minimi, varieta | struttura → porzioni → massimi → tempo → energia → quote → minimi → varieta |
| E05/101 | calorie, calorie_media, fibra, frutta_verdura, micronutrienti, modelli, olio_minimo, porzioni, proteine_minime, quote, spuntini, varieta_giornaliera, varieta_settimanale | energia, struttura, porzioni, quote, minimi, varieta | massimi → tempo → energia → struttura → porzioni → quote → minimi → varieta |
| E06/101 | porzioni, saturi, spuntini | struttura, porzioni, massimi | energia → quote → minimi → varieta → tempo → struttura → porzioni → massimi |
| BR-E06/101 | modelli, porzioni, ripetizioni | struttura, porzioni, varieta | energia → quote → minimi → massimi → tempo → struttura → porzioni → varieta |


## Confronto scala rigida e produzione — 18 novembre 2026

Lettura iniziale del resoconto di `75b0ccb` e della nota Obsidian esistente, allora identica. Nessuna modifica a produzione, regole, concessioni, banco, giudice o catalogo. Nessuna nuova corsa elastica. Le otto nuove generazioni sono in serie, seme 101, fotografia 2H, `caffeinate -dimsu`, corrente e coperchio aperto controllati durante la corsa, carico a un minuto sotto 4 all’avvio. I quattro riferimenti ordinari provengono dal resoconto `f43ebb1`; `git diff f43ebb1 75b0ccb -- generatore-py/quadrio_gen banco` è vuoto.

### 1. Differenze effettive

**L’ultimo passo NON è lo stesso proto di produzione.** La copia ha più variabili e vincoli, filtri trasformati in esclusioni esplicite, e ausiliari di preferenza rimossi o scollegati. Non è però emersa una regola nutrizionale diversa che renda validi soltanto nella copia i quattro menu: ho fissato nel modello originale D tutte le scelte, quantità e quantità d’olio dei piani finali, senza togliere alcun suo vincolo, e CP-SAT ha completato gli ausiliari in tutti e quattro i casi. È una verifica di appartenenza di quei quattro menu, non una prova automatica di equivalenza globale dei due proto. I quattro piani diagnostici conservano il precedente PASSA del giudice, zero violazioni.

| Fattore | Ultimo passo diagnostico, tutti i gruppi attivi | Produzione ordinaria |
| --- | --- | --- |
| Tempo | BR-A09: 47,873 s; ≥129,616 s di costruzione+processi della scala<br>BR-A11: 55,219 s; ≥158,715 s di costruzione+processi della scala<br>BR-A19: 53,361 s; ≥153,685 s di costruzione+processi della scala<br>E05: 47,348 s; ≥179,105 s di costruzione+processi della scala. I totali sono limiti inferiori del costo effettivo: non includono tutte le clonazioni/esportazioni e attese. Fino a 60 s per ciascuno dei nove solve; stop a 60 s, terminazione a 70 s se necessario. | 60 s per l’intera generazione; scadenza coordinatore 57,5 s, con ulteriori riserve. Fase 1 alternata 4/1,5 s; fase integrale ≤4,85 s, preparazione hint compresa; solve esterno ≤30 s. `due_fasi_calcio.py:27–38,146–203`; `solve_scadenza.py:20–22,173–195`. |
| Worker e parallelismo | Un solo gradino D alla volta, 10 worker. Mac con 10 CPU logiche. `scala_gruppi.py:25–27,67–70`. | A/B/C/D insieme: 3/2/3/2 worker principali. D ha 2 worker; i solve di proiezione e riparazione ne usano 1. `due_fasi_calcio.py:38,242–252`; `ab.py:297`; `punto_verificato_ab.py:26`; `ripara_punto_ab.py:36`. |
| Seme | 101 a ogni passo, con un solver nuovo. `scala_gruppi.py:67–69`. | 101 al tentativo 0; deterministico ma diverso nei tentativi successivi. `due_fasi_calcio.py:41–43,183–185`; `ab.py:298`. |
| Hint | Intero vettore del passo precedente, dopo il riporto per nome. A09/A11/E05: da 07-minimi, prima di aggiungere varietà. A19: da 07-porzioni, prima di aggiungere i massimi nutrizionali. Ogni solve precedente alimenta il successivo. `scala_gruppi.py:174–211`; `gruppi_rigidi.py:121–126`. | Clone senza AR del calcio, proiezione/punto iniziale, possibile completamento e riparazione sul modello integrale; può restare soltanto l’hint di menu. Nessun hint da una scala di gruppi. `due_fasi_calcio.py:46–96`; `ab.py:303–373`. |
| Ordine di attivazione | BR-A09: struttura → porzioni → massimi → tempo → energia → quote → minimi → varieta<br>BR-A11: quote → massimi → tempo → energia → struttura → porzioni → minimi → varieta<br>BR-A19: energia → quote → minimi → varieta → tempo → struttura → porzioni → massimi<br>E05: massimi → tempo → energia → struttura → porzioni → quote → minimi → varieta. I passi sono cloni del proto completo con righe disattivate: non sono vincoli aggiunti fisicamente uno in fondo all’altro. Nessuno stato di ricerca o clausola appresa passa al passo seguente; passa l’hint. `gruppi_rigidi.py:100–110`; `scala_gruppi.py:67,174–211`. | Tutte le famiglie sono presenti nella costruzione. Fase 1 toglie solo l’AR del calcio, poi fase integrale completa. `due_fasi_calcio.py:46–67,166–168`. |
| Filtri | Stesse esclusioni effettive sui piatti nell’ultimo passo dei quattro casi verificati; Italia, tempo e pane a colazione sono righe esplicite. Salute e occasione sono vincoli AB. Dieta, allergie, esclusioni, strumenti e trasportabilità restano rigidi. BR-A09: 21166 voci aggiunte, tutte fissate a zero; BR-A11: 21446 voci aggiunte, tutte fissate a zero; BR-A19: 21446 voci aggiunte, tutte fissate a zero; E05: 21494 voci aggiunte, tutte fissate a zero. Domini delle porzioni comuni identici. `gruppi_rigidi.py:56–97`. | Esclusioni/Italia/salute/occasione, tempo e pane operano anche prima di creare le variabili. Strumenti e altri divieti AB operano nel proto. `catalogo.py:65–82`; `ab.py:135–144,179,236–240`; `modello.py:168–170`. |
| Gradino e concessioni | D = AB_7 per tutti e quattro. Stesse concessioni di D; BR-A11 dichiara anche quota_minima/uova. Non è il modello elastico e non conserva le formule proporzionali delle precedenti corse elastiche. `scala_gruppi.py:170–172`; `gruppi_rigidi.py:69`; `ab.py:66–80`. | A/B/C/D paralleli; se A riesce viene consegnato subito, altrimenti a scadenza il più severo trovato. D usa lo stesso assetto di concessioni. `due_fasi_calcio.py:252–266,386–388`; `ab.py:60–104`. |
| Ricerca CP-SAT e obiettivo | Solver diretto, interleave_search predefinito false; probing e simmetrie ai predefiniti, stop_after_first_solution=true. Obiettivo e assumptions assenti. Preferenze: obiettivo.aggiungi non eseguito; altri legami ausiliari neutralizzati, anche con tutti i gruppi attivi. `scala_gruppi.py:60–70`; `gruppi_rigidi.py:68,102–110`; `modello_elastico.py:19–20`. | interleave_search=true, share_binary_clauses=false, probing=0, symmetry=0; niente stop_after_first_solution nell’integrale, per il problema OR-Tools annotato nel codice. L’obiettivo è temporaneamente tolto, **i suoi ausiliari restano**. `ab.py:297–318,112–125`. Le differenze sono ulteriori fattori, non confusi con il solo tempo nelle prove qui sotto. |
| Dimensioni finali del proto | BR-A09: 101.612 variabili / 284.478 vincoli<br>BR-A11: 102.650 variabili / 285.651 vincoli<br>BR-A19: 102.650 variabili / 286.407 vincoli<br>E05: 102.650 variabili / 286.575 vincoli | BR-A09: 24.984 / 64.975<br>BR-A11: 25.347 / 65.638<br>BR-A19: 25.347 / 65.631<br>E05: 25.145 / 65.087 (variabili / vincoli). |
| Menu diagnostico fissato nel modello originale | BR-A09: OPTIMAL in 0,073 s; BR-A11: OPTIMAL in 0,073 s; BR-A19: OPTIMAL in 0,072 s; E05: OPTIMAL in 0,069 s | Tutte le decisioni del menu sono fissate ai valori diagnostici; gli ausiliari originali sono completati senza eliminare regole. `diagnostica/audit_confronto.py:99–145` e dati audit nel pacchetto allegato. |

### 2. Prove, un fattore alla volta

Sequenza **cumulativa e dichiarata**: (i) solo tetti di tempo estesi, 180 s per settimana e 60 s per fase integrale/singolo solve, con lo stop morbido originale; (ii) stessi tetti, cambiando soltanto la fonte dell’hint di D. Gli altri gradini conservano la propria preparazione. Non ho usato il piano finale valido come hint: ho importato piatti e quantità del penultimo passo, per nome, lasciando invariata la preparazione dell’hint di produzione. Tutte le scelte positive di questi quattro penultimi menu hanno una voce nel modello originale; non è stata persa alcuna scelta positiva nel riporto. Il vettore tecnico completo diagnostico non è copiabile per indice: dimensioni diverse e 63 variabili originali senza corrispondenza; la prova riguarda la fonte del menu, non l’intero meccanismo di hint diagnostico. `diagnostica/confronto_produzione.py:25–59`; `audit_confronto.py`, funzione `dettagli_hint`.

Sono rimasti invariati worker 3/2/3/2, derivazione dei semi, pipeline a due fasi, parametri di ricerca, modelli, filtri e concessioni. Varianti X/Y e suggerimento lineare spenti. L’ordine resta quello originale in queste prove. Riferimenti ordinari già disponibili, non rifatti. Il tempo di generazione è quello monotono interno da tempo_ms; la parete esterna è conservata separatamente nel CSV.

| Caso / seme | Prova | Piano | Gradino | Generazione (s) | Ritorno del piano da D (s dall’avvio) | Giudice |
| --- | --- | --- | --- | ---: | ---: | --- |
| BR-A09/101 | produzione ordinaria, riferimento f43ebb1 | no, UNKNOWN | — | 57,226 | — | n/a: nessun piano |
| BR-A11/101 | produzione ordinaria, riferimento f43ebb1 | no, UNKNOWN | — | 56,975 | — | n/a: nessun piano |
| BR-A19/101 | produzione ordinaria, riferimento f43ebb1 | no, UNKNOWN | — | 57,229 | — | n/a: nessun piano |
| E05/101 | produzione ordinaria, riferimento f43ebb1 | no, UNKNOWN | — | 57,230 | — | n/a: nessun piano |
| BR-A09/101 | solo tempi | no, UNKNOWN | — | 177,256 | — | n/a: nessun piano |
| BR-A11/101 | solo tempi | no, UNKNOWN | — | 177,246 | — | n/a: nessun piano |
| BR-A19/101 | solo tempi | no, UNKNOWN | — | 177,165 | — | n/a: nessun piano |
| E05/101 | solo tempi | no, UNKNOWN | — | 177,234 | — | n/a: nessun piano |
| BR-A09/101 | stessi tempi + hint del penultimo passo in D | no, UNKNOWN | — | 177,265 | — | n/a: nessun piano |
| BR-A11/101 | stessi tempi + hint del penultimo passo in D | no, UNKNOWN | — | 177,295 | — | n/a: nessun piano |
| BR-A19/101 | stessi tempi + hint del penultimo passo in D | sì | AB_7 | 177,226 | 70,323 | FALLISCE: solo generazione oltre 60 s; 0 altre violazioni |
| E05/101 | stessi tempi + hint del penultimo passo in D | no, UNKNOWN | — | 177,267 | — | n/a: nessun piano |

Il solo tempo esteso dà **0/4**; aggiungendo l’hint intermedio si trova **1/4**, BR-A19/D. Questa è una sufficienza osservata di tempo+fonte dell’hint su BR-A19, **non** la dimostrazione che il solo hint recuperi il caso entro il budget ordinario o che spieghi gli altri tre casi. Completato lo stesso gruppo di quattro prove, non ho avviato ulteriori esperimenti su ordine, filtri o altri parametri, applicando lo stop richiesto al primo fattore con un effetto osservato. La causa resta non isolata su BR-A09, BR-A11 ed E05.

Per BR-A19: il candidato usato è il numero 1, pubblicato dopo **35,401 s del solve integrale**; il solve termina naturalmente dopo **54,104 s**, cioè circa **18,703 s dopo la pubblicazione**. Dai log del supervisore la pubblicazione si colloca fra **50,481 e 51,482 s** della generazione: è un intervallo ricostruito, non un istante assoluto registrato. D arriva al coordinatore a 70,323 s, mentre A/B/C terminano UNKNOWN verso 177 s; il coordinatore attende A fino alla scadenza estesa e consegna a 177,226 s. Il giudice immutato segnala una violazione di generazione e nessuna violazione nutrizionale, strutturale o delle scelte. Il piano consegnato e il verdetto originali sono salvati, senza accorciare tempo_ms per farlo passare. Fonti: log e risultato BR-A19/hint; attesa in `due_fasi_calcio.py:377–389`, parametri in `ab.py:299–318`.

Un errore nella sola scrittura del riepilogo di BR-A19 (motivo=null nel piano, letto come dizionario) è avvenuto **dopo** il salvataggio di piano e giudizio. Non ho rifatto la generazione: tempo interno, risultati e log sono intatti; parete del supervisore e valore numerico del carico non conservati sono indicati come mancanti nel CSV. I controlli di corrente/coperchio/carico erano stati superati. Corretta soltanto questa scrittura nel nuovo script diagnostico. Il file ERRORE originale resta nel pacchetto dati. E05 è stata eseguita separatamente una sola volta per completare la serie.

### 3. I cinque casi rimasti non trovati

Conteggi ottenuti ricostruendo i modelli originali C/D, **senza risolverli**. ID ricetta distinti sull’unione delle caselle dei sette giorni, dopo dieta/esclusioni, Italia, salute/occasioni, strumenti, trasportabilità, tempo individuale e divieti unari del modello. Un avanzo privo di una preparazione precedente compatibile nei due giorni ammessi è escluso. Sono disponibilità individuali, non garanzie che tutti i piatti siano combinabili nella stessa settimana o nello stesso pasto. `catalogo.py:65–82`; `ab.py:135–144,174–198,236–248`; `modello.py:162–170`; `diagnostica/audit_confronto.py`, funzione `conta`.

Ordine dei conteggi per ruolo: **colazione / primo / secondo / contorno / piatto unico / spuntino**. Piatto unico è un sottoinsieme di primi/secondi con proteina+base amidacea, non una nuova ricetta da sommare agli altri. Le colazioni composte sono indicate separatamente: componenti latte/base/frutta; le loro combinazioni sono alternative alla singola ricetta di colazione, non piatti del catalogo aggiuntivi. Gruppi proteici: **rossa / bianca / pesce / uova / legumi / formaggi**; gruppo assegnato come nel conteggio delle quote, solo per le portate principali. Quote esenti e minimi effettivi sono conservati nei dati JSON. Nessun minimo di formaggi è richiesto. `metadati.py:23–32`; `quote.py:5–35`; `vincoli_settimana.py:57–77`.

| Caso / gradino | Profilo (giorni 1–7) | Passo che blocca / prova | Ricette distinte per ruolo | Componenti colazione latte/base/frutta | Ricette per gruppo proteico | Distinti necessari con max 2 / limiti effettivi |
| --- | --- | --- | --- | --- | --- | --- |
| BR-A13/101, D | 4483 kcal; pescetariano; nessuna esclusione/allergia; cucina 1,2,3,4,5,6,7; pranzi fuori nessuno; spuntini flessibili → 2–3; cena 45 min; strumenti forno,microonde | 07-minimi → varieta: UNKNOWN a scadenza 60 s, **non** INFEASIBLE | 45 / 58 / 137 / 96 / 27 / 51 | 10 / 8 / 34 | 0 / 0 / 79 / 18 / 56 / 0 | Max2: ≥4 colazioni, ≥7 principali, ≥7–11 spuntini. Effettivi D: ≥3 colazioni, ≥14 principali, ≥5–7 spuntini. |
| BR-A17/101, D | 4925 kcal; onnivoro; nessuna esclusione/allergia; cucina 1,2,3,4,5,6,7; pranzi fuori nessuno; spuntini flessibili → 2–3; cena 40 min; strumenti forno,frullatore | 06-struttura → porzioni: UNKNOWN a scadenza 60 s, **non** INFEASIBLE | 45 / 64 / 189 / 95 / 33 / 51 | 10 / 8 / 34 | 20 / 39 / 79 / 17 / 56 / 0 | Max2: ≥4 colazioni, ≥7 principali, ≥7–11 spuntini. Effettivi D: ≥3 colazioni, ≥14 principali, ≥5–7 spuntini. |
| BR-C17/101, D | 3971 kcal; onnivoro; nessuna esclusione/allergia; cucina 1,2,3,4,5,6,7; pranzi fuori nessuno; spuntini 0 → 2 per regola kcal; cena 40 min; strumenti forno,frullatore | 07-minimi → varieta: UNKNOWN a scadenza 60 s, **non** INFEASIBLE | 45 / 64 / 189 / 95 / 33 / 51 | 10 / 8 / 34 | 20 / 39 / 79 / 17 / 56 / 0 | Max2: ≥4 colazioni, ≥7 principali, ≥7 spuntini. Effettivi D: ≥3 colazioni, ≥14 principali, ≥5 spuntini. |
| E06/101, D | 5000 kcal; onnivoro; nessuna esclusione/allergia; cucina 1,2,3,4,5,6,7; pranzi fuori nessuno; spuntini flessibili → 2–3; cena 40 min; strumenti piano cottura,forno | 06-struttura → porzioni: UNKNOWN a scadenza 60 s, **non** INFEASIBLE | 45 / 63 / 189 / 95 / 32 / 51 | 10 / 8 / 34 | 20 / 39 / 79 / 17 / 55 / 0 | Max2: ≥4 colazioni, ≥7 principali, ≥7–11 spuntini. Effettivi D: ≥3 colazioni, ≥14 principali, ≥5–7 spuntini. |
| BR-E06/101, C | 2801 kcal; pescetariano; lattosio assoluto, uova allergia; cucina 1,2,4,6,7; pranzi fuori 2; spuntini 1; cena 15 min; strumenti frullatore | 07-porzioni → varieta: UNKNOWN a scadenza 60 s, **non** INFEASIBLE | 24 / 51 / 88 / 79 / 17 / 38 | 3 / 8 / 34 | 0 / 0 / 50 / 0 / 51 / 0 | Max2: ≥4 colazioni, ≥5 principali freschi con avanzi (7 senza esenzioni), ≥4 spuntini. Effettivi C: ≥3 colazioni, ≥10 principali freschi, ≥3 spuntini. |

I numeri necessari sono **limiti inferiori per categorie**, non un numero esatto di primi/secondi/contorni: dipende dalla scelta fra piatto unico, secondo+contorno e completo. Per il confronto richiesto a max2: ceil(7/2)=4 colazioni, ceil(14/2)=7 principali senza l’esenzione avanzi, ceil(7×spuntini/2) per gli spuntini. Con BR-E06 ci sono almeno 10 principali preparati/pronti nei cinque giorni di cucina: ceil(10/2)=5 ricette fresche; gli altri quattro pasti possono essere avanzi. Fonte dell’esenzione: `vincoli_settimana.py:19–32,66–74`; `varieta.py:12–14`.

**Il max2 non è il limite applicato in questi C/D:** la concessione porta la varietà generale e delle combinazioni di colazione a 3 (`ab.py:89`, `varieta_colazioni.py:32`), ma resta il massimo di una preparazione per ricetta principale (`regole.py:99`, `vincoli_settimana.py:63`) e tre per spuntino (`regole.py:100`, `vincoli_settimana.py:64`). Ne derivano i limiti effettivi indicati nella tabella; il pane semplice e i singoli componenti di colazione hanno le esenzioni previste (`ab.py:95`, `varieta.py:7–12`). In ciascuno dei cinque casi ci sono inoltre 2 ricette principali senza gruppo di quota. Le disponibilità giornaliere/casella sono nel CSV allegato; i conteggi non dimostrano una soluzione, né dimostrano che manchi una ricetta specifica.

Dati e riproduzione: `Confronto scala e produzione — prove.csv`, `Confronto scala e produzione — piatti ammessi.csv`, `Confronto scala e produzione — dati.zip`; script nuovi `diagnostica/confronto_produzione.py` e `diagnostica/audit_confronto.py`. Configurazioni esatte e richieste nel pacchetto, senza varianti X/Y o LP. Le otto generazioni hanno tutte superato i controlli di alimentazione; nessuna ripetizione per batteria. Non sono state effettuate nuove prove su ordine o filtri dopo l’effetto osservato dell’hint, né nuove corse sui cinque non trovati.

**Conclusione (cinque righe).**
I quattro menu diagnostici appartengono anche al modello originale: la loro esistenza è verificata, con ausiliari originali e regole intatte.
Il solo tempo esteso non recupera nessuno dei quattro; tempo più hint intermedio recupera BR-A19/D, non gli altri tre.
BR-A19 pubblica il candidato in 35,401 s di solve, restituisce D a 70,323 s e viene consegnato a 177,226 s: il giudice boccia soltanto il tempo di generazione.
Non è isolata una causa unica per tutti e quattro: le differenze di worker, ricerca e rappresentazione restano distinte dai fattori misurati.
I cinque casi restanti sono tutti UNKNOWN a scadenza, senza prova di impossibilità; i conteggi di ricette sono condizioni necessarie, non prove di fattibilità.
