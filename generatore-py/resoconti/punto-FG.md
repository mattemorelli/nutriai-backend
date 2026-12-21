# Punti F e G – Lancio Italia

## F1 · Test G5

Verifica mirata dalla radice del worktree, con lo stesso checkpoint prima e dopo.

```sh
QUADRIO_RISULTATI="$PWD/banco/risultati/2026-11-06-0033/risultati.json" \
  node --test generatore-py/tests/metadati108.test.cjs
```

| Prova | Esito |
| --- | --- |
| Su `6e18ea0` | 0/1. La farina di ceci nel menu dichiara `['legumi']`, la ricostruzione dalla fotografia storica restituisce `[]`. |
| Su `a2ff8ee` | 1/1. Esaminate 108 generazioni, con 4.939 piatti nei piani, di cui 295 colazioni composte. |
| Checkpoint temporaneo senza `legumi` sulla farina di ceci | 0/1. Il test respinge la categoria mancante. |
| Checkpoint temporaneo con un ID errato nell’elenco dei componenti | 0/1. Il test respinge la colazione alterata. |

Il gruppo, tutte le categorie e i nutrienti degli ingredienti restano confrontati con le fonti attese. Nel catalogo A-B, la farina identificata come farina di ceci deve includere `legumi` anche quando la fotografia storica omette l’associazione. Questo caso è esplicito nella ricostruzione del test e vale sia per i piatti di catalogo sia per quelli composti.

Il ramo delle colazioni composte verifica ora tre componenti distinti e abilitati nella fotografia, la corrispondenza tra lista e ingredienti, l’ID derivato, i metadati del piatto, il peso e i totali nutrizionali. Rimangono i confronti dei piatti di catalogo, dei modelli dei pasti e degli esiti di ricerca.

## F2 · Calcio nella fotografia di lancio

In `banco/catalogo/2026-12-18-lancio-italia.json` ci sono 232 alimenti, 390 piatti e 1.378 associazioni piatto–ingrediente. Il campo `calcium_mg_100g` è presente per tutti gli alimenti e ha valore `null` in 5 casi. Il conteggio dei piatti distinti attraverso `dish_ingredients.food_id` dà 0 per tutti e cinque.

| Alimento | ID | Piatti |
| --- | --- | ---: |
| Senape in polvere | `170929` | 0 |
| Anice stellato | `anice_stellato_it` | 0 |
| Basilico thai | `basilico_thai_it` | 0 |
| Estragone fresco | `estragone_it` | 0 |
| Vaniglia | `vaniglia_it` | 0 |

## F3 · Pulizia

Eliminati i due file di bytecode non tracciati `banco/__pycache__/diagnosi-3b.cpython-314.pyc` e `banco/__pycache__/verifica-capacita.cpython-314.pyc`, poi la cartella vuota. Commit `d06dea6`, con regola verificata da `git check-ignore`.

Le vecchie corse sono state ispezionate prima della pulizia. `2026-12-20-1233` contiene le 108 generazioni del banco su `0c2f52a` descritto nella chiusura dei Blocchi 7 e 8. Il checkpoint del calendario del 20 dicembre è citato nei resoconti B ed E. Le cartelle delle prove rifiutate per il digest, dei rilanci successivi e dei punti B–D contengono la relativa evidenza. La ricerca di file temporanei nelle cartelle del banco non ha individuato altri scarti certi. Non è emerso alcun ingrediente o sorgente da eliminare con una prova di inutilità per il lancio.

## G1 · Confronto delle misure

Scelta `tutti`, seme 101, settimana 2026-12-14. Ogni corsa è stata avviata separatamente con `caffeinate -dimsu`, lavorando in `/private/tmp/nutriai-fg.uGm1o1`, con `TMPDIR` dedicato e log su file. L’unità è €/1.000 kcal pianificate. Il banco esclude i piani con ingredienti senza prezzo, interpola linearmente i rapporti completi e arrotonda le soglie per eccesso al centesimo.

| Misura | Rapporti completi | Media aritmetica | P10 | P50 | P90 | Soglie arrotondate |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Originale, 20/12 | 33/36 | 5,046764 | 4,061460 | 4,744482 | 6,573823 | 4,07 / 4,75 / 6,58 |
| Storica, 21/12 | 32/36 | 5,112370 | 4,058598 | 5,079988 | 6,666104 | 4,06 / 5,08 / 6,67 |
| G1, prima misura | 31/36 | 5,197671 | 4,195371 | 5,154876 | 6,650248 | 4,20 / 5,16 / 6,66 |
| G1, seconda misura | 32/36 | 4,978847 | 4,056136 | 4,649527 | 6,380626 | 4,06 / 4,65 / 6,39 |

Nel confronto storico P06, P10 e P26 restano esclusi per le lenticchie rosse cotte senza prezzo. Non entra alcun profilo. Esce P36, che passa da 5,532361 €/1.000 kcal a un costo incompleto. Nel secondo menu AB_0 compaiono 88 g di lenticchie rosse cotte nel piatto del giorno 6. Il valore 5,08 è la soglia della fascia media, cioè il P50 arrotondato. La media aritmetica è 5,112370.

La rimozione del solo P36 dai rapporti originali porterebbe il P50 a 4,693585. Cambiano anche otto rapporti rimasti completi, in particolare P03 da 4,316700 a 5,154876, P11 da 4,642687 a 5,904336 e P35 da 5,856724 a 6,780965. Il passaggio a 5,08 dipende quindi anche dai menu effettivamente ottenuti. Il codice del banco, il listino e i profili sono gli stessi nel confronto storico. L’impronta delle due misure storiche è `12ba6f8c…`. Nel catalogo finale `029f6ba9…` cambia l’impronta di `fabbisogno.js` registrata nella fotografia, come documentato da `ba69906`.

| Misura | Profili usati | Esclusi |
| --- | --- | --- |
| Originale | Tutti gli altri 33 | P06, P10, P26 (prezzo mancante) |
| Storica del 21/12 | Tutti gli altri 32 | P06, P10, P26, P36 (prezzo mancante) |
| G1, prima | Tutti gli altri 31 | P06, P08, P10, P26 (prezzo mancante), P15 (ricerca inconclusa) |
| G1, seconda | Tutti gli altri 32 | P06, P10, P26, P35 (prezzo mancante) |

Rispetto all’originale, nella prima misura escono P08 e P15, nella seconda esce P35. Non entra alcuno dei tre originariamente esclusi. Tra le due misure nuove rientrano P08 e P15 ed esce P35. P08 e P35 hanno 88 g di lenticchie rosse cotte solo nella misura in cui sono esclusi. P15 passa da `ricerca_non_conclusa/UNKNOWN` dopo 57,307 s a un piano AB_6 dopo 57,237 s. Anche tra i rapporti rimasti completi variano i costi, per esempio P29 da 5,677662 a 3,713151 €/1.000 kcal e P27 da 5,798124 a 4,373297.

I JSON delle due misure sono nelle cartelle `misura-1/quadrio-budget-Iu5iqd` e `misura-2/quadrio-budget-b4JjAl` sotto la cartella temporanea indicata sopra. Ciascun file `misura-costo-per-kcal.txt` contiene una riga JSON per profilo e il riepilogo JSON finale.

## G2 · Soglie in uso

Le due misure consecutive hanno prodotto campioni e percentili diversi a parità di fotografia, seme, settimana e listino. `fasce.json` conserva 4,07 / 4,75 / 6,58 €/1.000 kcal e lo stato `da_confermare`. Non c’è un commit delle fasce. Le due serie di soglie candidate sono riportate sopra.

## G3 · Banco budget con le soglie in uso

Banco `--prova` sul catalogo finale, con seme 101, settimana 2026-12-14 e tetti 4,07 / 4,75 / 6,58. I 108 JSON sono in `/private/tmp/nutriai-fg.uGm1o1/prova/quadrio-budget-DpEflm`. Per il punto C sono stati confrontati i 108 JSON di `/private/tmp/nutriai-lancio-budget.VI2qkh/quadrio-budget-6avdDw`. I conteggi per fascia e gli esiti del giudice sono verificati sul record JSON finale di `riepilogo-prova.txt`.

| Fascia | Piani al punto C | Piani al primo passaggio G3 | Guadagni | Perdite | Violazioni salute |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bassa | 28 | 27 | 1 | 2 | 0 |
| Media | 26 | 30 | 4 | 0 | 0 |
| Alta | 36 | 36 | 0 | 0 | 0 |
| Totale | 90 | 93 | 5 | 2 | 0 |

Ritrovati P35 in bassa e P05, P26, P34, P35 in media. P26 e P31 in bassa sono le due perdite rispetto ai JSON del punto C. Il banco ha registrato 15 ricerche inconcluse, tutte allo stato `UNKNOWN`, 0 errori e 0 esiti `BUDGET_TROPPO_BASSO`. Il tempo massimo a parete è 57,407 s.

| Corsa ripetuta | Replica 1 | Replica 2 | Replica 3 | Decisione R6 |
| --- | --- | --- | --- | --- |
| P26 bassa | Piano, 56,709 s | UNKNOWN, 56,797 s | Piano, 56,726 s | 2/3, rumore |
| P31 bassa | Piano, 44,893 s | Piano, 44,916 s | Piano, 44,831 s | 3/3, rumore |

Le sei repliche, in `/private/tmp/nutriai-fg.uGm1o1/rilanci`, sono state eseguite una alla volta con lo stesso adattatore, giudice, tetto e seme. Zero violazioni ed errori. I due piani recuperati per P26 costano 62,677996 € a fronte di un limite di 62,678 €. I tre piani di P31 costano 56,933528 € a fronte di un limite di 56,98 €. Entrambe le perdite iniziali sono rumore secondo la soglia fissata. Dopo R6 il conto è **95/108, +5 rispetto al primo passaggio del punto C** (bassa 29, media 30, alta 36). I 15 esiti inconclusi osservati nel banco G3 scendono a 13 contando le due corse recuperate.
