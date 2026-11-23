# Quadrio · Stato della chiusura del generatore

Aggiornato il 23 novembre 2026. Piano integrale in [PIANO-FINE-GENERATORE.md](PIANO-FINE-GENERATORE.md).

## Ripartenza

- Copia di lavoro del prototipo. Ramo `quadrio/servizio-python-locale-notte`, base `11991f3`. Il ramo del banco sul repository originale è a `1c8efdd`.
- Fatto. Brief archiviato qui nel repository. Blocco 1 chiuso dopo la verifica di entrambe le serie. Il prototipo D1 imposta due worker CP-SAT, verifica la riga nativa e ha una configurazione Docker Compose con due CPU.
- In corso. Blocco 1. Blocco 1 verificato. Prima serie e replica indipendente complete. Verdetto acquisito e rilievo sul controllo corretto. Passo successivo, diagnosi del blocco 2.
- In attesa di Matteo. Nulla.
- Ultimo banco completo disponibile. 200/240 promossi entro 60 s, 39 scadenze di ricerca, un processo interrotto, zero oltre il limite. BR-E14 ha una prova indipendente di impossibilità sul catalogo 2H, per i tre semi. Le condizioni di questa serie, con massimo due worker per solve sul Mac, differiscono dalla nuova serie Docker con due worker fissi e due CPU.
- Ultimi tempi a parete. Minimo 5,16 s, mediana 24,03 s, P90 57,35 s, massimo 57,43 s. La serie storica aveva 199/240 promozioni. La prova separata a due worker fissi sul Mac si era fermata a 98/199 con sei scadenze.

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
