# Quadrio · Stato della chiusura del generatore

Aggiornato il 26 novembre 2026. Piano integrale in [PIANO-FINE-GENERATORE.md](PIANO-FINE-GENERATORE.md).

## Ripartenza

- Copia di lavoro del prototipo. Ramo `quadrio/servizio-python-locale-notte`, base `11991f3`. Il ramo del banco sul repository originale è a `1c8efdd`.
- Fatto. Brief archiviato qui nel repository. Blocco 1 chiuso nel commit `925a0ed` dopo la verifica di entrambe le serie. Il prototipo D1 imposta due worker CP-SAT, verifica la riga nativa e ha una configurazione Docker Compose con due CPU.
- Aperto. Blocco 2. Il terzo candidato ha completato il banco con 222 promozioni. Restano 15 scadenze su profili ammissibili. Il terzo candidato è registrato nel commit `bfb3913`. Il blocco 3 dipende dalla chiusura del blocco 2.
- In attesa di Matteo. Nulla.
- Ultimo banco completo. Terzo candidato in Docker con due CPU e due worker verificati, 222/240 promossi, 18 scadenze, zero bocciati, oltre il limite o non validi. Tre scadenze sono di BR-E14, impossibile secondo il certificato indipendente 2H.
- Ultimi tempi a parete. Minimo 6,27 s, mediana 17,70 s, massimo 57,47 s. Il secondo candidato aveva 214 promossi e 15,30 s di mediana. La replica Docker uniforme di riferimento aveva 166 promossi con 38,54 s di mediana.

## Blocco 1 · Fatto quando

I risultati delle 240 coppie del realistico D1, 80 profili per 3 semi, sono verificati dal giudice originale su Docker limitato a due CPU. Il log nativo conferma due worker per tutte le ricerche avviate. Se manca la conferma, la serie si ferma. STATO.md contiene promossi, scaduti, impossibili, errori e tempi min/mediana/max, con il limite di 60 s, e rimanda al dettaglio di ogni scadenza e delle prove precedenti. Una nuova sessione Codex indipendente controlla il diff e ripete il banco prima del commit. Nessun altro blocco in corso.

## Ripresa con l’opzione A · Fatto quando

Un tentativo annullato è contato a parte solo se una riga nativa conferma che era ancora nella preparazione e l’arresto si riferisce allo stesso tentativo. La riga con il numero di worker è scritta sincronicamente prima che OR-Tools avvii la ricerca. Un conteggio diverso da due o un risultato ambiguo ferma ancora la serie. Prima del banco, la verifica mirata deve riconoscere separatamente conferme, annullamenti dimostrabili e casi senza evidenza. Il benchmark riparte su risultati separati senza sovrascrivere BR-A01/101 della prima prova.

- Quattro verifiche del controllo passate. La traccia precedente resta in [blocco1-dati.jsonl](../../fine-generatore/blocco1-dati.jsonl).

- Incidente BR-A15/202. Il kernel Linux registra la terminazione di Python alle 17:04:05 per esaurimento della RAM. La traccia mostrava CP-SAT prima dell’avvio della ricerca. Il caso resta non valido e va ripreso. Dati della tranche conservati.

- BR-E18/101 ha fatto terminare un processo Linux per memoria esaurita con la VM da 8 GiB. Il kernel ha registrato circa 3,91 GiB privati nel solo processo terminato. La condizione di riferimento finale assegna 8 GiB al container e 10 GiB alla VM per dare spazio al sistema. Cloud Run ammette fino a 8 GiB con due CPU. [Limiti Cloud Run](https://docs.cloud.google.com/run/docs/configuring/services/memory-limits)

## Blocco 1 · Risultati Docker

Fonte `11991f3` con sola traccia aggiuntiva approvata, Linux ARM64, due CPU e due worker per ricerca, fotografia 2H, stessi profili e semi D1. Una generazione alla volta. Limite di generazione 60 s, guardia esterna 75 s. Il tempo a parete è misurato nel container, prima del giudice.

| Eseguite | Valide | Promosse | Scadute | Impossibili dimostrate | Altri senza piano | Bocciate | Oltre 60 s | Non valide | Min / mediana / max (valide) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 240/240 | 240 | 170 | 70 | 0 | 0 | 0 | 0 | 0 | 6,06 / 36,35 / 57,51 s |

Avvii di ricerca confermati a due worker nelle corse registrate 3871. Chiusure nel presolve senza avvio nativo di ricerca 4786. Annullamenti prima della ricerca confermati 220. Gli altri tentativi senza conferma fermano la serie.

Le prime 43 corse valide usano la VM da 4 GiB, le successive 188 la VM da 8 GiB. Da BR-E18/101 il container ha 8 GiB dedicati, in una VM da 10 GiB. Stessa immagine, codice, catalogo, giudice, due CPU e tempi limite. Il disco della VM è da 9 GiB.

Tentativi tecnici archiviati a parte. BR-A05/101 senza spazio. BR-A15/202 e BR-E18/101 fermati dal kernel per memoria esaurita. BR-B01/202 senza conferma dello stato del Mac al termine. [Prima tranche](file:///Users/matte/Documents/Codex/2026-11-21/contesto-un-altro-agente-ha-fatto/work/fine-generatore/blocco1-opzione-a-dati.jsonl) · [Seconda](file:///Users/matte/Documents/Codex/2026-11-21/contesto-un-altro-agente-ha-fatto/work/fine-generatore/blocco1-ripresa-dati.jsonl) · [Terza](file:///Users/matte/Documents/Codex/2026-11-21/contesto-un-altro-agente-ha-fatto/work/fine-generatore/blocco1-ripresa-memoria-dati.jsonl) · [Quarta](file:///Users/matte/Documents/Codex/2026-11-21/contesto-un-altro-agente-ha-fatto/work/fine-generatore/blocco1-ripresa-host-dati.jsonl).

Nelle scadenze sono incluse le risposte con arresto dei gradini se la diagnostica conferma la scadenza. I log conservano entrambi i dettagli.

### Scadenze e piani già documentati

| Coppia | Tempo | Fra le 37 precedenti | Piano già documentato |
|---|---:|---|---|
| BR-A09/303 | 57,44 s | No | D1 storico, seme 101, 10,00 s |
| BR-A11/101 | 57,48 s | No | D1 tetto a due, Mac, seme 101, 10,69 s |
| BR-A11/202 | 57,46 s | No | D1 tetto a due, Mac, seme 101, 10,69 s |
| BR-A13/101 | 57,46 s | No | D1 tetto a due, Mac, seme 202, 57,04 s |
| BR-A13/202 | 57,35 s | No | D1 tetto a due, Mac, seme 202, 57,04 s |
| BR-A15/101 | 57,49 s | No | D1 tetto a due, Mac, seme 101, 9,87 s |
| BR-A15/303 | 57,45 s | No | D1 tetto a due, Mac, seme 101, 9,87 s |
| BR-A16/202 | 57,51 s | No | D1 storico, seme 101, 56,71 s |
| BR-A16/303 | 57,50 s | No | D1 storico, seme 101, 56,71 s |
| BR-A17/101 | 57,46 s | No | D1 storico, seme 101, 57,24 s |
| BR-A17/202 | 57,39 s | Sì | D1 storico, seme 101, 57,24 s |
| BR-A17/303 | 57,40 s | Sì | D1 storico, seme 101, 57,24 s |
| BR-A19/202 | 57,49 s | No | D1 tetto a due, Mac, seme 303, 9,57 s |
| BR-A19/303 | 57,45 s | No | D1 tetto a due, Mac, seme 303, 9,57 s |
| BR-B01/101 | 57,44 s | Sì | D1 tetto a due, Mac, seme 303, 45,70 s |
| BR-B01/202 | 57,50 s | Sì | D1 tetto a due, Mac, seme 303, 45,70 s |
| BR-B01/303 | 57,47 s | No | D1 tetto a due, Mac, seme 303, 45,70 s |
| BR-B03/101 | 57,44 s | Sì | D1 storico, seme 202, 57,28 s |
| BR-B03/202 | 57,46 s | No | D1 storico, seme 202, 57,28 s |
| BR-B03/303 | 57,46 s | Sì | D1 storico, seme 202, 57,28 s |
| BR-B05/101 | 57,45 s | Sì | D1 tetto a due, Mac, seme 202, 57,22 s |
| BR-B05/202 | 57,45 s | No | D1 tetto a due, Mac, seme 202, 57,22 s |
| BR-B05/303 | 57,45 s | Sì | D1 tetto a due, Mac, seme 202, 57,22 s |
| BR-B08/101 | 57,44 s | Sì | D1 tetto a due, Mac, seme 202, 11,02 s |
| BR-B08/202 | 57,45 s | No | D1 tetto a due, Mac, seme 202, 11,02 s |
| BR-B08/303 | 57,39 s | Sì | D1 tetto a due, Mac, seme 202, 11,02 s |
| BR-B10/101 | 57,42 s | No | D1 tetto a due, Mac, seme 202, 57,21 s |
| BR-B10/202 | 57,44 s | No | D1 tetto a due, Mac, seme 202, 57,21 s |
| BR-B10/303 | 57,40 s | Sì | D1 tetto a due, Mac, seme 202, 57,21 s |
| BR-B11/101 | 57,45 s | Sì | D1 storico, seme 202, 56,58 s |
| BR-B11/202 | 57,46 s | No | D1 storico, seme 202, 56,58 s |
| BR-B11/303 | 57,44 s | Sì | D1 storico, seme 202, 56,58 s |
| BR-B13/101 | 57,45 s | Sì | D1 tetto a due, Mac, seme 303, 48,15 s |
| BR-B13/202 | 57,45 s | Sì | D1 tetto a due, Mac, seme 303, 48,15 s |
| BR-B13/303 | 57,45 s | No | D1 tetto a due, Mac, seme 303, 48,15 s |
| BR-B15/101 | 57,44 s | Sì | diagnostica estesa, unico rilievo del giudice oltre 60 s, seme 101, 63,16 s |
| BR-B15/202 | 57,46 s | Sì | diagnostica estesa, unico rilievo del giudice oltre 60 s, seme 101, 63,16 s |
| BR-B15/303 | 57,46 s | Sì | diagnostica estesa, unico rilievo del giudice oltre 60 s, seme 101, 63,16 s |
| BR-B16/101 | 57,40 s | Sì | D1 tetto a due, Mac, seme 303, 29,11 s |
| BR-B16/202 | 57,41 s | Sì | D1 tetto a due, Mac, seme 303, 29,11 s |
| BR-B16/303 | 57,39 s | No | D1 tetto a due, Mac, seme 303, 29,11 s |
| BR-B18/101 | 57,44 s | Sì | D1 tetto a due, Mac, seme 202, 11,15 s |
| BR-B18/202 | 57,47 s | No | D1 tetto a due, Mac, seme 202, 11,15 s |
| BR-B18/303 | 57,45 s | Sì | D1 tetto a due, Mac, seme 202, 11,15 s |
| BR-B20/202 | 57,40 s | Sì | D1 storico, seme 101, 12,70 s |
| BR-B20/303 | 57,40 s | Sì | D1 storico, seme 101, 12,70 s |
| BR-C01/101 | 57,44 s | Sì | diagnostica estesa, unico rilievo del giudice oltre 60 s, seme 101, 437,10 s |
| BR-C01/202 | 57,45 s | Sì | diagnostica estesa, unico rilievo del giudice oltre 60 s, seme 101, 437,10 s |
| BR-C01/303 | 57,44 s | Sì | diagnostica estesa, unico rilievo del giudice oltre 60 s, seme 101, 437,10 s |
| BR-C02/101 | 57,45 s | No | D1 tetto a due, Mac, seme 101, 11,35 s |
| BR-C02/202 | 57,42 s | Sì | D1 tetto a due, Mac, seme 101, 11,35 s |
| BR-C02/303 | 57,48 s | Sì | D1 tetto a due, Mac, seme 101, 11,35 s |
| BR-C03/101 | 57,45 s | Sì | diagnostica estesa, unico rilievo del giudice oltre 60 s, seme 101, 364,78 s |
| BR-C03/202 | 57,45 s | Sì | diagnostica estesa, unico rilievo del giudice oltre 60 s, seme 101, 364,78 s |
| BR-C03/303 | 57,47 s | Sì | diagnostica estesa, unico rilievo del giudice oltre 60 s, seme 101, 364,78 s |
| BR-C05/101 | 57,44 s | No | D1 storico, seme 303, 12,77 s |
| BR-C05/202 | 56,86 s | Sì | D1 storico, seme 303, 12,77 s |
| BR-C05/303 | 57,46 s | No | D1 storico, seme 303, 12,77 s |
| BR-C07/101 | 57,47 s | Sì | D1 storico, seme 303, 12,57 s |
| BR-C07/202 | 57,45 s | No | D1 storico, seme 303, 12,57 s |
| BR-C07/303 | 57,45 s | No | D1 storico, seme 303, 12,57 s |
| BR-C19/101 | 57,44 s | No | D1 tetto a due, Mac, seme 101, 57,09 s |
| BR-C19/303 | 57,44 s | No | D1 tetto a due, Mac, seme 101, 57,09 s |
| BR-E08/202 | 57,48 s | No | D1 storico, seme 202, 57,18 s |
| BR-E08/303 | 57,46 s | Sì | D1 storico, seme 202, 57,18 s |
| BR-E14/101 | 57,37 s | No | Nessuno nei dati consultati. Certificato 2H per BR-E14. |
| BR-E14/202 | 57,45 s | No | Nessuno nei dati consultati. Certificato 2H per BR-E14. |
| BR-E14/303 | 57,44 s | No | Nessuno nei dati consultati. Certificato 2H per BR-E14. |
| BR-E17/202 | 57,44 s | Sì | D1 storico, seme 101, 36,85 s |
| BR-E17/303 | 57,44 s | Sì | D1 storico, seme 101, 36,85 s |

Dati, piani, giudizi e log nativo in [blocco1-ripresa-cap8-dati.jsonl](file:///Users/matte/Documents/Codex/2026-11-21/contesto-un-altro-agente-ha-fatto/work/fine-generatore/blocco1-ripresa-cap8-dati.jsonl). [Riproduzione Docker e stderr](file:///Users/matte/Documents/Codex/2026-11-21/contesto-un-altro-agente-ha-fatto/work/fine-generatore/blocco1-ripresa-cap8-docker.log).

### Banco Docker completo · preparazione della revisione

Verificate le 240 coppie nell’ordine congelato e senza duplicati. In 37 delle 70 scadenze ricompare una delle 37 coppie indagate prima. Per 67 scadenze esiste un piano documentato altrove. Il runtime ha riportato la scadenza anche sui 3 semi di BR-E14, che ha separatamente un certificato di impossibilità su 2H. Sono inclusi nei 70 e non contati due volte.

Rispetto al Mac con tetto a due, conservate 170 promozioni, perse 30, guadagnate 0. Le condizioni CPU e la scelta dei worker differiscono. Per la revisione, nuova serie intera con 8 GiB al container e 2 CPU, conservata separatamente.

[Riepilogo verificato](file:///Users/matte/Documents/Codex/2026-11-21/contesto-un-altro-agente-ha-fatto/work/fine-generatore/blocco1-riepilogo.json).

Sessione indipendente di revisione `01a2099d-7db3-7352-9da7-9c5d55d89941`. La ripetizione parte da zero con due CPU e 8 GiB riservati al container. Dati di revisione in una cartella temporanea separata.

Percorso originale della replica [dati grezzi e log](file:///private/tmp/quadrio-blocco1-revisione-jhiwsuxx). Prima di riprendere dal blocco 2, leggere il verdetto della sessione indipendente.

### Verdetto della revisione indipendente

Il giudice originale promuove 166 piani su 240 nella replica uniforme, due CPU e 8 GiB per il container. I tempi a parete sono 6,45 s minimo, 38,54 s mediana e 57,54 s massimo. Nessun piano bocciato, nessuna corsa invalida e nessun caso oltre 60 s. Le scadenze sono 74, di cui 3 semi di BR-E14 con certificato già verificato. Per le altre 71 esiste un piano documentato.

Tra prima serie e replica, 161 coppie passano entrambe. Nove passano solo nella prima serie e cinque solo nella replica. Le altre 65 scadono entrambe le volte. Nella replica il log nativo conferma 3.666 ricerche con due worker. Risultano inoltre 5.005 chiusure documentate prima della ricerca e 231 annullamenti documentati.

La revisione ha individuato una riserva nel controllo del log. Un esito INFEASIBLE, da solo, poteva far classificare un tentativo come chiuso in preparazione. Il controllo locale ora richiede la riga nativa di chiusura. Un test mirato rifiuta il caso senza riga. Rileggendo tutte le 480 tracce, conteggi, conferme e validità restano identici. Il codice eseguito e gli input originali non sono cambiati durante questa verifica.

- [Confronto delle 240 coppie](../../fine-generatore/blocco1-confronto-coppie.csv)
- [Dati integrali della replica](../../fine-generatore/blocco1-revisione-dati.jsonl.gz)
- [Riepilogo indipendente](../../fine-generatore/blocco1-revisione-riepilogo.json)
- [Verifica del controllo rafforzato](../../fine-generatore/blocco1-revisione-controllo-stretto.json)
- [Programma locale di verifica](../../fine-generatore/banco_docker.py)

La replica uniforme è il riferimento per il blocco 2. Le scadenze sui profili con un piano documentato e i tre semi del profilo con certificato vanno trattati secondo i loro esiti.

## Blocco 2 · Fatto quando

Nel container con due CPU, due worker CP-SAT verificati e 8 GiB di RAM, tutte le coppie realistico D1 per cui esiste un piano ricevono un piano approvato entro 60 s. Per ogni caso davvero impossibile deve esserci il certificato. Si misurano le cause confrontando le tracce delle due serie e, quando serve, corse mirate. Dopo la misura si prova una sola correzione di ricerca alla volta, senza cambiare regole, dati, catalogo, giudice o scadenza totale. Banco intero e revisione indipendente prima del commit.

### Diagnosi iniziale, solo dati già raccolti

Delle 71 scadenze con piano documentato altrove, 17 sono nel gruppo ad alte calorie A, 32 nel gruppo B, 19 nel gruppo C e 3 nel gruppo E. Il modello A viene costruito in mediana in 2,06 s nel gruppo A e circa 1,60 s in B/C. Nei B/C scaduti, il primo tentativo CP-SAT parte in mediana in 3,67–3,77 s. Si avviano 69 solve per corsa alla mediana, con zero sottoproblemi fattibili alla mediana. I casi bassi BR-B01/101, BR-B15/101, BR-B16/101, BR-C01/101 e BR-C03/101 fanno tutti fra 67 e 72 solve e nessuno conclude con un candidato fattibile. Nei casi alti e vegani si vedono anche soluzioni intermedie che non diventano un piano valido. [Misure delle 71 scadenze](../../fine-generatore/blocco2-scadenze-fasi.csv)

Prova mirata in corso, prima di qualunque correzione. Sette coppie scadute già documentate, stesso gradino per due prove a due CPU e 8 GiB, una alla volta. Si confrontano il metodo attuale a gradino isolato e il modello completo diretto allo stesso gradino. Questo separa, per quei casi, l’effetto delle finestre brevi da quello dei gradini in concorrenza. Catalogo, regole, giudice, limiti globali e due worker invariati.

Misura mirata conclusa. Sei casi sotto 1.800 kcal recuperati dal diretto e nessuno dalle due fasi isolate. BR-A11/101 recuperato dalle due fasi isolate e senza piano con il diretto. La correzione candidata è un primo tentativo diretto in A e C sui profili sotto 1.800 kcal, poi metodo attuale nel tempo restante. Nessuno spostamento dell’avvio dei gradini. [Diagnosi con tempi](../../fine-generatore/BLOCCO2-DIAGNOSI.md)

### Collaudo della correzione candidata

Banco del candidato completato con codice 0, dopo 2 recuperi nelle prove mirate.

[Prove mirate](../../fine-generatore/blocco2-candidato-mirate.jsonl) · [Banco candidato](../../fine-generatore/blocco2-candidato-banco.jsonl)
Coppie registrate 240. Promosse 187, scadute 53, nessun piano bocciato, nessuna corsa oltre 60 s e nessuna prova non valida.
Tempi min / mediana / max 6,01 / 31,28 / 57,49 s.

### Esito del primo candidato

187/240 promossi, 53 scadenze, nessun piano bocciato o oltre 60 s. Tempi 6,01 / 31,28 / 57,49 s (minimo, mediana, massimo). Rispetto alla replica uniforme, 22 coppie recuperate e 1 perse. 19 recuperi e 0 perdite riguardano coppie in cui il nuovo tentativo si è attivato. I tre BR-E14 contano nelle 53 scadenze del runtime e conservano il certificato indipendente. Restano 50 scadenze su profili ammissibili. La prima correzione non chiude il blocco 2 e resta senza commit. [Confronto coppia per coppia](../../fine-generatore/blocco2-confronto-coppie.csv) · [Riepilogo](../../fine-generatore/blocco2-candidato-riepilogo.json)

Il confronto isolato e quello concorrente mostrano che anticipare il solve integrale spiega una parte dei recuperi. BR-B01/101 e BR-C01/101 sono ancora scaduti mentre i gradini si dividono le due CPU. La prossima misura usa il meccanismo A_solo già presente nel codice, solo nella diagnosi e senza cambiare l’avvio predefinito. Si mantengono codice candidato, due CPU, due worker, 8 GiB, limiti e stesso giudice.

Misura A_solo avviata su sei scadenze e tre controlli. Il benchmark confronta lo stesso candidato e gli stessi limiti, ma il gradino A parte da solo e gli altri partono dopo 20 s se serve. Nessun nuovo cambiamento nel codice del generatore. [Dati della misura](../../fine-generatore/blocco2-a-solo-dati.jsonl).

Nove prove A_solo finite. Tre recuperi in sei scadenze e tre controlli preservati. Sotto 1.800 kcal BR-B01/101 passa in 19,69 s e BR-C01/101 in 29,60 s. I controlli passano in 12,10 s, 11,06 s e 15,23 s. Nei profili alti l’effetto è misto. Scelta misurata per il secondo candidato: soltanto sotto 1.800 kcal, usare lo schema A_solo esistente con avvio dei gradini di riserva a 20 s se necessario. Stesso limite complessivo e stesso giudice. La prima correzione mantiene il tentativo iniziale sul modello intero. [Misure](../../fine-generatore/BLOCCO2-DIAGNOSI.md)

### Collaudo della priorità temporanea ad A

Banco del candidato completato con codice 0, dopo 2 recuperi nelle prove mirate.

[Prove mirate](../../fine-generatore/blocco2-priorita-mirate.jsonl) · [Banco candidato](../../fine-generatore/blocco2-priorita-banco.jsonl)
Coppie registrate 240. Promosse 214, scadute 26, impossibili dimostrate 0, senza piano per altro 0, bocciate 0, oltre 60 s 0, non valide 0.
Tempi min / mediana / max 6,43 / 15,30 / 57,47 s.

### Esito del secondo candidato

214/240 promossi, 26 scadenze. Tempi min / mediana / max 6,43 / 15,30 / 57,47 s. Zero piani bocciati, fuori tempo o corse non valide. Rispetto al primo candidato si contano 29 coppie recuperate e 2 perse. Rispetto alla replica uniforme si contano 48 recuperate e 0 perse. La nuova priorità A si è attivata in 75 coppie, con 23 recuperi e una perdita in quel gruppo. I tre semi di BR-E14 sono fra le 26 scadenze e hanno certificato indipendente. Restano 23 scadenze ammissibili, distribuite fra i gruppi A 11, B 1, C 9, E 2. Il blocco 2 resta aperto e il candidato senza commit.

[Confronto per coppia](../../fine-generatore/blocco2-priorita-confronto.csv) · [Riepilogo](../../fine-generatore/blocco2-priorita-riepilogo.json) · [Dati grezzi](../../fine-generatore/blocco2-priorita-banco.jsonl)

Misure dei residui in preparazione, senza nuovi cambi di ricerca. BR-C05 e BR-C07 hanno sei scadenze a 2.133–2.391 kcal, fuori dalla fascia del candidato. Per ogni seme si confrontano il modello intero e le due fasi, allo stesso gradino A isolato. Per il gruppo alto si misura solo l’avvio A_solo, su sei scadenze e tre controlli. I due gruppi usano l’immagine del candidato con 214 promozioni.

La parte a calorie medie è finita. Con A isolato, il metodo a due fasi trova quattro piani promossi su sei e il tentativo integrale zero, con due worker verificati. BR-C05 passa per tutti e tre i semi (46,28–48,28 s), sempre al quinto tentativo. BR-C07 passa solo con 101 (27,45 s, terzo tentativo). Il tentativo integrale unico termina senza soluzione in 28,82–28,94 s per tutti. Quindi questa misura esclude di estendere a questi due profili l’anticipo del solve integrale. La prova A_solo sui profili alti e sui controlli è ancora in corso. [Dati a calorie medie](../../fine-generatore/blocco2-residui-medio.jsonl) · [Dati dei profili alti](../../fine-generatore/blocco2-residui-alto.jsonl)

Il confronto A_solo a calorie alte ha recuperato quattro scadenze su sei, ma perde il controllo BR-A16/101. Recuperi BR-A12/303 (B, 57,37 s), BR-A15/202 (A, 6,41 s), BR-C17/303 (A, 6,61 s), BR-C19/303 (B, 57,27 s). BR-A11/202 e BR-A15/303 scadono ancora. Rimangono promossi i controlli BR-A01/101 e BR-A20/101. La perdita del controllo ferma l’estensione di A_solo ai profili alti; nessun cambio al candidato.

La misura successiva è solo diagnostica. Per verificare quanto dei recuperi isolati a calorie medie sopravvive nell’ingresso normale, si usa lo stesso metodo a due fasi con A da solo, riserve a 50 s e limite totale invariato. I 50 s derivano dal massimo isolato di 48,28 s su BR-C05. Si confrontano i tre semi di BR-C05/C07 e i tre controlli BR-C09, compreso BR-C09/202 che col candidato ha bisogno della riserva B. La prova è informativa solo se il giudice promuove i recuperi e il costo sulle riserve è misurato sui controlli. Nessuna modifica al codice del generatore.

Con riserve a 50 s, tre recuperi su sei: BR-C05/202 in 47,83 s, BR-C05/303 in 46,10 s e BR-C07/101 in 27,76 s, tutti in A. BR-C05/101 scade anche con A solo prima che partano le riserve. Le prime quattro ripartenze seguono quasi gli stessi tempi della prova isolata; alla quinta la ricerca intermedia si chiude a 4,02 s senza risultato, mentre nell’isolato conclude in 3,31 s con una soluzione intermedia. I due BR-C07/202 e /303 scadono ancora. I controlli BR-C09/101 e /303 passano in A; BR-C09/202, promosso in B con l’avvio normale, scade. L’estensione a 50 s viene esclusa. [Dati delle nove corse](../../fine-generatore/blocco2-a-50-dati.jsonl)

Prossima misura solo diagnostica. BR-A13 e BR-A17 scadono su tutti e tre i semi con il candidato e hanno piani storici vicini a 57 s. Le tracce mostrano molti tentativi brevi; si prova la modalità Y già nel codice, che dopo due tentativi usa una finestra integrale più lunga in C e D. L’avvio dei gradini e la scadenza restano gli stessi. Si provano tutti e tre i semi per ciascun profilo e si ricontrollano tre corse ad alte calorie già promosse, incluse riserve.

Modalità Y esclusa. Zero recuperi su sei, con scadenze fra 57,04 e 57,31 s. Tutti e tre i controlli sono promossi, ma BR-A16/101 scende da C a D; BR-A14/101 sale da D ad A. Nessuna corsa invalida e nessuna modifica al generatore. [Dati delle nove corse](../../fine-generatore/blocco2-y-dati.jsonl)

Ultima prova causale sui due profili con più scadenze. Nei dati del banco su Mac BR-A13/101 e BR-A17/101 passavano in C, BR-A13/202 in B. Si isola esattamente quel gradino, dentro Docker sulle due CPU, per verificare se la concorrenza fra gradini spiega il mancato piano. Si confrontano due fasi e solve diretto. BR-A16/101 in C serve come controllo. Nessun cambio al candidato.

Nelle otto prove isolate, il metodo a due fasi promuove BR-A13/101 in C a 6,94 s e BR-A13/202 in B a 6,19 s. Il controllo BR-A16/101 in C passa a 26,34 s. BR-A17/101 scade anche da solo in C (56,97 s). Il solve diretto non trova piani in nessuna delle quattro prove (28,69–28,94 s). L’isolamento risolve il problema di BR-A13 nei due semi misurati. Da questa prova non basta a spiegare BR-A17. Un tentativo di avvio del container precedente al test è escluso perché il montaggio in sola lettura è stato rifiutato prima dell’esecuzione. [Dati validi](../../fine-generatore/blocco2-riserve-isolate-v2-dati.jsonl) · [Avvio rifiutato](../../fine-generatore/blocco2-riserve-isolate-docker.log)

Prossima verifica, solo nell’ingresso diagnostico. Per BR-A13 si prova ad assegnare i primi 8 s a B oppure C, poi avviare tutti gli altri gradini. Il tempo deriva dai 6,19–6,94 s misurati con un gradino isolato. La scelta del piano resta in ordine A, B, C, D, la scadenza complessiva è sempre 60 s. Stesse due coppie scadute e controlli BR-A01/101, BR-A12/202, BR-A16/101 con piani A, B e C. Nessuna adozione se i controlli perdono il piano o peggiorano di gradino.

B da solo fino a 8 s recupera entrambe le scadenze (BR-A13/101 A in 43,51 s e BR-A13/202 B in 57,31 s). I tre controlli passano ad A, in 18,27, 45,80 e 40,15 s. Partendo da C si recupera solo BR-A13/101 in C, con i tre controlli promossi. I dati nativi confermano due worker; ogni gradino restante parte a 8 s. [B per primo](../../fine-generatore/blocco2-riserva-prima-b.jsonl) · [C per primo](../../fine-generatore/blocco2-riserva-prima-c.jsonl)

Si collauda la sola priorità di B per i primi 8 s nel gruppo con quattro gradini, da 3.300 kcal. Le regole di ogni gradino, l’ordine di scelta del piano e il limite complessivo restano invariati. L’ingresso normale deve ripetere almeno un recupero e conservare o migliorare il gradino di tutti i tre controlli prima di rifare il banco intero. La prova intera sarà confrontata coppia per coppia con le 214 promozioni del secondo candidato.

### Collaudo della priorità temporanea alla riserva

Banco del candidato completato con codice 0 dopo un recupero nelle prove mirate. BR-A13/202 passa in B, BR-A13/101 scade. I tre controlli conservano almeno il gradino di riferimento.

[Prove mirate](../../fine-generatore/blocco2-riserva-mirate.jsonl) · [Banco candidato](../../fine-generatore/blocco2-riserva-banco.jsonl)
Coppie registrate 240. Promosse 222, scadute 18, impossibili dimostrate 0, senza piano per altro 0, bocciate 0, oltre 60 s 0, non valide 0.
Tempi min / mediana / max 6,27 / 17,70 / 57,47 s.

### Esito del terzo candidato

222/240 piani promossi. La distribuzione è A 188, B 31, C 2, D 1. Si recuperano otto coppie e si conservano tutte le 214 promozioni del secondo candidato. Su dieci coppie migliora il gradino e su otto peggiora. La mediana cala di 20,84 s rispetto alla replica di riferimento e sale di 2,40 s rispetto al secondo candidato. La nuova partenza da B è usata in 69 coppie e tutte le otto promozioni aggiuntive sono in quel gruppo. Le ricerche partite con due worker sono 2.673. Si separano 1.822 chiusure native prima della ricerca e 137 annullamenti documentati.

I tre semi di BR-E14 scadono nel generatore. Il certificato indipendente distingue quei tre esiti dalle 15 scadenze su profili ammissibili. Le 15 coppie erano già scadute nel secondo candidato. BR-A17, BR-C05 e BR-C07 scadono con tutti e tre i semi. Per BR-C05 e BR-C07 l’isolamento di A ha trovato quattro piani, ma riservare 50 s solo ad A perde BR-C09/202. Per BR-A17/101 anche C isolato scade. Le altre scadenze sono BR-A11/101, BR-A13/101, BR-B18/303, BR-C03/303, BR-E08/303 e BR-E17/202.

Il criterio del blocco 2 richiede 237 piani approvati entro 60 s più il certificato di BR-E14. Restano aperte la ricerca sulle 15 coppie e la revisione indipendente del candidato completo. Il terzo candidato è registrato nel commit `bfb3913`. Nessuna modifica al banco, al giudice, al catalogo, alle regole o al limite complessivo. Base del candidato `925a0ed`. Il commit `bfb3913` contiene il file di ricerca verificato nella serie da 222 piani.

[Confronto per coppia](../../fine-generatore/blocco2-riserva-confronto.csv) · [Riepilogo con le 15 coppie](../../fine-generatore/blocco2-riserva-riepilogo.json) · [Dati grezzi](../../fine-generatore/blocco2-riserva-banco.jsonl) · [Diagnosi](../../fine-generatore/BLOCCO2-DIAGNOSI.md)

## Ripresa del 26 novembre · Misura della prima fase

Si parte dal candidato da 222 promozioni. In BR-C05 e BR-C07 molti tentativi brevi finiscono senza un piano intermedio. Si ripete il gradino A isolato con due CPU e due worker, confrontando la finestra lunga attuale di 6 s e una finestra di 15 s. Resta la finestra breve di 1,5 s e si conservano il budget della fase integrale e il limite complessivo. Tre coppie scadute e due controlli. Si registrano i tempi e la quantità di valori che la prima fase passa alla seconda. Una correzione è in considerazione soltanto se la prova isolata recupera una coppia e i controlli restano promossi. Prima di ogni eventuale modifica occorre confermare il risultato nell’ingresso normale. Il codice del generatore resta quello del candidato precedente.

La misura è pronta e in attesa di alimentazione stabile. Il controllo della macchina ha fermato entrambi gli avvii prima di Docker perché il Mac risultava a batteria. Fra i due controlli compariva l’alimentazione di rete, con batteria indicata in scarica. Zero corse nuove. Alla ripresa eseguire il [copione di misura](../../fine-generatore/esegui_blocco2_fase1.py), che controlla nuovamente l’alimentazione prima di partire e dopo ogni corsa.

Sulle due scadenze isolate di BR-C07, la costruzione richiede 0,84–0,87 s. La prima fase occupa 24,67–24,79 s e la fase integrale 31,05–31,19 s, distribuite su sei tentativi. Il ritardo riguarda la ricerca e la ripetizione dei tentativi. Dai dati precedenti manca la prova che allungare la prima fase consenta un recupero. [Tempi riletti](../../fine-generatore/BLOCCO2-DIAGNOSI.md)

## Frutta fresca per pasto

Il modello A–D e il ricontrollo esatto limitano la frutta fresca totale a 150 g in ciascun pasto o spuntino, compresa la colazione. La porzione standard e la distribuzione sono nelle [Linee guida CREA 2018](https://sapermangiare.an.crea.gov.it/493/le-giuste-porzioni-e-le-frequenze-di-consumo-consigliate.html) e nel [capitolo sulla frutta e verdura](https://sapermangiare.an.crea.gov.it/files/download/linee-guida/linee-guida-02.pdf). Il minimo giornaliero frutta e verdura di 400 g e i gradini già previsti per le calorie alte restano invariati.

Base `bfb3913` con 222/240 promossi, 18 scadenze e mediana 17,70 s. Nei 222 menu, 76 colazioni su 1.554 superano 300 g di frutta fresca, con un massimo di 564 g. I 20 test Python mirati passano, inclusi il controllo esatto a 150 g e il rifiuto di due portate che superano insieme il limite.

La replica completa usa gli stessi input D1 e il giudice congelato. Copia Docker preparata. Il controllo dell’alimentazione ha fermato la partenza e manca anche la configurazione Lima della macchina virtuale precedente. Esiti aggiornati e confronto per profilo in attesa. Le 15 coppie rimaste sono fuori da questa verifica.

- Banco completo 240/276 + tempi + macchina virtuale, da fare con il Mac in carica prima del lancio.
