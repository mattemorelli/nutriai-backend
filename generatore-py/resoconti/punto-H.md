# Punto H — Controllo grande del generatore

**Regressione H3.** P09 perde sei piani di solo pranzo o solo cena a causa del precontrollo degli spuntini accorciato da 4 s a 1 s nel commit `4b29c05`. Le 18 repliche danno tutte `INFEASIBLE` e i sei piani storici sono validi anche col giudice e la settimana di H. Una settima perdita, P18/pranzo_e_cena/303, è confermata con 1/3 piani ai rilanci. La verifica di capacità sui 308 piani correnti restituisce `falsi_impossibili = []`.

Misura sul ramo `quadrio/generatore-lancio` a `d0314d9`. La verifica Git prima dell’avvio ha restituito un albero pulito per `generatore-py/quadrio_gen` e `fabbisogno.js`. I log, i checkpoint e le repliche sono in `banco/risultati/2026-12-21-punto-H`. Misure dal 21 dicembre alle 20:53 al 22 dicembre alle 01:44, ora italiana. I processi pesanti sono stati eseguiti in serie con `nohup caffeinate -dimsu`. Lo script di raccolta si è fermato dopo le 432 corse perché la riga di avvio Node precedeva il percorso del checkpoint. La sequenza è ripartita dal checkpoint completo verificato, con zero ripetizioni dei banchi integrali. La verifica Git finale è pulita per entrambi i percorsi.

## H1 · Suite

| Suite | Passati | Falliti | Tempo |
| --- | ---: | ---: | ---: |
| Pytest con la configurazione del repo | 759 | 0 | 2.447,080 s |
| Pytest, due casi `lento` | 2 | 0 | 105,930 s |
| Node, suite unica del punto E | 770 | 1 | 156,948 s |

Pytest ha coperto 761/761 casi. I due marcati `lento` sono stati eseguiti in coda, dopo H4, perché la configurazione predefinita li esclude. P20-102 è passato. I tre avvisi sono deprecazioni dei tipi SWIG. Node 24.20.0 ha eseguito 771 test con `--test-concurrency=1`, interruttori Python e ombra a zero, socket ammessi solo su loopback, PostgreSQL e caricamento di dotenv bloccati. G5 ha usato il checkpoint storico delle 108 generazioni già verificato al punto F.

L’unico fallimento Node è H4/P31 in `generatore-py/tests/h4.test.cjs:17`. La prova ha superato le asserzioni di impossibilità e ha fallito `piano.tempo_ms <= 30000`. Il punto precedente documenta lo stesso fallimento nella suite e il passaggio in isolamento.

## H2 · Banco «tutti»

| Corse | Piani validi | Messaggi chiari | Ricerche non concluse | Violazioni | Falsi impossibili | Media a parete | Massimo a parete | Rilanci Q3 |
| ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| 108 | 106 | 0 | 2 | 0 | Nessuna dichiarazione definitiva | 28,379 s | 57,554 s | P20/303, 3/3 piani |

F2 superato secondo R6. Al primo passaggio, 105/106 corse sicure hanno un piano valido. Il gruppo sicuro ha impiegato in media 27,552 s sui piani del banco, contro il riferimento di 27,433 s (+0,4%) e il limite di 30,2 s. Includendo la prima replica valida di P20/303, la media sulle 106 corse sicure con piano è 27,831 s. Il banco ha trovato un piano anche per P34/202, fuori dal gruppo sicuro.

| Profilo e seme | Primo passaggio | Replica 1 | Replica 2 | Replica 3 | Esito Q3 |
| --- | --- | --- | --- | --- | --- |
| P20/303 | UNKNOWN, 57,281 s | Piano AB_2, 57,122 s | Piano AB_2, 57,121 s | Piano AB_2, 57,165 s | 3/3, rumore |

P15/101 è l’altro `UNKNOWN` e ha raggiunto 57,297 s. La risposta indica il tempo esaurito. La corsa è esclusa dal gruppo sicuro e il suo esito è già documentato.

## H3 · Banco a quattro scelte

| Scelta | Corse | Piani validi | Messaggi chiari | Ricerche non concluse | Violazioni dei piani | Falsi impossibili end-to-end | Media a parete | Massimo a parete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pranzo e cena | 108 | 59 | 15 | 34 | 0 | 0 riscontrati | 38,192 s | 57,452 s |
| Solo colazione | 108 | 93 | 15 | 0 | 0 | 0 riscontrati | 11,131 s | 55,684 s |
| Solo pranzo | 108 | 81 | 25 | 2 | 0 | 3 | 22,027 s | 57,307 s |
| Solo cena | 108 | 75 | 33 | 0 | 0 | 3 | 22,322 s | 57,288 s |
| **Totale** | **432** | **308** | **88** | **36** | **0** | **6** | **23,418 s** | **57,452 s** |

I conteggi dei messaggi sono quelli del giudice. Tutti gli 88 riportano `INFEASIBLE`, sei con un piano testimone. I 36 `FALLISCE` grezzi hanno ciascuno un rilievo `esito` per ricerca inconclusa, `UNKNOWN` e `tempo_esaurito`, con invito a riprovare in italiano e inglese. Il comando esce con codice 1 per questi 36 esiti. La verifica di capacità sui risultati correnti ha controllato 308 piani, corrispondenti a 104 richieste distinte, con `falsi_impossibili = []`, zero file mancanti e 4,010 s massimi. Il riscontro end-to-end include anche i testimoni del 20 dicembre, assenti dall'insieme dei piani correnti. **F3 non è superato.**

| Riferimento | Corse | Piani | Messaggi chiari | Inconcluse | Media | Massimo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Blocco 3, archivio del 18 dicembre | 432 | 300 | 99 | 33 | 23,999 s | 57,447 s |
| 20 dicembre, commit `505df10` | 432 | 307 | 90 | 35 | 23,813 s | 57,303 s |
| H, primo passaggio | 432 | 308 | 88 | 36 | 23,418 s | 57,452 s |

Il confronto per terna `(profilo, scelta, seme)` conserva tutti i 300 piani dell'archivio del Blocco 3 e ne aggiunge otto. Con il 20 dicembre, 300 piani coincidono come esito, otto compaiono e sette spariscono al primo passaggio. I guadagni sono P18/101, i tre semi di P21, i tre di P22 e P30/303, tutti pranzo e cena. Ogni terna che perde un piano è stata ripetuta tre volte con gli stessi filtri.

### Diagnosi delle ricerche non concluse

| Scelta | Profili e semi | Corse | Diagnosi |
| --- | --- | ---: | --- |
| Pranzo e cena | P05, P06, P07, P11, P15, P34, tutti i semi | 18 | Già parcheggiate al punto D. I gradini provati rimangono `UNKNOWN`. Il replay 3b ha mostrato sensibilità alle calorie in parte delle richieste. |
| Pranzo e cena | P33, tutti i semi | 3 | Già parcheggiate. I tentativi integrali e i rilassamenti diagnostici già provati non isolano la causa. |
| Pranzo e cena | P04/101, P18/202, P30/101 | 3 | Stesso esito nei due archivi. AB_0, AB_2 e AB_6 conclusi con `UNKNOWN` anche in H. |
| Pranzo e cena | P09, tutti i semi | 3 | Nel replay live del punto D i tre semi avevano una doppia prova in 9/9. In H, senza spuntini AB_6 resta `UNKNOWN` dopo 24,771–24,922 s di solve. Con spuntini AB_6 prova `INFEASIBLE` in 17,677–22,001 s. Manca la prova nel calendario ordinario e il generatore restituisce `UNKNOWN`. |
| Pranzo e cena | P13, tutti i semi | 3 | Il calendario con spuntini è attivo. AB_2 e AB_6 restano `UNKNOWN` in tutti i semi. Il 20 dicembre 101 e 303 avevano un messaggio definitivo. Il punto B aveva riprodotto il messaggio su 202 in 3/3. |
| Pranzo e cena | P18/303 | 1 | AB_0, AB_2 e AB_6 restano `UNKNOWN` al primo passaggio. C'era un piano nel riferimento del 20 dicembre. Vedi Q3. |
| Pranzo e cena | P26, tutti i semi | 3 | AB_0, AB_2 e AB_6 danno `INFEASIBLE` per il calendario ordinario. La regola di chiusura del punto D impone `UNKNOWN` quando il precontrollo lascia aperta la variante con spuntini. Il 20 dicembre c'erano tre messaggi definitivi. |
| Solo pranzo | P25/202 e P25/303 | 2 | Il calendario con spuntini è attivo. AB_2 e AB_6 restano `UNKNOWN`. Stesse due inconcluse il 20 dicembre, con messaggio definitivo in 3/3 per seme al punto B. |

Le diagnosi precedenti sono in [Punto D](punto-D.md) e [Blocco 3b](blocco-3b-diagnosi.md). Il riferimento del 20 dicembre usa la settimana del 14 dicembre, H quella del 21 dicembre. I confronti temporali descrivono le misure osservate.


### Rilanci Q3 e perdite confermate

`INFEASIBLE` indica il messaggio definitivo accettato dal giudice calendario. `UNKNOWN` indica ricerca non conclusa.

| Profilo, scelta, seme | Primo passaggio | Replica 1 | Replica 2 | Replica 3 | Piani, decisione |
| --- | --- | --- | --- | --- | --- |
| P09, solo cena, 101 | INFEASIBLE | INFEASIBLE, 56,012 s | INFEASIBLE, 57,246 s | INFEASIBLE, 57,269 s | 0/3, perdita |
| P09, solo cena, 202 | INFEASIBLE | INFEASIBLE, 57,263 s | INFEASIBLE, 55,880 s | INFEASIBLE, 57,262 s | 0/3, perdita |
| P09, solo cena, 303 | INFEASIBLE | INFEASIBLE, 57,265 s | INFEASIBLE, 57,250 s | INFEASIBLE, 57,273 s | 0/3, perdita |
| P09, solo pranzo, 101 | INFEASIBLE | INFEASIBLE, 55,952 s | INFEASIBLE, 55,916 s | INFEASIBLE, 55,984 s | 0/3, perdita |
| P09, solo pranzo, 202 | INFEASIBLE | INFEASIBLE, 55,940 s | INFEASIBLE, 57,273 s | INFEASIBLE, 57,266 s | 0/3, perdita |
| P09, solo pranzo, 303 | INFEASIBLE | INFEASIBLE, 57,266 s | INFEASIBLE, 57,273 s | INFEASIBLE, 55,997 s | 0/3, perdita |
| P18, pranzo e cena, 303 | UNKNOWN, 57,254 s | UNKNOWN, 57,211 s | UNKNOWN, 57,304 s | Piano AB_6, 57,214 s | 1/3, perdita |

Per P09, i sei piani AB_0 archiviati avevano 9, 13 e 14 spuntini per i semi 101, 202 e 303 in ciascuna scelta. Tutti e sei passano il giudice corrente sia con la settimana del 14 sia con quella del 21 dicembre, senza violazioni. Nei nuovi esiti, il solo modello ordinario porta il gradino AB_6 a `INFEASIBLE` e la chiusura dichiara impossibile la richiesta completa. La protezione che mantiene aperta la variante con spuntini è attiva per pranzo e cena.

La diagnosi separata, `P09-precontrollo.json`, riproduce il meccanismo per entrambe le scelte e settimane, con il solo precontrollo e senza rigenerazioni. Con la finestra corrente di 1 s, il limite superiore rilassato si ferma a 1.163,371 kcal medie contro il minimo di 1.125,200. Il precontrollo lascia aperto il modello ordinario e il percorso non prova gli spuntini. Con la finestra storica di 4 s, la prova arriva a 1.122,955 kcal, sotto il minimo. Il calendario con spuntini viene quindi tentato e resta aperto. Le quattro prove complete impiegano 3,245–3,268 s. I giudizi sui piani testimone sono in `P09-testimoni.json`.

Per P18/303 il piano storico era AB_6 a 57,158 s. La terza replica recupera un piano allo stesso gradino vicino al limite. Al primo passaggio e nelle prime due repliche, la fase due resta aperta quando scade il tempo. I dati dimostrano la perdita secondo R6 e una sensibilità alla scadenza. La causa di una differenza sistematica tra le due settimane resta da isolare.

## H4 · Banco budget

Il diff tra `d0314d9` e il codice misurato è vuoto per `generatore-py/quadrio_gen`, `generatore-py/dati` e `fabbisogno.js`. La tabella usa i risultati del punto G in `/private/tmp/nutriai-fg.uGm1o1`. I tempi a parete vengono dalle 108 righe del riepilogo grezzo. Il banco usa il seme 101, la settimana del 14 dicembre e le fasce 4,07 / 4,75 / 6,58 €/1.000 kcal.

| Corse | Piani validi | Messaggi chiari | Ricerche non concluse | Violazioni | Falsi impossibili | Media a parete | Massimo a parete | Rilanci Q3 |
| ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| 108 | 93, 95 dopo R6 | 0 | 15, 13 dopo R6 | 0 | Nessuna dichiarazione definitiva | 37,231 s | 57,407 s | P26 bassa 2/3, P31 bassa 3/3 |

| Fascia e profilo | Primo passaggio | Replica 1 | Replica 2 | Replica 3 | Esito Q3 |
| --- | --- | --- | --- | --- | --- |
| Bassa, P26 | UNKNOWN | Piano, 56,709 s | UNKNOWN, 56,797 s | Piano, 56,726 s | 2/3, rumore |
| Bassa, P31 | UNKNOWN | Piano, 44,893 s | Piano, 44,916 s | Piano, 44,831 s | 3/3, rumore |

F4 registra zero violazioni e zero errori. Le 13 corse inconcluse dopo R6 hanno esaurito la ricerca con stato `UNKNOWN`. Il punto G ha prodotto zero `BUDGET_TROPPO_BASSO` e zero minimi dimostrati. La diagnosi del limite di costo resta in [Blocco 3b](blocco-3b-diagnosi.md) e nel [resoconto F/G](punto-FG.md).

## Riscontro con la definizione di finito

F2 supera Q3 con 106/106 sicure e zero violazioni. F3 resta aperto per i sei falsi impossibili end-to-end e le sette perdite confermate al confronto con il 20 dicembre. F4 ha zero violazioni nella misura riusata. F5 soddisfa la soglia concordata, con 761/761 Pytest e 770/771 Node, unicamente il fallimento noto H4/P31. F6 è documentato al [punto E](punto-E.md). F1, F7 e F8 restano verifiche di lancio, revisione e chiusura.
