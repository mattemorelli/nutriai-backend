# Punto C — Banco budget

Banco `node banco/esegui-budget.js --prova` su `ba69906` nel ramo `quadrio/generatore-lancio`, sotto `caffeinate -dimsu`. Le 108 corse usano il seme 101, la settimana del 14/12/2026 e le soglie 4,07, 4,75 e 6,58 €/1.000 kcal. Esiti e tempi sono letti dai JSON delle corse. Errori e violazioni sono verificati nei contatori JSON del banco.

## Primo passaggio

| Fascia | Piani di riferimento | Piani | Senza piano | BUDGET_TROPPO_BASSO | Ricerche non concluse | Violazioni salute | Errori | Media a parete (s) | Max a parete (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bassa | 29 | 28 | 8 | 0 | 8 | 0 | 0 | 42,483 | 56,958 |
| Media | 29 | 26 | 10 | 0 | 10 | 0 | 0 | 39,982 | 57,009 |
| Alta | 36 | 36 | 0 | 0 | 0 | 0 | 0 | 37,141 | 56,905 |
| **Totale** | **94** | **90** | **18** | **0** | **18** | **0** | **0** | **39,869** | **57,009** |

Tutti i 18 esiti senza piano sono `ricerca_non_conclusa`, con stato `UNKNOWN` e chiusura `tempo_esaurito`. Il banco ha restituito zero cifre minime di budget. I 14 casi già inconclusi nel riferimento sono rimasti inconclusi. Il confronto per coppia profilo/fascia identifica quattro perdite al primo passaggio: P35 in bassa e P05, P26 e P35 in media.

- [Log del banco](../../banco/risultati/2026-12-21-punti-BC/budget-prova.log)
- [JSON delle 108 corse](/private/tmp/nutriai-lancio-budget.VI2qkh/quadrio-budget-6avdDw)
- [JSON del riferimento da 94 piani](/private/tmp/nutriai-v2-correzione.ei6VLf/quadrio-budget-umE3Y9)

## Rilanci delle quattro perdite

Per ogni coppia ho eseguito tre repliche isolate e seriali sotto `caffeinate -dimsu`. Le repliche chiamano le stesse funzioni di esecuzione e verifica di `esegui-budget.js`, con profilo, fascia, seme e settimana del banco. I tempi sono a parete.

| Corsa | Replica 1 (s) | Replica 2 (s) | Replica 3 (s) | Classificazione |
|---|---|---|---|---|
| P05 media | [Inconclusa · 56,188](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P05-media-1.json.verifica.json) | [Piano · 56,801](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P05-media-2.json.verifica.json) | [Piano · 56,826](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P05-media-3.json.verifica.json) | Rumore, 2/3 |
| P26 media | [Piano · 32,595](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P26-media-1.json.verifica.json) | [Inconclusa · 56,815](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P26-media-2.json.verifica.json) | [Inconclusa · 56,798](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P26-media-3.json.verifica.json) | Perdita confermata, 1/3 |
| P35 bassa | [Inconclusa · 57,319](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P35-bassa-1.json.verifica.json) | [Inconclusa · 56,993](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P35-bassa-2.json.verifica.json) | [Inconclusa · 56,761](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P35-bassa-3.json.verifica.json) | Perdita confermata, 0/3 |
| P35 media | [Piano · 56,988](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P35-media-1.json.verifica.json) | [Piano · 56,766](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P35-media-2.json.verifica.json) | [Piano · 56,997](../../banco/risultati/2026-12-21-punti-BC/rilanci-budget/P35-media-3.json.verifica.json) | Rumore, 3/3 |

Le 12 repliche hanno prodotto 6 piani validi e 6 ricerche non concluse per tempo esaurito, con zero violazioni, zero errori e zero `BUDGET_TROPPO_BASSO`. Il criterio di salute è soddisfatto. Il criterio di tenuta rispetto ai 94 piani di riferimento fallisce per due corse, P26 media e P35 bassa. Con il rumore riclassificato, il confronto riconosce 92/108 corse con piano (bassa 28, media 28, alta 36).
