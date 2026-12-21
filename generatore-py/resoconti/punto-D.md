# Punto D · Esiti del generatore per pranzo e cena

Riferimento di partenza `4b29c05`. Alla ripresa, `fe90adf` conteneva già la correzione per le prove del solo calendario ordinario. Le repliche sono processi distinti di `node banco/esegui-calendario.js --scelte pranzo_e_cena --profili Pxx --semi NNN`, eseguiti in sequenza sotto `caffeinate -dimsu`. I tempi per replica vengono dal campo `parete_ms` dei checkpoint. Il giudizio e il contenuto della risposta vengono dai JSON dei piani.

## Perché il replay 3b arrivava più lontano

Nel banco vero precedente, i modelli integrali iniziali usavano tre worker con ricerca interallacciata. Entrambi i profili entravano nella ricerca in due fasi dopo il primo integrale di AB_6. Il precontrollo lasciava lo stato senza spuntini, quindi gli spuntini non avevano una finestra di ricerca. Il replay offline risolveva al gradino AB_6 con sei worker e parametri diversi, in entrambi i calendari. P22/202 e P22/303 avevano anche un suggerimento completo dai piani archiviati.

| Profilo e seme | Parete prima, s | Costruzione AB_0, s | Integrale AB_0, s | Integrale AB_6, s | Esito AB_6 | Chiamate CP-SAT AB_6 |
|---|---:|---:|---:|---:|---|---:|
| P09/202 | 57,039 | 1,097 | 25,795 | 25,616 | UNKNOWN | 41 |
| P22/202 | 57,085 | 1,202 | 26,644 | 24,305 | UNKNOWN | 10 |

Per P09/202 AB_0 dà `INFEASIBLE` e termina a 28,389 s. L'esito riguarda il gradino stretto e il calendario senza spuntini. Non basta per escludere un piano. Per P22/202, AB_0 usa inoltre 23,781 s nella prima fase e 3,731 s nella seconda. I JSON originali sono negli archivi dei due rilanci diretti. [Indici dei rilanci](../../banco/risultati/2026-12-21-punto-D)

## Due tentativi

1. **Portare in produzione la ricerca del replay.** Gradino più permissivo, sei worker, modello integrale di sola fattibilità in entrambi i calendari, con tempo riservato agli spuntini. P09/202 prova entrambi i calendari in 27,761 s (solve 7,557 e 16,413 s), P22/101 trova il piano verificato in 26,421 s (solve 13,969 e 8,731 s). La ricerca a portfolio del replay resta concorrente senza interallacciamento. Inoltre il solo timeout del solutore può sforare, come documenta il replay budget P09.
2. **Ricerca interallacciata con scadenza esterna.** Nella prima ripartizione (21 s e 29 s), P09/202 raggiunge `INFEASIBLE` con spuntini e resta `UNKNOWN` senza. P22/101 passa in 27,718 s, con 5,616 s di solve nella modalità con spuntini. La misura del primo tentativo supervisionato assegna 29 s alla modalità senza spuntini e 26 s alla modalità con spuntini. In questo pilota P09/202 dà la doppia prova in 41,528 e 42,991 s. P22 passa ai tre semi in 34,851, 34,817 e 37,471 s.

Il percorso si usa per `pranzo_e_cena` senza budget, quando il precontrollo lascia aperta la ricerca e il limite superiore aritmetico supera il minimo settimanale di al più il 18%. Il 18% è una soglia di instradamento scelta per comprendere i margini misurati di P09 e P22 (2,7% e 16,8%). Le finestre includono costruzione e supervisione e rientrano nella scadenza del coordinatore. Il caso con zero pasti attivi resta sul percorso ordinario.

Il modello mantiene tutte le regole del gradino, la varietà delle colazioni e il ricontrollo del calcio. L'ordine fisso della prova non dipende dal seme della richiesta. Quando il calendario senza spuntini resta aperto, la ricerca con spuntini usa il seme richiesto. Per una doppia prova integrale, il codice pubblica `VINCOLI_INCOMPATIBILI` e `ricerca_esaurita: true`. La prova del solo calendario ordinario lascia la ricerca non conclusa se il precontrollo ha lasciato aperti gli spuntini. Il messaggio per i pasti scelti invita a riprovare.

## Diagnosi delle 35 richieste ancora aperte in 3b

| Gruppo | Corse | Prove già disponibili e decisione |
|---|---:|---|
| Pranzo e cena, sensibilità alle calorie | 18 | P05, P06, P07, P11, P15 e P34. Togliere il gruppo calorie ha dato testimoni in parte dei replay. Il limite superiore esteso supera il minimo richiesto. La disattivazione delle calorie serve solo alla diagnosi. |
| Pranzo e cena, nessuna causa isolata | 3 | P33. Il rilassamento calorico e la rimozione del solo minimo di calcio non hanno prodotto un testimone. I dati non permettono una conclusione. |
| Budget con testimone sopra tetto | 12 | P06, P07, P13, P20, P25, P34, due fasce ciascuno. I limiti inferiori sono sotto i tetti. Il replay ha già provato la ricerca integrale in minimizzazione con tetto e suggerimenti quando disponibili. Il testimone senza tetto non dimostra il minimo. |
| Budget con testimone fuori tempo | 2 | P09 bassa e media. Il solve senza tetto è durato oltre 110 s e il giudice lo ha respinto. Nel percorso ordinario il solutore ha già supervisione esterna. Non emerge un nuovo limite inferiore sopra il tetto. |

Ho confrontato anche i costi esatti dei sette piani di fascia alta già verificati con ciascun tetto basso e medio. Nessuno dei 14 confronti rientra nel tetto. Lo scarto minore è di 9,647 € per P09 in fascia media. Questo controllo usa piani esistenti e lascia aperta la fattibilità sotto quei tetti. [Confronti dai JSON del banco budget](../../banco/risultati/2026-12-21-punto-D/budget-controllo-testimoni.jsonl)

Le 14 richieste budget sono state rilanciate in processi distinti con le funzioni del banco budget, al seme 101 e per la settimana del 14 dicembre. Tutte 14 restano `UNKNOWN`, senza violazioni del giudice budget e con massimo 56,816 s. Tutti i JSON danno HTTP 503 nel classificatore dell'app, quindi il client può ripetere la generazione. Il testo proposto per un eventuale aggiornamento della presentazione è «Non abbiamo potuto confermare un piano entro il tuo budget. Puoi riprovare.». [Giudizi budget](../../banco/risultati/2026-12-21-punto-D/budget) · [Esiti del classificatore](../../banco/risultati/2026-12-21-punto-D/risposte-budget.jsonl)

## Verifica della riproducibilità

Nel candidato finale, le 9 repliche P09 danno tutte la doppia prova. I solve senza spuntini durano 21,221–22,977 s. Quelli con spuntini durano 15,892–16,617 s. Per entrambe le modalità, i tempi deterministici CP-SAT coincidono fra le nove repliche. Il riferimento aveva 0 esiti dimostrati sui tre semi.

Le 9 repliche P22 danno tutte piani verificati dal banco. Il primo solve resta aperto a 24,925–24,961 s. Con gli spuntini il solve dura 5,590–8,248 s. Le impronte dei giorni sono identiche in tre repliche su tre dello stesso seme e diverse fra i semi. Il riferimento aveva 0 piani sui tre semi.

I JSON passati al classificatore HTTP dell’app danno 422 per la prova P09/202. Per P05/101, la ricerca inconclusa dà 503 con «Non abbiamo potuto confermare un piano per i pasti che hai scelto. Puoi riprovare.». [Codici e messaggi dai JSON](../../banco/risultati/2026-12-21-punto-D/risposte-app.jsonl)

Il test della prova singola e quello del nuovo messaggio falliscono sul riferimento e passano nel commit `fe90adf`. I tre test della doppia prova falliscono prima dell'integrazione e passano sul candidato. Il test dei worker fallisce prima del supporto nella supervisione. Il test del calendario vuoto riproduce il `KeyError` nel pilota e passa con la correzione che esclude il calendario senza giorni attivi. [Q8 e JSON delle 18 repliche](../../banco/risultati/2026-12-21-punto-D)

## Repliche isolate sul banco vero

| Profilo | Seme | Prima (20/12), s | Dopo | Repliche valide | Parete dopo, s | Menu distinti |
|---|---:|---|---|---:|---|---:|
| P09 | 101 | UNKNOWN · 57,147 | INFEASIBLE | 3/3 | 41,446, 43,861, 44,098 | — |
| P09 | 202 | UNKNOWN · 57,132 | INFEASIBLE | 3/3 | 43,021, 43,612, 44,003 | — |
| P09 | 303 | UNKNOWN · 57,148 | INFEASIBLE | 3/3 | 43,723, 43,748, 44,037 | — |
| P22 | 101 | UNKNOWN · 57,156 | PIANO | 3/3 | 34,855, 34,954, 34,980 | 1 |
| P22 | 202 | UNKNOWN · 57,201 | PIANO | 3/3 | 34,845, 34,929, 34,959 | 1 |
| P22 | 303 | UNKNOWN · 57,188 | PIANO | 3/3 | 37,544, 37,501, 37,506 | 1 |

## Campione storico

Il checkpoint del 20 dicembre e il riepilogo del 18 dicembre elencano 33 ricerche inconcluse ciascuno, con 30 coppie profilo e seme in comune. Il primo aggiunge P13/202, P18/101 e P30/303. Il secondo aggiunge P04/303, P18/303 e P28/101. Ho usato il checkpoint del 20 dicembre per il criterio e ho incluso anche le tre coppie presenti solo nel riepilogo e i semi che avevano un piano per i profili interessati. L'unione contiene 40 coppie, di cui sei coperte dalle repliche isolate di P09 e P22. [Inventario](../../banco/risultati/2026-12-21-punto-D/campione.jsonl)

Il banco calendario usa la settimana corrente. Tra il 14 e il 21 dicembre il mese è lo stesso per tutti e sette i giorni e i profili del campione coprono tutti 14 pasti principali. Le quote restano intere a questa copertura. Nella fotografia cambia solo il valore che registra l'impronta di `fabbisogno.js`. [Controllo degli input](../../banco/risultati/2026-12-21-punto-D/confronto-input-storici.json)

Alla ripresa, 19 delle 34 corse avevano un esito nel checkpoint. Il checkpoint interrotto di P18/101 era vuoto. Ho completato le altre 15 corse. Al primo passaggio risultano otto piani verificati, 26 ricerche inconcluse e zero impossibilità. P04/303 ha trovato lo stesso piano in entrambi i rilanci e rientra nel rumore secondo la soglia 2/3. Si ritrovano tutti e nove gli esiti positivi storici. I nove casi con piano storico hanno seguito il percorso ordinario. La prova integrale ha eseguito entrambi i calendari anche per i nove semi di P05, P11 e P15, tutti ancora inconclusi.

| Profilo e seme | Piano di riferimento | Piani nel candidato | Parete, s |
|---|---|---:|---|
| P04/202 | 18 e 20 dicembre | 1/1 | 41,400 |
| P04/303 | 20 dicembre | 2/3 | 57,256, 57,140, 57,187 |
| P18/101 | 18 dicembre | 1/1 | 57,033 |
| P18/303 | 20 dicembre | 1/1 | 57,069 |
| P28/101 | 20 dicembre | 1/1 | 57,141 |
| P28/202 | 18 e 20 dicembre | 1/1 | 57,098 |
| P28/303 | 18 e 20 dicembre | 1/1 | 57,115 |
| P30/202 | 18 e 20 dicembre | 1/1 | 57,086 |
| P30/303 | 18 dicembre | 1/1 | 57,133 |

Delle 33 coppie inconcluse nel checkpoint del 20 dicembre, cinque ora hanno un piano (i tre semi P22, P18/101 e P30/303), tre hanno una prova di impossibilità (i semi P09) e 25 restano inconcluse. La durata massima delle repliche di pranzo e cena del candidato è 57,308 s. Il confronto delle nuove prove con i JSON archiviati per P09 pranzo e cena trova zero piani contraddittori. [Confronto dei JSON storici](../../banco/risultati/2026-12-21-punto-D/confronto-campione.json) · [Esiti del campione](../../banco/risultati/2026-12-21-punto-D/campione-esiti.jsonl) · [Incrocio degli archivi P09](../../banco/risultati/2026-12-21-punto-D/archivio-prove-integrali.json)

## Q4 · Calendario completo e richiesta senza pasti scelti

Per P01/101, i quattro menu (calendario esplicito o implicito, riferimento o candidato) hanno la stessa impronta dei giorni. In entrambi i confronti prima e dopo coincidono tutti i campi del piano, esclusi i tempi e la telemetria di esecuzione. Il banco ordinario con calendario implicito dà due piani validi e zero violazioni. I tempi interni del candidato sono 8,701 s con calendario esplicito e 8,639 s senza la selezione dei pasti.

Il giudice del banco a quattro scelte applicato a «tutti» segnala gli stessi 14 scarti `calorie_pasto` sullo stesso menu, sia sul riferimento sia sul candidato. Applica la fascia del 20% a ciascun pasto a partire dal residuo dopo gli spuntini. Il banco ordinario usa il suo giudice per la generazione della settimana intera. La discrepanza tra i due giudizi è riportata come problema aperto di Q4. [Confronto Q4](../../banco/risultati/2026-12-21-punto-D/q4-confronto.jsonl)

Il giudice ordinario A-B applicato ai due JSON del calendario esplicito approva entrambi i piani con zero violazioni. La suite mirata passa 60 test, inclusi quattro confronti binari dei modelli con calendario implicito ed esplicito. Due test marcati lenti sono stati esclusi. [Giudizi A-B](../../banco/risultati/2026-12-21-punto-D/q4-giudice-tutti.jsonl) · [Esito pytest](../../banco/risultati/2026-12-21-punto-D/q8-q4.log)

## Controllo di capacità

L'avvio diretto sull'intero albero dei risultati si ferma sullo SHA-256 della fotografia, come in C3. Venti manifesti storici indicano il percorso della fotografia di lancio corrente con il digest precedente. Per il controllo combinato ho usato l'implementazione originale del banco con copie temporanee dei manifesti. Nei 20 record il percorso punta ai byte estratti da `ba69906^` e verificati contro il digest dichiarato. Il resto dei manifesti, i piani e i riepiloghi hanno i loro dati originali. [Errore del controllo diretto](../../banco/risultati/2026-12-21-punto-D/capacita-diretta.log) · [Lancio del controllo combinato](../../banco/risultati/2026-12-21-punto-D/capacita-archivi.py)

| Verifica | Richieste distinte | Piani A-B verificati | Falsi impossibili | File mancanti |
|---|---:|---:|---:|---:|
| CLI originale, soli risultati nuovi | 6 | 21 | 0 | 0 |
| Archivi, riepiloghi e risultati nuovi | 471 | 1.205 | 0 | 0 |

Per la prima riga, la CLI originale è stata copiata senza modifiche in una radice temporanea con i soli manifesti nuovi. Il secondo insieme include 338 piani con pasti scelti, 22 con budget e le richieste ricostruite dai riepiloghi storici. [JSON della CLI](../../banco/risultati/2026-12-21-punto-D/capacita-corse-nuove.json) · [JSON del controllo combinato](../../banco/risultati/2026-12-21-punto-D/capacita-archivi.json)

## Esito per corsa delle 35 richieste

| Gruppo | Profilo | Seme | Variante | Prima | Dopo | Repliche dopo | Parete dopo, s | Causa o evidenza 3b |
|---|---|---:|---|---|---|---:|---|---|
| Calorie | P05 | 101 | pranzo_e_cena | UNKNOWN · 57,202 s | UNKNOWN | 1 | 57,262 | Copia senza calorie fattibile, senza spuntini |
| Calorie | P05 | 202 | pranzo_e_cena | UNKNOWN · 57,223 s | UNKNOWN | 1 | 57,244 | Nessuna regola isolata su questo seme |
| Calorie | P05 | 303 | pranzo_e_cena | UNKNOWN · 57,208 s | UNKNOWN | 1 | 57,268 | Copia senza calorie fattibile, senza spuntini |
| Calorie | P06 | 101 | pranzo_e_cena | UNKNOWN · 57,264 s | UNKNOWN | 1 | 57,308 | Copia senza calorie fattibile, senza spuntini |
| Calorie | P06 | 202 | pranzo_e_cena | UNKNOWN · 57,267 s | UNKNOWN | 1 | 57,279 | Nessuna regola isolata su questo seme |
| Calorie | P06 | 303 | pranzo_e_cena | UNKNOWN · 57,268 s | UNKNOWN | 1 | 57,288 | Nessuna regola isolata su questo seme |
| Calorie | P07 | 101 | pranzo_e_cena | UNKNOWN · 57,293 s | UNKNOWN | 1 | 57,267 | Copia senza calorie fattibile, senza spuntini |
| Calorie | P07 | 202 | pranzo_e_cena | UNKNOWN · 57,271 s | UNKNOWN | 1 | 57,261 | Copia senza calorie fattibile, senza spuntini |
| Calorie | P07 | 303 | pranzo_e_cena | UNKNOWN · 57,245 s | UNKNOWN | 1 | 57,282 | Copia senza calorie fattibile, senza spuntini |
| Calorie | P11 | 101 | pranzo_e_cena | UNKNOWN · 57,203 s | UNKNOWN | 1 | 57,221 | Copia senza calorie fattibile, senza spuntini, con spuntini |
| Calorie | P11 | 202 | pranzo_e_cena | UNKNOWN · 57,203 s | UNKNOWN | 1 | 57,215 | Copia senza calorie fattibile, senza spuntini, con spuntini |
| Calorie | P11 | 303 | pranzo_e_cena | UNKNOWN · 57,196 s | UNKNOWN | 1 | 57,212 | Copia senza calorie fattibile, senza spuntini, con spuntini |
| Calorie | P15 | 101 | pranzo_e_cena | UNKNOWN · 57,242 s | UNKNOWN | 1 | 57,250 | Copia senza calorie fattibile, senza spuntini |
| Calorie | P15 | 202 | pranzo_e_cena | UNKNOWN · 57,254 s | UNKNOWN | 1 | 57,245 | Copia senza calorie fattibile, senza spuntini |
| Calorie | P15 | 303 | pranzo_e_cena | UNKNOWN · 57,244 s | UNKNOWN | 1 | 57,250 | Copia senza calorie fattibile, senza spuntini, con spuntini |
| Causa aperta | P33 | 101 | pranzo_e_cena | UNKNOWN · 57,228 s | UNKNOWN | 1 | 57,234 | Nessuna regola isolata su questo seme |
| Causa aperta | P33 | 202 | pranzo_e_cena | UNKNOWN · 57,208 s | UNKNOWN | 1 | 57,188 | Nessuna regola isolata su questo seme |
| Causa aperta | P33 | 303 | pranzo_e_cena | UNKNOWN · 57,249 s | UNKNOWN | 1 | 57,202 | Nessuna regola isolata su questo seme |
| Calorie | P34 | 101 | pranzo_e_cena | UNKNOWN · 57,257 s | UNKNOWN | 1 | 57,260 | Copia senza calorie fattibile, senza spuntini, con spuntini |
| Calorie | P34 | 202 | pranzo_e_cena | UNKNOWN · 57,243 s | UNKNOWN | 1 | 57,241 | Copia senza calorie fattibile, senza spuntini, con spuntini |
| Calorie | P34 | 303 | pranzo_e_cena | UNKNOWN · 57,255 s | UNKNOWN | 1 | 57,243 | Copia senza calorie fattibile, senza spuntini, con spuntini |
| Budget sopra tetto | P06 | 101 | bassa | UNKNOWN · 56,775 s | UNKNOWN | 1 | 55,989 | Piano da 116,75 € senza tetto |
| Budget sopra tetto | P06 | 101 | media | UNKNOWN · 55,951 s | UNKNOWN | 1 | 56,003 | Piano da 116,75 € senza tetto |
| Budget sopra tetto | P07 | 101 | bassa | UNKNOWN · 56,342 s | UNKNOWN | 1 | 56,338 | Piano da 128,21 € senza tetto |
| Budget sopra tetto | P07 | 101 | media | UNKNOWN · 56,695 s | UNKNOWN | 1 | 56,412 | Piano da 128,21 € senza tetto |
| Budget fuori tempo | P09 | 101 | bassa | UNKNOWN · 56,801 s | UNKNOWN | 1 | 56,816 | Solo senza tetto, oltre 110 s |
| Budget fuori tempo | P09 | 101 | media | UNKNOWN · 56,854 s | UNKNOWN | 1 | 56,774 | Solo senza tetto, oltre 110 s |
| Budget sopra tetto | P13 | 101 | bassa | UNKNOWN · 56,160 s | UNKNOWN | 1 | 56,219 | Piano da 128,35 € senza tetto |
| Budget sopra tetto | P13 | 101 | media | UNKNOWN · 56,106 s | UNKNOWN | 1 | 56,223 | Piano da 128,35 € senza tetto |
| Budget sopra tetto | P20 | 101 | bassa | UNKNOWN · 56,069 s | UNKNOWN | 1 | 56,081 | Piano da 118,33 € senza tetto |
| Budget sopra tetto | P20 | 101 | media | UNKNOWN · 56,049 s | UNKNOWN | 1 | 56,258 | Piano da 118,33 € senza tetto |
| Budget sopra tetto | P25 | 101 | bassa | UNKNOWN · 55,971 s | UNKNOWN | 1 | 56,343 | Piano da 129,37 € senza tetto |
| Budget sopra tetto | P25 | 101 | media | UNKNOWN · 55,941 s | UNKNOWN | 1 | 56,790 | Piano da 129,37 € senza tetto |
| Budget sopra tetto | P34 | 101 | bassa | UNKNOWN · 56,150 s | UNKNOWN | 1 | 56,469 | Piano da 124,26 € senza tetto |
| Budget sopra tetto | P34 | 101 | media | UNKNOWN · 56,259 s | UNKNOWN | 1 | 56,358 | Piano da 124,26 € senza tetto |

## Esito e commit

P09 e P22 raggiungono il criterio delle repliche per tutti i semi. I nove positivi storici si ritrovano secondo il criterio 2/3 sui rilanci. Le 35 richieste residue sono ancora ricerche inconcluse e hanno la diagnosi per corsa sopra.

- `fe90adf` — Una prova del solo calendario ordinario lascia aperti gli spuntini.
- `3587117` — Worker dedicati per il solve supervisionato.
- `4576b12` — Prova integrale di entrambi i calendari per pranzo e cena.
