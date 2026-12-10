# Banco Catalogo Italia — prima e dopo

108 corse per fotografia. Adattatore python-due-fasi, Python 3.14.10, stessi 36 profili e semi 101, 202 e 303.

| Misura | Prima | Dopo |
|---|---:|---:|
| Piani trovati | 106 | 105 |
| Piani promossi | 106 | 105 |
| Profili promossi | 35 | 33 |
| Tempo medio a parete | 23,93 s | 78,98 s |
| Tempo massimo a parete | 57,49 s | 3978,08 s |

- Commit del prima `950cab7aee47dc7a88f46b700321fd6d7fe15d65` e del dopo `d8cbe08f198f83fc0f860238706d501ab0ddbde5`.
- Risultati del prima in `banco/risultati/2026-12-10-1247/checkpoint.json` e del dopo in `banco/risultati/2026-12-10-1340/checkpoint.json`.
- Il dopo comprende sia le modifiche della fotografia sia il nuovo vincolo. I due effetti non sono isolati dai tempi o dagli esiti del confronto.

Su 1442 pranzi e cene confrontabili, 103 del prima violano la nuova regola. Di questi, 103 hanno portate diverse nel dopo. Nel dopo, il controllo sui piani restituiti rileva 0 pasti in violazione.

## Profili che cambiano esito

- P09 passa da PASSA a FALLISCE.
- P20 passa da PASSA a FALLISCE.

## Corse che cambiano esito e motivi

- P09/303 ha avuto «piano promosso» nel prima e «tempo_esaurito» nel dopo.
- P20/101 ha avuto «piano promosso» nel prima e «tempo_esaurito» nel dopo.
- P25/101 ha avuto «tempo_esaurito» nel prima e «piano promosso» nel dopo.
- P25/202 ha avuto «tempo_esaurito» nel prima e «piano promosso» nel dopo.
- P25/303 ha avuto «piano promosso» nel prima e «tempo_esaurito» nel dopo.

## Qualità della misura dei tempi

Il registro macOS di alimentazione (`pmset -g log`) registra l’ingresso in sospensione alle 14:25:40 CET e il risveglio alle 15:53:25 CET. I tempi a parete sono riportati come registrati e includono l’interruzione. P32/303 registra 1.022,87 s a parete e 26,34 s interni a Python. P33/101 registra 3.978,08 s a parete e 57,19 s interni. Il confronto delle prestazioni a parete resta sospeso. La raccolta ricette è stata avviata durante il banco.

Entrambi i banchi hanno completato 108 generazioni e poi hanno restituito `spawn EPERM` su `ps` alla chiusura della telemetria di sistema. I checkpoint completi nelle corse sono conservati in formato gzip assieme ai resoconti. Il macOS ha sospeso il dopo senza cambiare la data o la settimana del piano.

## Fotografia e regole

- La fotografia del dopo è `banco/catalogo/2026-12-10-dopo.json`, commit `f31f606`. Il confronto per ID verifica due rimozioni, due sostituzioni di ingredienti e le modifiche a nomi e passaggi legate alla richiesta. I 28 lotti locali e la stagionalità sono stati conservati. I piatti al filtro Italia passano da 515 a 513 e quelli caricati da Python da 481 a 479.
- La nuova regola del commit `d8cbe08` vale per tutte le coppie di piatti di pranzo e cena. Un secondo piatto con almeno 20 g effettivi di formaggio, ricotta o panna è incompatibile con un piatto di pesce. Le soglie esistenti sono state conservate.
- Le cinque voci di formaggi e ricotta usate nei primi, secondi e contorni del mercato Italia risultano tutte riconosciute. Nel catalogo completo restano famiglie specifiche come feta e provolone, oggi fuori da questo insieme, da includere nel riconoscimento se si amplia il catalogo.
- Verificati 118 test Node, 7 test Python mirati al modello e una prova diretta della soglia del formaggio a 20 g. Orzo con taccole resta in lista per il ruolo, perché la lista finale di interventi sulla fotografia non lo comprende.
