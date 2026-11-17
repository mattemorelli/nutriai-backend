# Gradini isolati A, D e C — primo candidato

18 corse valide in serie, seme 101, sul generatore di `09ba47a`. Esiti finali UNKNOWN 18. Primi candidati osservati in A 0/9, D 0/8 e C 0/1. Massimo a orologio 177,250 s. Scarti di protocollo 0.

Budget esterno 180 s, con la riserva interna usuale di 2,5 s. Ogni gradino usa il percorso normale in isolamento. I solve principali hanno 10 worker, gli ausiliari mantengono un worker. D si applica agli otto profili da almeno 3.300 kcal. BR-E06 ha 2.801 kcal e usa C al suo posto. Comando dalla radice del repository `caffeinate -dimsu node diagnosi/gradini_isolati.cjs <cartella-dati>`.

I tempi sono dall’avvio della prova. Il CSV conserva tutte le pubblicazioni del modello integrale, comprese quelle nella riparazione dell’hint. Gli eventuali miglioramenti valgono nel rispettivo solve. La fase finale ordinaria cerca la fattibilità e termina al primo piano valido. Lo script invia al giudice invariato il primo e l’ultimo candidato con il tempo di pubblicazione più il ricontrollo esatto. Il suo limite rimane di 60 s. In questa serie il giudice non ha ricevuto candidati.

[Medie e massimi per caso e componente](Gradini%20isolati%20%E2%80%94%20medie%20e%20massimi%20fuori%20CP-SAT.csv). Dati della generazione parallela già salvati. Medie e massimi sono sui gradini avviati di ciascun caso. Il residuo aggregato include il pre-modello e il passaggio al solve. I tre addendi sono anche disponibili separatamente. Ogni gradino costruiva una volta il proprio modello con le sue concessioni, in 2,300–4,131 s (media 3,571 s).

Nessun gradino isolato ha pubblicato un primo candidato sotto i 40 s.

[Pubblicazioni, giudizi e confronto con i gradini in parallelo](Gradini%20isolati%20%E2%80%94%20candidati%20e%20confronto.csv)

| Caso | Primo candidato D (s) | Primo candidato A (s) | Esito D | Esito A | Giudice primo → ultimo |
| --- | --- | --- | --- | --- | --- |
| BR-A09/101 | — | — | UNKNOWN | UNKNOWN | — |
| BR-A11/101 | — | — | UNKNOWN | UNKNOWN | — |
| BR-A13/101 | — | — | UNKNOWN | UNKNOWN | — |
| BR-A17/101 | — | — | UNKNOWN | UNKNOWN | — |
| BR-A19/101 | — | — | UNKNOWN | UNKNOWN | — |
| BR-C17/101 | — | — | UNKNOWN | UNKNOWN | — |
| E05/101 | — | — | UNKNOWN | UNKNOWN | — |
| E06/101 | — | — | UNKNOWN | UNKNOWN | — |
| BR-E06/101 | — (C) | — | UNKNOWN (C) | UNKNOWN | — |
