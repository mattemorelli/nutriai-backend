# Banco A-B dopo correzioni

Generatore `0c230b8`, con le varianti X e Y spente. Riferimento `c675eac`, 379 piani approvati su 504.
La CLI è partita senza `QUADRIO_RICERCA_LUNGA`. In `due_fasi_calcio.py:355` il valore predefinito è vuoto, alle righe 204–211 il coordinatore omette `variante` e alle righe 145–168 il worker esegue i tentativi brevi come in `f047c6a`. Ogni risposta è stata verificata per escludere la diagnostica delle varianti.
Stessi file dei profili, semi 101, 202 e 303, catalogo 2H con SHA-256 `03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6`.
Le generazioni sono state eseguite in serie con `caffeinate -dimsu`, coperchio aperto e carico medio a un minuto sotto 4 all’avvio. `ioreg` ha verificato `ExternalConnected` prima e dopo ogni generazione.
Il tempo a parete comprende il processo Python e la lettura della risposta. Il tempo del giudice misura la chiamata a `valuta`. Il totale somma questi due tempi. Le attese per le condizioni del Mac sono escluse. Le percentuali per gruppo hanno come denominatore tutti i casi del gruppo. Il P95 usa il rango arrotondato per eccesso.

## Totali per gruppo

| Gruppo | Piani | Falliti | Δ piani | Gradini A / B / C / D | Mediana gen. | P95 gen. | Max gen. | Gen. entro 45 s | Totale entro 60 s | Violazioni | Stop esterni | Interruzioni interne |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 23/60 | 37 | +4 | 13 / 5 / 5 / 0 | 57,36 s | 57,46 s | 57,48 s | 22/60 (36,7%) | 60/60 (100,0%) | 0 | 0 | 10 |
| B | 42/60 | 18 | +3 | 27 / 14 / 1 / 0 | 25,40 s | 57,39 s | 57,44 s | 39/60 (65,0%) | 60/60 (100,0%) | 0 | 0 | 3 |
| C | 23/60 | 37 | -3 | 13 / 9 / 1 / 0 | 57,13 s | 57,46 s | 57,47 s | 21/60 (35,0%) | 60/60 (100,0%) | 0 | 0 | 7 |
| E | 47/60 | 13 | +0 | 36 / 7 / 4 / 0 | 8,87 s | 57,39 s | 57,45 s | 46/60 (76,7%) | 60/60 (100,0%) | 0 | 0 | 2 |
| standard | 103/108 | 5 | -1 | 81 / 19 / 3 / 0 | 11,16 s | 37,45 s | 57,44 s | 103/108 (95,4%) | 108/108 (100,0%) | 0 | 0 | 1 |
| estremi | 147/156 | 9 | +3 | 136 / 9 / 2 / 0 | 11,05 s | 57,38 s | 57,45 s | 147/156 (94,2%) | 156/156 (100,0%) | 0 | 0 | 0 |
| Totale | 385/504 | 119 | +6 | 306 / 63 / 16 / 0 | 11,71 s | 57,43 s | 57,48 s | 378/504 (75,0%) | 504/504 (100,0%) | 0 | 0 | 23 |

Fra i piani approvati, 378/385 (98,2%) entro 45 s di generazione e 385/385 (100,0%) entro 60 s con il giudice.
4 piani approvati dopo 55 s con il giudice, di cui 4 già oltre 55 s alla fine della generazione.
Massimo del tempo totale 57,48 s per BR-A15/303. Massimo fra i piani approvati 57,20 s per BR-A14/303.
Massimo interno 57,38 s. Carico all’avvio da 2,871582 a 3,999512.
0 generazioni ripetute per l’alimentazione, su 0 coppie profilo/seme. 0 scarti per il coperchio.

## I 26 piani tardivi del banco di riferimento

20 approvati, 6 persi. Fra gli approvati, 15 allo stesso gradino, 4 a un gradino più basso e 1 a un gradino più alto.

| Caso | Tentativo storico | Gradino prima | Gen. prima | Esito ora | Gradino ora | Gen. ora | Interno | Giudice | Totale |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BR-A04/101 | 4 | A | 34,57 s | Approvato | A | 8,46 s | 8,38 s | 2,16 ms | 8,46 s |
| BR-A04/202 | 3 | B | 26,73 s | Approvato | A | 35,10 s | 35,03 s | 2,11 ms | 35,10 s |
| BR-A06/303 | 7 | C | 54,27 s | Approvato | C | 24,39 s | 24,32 s | 2,06 ms | 24,39 s |
| BR-A14/202 | 5 | A | 43,08 s | Approvato | A | 44,26 s | 44,17 s | 2,58 ms | 44,27 s |
| BR-B01/303 | 5 | A | 39,41 s | Approvato | A | 39,57 s | 39,49 s | 1,90 ms | 39,57 s |
| BR-B02/101 | 3 | A | 23,33 s | Approvato | A | 24,20 s | 24,13 s | 1,99 ms | 24,21 s |
| BR-B02/303 | 4 | C | 32,94 s | Approvato | B | 12,09 s | 12,02 s | 2,28 ms | 12,09 s |
| BR-B05/202 | 5 | B | 43,81 s | Approvato | B | 13,08 s | 12,99 s | 1,80 ms | 13,08 s |
| BR-B08/101 | 5 | B | 40,70 s | Processo interrotto | — | 57,43 s | 57,36 s | 0,67 ms | 57,43 s |
| BR-B08/303 | 7 | B | 52,45 s | Tempo esaurito | — | 57,11 s | 57,03 s | 1,18 ms | 57,11 s |
| BR-B13/303 | 5 | A | 39,67 s | Tempo esaurito | — | 57,16 s | 57,08 s | 1,19 ms | 57,16 s |
| BR-B16/202 | 6 | A | 45,72 s | Approvato | A | 40,40 s | 40,31 s | 2,11 ms | 40,40 s |
| BR-B16/303 | 3 | A | 24,62 s | Approvato | A | 26,59 s | 26,51 s | 2,14 ms | 26,59 s |
| BR-B20/303 | 7 | A | 52,45 s | Approvato | A | 53,10 s | 53,01 s | 2,27 ms | 53,10 s |
| BR-C02/202 | 5 | B | 43,56 s | Approvato | B | 55,72 s | 55,65 s | 1,99 ms | 55,72 s |
| BR-C04/101 | 7 | C | 55,84 s | Approvato | B | 56,15 s | 56,07 s | 1,92 ms | 56,15 s |
| BR-C04/303 | 5 | B | 41,14 s | Approvato | B | 40,90 s | 40,82 s | 1,94 ms | 40,90 s |
| BR-C06/101 | 5 | A | 35,45 s | Approvato | A | 36,32 s | 36,25 s | 2,21 ms | 36,32 s |
| BR-C06/303 | 5 | A | 40,02 s | Approvato | A | 40,83 s | 40,74 s | 2,25 ms | 40,83 s |
| BR-C07/202 | 5 | B | 42,56 s | Tempo esaurito | — | 57,15 s | 57,06 s | 0,88 ms | 57,15 s |
| BR-C09/303 | 5 | A | 41,18 s | Tempo esaurito | — | 57,13 s | 57,06 s | 0,96 ms | 57,14 s |
| BR-C14/101 | 5 | A | 39,44 s | Processo interrotto | — | 57,47 s | 57,37 s | 1,15 ms | 57,47 s |
| BR-C18/202 | 3 | A | 24,91 s | Approvato | A | 25,60 s | 25,53 s | 2,01 ms | 25,60 s |
| BR-E17/303 | 7 | B | 48,77 s | Approvato | B | 49,02 s | 48,94 s | 1,79 ms | 49,02 s |
| BR-E18/303 | 3 | C | 27,75 s | Approvato | B | 11,26 s | 11,19 s | 2,15 ms | 11,26 s |
| P29/303 | 3 | A | 22,85 s | Approvato | B | 37,45 s | 37,36 s | 1,82 ms | 37,45 s |

## I 7 controlli della parte 4

| Caso | Esito | Gradino | Generazione | Interno | Giudice | Totale | Carico |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P20/202 | Approvato | A | 6,84 s | 6,75 s | 2,24 ms | 6,84 s | 3,780762 |
| P01/101 | Approvato | A | 11,46 s | 11,39 s | 2,22 ms | 11,47 s | 3,745117 |
| E23/202 | Approvato | C | 9,17 s | 9,08 s | 2,58 ms | 9,18 s | 3,488770 |
| BR-B16/202 | Approvato | A | 40,40 s | 40,31 s | 2,11 ms | 40,40 s | 3,768555 |
| BR-C04/101 | Approvato | B | 56,15 s | 56,07 s | 1,92 ms | 56,15 s | 3,842285 |
| BR-A06/303 | Approvato | C | 24,39 s | 24,32 s | 2,06 ms | 24,39 s | 3,981445 |
| BR-B20/303 | Approvato | A | 53,10 s | 53,01 s | 2,27 ms | 53,10 s | 3,817383 |

## I 9 recuperi della parte 4

| Caso | Esito | Gradino | Generazione | Interno | Giudice | Totale | Carico |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BR-A10/101 | Tempo esaurito | — | 57,36 s | 57,26 s | 0,82 ms | 57,36 s | 3,880859 |
| BR-A19/101 | Tempo esaurito | — | 57,41 s | 57,33 s | 0,98 ms | 57,41 s | 3,809570 |
| BR-C17/101 | Tempo esaurito | — | 57,39 s | 57,30 s | 1,00 ms | 57,39 s | 3,884766 |
| BR-B15/101 | Approvato | B | 23,34 s | 23,27 s | 1,92 ms | 23,34 s | 3,979004 |
| BR-B18/101 | Approvato | A | 33,32 s | 33,24 s | 1,92 ms | 33,33 s | 3,797852 |
| BR-E16/101 | Tempo esaurito | — | 57,39 s | 57,32 s | 0,70 ms | 57,39 s | 3,899902 |
| P25/202 | Tempo esaurito | — | 57,37 s | 57,28 s | 0,85 ms | 57,37 s | 3,868652 |
| E05/202 | Tempo esaurito | — | 57,39 s | 57,28 s | 1,03 ms | 57,39 s | 3,974609 |
| E29/101 | Approvato | B | 11,42 s | 11,35 s | 1,53 ms | 11,42 s | 3,811523 |

## I 6 casi difficili

| Caso | Esito | Gradino | Generazione | Interno | Giudice | Totale | Carico |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BR-A10/101 | Tempo esaurito | — | 57,36 s | 57,26 s | 0,82 ms | 57,36 s | 3,880859 |
| BR-A19/101 | Tempo esaurito | — | 57,41 s | 57,33 s | 0,98 ms | 57,41 s | 3,809570 |
| BR-C17/101 | Tempo esaurito | — | 57,39 s | 57,30 s | 1,00 ms | 57,39 s | 3,884766 |
| BR-E16/101 | Tempo esaurito | — | 57,39 s | 57,32 s | 0,70 ms | 57,39 s | 3,899902 |
| P25/202 | Tempo esaurito | — | 57,37 s | 57,28 s | 0,85 ms | 57,37 s | 3,868652 |
| E05/202 | Tempo esaurito | — | 57,39 s | 57,28 s | 1,03 ms | 57,39 s | 3,974609 |

## Confronto con il banco di riferimento

18 nuovi piani, 12 persi e 20 approvati a un gradino più alto.

| Caso | Gradino prima | Esito ora | Gradino ora | Totale |
| --- | --- | --- | --- | --- |
| BR-B08/101 | B | Processo interrotto | — | 57,43 s |
| BR-B08/202 | A | Tempo esaurito | — | 57,39 s |
| BR-B08/303 | B | Tempo esaurito | — | 57,11 s |
| BR-B13/303 | A | Tempo esaurito | — | 57,16 s |
| BR-B20/202 | B | Tempo esaurito | — | 57,37 s |
| BR-C02/303 | B | Tempo esaurito | — | 57,44 s |
| BR-C07/202 | B | Tempo esaurito | — | 57,15 s |
| BR-C09/303 | A | Tempo esaurito | — | 57,14 s |
| BR-C14/101 | A | Processo interrotto | — | 57,47 s |
| BR-C14/202 | B | Processo interrotto | — | 57,46 s |
| BR-E08/101 | B | Tempo esaurito | — | 57,31 s |
| P20/303 | A | Tempo esaurito | — | 57,40 s |
| BR-A02/303 | A | Approvato | B | 12,27 s |
| BR-A05/202 | B | Approvato | C | 15,82 s |
| BR-B04/303 | A | Approvato | B | 10,79 s |
| BR-B06/202 | A | Approvato | B | 10,70 s |
| BR-B14/101 | A | Approvato | B | 11,87 s |
| BR-B17/101 | A | Approvato | B | 14,35 s |
| BR-B19/303 | A | Approvato | B | 13,77 s |
| BR-C12/101 | A | Approvato | B | 42,18 s |
| BR-C14/303 | A | Approvato | B | 27,00 s |
| BR-E01/202 | B | Approvato | C | 25,30 s |
| BR-E01/303 | B | Approvato | C | 10,97 s |
| P13/202 | B | Approvato | C | 13,77 s |
| P23/202 | A | Approvato | C | 11,26 s |
| P27/202 | A | Approvato | B | 13,50 s |
| P29/303 | A | Approvato | B | 37,45 s |
| P30/101 | A | Approvato | B | 13,86 s |
| P32/202 | A | Approvato | B | 14,51 s |
| E01/101 | A | Approvato | C | 14,31 s |
| E23/303 | A | Approvato | B | 8,13 s |
| E51/101 | A | Approvato | B | 13,76 s |

## Casi ancora senza piano

| Caso | Gruppo | Chiusura | Generazione | Totale |
| --- | --- | --- | --- | --- |
| BR-A01/101 | A | Tempo esaurito | 57,34 s | 57,34 s |
| BR-A01/202 | A | Tempo esaurito | 57,36 s | 57,36 s |
| BR-A01/303 | A | Tempo esaurito | 57,31 s | 57,31 s |
| BR-A07/101 | A | Processo interrotto | 57,46 s | 57,46 s |
| BR-A07/202 | A | Tempo esaurito | 57,43 s | 57,43 s |
| BR-A07/303 | A | Tempo esaurito | 57,37 s | 57,37 s |
| BR-A09/101 | A | Tempo esaurito | 57,34 s | 57,34 s |
| BR-A09/202 | A | Tempo esaurito | 57,39 s | 57,39 s |
| BR-A09/303 | A | Tempo esaurito | 57,41 s | 57,41 s |
| BR-A10/101 | A | Tempo esaurito | 57,36 s | 57,36 s |
| BR-A10/202 | A | Tempo esaurito | 57,24 s | 57,24 s |
| BR-A10/303 | A | Tempo esaurito | 57,38 s | 57,38 s |
| BR-A11/101 | A | Tempo esaurito | 57,39 s | 57,39 s |
| BR-A11/202 | A | Tempo esaurito | 57,37 s | 57,37 s |
| BR-A11/303 | A | Processo interrotto | 57,44 s | 57,44 s |
| BR-A12/101 | A | Processo interrotto | 57,44 s | 57,45 s |
| BR-A12/202 | A | Processo interrotto | 57,45 s | 57,45 s |
| BR-A12/303 | A | Processo interrotto | 57,45 s | 57,45 s |
| BR-A13/101 | A | Tempo esaurito | 57,39 s | 57,39 s |
| BR-A13/202 | A | Tempo esaurito | 57,38 s | 57,38 s |
| BR-A13/303 | A | Tempo esaurito | 57,43 s | 57,43 s |
| BR-A14/101 | A | Processo interrotto | 57,47 s | 57,47 s |
| BR-A15/101 | A | Processo interrotto | 57,47 s | 57,47 s |
| BR-A15/202 | A | Tempo esaurito | 57,43 s | 57,43 s |
| BR-A15/303 | A | Processo interrotto | 57,48 s | 57,48 s |
| BR-A16/101 | A | Tempo esaurito | 57,25 s | 57,25 s |
| BR-A16/202 | A | Tempo esaurito | 57,34 s | 57,34 s |
| BR-A16/303 | A | Tempo esaurito | 57,38 s | 57,39 s |
| BR-A17/101 | A | Tempo esaurito | 57,42 s | 57,42 s |
| BR-A17/202 | A | Tempo esaurito | 57,40 s | 57,40 s |
| BR-A17/303 | A | Tempo esaurito | 57,39 s | 57,39 s |
| BR-A18/101 | A | Processo interrotto | 57,46 s | 57,46 s |
| BR-A18/202 | A | Tempo esaurito | 57,37 s | 57,37 s |
| BR-A18/303 | A | Processo interrotto | 57,45 s | 57,45 s |
| BR-A19/101 | A | Tempo esaurito | 57,41 s | 57,41 s |
| BR-A19/202 | A | Tempo esaurito | 57,42 s | 57,42 s |
| BR-A19/303 | A | Tempo esaurito | 57,38 s | 57,39 s |
| BR-B01/101 | B | Tempo esaurito | 57,34 s | 57,34 s |
| BR-B01/202 | B | Tempo esaurito | 57,34 s | 57,34 s |
| BR-B03/303 | B | Tempo esaurito | 57,35 s | 57,35 s |
| BR-B05/101 | B | Processo interrotto | 57,43 s | 57,43 s |
| BR-B05/303 | B | Tempo esaurito | 57,16 s | 57,16 s |
| BR-B08/101 | B | Processo interrotto | 57,43 s | 57,43 s |
| BR-B08/202 | B | Tempo esaurito | 57,39 s | 57,39 s |
| BR-B08/303 | B | Tempo esaurito | 57,11 s | 57,11 s |
| BR-B10/303 | B | Processo interrotto | 57,44 s | 57,44 s |
| BR-B11/101 | B | Tempo esaurito | 57,15 s | 57,15 s |
| BR-B11/202 | B | Tempo esaurito | 57,13 s | 57,13 s |
| BR-B11/303 | B | Tempo esaurito | 57,34 s | 57,34 s |
| BR-B13/101 | B | Tempo esaurito | 57,15 s | 57,15 s |
| BR-B13/202 | B | Tempo esaurito | 57,36 s | 57,36 s |
| BR-B13/303 | B | Tempo esaurito | 57,16 s | 57,16 s |
| BR-B15/202 | B | Tempo esaurito | 57,13 s | 57,13 s |
| BR-B15/303 | B | Tempo esaurito | 57,13 s | 57,14 s |
| BR-B20/202 | B | Tempo esaurito | 57,37 s | 57,37 s |
| BR-C01/101 | C | Tempo esaurito | 57,12 s | 57,12 s |
| BR-C01/202 | C | Tempo esaurito | 57,13 s | 57,13 s |
| BR-C01/303 | C | Tempo esaurito | 57,12 s | 57,12 s |
| BR-C02/303 | C | Tempo esaurito | 57,44 s | 57,44 s |
| BR-C03/101 | C | Tempo esaurito | 57,13 s | 57,13 s |
| BR-C03/202 | C | Tempo esaurito | 57,14 s | 57,15 s |
| BR-C03/303 | C | Tempo esaurito | 57,12 s | 57,13 s |
| BR-C05/101 | C | Tempo esaurito | 56,91 s | 56,91 s |
| BR-C05/202 | C | Tempo esaurito | 57,14 s | 57,14 s |
| BR-C07/101 | C | Tempo esaurito | 57,15 s | 57,15 s |
| BR-C07/202 | C | Tempo esaurito | 57,15 s | 57,15 s |
| BR-C07/303 | C | Tempo esaurito | 56,80 s | 56,80 s |
| BR-C09/101 | C | Tempo esaurito | 57,13 s | 57,13 s |
| BR-C09/202 | C | Tempo esaurito | 57,17 s | 57,17 s |
| BR-C09/303 | C | Tempo esaurito | 57,13 s | 57,14 s |
| BR-C10/101 | C | Tempo esaurito | 57,40 s | 57,41 s |
| BR-C11/101 | C | Tempo esaurito | 57,14 s | 57,14 s |
| BR-C11/202 | C | Tempo esaurito | 57,18 s | 57,18 s |
| BR-C11/303 | C | Processo interrotto | 57,47 s | 57,47 s |
| BR-C13/101 | C | Tempo esaurito | 57,17 s | 57,17 s |
| BR-C13/202 | C | Tempo esaurito | 57,28 s | 57,28 s |
| BR-C13/303 | C | Processo interrotto | 57,46 s | 57,46 s |
| BR-C14/101 | C | Processo interrotto | 57,47 s | 57,47 s |
| BR-C14/202 | C | Processo interrotto | 57,46 s | 57,46 s |
| BR-C16/101 | C | Processo interrotto | 57,44 s | 57,44 s |
| BR-C16/202 | C | Tempo esaurito | 57,37 s | 57,37 s |
| BR-C16/303 | C | Processo interrotto | 57,45 s | 57,45 s |
| BR-C17/101 | C | Tempo esaurito | 57,39 s | 57,39 s |
| BR-C17/202 | C | Tempo esaurito | 57,28 s | 57,28 s |
| BR-C17/303 | C | Tempo esaurito | 57,41 s | 57,41 s |
| BR-C18/303 | C | Tempo esaurito | 57,39 s | 57,39 s |
| BR-C19/101 | C | Tempo esaurito | 57,41 s | 57,41 s |
| BR-C19/202 | C | Tempo esaurito | 57,45 s | 57,45 s |
| BR-C19/303 | C | Tempo esaurito | 57,40 s | 57,40 s |
| BR-C20/101 | C | Tempo esaurito | 57,43 s | 57,43 s |
| BR-C20/202 | C | Processo interrotto | 57,45 s | 57,45 s |
| BR-C20/303 | C | Tempo esaurito | 57,41 s | 57,41 s |
| BR-E06/101 | E | Tempo esaurito | 57,33 s | 57,33 s |
| BR-E06/202 | E | Processo interrotto | 57,45 s | 57,45 s |
| BR-E06/303 | E | Tempo esaurito | 57,39 s | 57,39 s |
| BR-E08/101 | E | Tempo esaurito | 57,30 s | 57,31 s |
| BR-E08/202 | E | Tempo esaurito | 57,34 s | 57,34 s |
| BR-E08/303 | E | Tempo esaurito | 57,33 s | 57,33 s |
| BR-E14/101 | E | Tempo esaurito | 57,34 s | 57,34 s |
| BR-E14/202 | E | Tempo esaurito | 57,32 s | 57,33 s |
| BR-E14/303 | E | Processo interrotto | 57,44 s | 57,45 s |
| BR-E16/101 | E | Tempo esaurito | 57,39 s | 57,39 s |
| BR-E16/202 | E | Tempo esaurito | 57,34 s | 57,34 s |
| BR-E16/303 | E | Tempo esaurito | 57,32 s | 57,32 s |
| BR-E17/101 | E | Tempo esaurito | 57,43 s | 57,43 s |
| P20/101 | standard | Tempo esaurito | 57,37 s | 57,37 s |
| P20/303 | standard | Tempo esaurito | 57,40 s | 57,40 s |
| P25/101 | standard | Tempo esaurito | 57,42 s | 57,42 s |
| P25/202 | standard | Tempo esaurito | 57,37 s | 57,37 s |
| P25/303 | standard | Processo interrotto | 57,44 s | 57,44 s |
| E05/101 | estremi | Tempo esaurito | 57,42 s | 57,42 s |
| E05/202 | estremi | Tempo esaurito | 57,39 s | 57,39 s |
| E05/303 | estremi | Tempo esaurito | 57,44 s | 57,44 s |
| E06/101 | estremi | Tempo esaurito | 57,39 s | 57,39 s |
| E06/202 | estremi | Tempo esaurito | 57,45 s | 57,45 s |
| E06/303 | estremi | Tempo esaurito | 57,38 s | 57,38 s |
| E52/101 | estremi | Tempo esaurito | 57,38 s | 57,38 s |
| E52/202 | estremi | Tempo esaurito | 57,41 s | 57,41 s |
| E52/303 | estremi | Tempo esaurito | 57,41 s | 57,41 s |

## Concessioni sulle quote minime

43 piani dichiarano almeno una porzione mancante.

| Gruppo profili | Gruppo proteico | Piani con concessione |
| --- | --- | --- |
| A | uova | 6 |
| B | carne_bianca | 2 |
| B | uova | 4 |
| C | carne_bianca | 1 |
| C | uova | 9 |
| E | uova | 4 |
| estremi | carne_bianca | 3 |
| estremi | uova | 3 |
| standard | carne_bianca | 3 |
| standard | uova | 15 |

## Dati per generazione

- [Generazioni A-B dopo correzioni.csv](Generazioni%20A-B%20dopo%20correzioni.csv)
- [Ripetizioni A-B dopo correzioni.csv](Ripetizioni%20A-B%20dopo%20correzioni.csv)
