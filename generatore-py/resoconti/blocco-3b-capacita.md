# Blocco 3b · Capacità dei pasti e del budget

Ramo `quadrio/generatore-lancio`, controllo introdotto in `1d86146`. Settimana del 14 dicembre 2026, fotografia di lancio, stesse richieste del banco. I semi delle 33 corse vengono dalla sezione «Corse fallite» del banco 4 scelte. Le 14 corse budget usano il seme 101, con le fasce 4,07 e 4,75 €/1.000 kcal.

Il controllo rapido ha prodotto 0 prove definitive sulle 47 richieste. Il banco precedente dimostra la fattibilità di 6 richieste pranzo+cena a parità di vincoli e con un altro seme. Per le altre 27 richieste pranzo+cena manca sia una prova di impossibilità sia un piano verificato. Per le 14 richieste budget manca anche un piano verificato entro il tetto. Un rilassamento compatibile con le soglie può avere soluzioni che il generatore non accetta.

## Pranzo e cena

| Profilo | Semi | Esito della richiesta | Limite superiore medio / minimo richiesto, kcal | Motivo |
|---|---|---|---:|---|
| P04 | 101, 303 | Piano storico | 1.977,59 / 1.862,40 | Il banco precedente ha un piano al seme 202. |
| P05 | 101, 202, 303 | Non provata | 2.307,19 / 2.172,80 | Il limite giornaliero precedente è 2.644,84 kcal contro 2.016. Anche il limite medio resta sopra il minimo. |
| P06 | 101, 202, 303 | Non provata | 2.636,79 / 2.483,20 | Il limite aritmetico senza spuntini è sotto il minimo medio. Con gli spuntini la prova non basta. |
| P07 | 101, 202, 303 | Non provata | 2.883,99 / 2.716,00 | Il limite superiore supera il minimo richiesto. |
| P09 | 101, 202, 303 | Non provata | 2.311,66 / 2.250,40 | Il limite superiore supera il minimo richiesto. |
| P11 | 101, 202, 303 | Non provata | 2.389,59 / 2.250,40 | Il limite superiore supera il minimo richiesto. |
| P15 | 101, 202, 303 | Non provata | 2.389,59 / 2.250,40 | Il limite superiore supera il minimo richiesto. |
| P18 | 202, 303 | Piano storico | 1.977,59 / 1.862,40 | Il banco precedente ha un piano al seme 101. |
| P22 | 101, 202, 303 | Non provata | 1.977,59 / 1.862,40 | Il limite superiore supera il minimo richiesto. |
| P28 | 101 | Piano storico | 1.977,59 / 1.862,40 | Il banco precedente ha piani ai semi 202 e 303. |
| P30 | 101 | Piano storico | 1.977,59 / 1.862,40 | Il banco precedente ha piani ai semi 202 e 303. |
| P33 | 101, 202, 303 | Non provata | 2.142,39 / 2.017,60 | Il limite superiore supera il minimo richiesto. |
| P34 | 101, 202, 303 | Non provata | 2.883,99 / 2.716,00 | Il limite superiore supera il minimo richiesto. |

## Budget

| Profilo | Fascia | Esito del controllo | Limite inferiore / tetto, € | Motivo |
|---|---|---|---:|---|
| P06 | bassa | Non provata | 6,7670 / 91,168 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |
| P06 | media | Non provata | 6,7670 / 106,400 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |
| P07 | bassa | Non provata | 34,4788 / 99,715 | Il limite intero del solutore è sotto il tetto. |
| P07 | media | Non provata | 34,4788 / 116,375 | Il limite intero del solutore è sotto il tetto. |
| P09 | bassa | Non provata | 36,7008 / 82,621 | Il limite intero del solutore è sotto il tetto. |
| P09 | media | Non provata | 36,4961 / 96,425 | Il limite intero del solutore è sotto il tetto. |
| P13 | bassa | Non provata | 16,3917 / 82,621 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |
| P13 | media | Non provata | 16,3917 / 96,425 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |
| P20 | bassa | Non provata | 18,0874 / 91,168 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |
| P20 | media | Non provata | 18,0874 / 106,400 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |
| P25 | bassa | Non provata | 6,7670 / 91,168 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |
| P25 | media | Non provata | 6,7670 / 106,400 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |
| P34 | bassa | Non provata | 7,4015 / 99,715 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |
| P34 | media | Non provata | 7,4015 / 116,375 | CP-SAT è rimasto UNKNOWN. Il limite aritmetico è sotto il tetto. |

## Verifica

- Rilanci completi, in sequenza, con seme 101 e scadenza ordinaria. P04 pranzo+cena termina in `UNKNOWN` a 57,237 s, P05 pranzo+cena a 57,259 s, P06 pranzo+cena a 57,458 s e P06 budget medio a 56,634 s. Per questi quattro rilanci ci sono 0 piani e 0 prove di impossibilità. Le altre 43 richieste sono state rieseguite attraverso il solo controllo rapido.
- Caso di prova separato su P01 con tetto di 0,01 €. Il generatore ha restituito `BUDGET_TROPPO_BASSO` in 38,634 s, con limite inferiore provato di 3,1720635061 € e piano verificato da 24,57783975493 €. Il test dei messaggi controlla anche l'arrotondamento per eccesso al centesimo.
- Sicurezza. **0 falsi impossibili su 1.344 richieste con esito storico positivo**. Il controllo ha letto 864 piani dei cataloghi offline nei JSON del repository, inclusi 22 con budget. Ha ricostruito dal solo resoconto le richieste dei 300 piani delle quattro scelte, dei 72 cambi con pasto fuori e dei 108 sgarri. Per questi tre gruppi il resoconto attesta l'esito, mentre il menu completo non è disponibile.
- L'inventario ha contato anche 850 piani dei generatori precedenti ai cataloghi offline. Quei piani non rientrano nel controllo A-B. La verifica supplementare ha usato una finestra di 1,2 s per la prova estesa sui calendari `tutti` senza budget. Questo controllo esteso interviene in produzione con pasti scelti o budget.
- La prima verifica in lettura è rimasta attiva dopo il segnale di interruzione e si è sovrapposta per un tratto a quella definitiva. L'ho terminata prima dei rilanci completi. Entrambe le verifiche di capacità impiegavano un worker per solutore.
- Q8 sulle nuove prove. Sul codice precedente falliscono 18 nuovi casi. Sul codice modificato passano tutti e 18, e passano 68 casi complessivi nei tre file pytest mirati.
- I 4 test HTTP locali passano con accesso al loopback. Una prova aggiuntiva verifica HTTP 422 per il codice calorico con ricerca esaurita e HTTP 503 senza prova.
- Revisione indipendente con il ruolo `revisore` disponibile. Il modello Sonnet richiesto non era disponibile. Corrette l'attribuzione quando le due modalità hanno cause diverse e la dichiarazione di minimo quando l'ottimo riguarda un solo calendario.
- Nel replay delle 47 richieste, il controllo dura al massimo 4,023 s a parete.
- Nessuna prova del minimo di prezzo effettivo per le 14 richieste budget. Gli importi della tabella sono limiti inferiori, confrontati prima di arrotondarli per il resoconto.

```sh
generatore-py/.venv/bin/python -B banco/verifica-capacita.py --bersagli
generatore-py/.venv/bin/python -B banco/verifica-capacita.py
```

## Proposta per la nota di avanzamento

La nota nel vault è fuori dal perimetro di scrittura di questo lavoro. `node strumenti/avanzamento-generatore.js --da Codex --controlla` riporta il 58% sul contenuto attuale.

| Voce | Peso | Stato | Prova |
|---|---:|---|---|
| Blocco 3b · Controllo di capacità esteso e risposte dimostrate | 3 | fatto | `1d86146`, 18 test nuovi e 0 falsi impossibili su 1.344 richieste verificate. |
| Blocco 3b · Archiviare i menu completi dei banchi calendario, cambi e sgarro | 1 | da fare | I resoconti consentono di ricostruire 480 richieste con esito positivo. I JSON dei menu corrispondenti non sono nella cartella dei risultati. |
| Blocco 3b · Preservare il motivo specifico con la scelta sostenibile | 1 | fatto | `dcdc011`, due test su budget e calorie. |
| Blocco 3b · Mostrare in app il costo verificato al centesimo | 1 | fatto | `d376feb`, caso di prova da 0,025 € visualizzato come 0,03 € e valore esatto conservato. |

Proposta per lo Storico

- 2026-12-20 — Codex — Blocco 3b, controllo esteso e risposte IT/EN. Q8 18 falliti prima e 18 passati dopo, 68 pytest mirati passati. Sicurezza 0 falsi impossibili su 1.344 richieste. Quarantasette richieste bersaglio riesaminate, zero prove definitive e quattro rilanci integrali inconclusi. Sei richieste pranzo+cena hanno un piano storico con un altro seme. La voce sulle 14 corse budget resta aperta.
