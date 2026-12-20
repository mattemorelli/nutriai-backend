# Blocco 3b · Diagnosi CP-SAT dei 41 bersagli

Richieste del [Blocco 3b](blocco-3b-capacita.md), fotografia di lancio del 18 dicembre 2026, settimana del 14 dicembre. Sono incluse le 27 corse pranzo+cena ancora aperte e le 14 a budget basso o medio, tutte con il loro seme originale.

Il replay e i rilanci hanno verificato 3 piani pranzo+cena per P22 e 3 richieste impossibili per P09, coperte dalla stessa prova su due modelli integrali. Restano 35 richieste inconcluse, 21 pranzo+cena e 14 budget.

## Metodo

Il replay costruisce `ModelloAB` con le scelte utente, il calendario, i filtri di catalogo, i vincoli settimanali e nutrizionali, gli avanzi, la varietà componibile della colazione e, per le corse budget, il tetto di spesa esatto e le esclusioni per i prezzi mancanti. Usa il gradino di produzione più ampio consentito al profilo, AB_6 o AB_7. Le concessioni di questi gradini fanno parte del generatore già in uso. Il modello integrale del replay li applica senza disattivare ulteriori vincoli. Per pranzo+cena si interroga prima il calendario senza spuntini, poi quello con gli spuntini ammessi dalla procedura di recupero. Una prova globale richiede `INFEASIBLE` in entrambe le modalità.

Le corse sono eseguite in serie nello stesso processo, con un solo solve alla volta e sei worker interni per il solve integrale. I semi 202 e 303 usano anche la permutazione dell'ordine di ricerca e la linearizzazione a livello 2. Per il budget, l'archivio può dare un suggerimento iniziale al solutore. Il suggerimento lascia libere tutte le variabili e la ricerca minimizza il costo con il tetto ancora attivo. I candidati sono ricalcolati e passati ai giudici esistenti, con i tempi reali. Lo stato `PIANO` richiede il loro esito `PASSA`.

Quando il solve integrale resta inconcluso, una copia del modello prova a togliere il solo gruppo `calorie` per pranzo+cena o il solo `tetto_costo` per il budget. Un risultato fattibile in quella copia individua una sensibilità alla regola. Solo il solve integrale può dimostrare l'impossibilità della richiesta originale. Su un modello integrale `INFEASIBLE`, un secondo solve con le regole indicizzate come assunzioni cerca un nucleo sufficiente. Il nucleo può includere più regole e si appoggia ai vincoli strutturali del modello.

Il tempo per riga è il tempo a parete della richiesta, inclusi costruzione del modello, diagnosi e ricontrollo. I dettagli dei singoli solve sono nelle [tracce JSONL](blocco-3b-diagnosi/corse.jsonl). Il pilota P05 usa un'altra risoluzione integrale, documentata a parte.

```sh
generatore-py/.venv/bin/python -Bu banco/diagnosi-3b.py --uscita generatore-py/resoconti/blocco-3b-diagnosi
generatore-py/.venv/bin/python -B banco/verifica-capacita.py
```

## P05 e P09

Per **P05 pranzo+cena** il [pilota integrale](blocco-3b-diagnosi/p05-pilota.jsonl) ha restituito `UNKNOWN` al seme 101, dopo 55,288 s senza spuntini e 56,926 s con spuntini. Il log grezzo della corsa da 400 s citata nel brief non è presente fra i resoconti del repository consultati. Il replay ha restituito ancora `UNKNOWN` in entrambe le modalità ai semi 101, 202 e 303. I due ultimi semi hanno usato un altro ordine delle variabili. Il limite superiore precedente di 2.644,84 kcal resta sopra le 2.016 richieste al giorno. Ai semi 101 e 303 la copia senza spuntini diventa fattibile togliendo il gruppo calorico. Rimane aperta la fattibilità della richiesta completa.

Per **P09 pranzo+cena** il seme 202 ha dato `INFEASIBLE` su AB_6 senza spuntini in 8,897 s e con spuntini in 20,595 s di CP-SAT. Le impronte dei modelli, senza obiettivo e senza suggerimenti, coincidono per tutti i semi in ciascuna modalità. I solve 101 e 303 sono rimasti `UNKNOWN`, ma la prova riguarda gli stessi due insiemi di vincoli. Per entrambi i semi e per entrambe le modalità la sola rimozione del gruppo calorie (fasce del pasto, del giorno e della media settimanale) dà una soluzione. Il gruppo calorico partecipa quindi al conflitto con gli altri vincoli. Il nucleo sufficiente delle assunzioni è rimasto da isolare.

Il replay ha serializzato P09/202 nel formato che l'app tratta come `nessun_piano`. L'esito del generatore è `impossibile`, con `ricerca_esaurita: true`, `motivo.status: INFEASIBLE` e `motivo.codice: VINCOLI_INCOMPATIBILI`. La risposta include il gradino AB_6, le 2.900 kcal del profilo, il target proteico di 96 g e i due esiti del solutore. Il giudice calendario ha risposto `MESSAGGIO CHIARO` con zero violazioni. La formattazione è collegata al replay offline.

## Esito per corsa

`Calorie` in tabella identifica una copia fattibile dopo la rimozione dell’intero gruppo calorico. Il replay e gli eventuali rilanci riportano i rispettivi tempi a parete. I solve originali dei semi P09 101 e 303 restano `UNKNOWN` nelle tracce.

### Pranzo e cena

| Profilo | Seme | Esito | Regola o riscontro | Replay, s | Rilancio, s |
|---|---:|---|---|---:|---:|
| P05 | 101 | UNKNOWN | Calorie, senza spuntini | 61,362 | — |
| P05 | 202 | UNKNOWN | Nessuna isolata | 62,086 | — |
| P05 | 303 | UNKNOWN | Calorie, senza spuntini | 62,051 | — |
| P06 | 101 | UNKNOWN | Calorie, senza spuntini | 61,919 | — |
| P06 | 202 | UNKNOWN | Nessuna isolata | 62,281 | — |
| P06 | 303 | UNKNOWN | Nessuna isolata | 62,283 | — |
| P07 | 101 | UNKNOWN | Calorie, senza spuntini | 61,547 | — |
| P07 | 202 | UNKNOWN | Calorie, senza spuntini | 62,114 | — |
| P07 | 303 | UNKNOWN | Calorie, senza spuntini | 62,113 | — |
| P09 | 101 | INFEASIBLE da 202 | Calorie, entrambe le modalità | 52,970 | — |
| P09 | 202 | INFEASIBLE | Calorie, entrambe le modalità | 47,922 | — |
| P09 | 303 | INFEASIBLE da 202 | Calorie, entrambe le modalità | 52,907 | — |
| P11 | 101 | UNKNOWN | Calorie, entrambe le modalità | 58,933 | — |
| P11 | 202 | UNKNOWN | Calorie, entrambe le modalità | 59,040 | — |
| P11 | 303 | UNKNOWN | Calorie, entrambe le modalità | 57,870 | — |
| P15 | 101 | UNKNOWN | Calorie, senza spuntini | 60,794 | — |
| P15 | 202 | UNKNOWN | Calorie, senza spuntini | 60,684 | — |
| P15 | 303 | UNKNOWN | Calorie, entrambe le modalità | 60,425 | — |
| P22 | 101 | Piano verificato | Piano con spuntini | 36,214 | — |
| P22 | 202 | Piano verificato | Piano con spuntini | 52,460 | 4,405 |
| P22 | 303 | Piano verificato | Piano con spuntini | 52,307 | 4,462 |
| P33 | 101 | UNKNOWN | Nessuna isolata | 62,337 | — |
| P33 | 202 | UNKNOWN | Nessuna isolata | 62,965 | — |
| P33 | 303 | UNKNOWN | Nessuna isolata | 63,873 | — |
| P34 | 101 | UNKNOWN | Calorie, entrambe le modalità | 60,646 | — |
| P34 | 202 | UNKNOWN | Calorie, entrambe le modalità | 60,664 | — |
| P34 | 303 | UNKNOWN | Calorie, entrambe le modalità | 58,849 | — |

### Budget, seme 101

La colonna di diagnosi riporta il costo di un piano verificato dopo la rimozione del solo tetto. Tutte le esclusioni per prezzi mancanti sono rimaste attive. Il tempo del rilancio senza tetto è condiviso fra le due fasce dello stesso profilo.

| Profilo | Fascia | Tetto, € | Esito con tetto | Diagnosi senza tetto | Replay, s | Rilancio, s |
|---|---|---:|---|---|---:|---:|
| P06 | bassa | 91,168 | UNKNOWN | Piano da 116,75 € | 46,358 | 22,212 |
| P06 | media | 106,400 | UNKNOWN | Piano da 116,75 € | 46,398 | 22,212 |
| P07 | bassa | 99,715 | UNKNOWN | Piano da 128,21 € | 46,291 | 19,168 |
| P07 | media | 116,375 | UNKNOWN | Piano da 128,21 € | 46,388 | 19,168 |
| P09 | bassa | 82,621 | UNKNOWN | FEASIBLE, fuori tempo al giudice | 45,573 | 113,273 / 111,761 |
| P09 | media | 96,425 | UNKNOWN | FEASIBLE, fuori tempo al giudice | 45,630 | 113,273 / 111,761 |
| P13 | bassa | 82,621 | UNKNOWN | Piano da 128,35 € | 45,943 | 19,136 |
| P13 | media | 96,425 | UNKNOWN | Piano da 128,35 € | 46,308 | 19,136 |
| P20 | bassa | 91,168 | UNKNOWN | Piano da 118,33 € | 45,820 | 41,942 |
| P20 | media | 106,400 | UNKNOWN | Piano da 118,33 € | 45,823 | 41,942 |
| P25 | bassa | 91,168 | UNKNOWN | Piano da 129,37 € | 46,209 | 19,116 |
| P25 | media | 106,400 | UNKNOWN | Piano da 129,37 € | 46,205 | 19,116 |
| P34 | bassa | 99,715 | UNKNOWN | Piano da 124,26 € | 46,194 | 19,554 |
| P34 | media | 116,375 | UNKNOWN | Piano da 124,26 € | 46,152 | 19,554 |

I rilanci del budget **P09** con il solo tetto rimosso hanno dato `FEASIBLE` in entrambi i tentativi. I tempi interni del solutore sono stati 111,625 e 110,159 s, a fronte di limiti impostati intorno a 17 s. Il tempo a parete è rimasto sotto 120 s. Il giudice ha respinto entrambi i candidati per la sua soglia di 60 s. Per gli altri sei profili i testimoni validati costano più di entrambe le fasce. Le 14 corse col tetto attivo restano `UNKNOWN` e il minimo necessario rimane da dimostrare.

Per **P22** il seme 101 ha prodotto un piano con spuntini in 36,214 s. Nei rilanci 202 e 303 il menu archiviato, usato solo come suggerimento, ha prodotto di nuovo un piano sul modello integro e il giudice lo ha validato. Il precontrollo ordinario del seme 101 restituisce `spuntini_aggiunti: false` e si ferma dopo il controllo senza spuntini. Il modello senza spuntini resta `UNKNOWN`.

La prova diagnostica supplementare che rimuove il solo minimo AR del calcio ha restituito `UNKNOWN` per P05/101 con spuntini e per P33/101 in entrambe le modalità. Restano aperte 21 richieste pranzo+cena distribuite su sette profili e tutte le 14 richieste budget. I rilanci, le impronte e la risposta codificata sono nelle [tracce aggiuntive](blocco-3b-diagnosi/rilanci.jsonl).
