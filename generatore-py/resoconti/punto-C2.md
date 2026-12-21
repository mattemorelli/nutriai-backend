# Punto C2 — P26 media e P35 bassa

## Repliche isolate

18 repliche seriali con `caffeinate -dimsu`, usando `esegui` e `verifica` di `banco/esegui-budget.js` in ogni versione. Seme 101, settimana del 14/12/2026, calendario «tutti», soglie 4,07, 4,75 e 6,58 €/1.000 kcal. Ogni versione ha usato la fotografia del proprio commit e la classificazione corrispondente. Le tabelle del catalogo, i dati della classificazione, le soglie e il codice del banco erano equivalenti nelle tre versioni. Il criterio è almeno due piani validi su tre. I tempi sono a parete, dal JSON del banco.

| Versione | Corsa | Replica 1 (s) | Replica 2 (s) | Replica 3 (s) | Piani |
|---|---|---|---|---|---:|
| `0712b1f` | P26 media | Piano · 35,816 | Piano · 36,323 | Inconclusa · 56,783 | 2/3 |
| `0712b1f` | P35 bassa | Inconclusa · 56,810 | Piano · 56,855 | Inconclusa · 56,780 | 1/3 |
| `0c2f52a` | P26 media | Piano · 27,934 | Piano · 45,644 | Inconclusa · 55,975 | 2/3 |
| `0c2f52a` | P35 bassa | Piano · 56,754 | Piano · 56,789 | Piano · 56,405 | 3/3 |
| `ba69906` | P26 media | Inconclusa · 55,927 | Piano · 56,254 | Inconclusa · 57,120 | 1/3 |
| `ba69906` | P35 bassa | Piano · 56,849 | Inconclusa · 56,765 | Inconclusa · 57,021 | 1/3 |

Nelle 18 repliche ci sono 10 piani, 8 ricerche non concluse e zero violazioni, errori o esiti `BUDGET_TROPPO_BASSO`. Le otto ricerche non concluse hanno stato `UNKNOWN` e chiusura `tempo_esaurito`. Il massimo è 57,120 s.

Per P26 media la perdita compare tra `0c2f52a` e `ba69906`. Per P35 bassa c'è già instabilità sul commit del riferimento 94/108, dove il banco originale aveva trovato un piano. La discesa da 3/3 a 1/3 si osserva tra `0c2f52a` e `ba69906`. Entrambe le corse superano la soglia su `0c2f52a`, quindi la condizione per misurare anche `7a95319` e `702d3a9` non scatta.

## Diagnosi R7

**1. Confronto strumentato.** Una corsa aggiuntiva per profilo e versione sui due lati della perdita. I marcatori JSONL misurano il tempo dall'ingresso Python e gli stati dei solve. Nella tabella, «tentativi» indica i tentativi del gradino esaminato e «fase 1 / 2» i tempi per la sua ultima ricerca, con tetto se avviata.

| Versione | Corsa e gradino | Precontrollo (s) | Ricerca ordinaria (s) e tentativi | Avvio con tetto (s) | Fase 1 / 2 (s), tentativi | Esito del gradino |
|---|---|---:|---|---:|---|---|
| `0c2f52a` | P26 media · AB_0 | — | 8,471 · 3 | 9,010 | 19,539 / 14,390 · 17 | Piano con tetto ricevuto a 45,010 s |
| `ba69906` | P26 media · AB_0 | 4,008 · `FEASIBLE` | 8,483 · 4 | 13,031 | 16,957 / 13,871 · 19 | `UNKNOWN`, controprova da 45,691 a 56,592 s |
| `0c2f52a` | P35 bassa · AB_6 | — | 6,641 · 1 | — | 1,103 / 2,684 · 1 | Piano ordinario entro il tetto ricevuto a 7,321 s |
| `ba69906` | P35 bassa · AB_6 | 4,014 · `UNKNOWN` | 8,524 · 3 | 13,080 | 21,107 / 8,913 · 16¹ | `UNKNOWN`, controprova da 45,935 a 55,882 s |

¹ Per P35 bassa su `ba69906`, il coordinatore conserva i dettagli dei tentativi e delle fasi del primo gradino, AB_0. La traccia di AB_6 separa i solve della sua ricerca con tetto (20 conclusi, 14,676 s CP-SAT complessivi, nessun candidato finale) da quelli della controprova (2 `UNKNOWN`, 8,720 s CP-SAT complessivi).

Il commit `1d86146` ha aggiunto il rilassamento esteso di capacità prima del lancio dei gradini in presenza di budget, anche con calendario «tutti». Nelle due tracce su `ba69906` il limite inferiore di costo è sotto il tetto e il precontrollo prosegue senza certificato d'impossibilità e senza cambiare richiesta. L'ordine di lancio è AB_0, AB_2, AB_6 in entrambe le versioni, rispettivamente nell'intervallo 0,228–0,269 s e 4,233–4,249 s. Nelle quattro tracce non parte il ramo integrale iniziale. Il replay del 3b non è nel percorso dell'adattatore del banco. Le controprove finali di minimizzazione e i solve senza tetto già esistevano su `0c2f52a`. Il percorso JSONL dell'app è estraneo all'esecuzione di queste repliche.

**2. Controllo isolato sul precontrollo.** Su una copia staccata di `ba69906` ho escluso solo il precontrollo iniziale per calendario «tutti», lasciando attivi i vincoli del modello, il tetto e le controprove. La prima replica di ciascuna corsa ha anche la traccia temporale. Anche queste sei repliche hanno zero violazioni.

| Corsa su copia diagnostica | Replica 1 (s) | Replica 2 (s) | Replica 3 (s) | Piani |
|---|---|---|---|---:|
| P26 media | Piano · 56,712 | Piano · 56,689 | Piano · 56,706 | 3/3 |
| P35 bassa | Piano · 56,856 | Inconclusa · 56,803 | Inconclusa · 56,813 | 1/3 |

- **P26 media.** Senza il precontrollo, AB_2 avvia la ricerca con tetto a 8,988 s invece di 13,015 s, e nella replica tracciata consegna il piano a 44,784 s. Nei tre rilanci AB_2 trova sempre un piano con tetto. La controprova recupera inoltre un piano valido di AB_6 in tutte e tre le repliche. Il precontrollo iniziale spiega la perdita di tempo utile con tetto e la sua esclusione recupera la resa da 1/3 a 3/3.
- **P35 bassa.** L'esclusione anticipa l'avvio con tetto di AB_6 da 13,080 a 9,070 s. Nella replica tracciata recupera un piano con tetto a 45,841 s. Negli altri due rilanci, tetto e controprove restano `UNKNOWN`. La finestra recuperata aiuta in una replica, ma il totale resta 1/3. Anche la prima ricerca ordinaria oscilla a parità di codice tra un piano valido e nessun candidato utile. La causa del calo da 3/3 rimane aperta.

## Correzione

Nessuna modifica o commit al generatore. I due tentativi di diagnosi isolano il costo per P26, ma il controllo non ripristina entrambe le corse e per P35 manca una causa dimostrata. I rilanci post-correzione, Q8 e il banco completo di capacità non scattano. Il controllo leggero all'ingresso del banco di capacità ha anche rilevato un problema distinto. `FOTO_LANCIO` in `banco/verifica-capacita.py` usa il digest della fotografia precedente, e il caricamento su `ba69906` restituisce `SHA-256 della fotografia non corrispondente`.

[Dati JSON delle 18 repliche e del controllo isolato](../../banco/risultati/2026-12-21-punto-C2/esiti) · [Tracce temporali JSONL](../../banco/risultati/2026-12-21-punto-C2/tracce) · [Verifica della fotografia](../../banco/risultati/2026-12-21-punto-C2/verifica-hash.log)
