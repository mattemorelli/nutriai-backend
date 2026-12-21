# Punto C3 — Precontrollo di capacità e ricerca con budget

## Correzione provata

Ho scelto l'opzione (b) in `9588490`. Con calendario «tutti», anche implicito, i gradini partono senza il rilassamento esteso. Il modello applica il tetto e la controprova continua a richiedere un piano verificato sopra il tetto per comunicare una cifra. Con i pasti scelti, il coordinatore assegna fino a un secondo al precontrollo che decide se cercare con gli spuntini aggiunti. Una verifica anticipata rimane necessaria per prendere questa decisione prima di costruire i modelli. I tetti, i gradini, le concessioni e i semi usati dal risolutore sono quelli già in uso.

`1596bea` associa `FOTO_LANCIO` allo SHA-256 `029f6ba91bc5979e824fd16be12038a56900c4f61cad92326a0a4aeae4f68edf`. `ba69906` ha cambiato nella fotografia solo l'impronta di `fabbisogno.js`. Ho mantenuto il digest esplicito perché il caricamento continui a rifiutare fotografie diverse. `3a4ed70` registra la classificazione già presente in locale per rendere il caricamento riproducibile anche da un checkout pulito. La classificazione coincide con quella precedente salvo il digest a cui è associata.

## Q8

| Percorso | Prima | Dopo |
|---|---|---|
| «Tutti» con budget, calendario esplicito e implicito | 2 test falliti sul precontrollo anticipato | 2 passati, cifra di 1,10 € verificata |
| Pasti scelti con e senza budget | 2 test falliti sul limite di 4 s | 2 passati con finestra di 1 s |
| Caricamento di `FOTO_LANCIO` | SHA-256 non corrispondente | Fotografia corrente caricata e copia alterata rifiutata |
| Classificazione in un checkout pulito | File assente nel commit | Fotografia caricata usando il file nel commit `3a4ed70` |

53 test Python mirati superati, compresi quelli per la cifra minima, gli spuntini e il contratto del replay 3b. I log Q8 sono nella [cartella delle prove](../../banco/risultati/2026-12-21-punto-C3).

## Budget · 12 repliche isolate

Ogni replica ha chiamato `esegui` e `verifica` di `banco/esegui-budget.js` in un processo distinto, in sequenza sotto `caffeinate -dimsu`. Seme 101, settimana 2026-12-14, calendario «tutti», soglie 4,07, 4,75 e 6,58 €/1.000 kcal. I tempi sono a parete.

| Caso | Replica 1 (s) | Replica 2 (s) | Replica 3 (s) | Piani | Soglia |
|---|---:|---:|---:|---:|---:|
| P26 media | 35,022 | 24,971 | 35,560 | 3/3 | ≥2/3 |
| P35 bassa | 56,824 · inconclusa | 56,797 | 56,800 | 2/3 | ≥1/3 |
| P05 media | 45,580 | 45,966 | 45,204 | 3/3 | ≥2/3 |
| P35 media | 56,795 | 56,834 | 56,828 | 3/3 | ≥2/3 |

11 piani, una ricerca inconclusa, zero violazioni, zero errori e massimo 56,834 s. I tre piani di P26 media sono in AB_0. Le repliche 1 e 3 hanno gli stessi giorni del riferimento `0712b1f`, mentre la replica 2 produce giorni diversi. I due piani di P35 bassa, entrambi in AB_6, hanno gli stessi giorni del riferimento. La ricerca concorrente con un limite a parete continua a variare a input uguale, come già visto in C2 anche sul riferimento. L'identità completa dell'output richiesta non è verificata.

[JSON e verifiche budget](../../banco/risultati/2026-12-21-punto-C3/budget-1) · [Confronto delle impronte dei giorni](../../banco/risultati/2026-12-21-punto-C3/impronte-budget.log)

## Sicurezza · archivio di capacità

Il caricamento della fotografia corrente passa. Rimane un problema distinto per 20 manifesti storici che dichiarano il digest precedente e puntano allo stesso percorso. Ho riprodotto il rifiuto del caricatore e ho estratto la fotografia da `ba69906^`, controllandone il digest prima di usarla. Il banco ha letto una copia temporanea dei manifesti con il solo percorso di questi 20 record aggiornato ai byte storici. Le richieste, i piani, i digest e i criteri del banco sono quelli originali. La prova include anche l'archivio della diagnosi 3b.

Il primo avvio si è fermato perché la copia temporanea reindirizzava anche i percorsi dei riepiloghi di cambio pasto e sgarro. Ho corretto il lanciatore per passare al banco solo la nuova radice dei manifesti, mantenendo i percorsi originali dei riepiloghi. Il controllo leggero ha riletto 300 richieste di pasti scelti, 72 con pasti fuori e 108 con pasti liberi prima di riavviare la verifica.

Il banco ha verificato 467 richieste distinte e 1.178 piani salvati, di cui 314 con pasti scelti e 22 con budget. Zero falsi impossibili e zero file mancanti. Il controllo più lungo è durato 4,021 s, con le finestre previste dal banco di capacità.

[Controllo dei byte storici](../../banco/risultati/2026-12-21-punto-C3/fotografia-archivi.log) · [Riproduzione della verifica](../../banco/risultati/2026-12-21-punto-C3/capacita-archivi.py) · [Risultato](../../banco/risultati/2026-12-21-punto-C3/capacita.json)

## P09 e P22 · pranzo e cena

Sei corse in sequenza con `node banco/esegui-calendario.js --profili Pxx --scelte pranzo_e_cena --semi NNN`, una per seme e profilo, sotto `caffeinate -dimsu`. Tutte hanno restituito `UNKNOWN` con chiusura `tempo_esaurito`. Il banco ha segnalato solo il criterio di esito inconcluso.

| Profilo | Seme 101 (s) | Seme 202 (s) | Seme 303 (s) | Esiti richiesti |
|---|---:|---:|---:|---:|
| P09 | 57,069 | 57,106 | 57,191 | 0/3 impossibilità dimostrate |
| P22 | 57,234 | 57,164 | 57,183 | 0/3 piani |

Il checkpoint diretto di `505df10` registra `UNKNOWN` su tutti e sei gli stessi casi. Nella catena del banco, il diff fra `505df10` e `ba69906` mostra solo l'aggiornamento dell'impronta di `fabbisogno.js` nella fotografia. Gli esiti positivi del 3b provengono dal replay integrale, che prova entrambi i calendari al gradino più largo con impostazioni di ricerca dedicate. Il banco diretto in ciascuna delle sei corse è entrato nel percorso a due fasi dopo i primi solve integrali di AB_0 e AB_6, senza una soluzione o una prova da quei solve.

[Sei corse dirette C3](../../banco/risultati/2026-12-21-punto-C3/calendario-1-misure.jsonl) · [Checkpoint diretto precedente](../../banco/risultati/2026-12-21-punto-C3/calendario-storico-diretto.log)

### Secondo tentativo · rilancio appaiato

Ho ripetuto il primo seme mancato per ciascun profilo sul candidato, poi sul controllo `ba69906` in un checkout separato con la stessa classificazione. Questo verifica se il banco diretto recupera gli esiti al rilancio e se la finestra originale del precontrollo li produce con lo stesso input. Le quattro corse sono state seriali con lo stesso comando e sotto `caffeinate -dimsu`.

| Profilo e seme | Candidato C3 | Controllo `ba69906` |
|---|---|---|
| P09/101 | `UNKNOWN` · 57,193 s | `UNKNOWN` · 57,239 s |
| P22/101 | `UNKNOWN` · 57,219 s | `UNKNOWN` · 57,193 s |

[Esiti appaiati](../../banco/risultati/2026-12-21-punto-C3/serie-calendario-controllo.log) · [JSON del controllo su ba69906](../../banco/risultati/2026-12-21-punto-C3/calendario-baseline)

## Esito

Il candidato supera le quattro soglie budget e la verifica di capacità. Il banco diretto manca gli esiti richiesti per entrambi i profili anche nel secondo tentativo. Il controllo prima della correzione riproduce lo stesso limite già osservato su `505df10`. Ho quindi ripristinato il codice di ricerca con `git revert` in `a2c9a28`, come richiesto. Il confronto con `ba69906` verifica il ripristino esatto del coordinatore e dei suoi test.

Il digest corretto `1596bea` e la classificazione associata `3a4ed70` sono verificati separatamente. `ab02cb7` registra i resoconti B, C e C2.
