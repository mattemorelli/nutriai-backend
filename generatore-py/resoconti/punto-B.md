# Punto B — Rilanci isolati del banco 4 scelte

Scelta `pranzo_e_cena`. Tre invocazioni indipendenti e seriali per coppia profilo/seme sul ramo `quadrio/generatore-lancio` a `ba69906`. Ogni invocazione ha usato `node banco/esegui-calendario.js --profili Pxx --scelte pranzo_e_cena --semi NNN`. L'intera sequenza è stata protetta con `caffeinate -dimsu`.

Gli esiti vengono da `checkpoint.json`, con riscontro nel JSON della corsa. I tempi sono a parete (`parete_ms`) e in secondi. Nel giudizio del banco, «Piano» equivale a `PASSA` e «Messaggio chiaro» a `MESSAGGIO CHIARO`. Entrambi contano per la soglia 2/3. Le celle vuote con trattino indicano che la soglia sul codice attuale esclude il rilancio sul commit pre-3b `0c2f52a`.

**Tutte e cinque le corse sono classificate come rumore.** Sulle 15 repliche, 4 piani validi, 9 messaggi chiari e 2 ricerche inconcluse. Nessuna corsa ha richiesto il worktree pre-3b. Il criterio rileva zero regressioni 3b.

| Corsa | Attuale 1 (s) | Attuale 2 (s) | Attuale 3 (s) | Prima 1 (s) | Prima 2 (s) | Prima 3 (s) | Classificazione |
|---|---|---|---|---|---|---|---|
| P13/202 | [Messaggio chiaro · 57,009](../../banco/risultati/calendario-2026-12-21T00-57-15.847Z/checkpoint.json) | [Messaggio chiaro · 57,048](../../banco/risultati/calendario-2026-12-21T00-58-12.904Z/checkpoint.json) | [Messaggio chiaro · 57,056](../../banco/risultati/calendario-2026-12-21T00-59-10.003Z/checkpoint.json) | — | — | — | rumore (3/3 attuale) |
| P18/101 | [Piano · 57,067](../../banco/risultati/calendario-2026-12-21T01-00-07.107Z/checkpoint.json) | [Fallisce · 57,133](../../banco/risultati/calendario-2026-12-21T01-01-04.222Z/checkpoint.json) | [Piano · 57,114](../../banco/risultati/calendario-2026-12-21T01-02-01.419Z/checkpoint.json) | — | — | — | rumore (2/3 attuale) |
| P25/202 | [Messaggio chiaro · 57,059](../../banco/risultati/calendario-2026-12-21T01-02-58.579Z/checkpoint.json) | [Messaggio chiaro · 57,046](../../banco/risultati/calendario-2026-12-21T01-03-55.681Z/checkpoint.json) | [Messaggio chiaro · 57,062](../../banco/risultati/calendario-2026-12-21T01-04-52.771Z/checkpoint.json) | — | — | — | rumore (3/3 attuale) |
| P25/303 | [Messaggio chiaro · 57,042](../../banco/risultati/calendario-2026-12-21T01-05-49.875Z/checkpoint.json) | [Messaggio chiaro · 57,014](../../banco/risultati/calendario-2026-12-21T01-06-46.959Z/checkpoint.json) | [Messaggio chiaro · 57,024](../../banco/risultati/calendario-2026-12-21T01-07-44.017Z/checkpoint.json) | — | — | — | rumore (3/3 attuale) |
| P30/303 | [Piano · 57,099](../../banco/risultati/calendario-2026-12-21T01-08-41.083Z/checkpoint.json) | [Fallisce · 57,180](../../banco/risultati/calendario-2026-12-21T01-09-38.230Z/checkpoint.json) | [Piano · 57,147](../../banco/risultati/calendario-2026-12-21T01-10-35.478Z/checkpoint.json) | — | — | — | rumore (2/3 attuale) |

### Fallimenti e riscontri

- P18/101 e P30/303 sono fallite entrambe nella seconda replica con `UNKNOWN`, chiusura `tempo_esaurito`. Il banco ha registrato «Ricerca inconclusa o spiegazione insufficiente». Le altre due repliche di ciascuna corsa hanno prodotto un piano valido.
- I nove messaggi chiari hanno `status: INFEASIBLE` e `chiusura: impossibilita_dimostrata`. Il banco li accetta come chiusure definitive anche quando il codice generico è `ricerca_non_conclusa`.
- Tutte le 15 invocazioni preliminari sono fallite in 0,242–0,573 s con `FileNotFoundError: Classificazione mancante`. La fotografia a `ba69906` cambia solo l'impronta di `fabbisogno.js` rispetto alla fotografia a `0c2f52a`. Dopo aver verificato l'uguaglianza del resto del JSON, ho copiato localmente la classificazione già versionata, aggiornando solo il riferimento SHA-256 nel file ignorato da Git. Le 15 prove della tabella sono state eseguite da zero dopo questo ripristino. I log integrali sono nelle cartelle dei checkpoint, come `esecuzione.log`. [Primo errore](../../banco/risultati/calendario-2026-12-21T00-56-47.386Z/checkpoint.json) · [Ultimo errore](../../banco/risultati/calendario-2026-12-21T00-56-51.808Z/checkpoint.json).
- Nel checkpoint integrale a `505df10`, le cadute P25/202 e P25/303 erano su `solo_pranzo`. Le rispettive corse su `pranzo_e_cena` erano già `MESSAGGIO CHIARO`. Questa prova ha usato `pranzo_e_cena` per tutte e cinque le coppie richieste. [Checkpoint del banco 4 scelte](../../banco/risultati/calendario-2026-12-20T17-27-13.074Z/checkpoint.json).

## Completamento del punto B — solo pranzo

Nel [banco 4 scelte del 20/12](../../banco/risultati/calendario-2026-12-20T17-27-13.074Z/checkpoint.json) P25/202 e P25/303 erano entrambe `FALLISCE` per tempo esaurito, rispettivamente in 57,169 s e 57,243 s. Per ciascun seme ho eseguito tre corse isolate su `ba69906` con `--profili P25 --scelte solo_pranzo`, una alla volta sotto `caffeinate -dimsu`.

| Corsa | Replica 1 (s) | Replica 2 (s) | Replica 3 (s) | Classificazione |
|---|---|---|---|---|
| P25/202 | [Messaggio chiaro · 57,067](../../banco/risultati/calendario-2026-12-21T10-39-54.584Z/checkpoint.json) | [Messaggio chiaro · 57,010](../../banco/risultati/calendario-2026-12-21T10-40-51.704Z/checkpoint.json) | [Messaggio chiaro · 57,017](../../banco/risultati/calendario-2026-12-21T10-41-48.757Z/checkpoint.json) | Rumore, 3/3 |
| P25/303 | [Messaggio chiaro · 57,052](../../banco/risultati/calendario-2026-12-21T10-42-45.816Z/checkpoint.json) | [Messaggio chiaro · 57,011](../../banco/risultati/calendario-2026-12-21T10-43-42.913Z/checkpoint.json) | [Messaggio chiaro · 57,062](../../banco/risultati/calendario-2026-12-21T10-44-39.970Z/checkpoint.json) | Rumore, 3/3 |

I checkpoint e i JSON concordano su 6/6 messaggi chiari, tutti con `INFEASIBLE` e chiusura `impossibilita_dimostrata` dopo l'aggiunta degli spuntini. Il criterio prefissato classifica entrambe le cadute come rumore. Zero rilanci richiesti su `0c2f52a`. [Log delle invocazioni](../../banco/risultati/2026-12-21-punti-BC).
