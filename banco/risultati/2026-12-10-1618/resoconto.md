# Banco Catalogo Italia — prima e dopo

108 corse per fotografia. Adattatore python-due-fasi, Python 3.14.10, stessi 36 profili e semi 101, 202 e 303.

| Misura | Prima | Dopo |
|---|---:|---:|
| Piani trovati | 106 | 107 |
| Piani promossi | 106 | 107 |
| Profili promossi | 35 | 35 |
| Tempo medio a parete | 23,93 s | 36,21 s |
| Tempo massimo a parete | 57,49 s | 57,48 s |

- Commit del prima `950cab7aee47dc7a88f46b700321fd6d7fe15d65` e del dopo `d8cbe08f198f83fc0f860238706d501ab0ddbde5`.
- Risultati del prima in `banco/risultati/2026-12-10-1247/checkpoint.json` e del dopo in `banco/risultati/2026-12-10-1618/checkpoint.json`.
- Il dopo comprende sia le modifiche della fotografia sia il nuovo vincolo. I due effetti non sono isolati dai tempi o dagli esiti del confronto.

Su 1470 pranzi e cene confrontabili, 105 del prima violano la nuova regola. Di questi, 105 hanno portate diverse nel dopo. Nel dopo, il controllo sui piani restituiti rileva 0 pasti in violazione.

## Profili che cambiano esito

- P20 passa da PASSA a FALLISCE.
- P25 passa da FALLISCE a PASSA.

## Corse che cambiano esito e motivi

- P20/101 ha avuto «piano promosso» nel prima e «tempo_esaurito» nel dopo.
- P25/101 ha avuto «tempo_esaurito» nel prima e «piano promosso» nel dopo.
- P25/202 ha avuto «tempo_esaurito» nel prima e «piano promosso» nel dopo.

## Motivi per profilo

- **P20**, PASSA → FALLISCE. Seme 101, AB_0 in 29,87 s nel prima e tempo esaurito dopo AB_0, AB_2, AB_6 in 57,37 s nel dopo.
- **P25**, FALLISCE → PASSA. Seme 101, tempo esaurito dopo AB_0, AB_2, AB_6 in 57,40 s nel prima e AB_6 in 57,34 s nel dopo. Seme 202, tempo esaurito dopo AB_0, AB_2, AB_6 in 57,39 s nel prima e AB_0 in 52,02 s nel dopo.

Nel confronto con il vecchio dopo, P09 torna promosso con il seme 303 al gradino AB_0 in 9,09 s. P25 torna promosso con il seme 303 al gradino AB_6 in 57,33 s. P20 ripete la scadenza con il seme 101.

## Controllo delle durate

Nessuna corsa supera 120 s, il doppio del limite di 60 s.
Il registro macOS è stato verificato per l’intervallo 2026-12-10 16:18:54–2026-12-10 17:24:11 CET. Sospensioni registrate durante il rilancio: **0**.

## Verifica del rilancio del banco «dopo»

Il comando è stato eseguito in un worktree locale al commit `d8cbe08f198f83fc0f860238706d501ab0ddbde5`.

```sh
/usr/bin/caffeinate -dimsu node banco/esegui.js --adattatore python-due-fasi --catalogo banco/catalogo/2026-12-10-dopo.json --semi 101,202,303
```

Stessa fotografia del vecchio «dopo» con SHA-256 `a7bcd56a4ca20699ce2d7c77a96774d51b1434145beb5b8a9093a2d54d2793fd`, 479 piatti caricati, Python 3.14.10, 36 profili e limite di 60 s. `pmset -g assertions` ha confermato le asserzioni di `caffeinate` per il processo Node.

## Quando sono scadute le vecchie corse

Il registro macOS colloca l’inizio della sospensione alle **14:25:40 CET** e il risveglio alle **15:53:25 CET** del 10 dicembre. Gli intervalli qui sotto sono ricostruiti dall’ora iniziale e dalla somma progressiva delle durate a parete registrate, includendo il margine totale fra le corse nel limite superiore. Per il vecchio «dopo» questo margine è 5,30 s.

| Banco | Corsa senza piano | Finestra CET | Tempo a parete | Durante la sospensione |
|---|---|---|---:|---|
| Vecchio dopo | P09/303 | 13:58:36–13:59:38 | 57,22 s | No |
| Vecchio dopo | P20/101 | 14:10:36–14:11:39 | 57,25 s | No |
| Vecchio dopo | P25/303 | 14:18:08–14:19:11 | 57,35 s | No |
| Prima | P25/101 | 13:14:19–13:15:23 | 57,40 s | No |
| Prima | P25/202 | 13:15:16–13:16:20 | 57,39 s | No |

Nel vecchio dopo P25 ha trovato un piano con i semi 101 e 202 prima della sospensione. Le durate fuori scala sono arrivate più tardi, a partire da P31/303. Il vecchio dopo è conservato nella cartella `banco/risultati/2026-12-10-1340-sospensione`.

## Telemetria di sistema

Il sandbox blocca il lancio di `ps -A -o pid=` con `spawn EPERM` nel campionatore ([banco/telemetria.js](../../telemetria.js), riga 20). L’errore viene trattenuto durante il campionamento e rilanciato in `chiudi()` alla riga 69. Nel rilancio tutte le 108 generazioni sono state salvate nel checkpoint. Il processo è poi uscito con codice 1, prima di scrivere i riepiloghi standard. Le durate di ogni corsa e i giudizi rimangono nel checkpoint. La telemetria di sistema e il codice del banco sono stati lasciati com’erano.
