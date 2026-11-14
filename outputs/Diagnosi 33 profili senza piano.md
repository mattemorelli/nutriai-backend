# Diagnosi 33 profili senza piano

Generatore 0c230b8 e giudice del banco fdef0c4, catalogo 2H. Varianti X e Y spente.
Ogni gradino gira da solo con i worker assegnati nel banco e scadenza di 600 s. Il ciclo a tentativi brevi, i singoli budget, il suggerimento e il ricontrollo del piano restano quelli del generatore.
Mac con caffeinate -dimsu, coperchio aperto, ExternalConnected verificato con ioreg prima e dopo ogni operazione e carico a un minuto sotto 4 all’avvio. Misure, estrazioni dei nuclei e repliche in serie.
124/124 misure valide su 35 coppie profilo/seme e 12/12 repliche. Un’esecuzione scartata per condizioni del Mac.

Il primo fattibile è l’istante della prima soluzione integrale registrata dal callback CP-SAT o dal ritorno del risolutore quando il callback non era attivo. Il primo piano è il risultato accettato dal generatore. Fase 1 e completamento del suggerimento restano distinti dalla ricerca CP-SAT integrale. Il CSV distingue lo stato del punto recuperato da quello dell’ultimo solve integrale.
Il giudice riceve il piano originale e una copia diagnostica con il solo tempo impostato a zero. Il verdetto originale conserva il limite di 60 s. La classe «ricerca» richiede che almeno un piano superi tutti gli altri criteri.
Il nucleo parte da sufficient_assumptions_for_infeasibility sul modello diagnostico A-B, con un letterale per famiglia. Il nucleo è minimo per inclusione se rimuovere ciascuna famiglia rimasta rende il modello fattibile. Una controprova UNKNOWN lascia il minimo non confermato.

51 OPTIMAL, 9 FEASIBLE, 6 INFEASIBLE, 58 UNKNOWN.
60 piani restituiti. 30 passano il giudice originale, 30 lo passano dopo aver escluso il criterio di durata, 0 hanno almeno una violazione diversa dal tempo.
6/6 nuclei confermati minimi per inclusione.
Per BR-A01 nei gradini C e D il primo fattibile è misurato al ritorno del solver.
Il processo di misura è ripartito dal checkpoint dopo che il watchdog aveva interrotto BR-A09/B prima della serializzazione. Per quel gradino è riportata la ripetizione con la stessa scadenza interna di 600 s.

Il nucleo «scelte utente + spuntini» in A e B riguarda BR-A01, BR-A11, BR-A16. Questi profili chiedono tre spuntini al giorno e A e B ne consentono al massimo due (`ab.py:80–89` e `ab.py:250–253`).

Nei gradini UNKNOWN la mediana è 208,51 s per fase 1 e hint e 387,57 s per CP-SAT integrale.

## Classificazione per profilo

20 profili classificati come «ricerca», 0 impossibili, 13 indecisi.
Fra i 20 profili con un piano conforme, 13 hanno almeno un piano approvato entro 60 s.

| Profilo | Classe | Esiti per seme e gradino | Primo piano o conflitto |
| --- | --- | --- | --- |
| BR-A01 | ricerca | 101/A INFEASIBLE, 101/B INFEASIBLE, 101/C OPTIMAL, 101/D OPTIMAL | D con seme 101 in 83,85 s |
| BR-A07 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| BR-A09 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| BR-A10 | ricerca | 101/A OPTIMAL, 101/B FEASIBLE, 101/C UNKNOWN, 101/D UNKNOWN | B con seme 101 in 369,89 s |
| BR-A11 | indeciso | 101/A INFEASIBLE, 101/B INFEASIBLE, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| BR-A12 | ricerca | 101/A OPTIMAL, 101/B UNKNOWN, 101/C UNKNOWN, 101/D UNKNOWN | A con seme 101 in 101,85 s |
| BR-A13 | ricerca | 101/A UNKNOWN, 101/B OPTIMAL, 101/C OPTIMAL, 101/D OPTIMAL | C con seme 101 in 6,94 s |
| BR-A15 | ricerca | 101/A OPTIMAL, 101/B OPTIMAL, 101/C OPTIMAL, 101/D OPTIMAL | C con seme 101 in 7,69 s |
| BR-A16 | indeciso | 101/A INFEASIBLE, 101/B INFEASIBLE, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| BR-A17 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| BR-A18 | ricerca | 101/A FEASIBLE, 101/B OPTIMAL, 101/C UNKNOWN, 101/D OPTIMAL | B con seme 101 in 53,10 s |
| BR-A19 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| BR-B08 | ricerca | 101/A FEASIBLE, 101/B OPTIMAL, 101/C OPTIMAL, 202/A OPTIMAL, 202/B OPTIMAL, 202/C OPTIMAL, 303/A OPTIMAL, 303/B OPTIMAL, 303/C FEASIBLE | A con seme 202 in 7,35 s |
| BR-B11 | ricerca | 101/A FEASIBLE, 101/B OPTIMAL, 101/C OPTIMAL | A con seme 101 in 53,22 s |
| BR-B13 | ricerca | 101/A FEASIBLE, 101/B OPTIMAL, 101/C OPTIMAL | A con seme 101 in 46,33 s |
| BR-C01 | ricerca | 101/A OPTIMAL, 101/B FEASIBLE, 101/C UNKNOWN | B con seme 101 in 11,41 s |
| BR-C03 | ricerca | 101/A FEASIBLE, 101/B FEASIBLE, 101/C OPTIMAL | C con seme 101 in 80,05 s |
| BR-C07 | ricerca | 101/A OPTIMAL, 101/B OPTIMAL, 101/C OPTIMAL | B con seme 101 in 83,02 s |
| BR-C09 | ricerca | 101/A OPTIMAL, 101/B OPTIMAL, 101/C OPTIMAL | B con seme 101 in 8,63 s |
| BR-C11 | ricerca | 101/A OPTIMAL, 101/B OPTIMAL, 101/C OPTIMAL | A con seme 101 in 8,70 s |
| BR-C13 | ricerca | 101/A OPTIMAL, 101/B OPTIMAL, 101/C OPTIMAL | C con seme 101 in 83,21 s |
| BR-C16 | ricerca | 101/A OPTIMAL, 101/B OPTIMAL, 101/C OPTIMAL, 101/D OPTIMAL | D con seme 101 in 8,28 s |
| BR-C17 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| BR-C19 | ricerca | 101/A UNKNOWN, 101/B OPTIMAL, 101/C OPTIMAL, 101/D UNKNOWN | B con seme 101 in 7,13 s |
| BR-C20 | ricerca | 101/A OPTIMAL, 101/B OPTIMAL, 101/C UNKNOWN, 101/D UNKNOWN | B con seme 101 in 23,46 s |
| BR-E06 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| BR-E08 | ricerca | 101/A UNKNOWN, 101/B OPTIMAL, 101/C OPTIMAL | C con seme 101 in 99,59 s |
| BR-E14 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| BR-E16 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| E05 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| E06 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| E52 | indeciso | 101/A UNKNOWN, 101/B UNKNOWN, 101/C UNKNOWN, 101/D UNKNOWN | Nessun piano entro 600 s nei gradini rimasti UNKNOWN |
| P25 | ricerca | 101/A OPTIMAL, 101/B OPTIMAL, 101/C OPTIMAL | B con seme 101 in 6,22 s |

## Misure per gradino

| Caso | Gradino | CP-SAT | Durata | Primo fattibile | Primo piano | Costruzione | Fase 1 + hint | Ricerca integrale | Giudice | Giudice escluso tempo | Nucleo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BR-A01/101 | A | INFEASIBLE | 5,23 s | — | — | 3,01 s | 1,37 s | 0,18 s | — | — | scelte utente, spuntini |
| BR-A01/101 | B | INFEASIBLE | 5,33 s | — | — | 3,10 s | 1,60 s | 0,19 s | — | — | scelte utente, spuntini |
| BR-A01/101 | C | OPTIMAL | 98,73 s | 98,62 s | 98,73 s | 3,21 s | 82,45 s | 12,59 s | FALLISCE | PASSA | — |
| BR-A01/101 | D | OPTIMAL | 83,85 s | 83,82 s | 83,85 s | 3,22 s | 69,38 s | 10,78 s | FALLISCE | PASSA | — |
| BR-A07/101 | A | UNKNOWN | 599,66 s | — | — | 3,07 s | 205,61 s | 390,53 s | — | — | — |
| BR-A07/101 | B | UNKNOWN | 599,67 s | — | — | 3,09 s | 204,26 s | 391,83 s | — | — | — |
| BR-A07/101 | C | UNKNOWN | 599,67 s | — | — | 3,18 s | 207,54 s | 388,47 s | — | — | — |
| BR-A07/101 | D | UNKNOWN | 599,67 s | — | — | 3,20 s | 207,41 s | 388,58 s | — | — | — |
| BR-A09/101 | A | UNKNOWN | 599,67 s | — | — | 3,07 s | 208,22 s | 387,91 s | — | — | — |
| BR-A09/101 | B | UNKNOWN | 599,78 s | — | — | 3,04 s | 205,96 s | 390,38 s | — | — | — |
| BR-A09/101 | C | UNKNOWN | 599,67 s | — | — | 3,14 s | 208,50 s | 387,55 s | — | — | — |
| BR-A09/101 | D | UNKNOWN | 599,67 s | — | — | 3,14 s | 207,72 s | 388,41 s | — | — | — |
| BR-A10/101 | A | OPTIMAL | 575,41 s | 575,39 s | 575,41 s | 2,95 s | 509,42 s | 62,63 s | FALLISCE | PASSA | — |
| BR-A10/101 | B | FEASIBLE | 369,89 s | 368,64 s | 369,89 s | 2,94 s | 326,32 s | 40,21 s | FALLISCE | PASSA | — |
| BR-A10/101 | C | UNKNOWN | 599,38 s | — | — | 2,92 s | 531,58 s | 64,46 s | — | — | — |
| BR-A10/101 | D | UNKNOWN | 599,29 s | — | — | 2,96 s | 531,38 s | 64,54 s | — | — | — |
| BR-A11/101 | A | INFEASIBLE | 5,14 s | — | — | 3,11 s | 1,45 s | 0,19 s | — | — | scelte utente, spuntini |
| BR-A11/101 | B | INFEASIBLE | 5,14 s | — | — | 3,13 s | 1,44 s | 0,19 s | — | — | scelte utente, spuntini |
| BR-A11/101 | C | UNKNOWN | 599,67 s | — | — | 3,22 s | 207,76 s | 388,30 s | — | — | — |
| BR-A11/101 | D | UNKNOWN | 599,67 s | — | — | 3,21 s | 208,09 s | 387,88 s | — | — | — |
| BR-A12/101 | A | OPTIMAL | 101,85 s | 101,83 s | 101,85 s | 2,60 s | 86,24 s | 12,51 s | FALLISCE | PASSA | — |
| BR-A12/101 | B | UNKNOWN | 599,67 s | — | — | 2,61 s | 523,84 s | 72,82 s | — | — | — |
| BR-A12/101 | C | UNKNOWN | 599,32 s | — | — | 2,61 s | 532,99 s | 63,32 s | — | — | — |
| BR-A12/101 | D | UNKNOWN | 599,66 s | — | — | 2,61 s | 532,65 s | 63,99 s | — | — | — |
| BR-A13/101 | A | UNKNOWN | 599,67 s | — | — | 2,63 s | 257,53 s | 339,11 s | — | — | — |
| BR-A13/101 | B | OPTIMAL | 36,37 s | 36,34 s | 36,37 s | 2,64 s | 20,26 s | 12,98 s | PASSA | PASSA | — |
| BR-A13/101 | C | OPTIMAL | 6,94 s | 6,92 s | 6,94 s | 2,73 s | 2,07 s | 1,75 s | PASSA | PASSA | — |
| BR-A13/101 | D | OPTIMAL | 21,71 s | 21,69 s | 21,71 s | 2,74 s | 11,14 s | 7,43 s | PASSA | PASSA | — |
| BR-A15/101 | A | OPTIMAL | 215,97 s | 215,95 s | 215,97 s | 3,04 s | 78,59 s | 133,95 s | FALLISCE | PASSA | — |
| BR-A15/101 | B | OPTIMAL | 245,53 s | 245,50 s | 245,53 s | 3,04 s | 84,89 s | 157,11 s | FALLISCE | PASSA | — |
| BR-A15/101 | C | OPTIMAL | 7,69 s | 7,67 s | 7,69 s | 3,14 s | 2,11 s | 2,05 s | PASSA | PASSA | — |
| BR-A15/101 | D | OPTIMAL | 290,96 s | 290,93 s | 290,96 s | 3,12 s | 124,49 s | 163,01 s | FALLISCE | PASSA | — |
| BR-A16/101 | A | INFEASIBLE | 6,37 s | — | — | 2,75 s | 3,00 s | 0,15 s | — | — | scelte utente, spuntini |
| BR-A16/101 | B | INFEASIBLE | 6,31 s | — | — | 2,73 s | 3,05 s | 0,15 s | — | — | scelte utente, spuntini |
| BR-A16/101 | C | UNKNOWN | 599,09 s | — | — | 2,81 s | 533,39 s | 62,48 s | — | — | — |
| BR-A16/101 | D | UNKNOWN | 599,54 s | — | — | 2,88 s | 533,73 s | 62,53 s | — | — | — |
| BR-A17/101 | A | UNKNOWN | 599,67 s | — | — | 3,08 s | 208,35 s | 387,84 s | — | — | — |
| BR-A17/101 | B | UNKNOWN | 599,67 s | — | — | 3,10 s | 208,21 s | 387,96 s | — | — | — |
| BR-A17/101 | C | UNKNOWN | 599,50 s | — | — | 3,18 s | 216,68 s | 379,25 s | — | — | — |
| BR-A17/101 | D | UNKNOWN | 599,67 s | — | — | 3,19 s | 208,25 s | 387,75 s | — | — | — |
| BR-A18/101 | A | FEASIBLE | 353,94 s | 352,68 s | 353,94 s | 3,01 s | 312,69 s | 37,82 s | FALLISCE | PASSA | — |
| BR-A18/101 | B | OPTIMAL | 53,10 s | 53,07 s | 53,10 s | 3,03 s | 43,57 s | 6,10 s | PASSA | PASSA | — |
| BR-A18/101 | C | UNKNOWN | 599,47 s | — | — | 3,04 s | 527,52 s | 68,51 s | — | — | — |
| BR-A18/101 | D | OPTIMAL | 335,43 s | 335,41 s | 335,43 s | 3,00 s | 293,86 s | 38,16 s | FALLISCE | PASSA | — |
| BR-A19/101 | A | UNKNOWN | 599,67 s | — | — | 3,12 s | 208,91 s | 387,24 s | — | — | — |
| BR-A19/101 | B | UNKNOWN | 599,67 s | — | — | 3,11 s | 207,13 s | 389,03 s | — | — | — |
| BR-A19/101 | C | UNKNOWN | 599,67 s | — | — | 3,19 s | 208,23 s | 387,86 s | — | — | — |
| BR-A19/101 | D | UNKNOWN | 599,67 s | — | — | 3,22 s | 208,08 s | 387,89 s | — | — | — |
| BR-B08/101 | A | FEASIBLE | 10,40 s | 9,25 s | 10,40 s | 2,79 s | 6,08 s | 1,04 s | PASSA | PASSA | — |
| BR-B08/101 | B | OPTIMAL | 10,01 s | 9,99 s | 10,01 s | 2,76 s | 5,75 s | 1,10 s | PASSA | PASSA | — |
| BR-B08/101 | C | OPTIMAL | 405,80 s | 405,78 s | 405,80 s | 2,78 s | 341,77 s | 60,85 s | FALLISCE | PASSA | — |
| BR-B08/202 | A | OPTIMAL | 7,35 s | 7,33 s | 7,35 s | 2,77 s | 3,11 s | 1,08 s | PASSA | PASSA | — |
| BR-B08/202 | B | OPTIMAL | 44,29 s | 44,27 s | 44,29 s | 2,76 s | 34,92 s | 6,21 s | PASSA | PASSA | — |
| BR-B08/202 | C | OPTIMAL | 61,44 s | 61,42 s | 61,44 s | 2,76 s | 48,98 s | 9,31 s | FALLISCE | PASSA | — |
| BR-B08/303 | A | OPTIMAL | 16,35 s | 16,33 s | 16,35 s | 2,74 s | 11,11 s | 2,10 s | PASSA | PASSA | — |
| BR-B08/303 | B | OPTIMAL | 84,23 s | 84,21 s | 84,23 s | 2,74 s | 68,78 s | 12,32 s | FALLISCE | PASSA | — |
| BR-B08/303 | C | FEASIBLE | 43,91 s | 42,78 s | 43,91 s | 2,77 s | 34,57 s | 6,18 s | PASSA | PASSA | — |
| BR-B11/101 | A | FEASIBLE | 53,22 s | 51,79 s | 53,22 s | 3,08 s | 42,66 s | 7,08 s | PASSA | PASSA | — |
| BR-B11/101 | B | OPTIMAL | 107,39 s | 107,36 s | 107,39 s | 3,12 s | 89,00 s | 14,77 s | FALLISCE | PASSA | — |
| BR-B11/101 | C | OPTIMAL | 108,89 s | 108,86 s | 108,89 s | 3,12 s | 90,74 s | 14,55 s | FALLISCE | PASSA | — |
| BR-B13/101 | A | FEASIBLE | 46,33 s | 45,26 s | 46,33 s | 3,12 s | 37,11 s | 5,60 s | PASSA | PASSA | — |
| BR-B13/101 | B | OPTIMAL | 79,74 s | 79,72 s | 79,74 s | 3,11 s | 65,05 s | 11,11 s | FALLISCE | PASSA | — |
| BR-B13/101 | C | OPTIMAL | 80,06 s | 80,03 s | 80,06 s | 3,08 s | 65,59 s | 10,99 s | FALLISCE | PASSA | — |
| BR-C01/101 | A | OPTIMAL | 39,95 s | 39,93 s | 39,95 s | 3,06 s | 31,55 s | 4,94 s | PASSA | PASSA | — |
| BR-C01/101 | B | FEASIBLE | 11,41 s | 10,02 s | 11,41 s | 3,08 s | 6,66 s | 1,27 s | PASSA | PASSA | — |
| BR-C01/101 | C | UNKNOWN | 599,72 s | — | — | 3,09 s | 520,62 s | 75,60 s | — | — | — |
| BR-C03/101 | A | FEASIBLE | 205,64 s | 204,14 s | 205,64 s | 3,09 s | 176,04 s | 26,02 s | FALLISCE | PASSA | — |
| BR-C03/101 | B | FEASIBLE | 199,59 s | 198,22 s | 199,59 s | 3,06 s | 171,13 s | 25,00 s | FALLISCE | PASSA | — |
| BR-C03/101 | C | OPTIMAL | 80,05 s | 80,03 s | 80,05 s | 3,08 s | 66,02 s | 10,48 s | FALLISCE | PASSA | — |
| BR-C07/101 | A | OPTIMAL | 112,68 s | 112,66 s | 112,68 s | 3,07 s | 95,19 s | 14,03 s | FALLISCE | PASSA | — |
| BR-C07/101 | B | OPTIMAL | 83,02 s | 82,99 s | 83,02 s | 3,08 s | 69,00 s | 10,54 s | FALLISCE | PASSA | — |
| BR-C07/101 | C | OPTIMAL | 112,73 s | 112,71 s | 112,73 s | 3,07 s | 95,41 s | 13,86 s | FALLISCE | PASSA | — |
| BR-C09/101 | A | OPTIMAL | 37,21 s | 37,19 s | 37,21 s | 3,06 s | 28,81 s | 4,95 s | PASSA | PASSA | — |
| BR-C09/101 | B | OPTIMAL | 8,63 s | 8,61 s | 8,63 s | 3,04 s | 3,84 s | 1,35 s | PASSA | PASSA | — |
| BR-C09/101 | C | OPTIMAL | 53,11 s | 53,08 s | 53,11 s | 3,03 s | 42,83 s | 6,85 s | PASSA | PASSA | — |
| BR-C11/101 | A | OPTIMAL | 8,70 s | 8,67 s | 8,70 s | 3,10 s | 3,84 s | 1,35 s | PASSA | PASSA | — |
| BR-C11/101 | B | OPTIMAL | 53,69 s | 53,66 s | 53,69 s | 3,12 s | 43,23 s | 6,95 s | PASSA | PASSA | — |
| BR-C11/101 | C | OPTIMAL | 83,41 s | 83,38 s | 83,41 s | 3,12 s | 69,30 s | 10,60 s | FALLISCE | PASSA | — |
| BR-C13/101 | A | OPTIMAL | 97,22 s | 97,20 s | 97,22 s | 3,10 s | 63,37 s | 30,36 s | FALLISCE | PASSA | — |
| BR-C13/101 | B | OPTIMAL | 98,20 s | 98,18 s | 98,20 s | 3,10 s | 82,34 s | 12,27 s | FALLISCE | PASSA | — |
| BR-C13/101 | C | OPTIMAL | 83,21 s | 83,19 s | 83,21 s | 3,09 s | 69,23 s | 10,49 s | FALLISCE | PASSA | — |
| BR-C16/101 | A | OPTIMAL | 22,81 s | 22,79 s | 22,81 s | 2,71 s | 16,51 s | 3,19 s | PASSA | PASSA | — |
| BR-C16/101 | B | OPTIMAL | 22,45 s | 22,43 s | 22,45 s | 2,75 s | 16,11 s | 3,20 s | PASSA | PASSA | — |
| BR-C16/101 | C | OPTIMAL | 23,21 s | 23,18 s | 23,21 s | 2,71 s | 16,99 s | 3,11 s | PASSA | PASSA | — |
| BR-C16/101 | D | OPTIMAL | 8,28 s | 8,26 s | 8,28 s | 2,72 s | 3,67 s | 1,49 s | PASSA | PASSA | — |
| BR-C17/101 | A | UNKNOWN | 599,67 s | — | — | 3,09 s | 208,76 s | 387,43 s | — | — | — |
| BR-C17/101 | B | UNKNOWN | 599,39 s | — | — | 3,08 s | 206,37 s | 389,45 s | — | — | — |
| BR-C17/101 | C | UNKNOWN | 599,67 s | — | — | 3,08 s | 207,47 s | 388,64 s | — | — | — |
| BR-C17/101 | D | UNKNOWN | 599,67 s | — | — | 3,11 s | 207,87 s | 388,20 s | — | — | — |
| BR-C19/101 | A | UNKNOWN | 599,63 s | — | — | 3,11 s | 210,55 s | 385,48 s | — | — | — |
| BR-C19/101 | B | OPTIMAL | 7,13 s | 7,10 s | 7,13 s | 3,14 s | 2,10 s | 1,40 s | PASSA | PASSA | — |
| BR-C19/101 | C | OPTIMAL | 156,98 s | 156,96 s | 156,98 s | 3,12 s | 58,14 s | 95,34 s | FALLISCE | PASSA | — |
| BR-C19/101 | D | UNKNOWN | 599,67 s | — | — | 3,13 s | 208,35 s | 387,80 s | — | — | — |
| BR-C20/101 | A | OPTIMAL | 39,03 s | 39,01 s | 39,03 s | 2,58 s | 31,30 s | 4,73 s | PASSA | PASSA | — |
| BR-C20/101 | B | OPTIMAL | 23,46 s | 23,44 s | 23,46 s | 2,58 s | 17,63 s | 2,86 s | PASSA | PASSA | — |
| BR-C20/101 | C | UNKNOWN | 599,64 s | — | — | 2,55 s | 531,09 s | 65,60 s | — | — | — |
| BR-C20/101 | D | UNKNOWN | 599,50 s | — | — | 2,56 s | 530,44 s | 66,10 s | — | — | — |
| BR-E06/101 | A | UNKNOWN | 599,66 s | — | — | 1,93 s | 337,46 s | 259,87 s | — | — | — |
| BR-E06/101 | B | UNKNOWN | 599,66 s | — | — | 1,92 s | 415,07 s | 182,28 s | — | — | — |
| BR-E06/101 | C | UNKNOWN | 599,66 s | — | — | 1,85 s | 421,73 s | 175,34 s | — | — | — |
| BR-E08/101 | A | UNKNOWN | 599,66 s | — | — | 1,45 s | 519,87 s | 77,86 s | — | — | — |
| BR-E08/101 | B | OPTIMAL | 383,39 s | 383,37 s | 383,39 s | 1,42 s | 332,21 s | 49,28 s | FALLISCE | PASSA | — |
| BR-E08/101 | C | OPTIMAL | 99,59 s | 99,57 s | 99,59 s | 1,42 s | 85,35 s | 12,34 s | FALLISCE | PASSA | — |
| BR-E14/101 | A | UNKNOWN | 599,66 s | — | — | 1,13 s | 520,94 s | 77,19 s | — | — | — |
| BR-E14/101 | B | UNKNOWN | 599,56 s | — | — | 1,15 s | 472,78 s | 125,15 s | — | — | — |
| BR-E14/101 | C | UNKNOWN | 599,03 s | — | — | 1,13 s | 478,26 s | 119,16 s | — | — | — |
| BR-E16/101 | A | UNKNOWN | 599,66 s | — | — | 1,65 s | 519,92 s | 77,61 s | — | — | — |
| BR-E16/101 | B | UNKNOWN | 599,10 s | — | — | 1,64 s | 519,52 s | 77,48 s | — | — | — |
| BR-E16/101 | C | UNKNOWN | 599,12 s | — | — | 1,63 s | 519,42 s | 77,58 s | — | — | — |
| E05/101 | A | UNKNOWN | 599,48 s | — | — | 3,07 s | 209,39 s | 386,55 s | — | — | — |
| E05/101 | B | UNKNOWN | 599,02 s | — | — | 3,08 s | 205,96 s | 389,48 s | — | — | — |
| E05/101 | C | UNKNOWN | 599,67 s | — | — | 3,30 s | 207,07 s | 388,80 s | — | — | — |
| E05/101 | D | UNKNOWN | 599,67 s | — | — | 3,14 s | 207,95 s | 388,20 s | — | — | — |
| E06/101 | A | UNKNOWN | 599,59 s | — | — | 3,06 s | 206,50 s | 389,55 s | — | — | — |
| E06/101 | B | UNKNOWN | 599,67 s | — | — | 3,07 s | 208,52 s | 387,60 s | — | — | — |
| E06/101 | C | UNKNOWN | 599,67 s | — | — | 3,15 s | 207,90 s | 388,14 s | — | — | — |
| E06/101 | D | UNKNOWN | 599,67 s | — | — | 3,15 s | 208,06 s | 388,07 s | — | — | — |
| E52/101 | A | UNKNOWN | 599,67 s | — | — | 3,05 s | 207,31 s | 388,83 s | — | — | — |
| E52/101 | B | UNKNOWN | 599,67 s | — | — | 3,08 s | 208,66 s | 387,46 s | — | — | — |
| E52/101 | C | UNKNOWN | 599,67 s | — | — | 3,15 s | 207,35 s | 388,71 s | — | — | — |
| E52/101 | D | UNKNOWN | 599,67 s | — | — | 3,18 s | 207,87 s | 388,14 s | — | — | — |
| P25/101 | A | OPTIMAL | 20,60 s | 20,58 s | 20,60 s | 2,61 s | 11,21 s | 6,29 s | PASSA | PASSA | — |
| P25/101 | B | OPTIMAL | 6,22 s | 6,20 s | 6,22 s | 2,59 s | 2,04 s | 1,19 s | PASSA | PASSA | — |
| P25/101 | C | OPTIMAL | 35,88 s | 35,86 s | 35,88 s | 2,70 s | 12,56 s | 20,22 s | PASSA | PASSA | — |

## I 12 cambi di gradino senza quota minima

Il banco ha conservato gli esiti dei worker, i tempi e gli scarti delle quote. I JSON dei 12 piani finali non sono disponibili. Le dichiarazioni del banco sono ricostruite da `ab.py:58–75` in base al gradino e al profilo.
Per tutti e 12 A risulta INTERROTTO alla selezione del vincitore. Un altro gradino ha consegnato il piano e la finestra di 3 s del coordinatore è scaduta prima di un piano A (`due_fasi_calcio.py:311–339`). Per BR-A05/202 il gradino storico era B e nel banco finale anche B è stato interrotto.
Le concessioni necessarie nella replica sono quelle che, tolte una alla volta, provocano una violazione nel giudice sul piano della replica. Anche a parità di gradino la replica può produrre un piano diverso da quello del banco.

| Caso | Storico → banco | Dichiarate nel banco | A nel banco | Gradino replica | Necessarie nella replica | Replica valida in A | Giudice replica |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BR-A02/303 | A → B | calorie_media, varieta_settimanale | INTERROTTO a ≈ 12,19 s | B | calorie_media, varieta_settimanale | No | PASSA |
| BR-A05/202 | B → C | calorie_media, varieta_settimanale, olio_minimo, modelli, ingrediente_giornaliero, spuntini | INTERROTTO a ≈ 15,75 s | C | calorie_media, varieta_settimanale, olio_minimo, ingrediente_giornaliero | No | PASSA |
| BR-B04/303 | A → B | calorie_media, varieta_settimanale | INTERROTTO a ≈ 10,72 s | B | varieta_settimanale | No | PASSA |
| BR-B17/101 | A → B | calorie_media, varieta_settimanale | INTERROTTO a ≈ 14,27 s | C | calorie_media, olio_minimo | No | PASSA |
| BR-B19/303 | A → B | calorie_media, varieta_settimanale | INTERROTTO a ≈ 13,69 s | C | calorie_media, varieta_settimanale, olio_minimo | No | PASSA |
| P23/202 | A → C | calorie_media, varieta_settimanale, olio_minimo, modelli, ingrediente_giornaliero | INTERROTTO a ≈ 11,18 s | C | calorie_media, varieta_settimanale, olio_minimo | No | PASSA |
| P27/202 | A → B | calorie_media, varieta_settimanale | INTERROTTO a ≈ 13,43 s | B | calorie_media, varieta_settimanale | No | PASSA |
| P29/303 | A → B | calorie_media, varieta_settimanale | INTERROTTO a ≈ 37,36 s | B | calorie_media, varieta_settimanale | No | PASSA |
| P32/202 | A → B | calorie_media, varieta_settimanale | INTERROTTO a ≈ 14,44 s | A | Nessuna | Sì | PASSA |
| E01/101 | A → C | calorie_media, varieta_settimanale, olio_minimo, modelli, ingrediente_giornaliero | INTERROTTO a ≈ 14,23 s | C | calorie_media, olio_minimo | No | PASSA |
| E23/303 | A → B | calorie_media, varieta_settimanale | INTERROTTO a ≈ 8,05 s | B | calorie_media, varieta_settimanale | No | PASSA |
| E51/101 | A → B | calorie_media, varieta_settimanale | INTERROTTO a ≈ 13,70 s | B | calorie_media | No | PASSA |

12/12 repliche approvate, 9 nello stesso gradino del banco finale.
Compatibili con le regole di A — P32/202 (12,05 s).

[CSV delle misure per gradino](Diagnosi%2033%20profili%20senza%20piano.csv)

[CSV delle repliche e controprove](Diagnosi%2033%20profili%20%E2%80%94%20concessioni.csv)
