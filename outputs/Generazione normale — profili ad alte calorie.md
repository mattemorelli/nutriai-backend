# Generazione normale A–B — profili ad alte calorie

9 casi misurati su 9, seme 101. 0 piani consegnati, 0 approvati, 9 casi senza piano. Tempo totale massimo 57,318 s.

Baseline `a15b29e`, misure sul commit di sola strumentazione `f43ebb1`, catalogo 2H. Generazioni in serie con il Mac alla corrente, `caffeinate -dimsu` e carico a un minuto sotto 4 all’avvio. Scarti di protocollo 0.

Apple M4, 10 core fisici (4 Performance e 6 Efficiency), 10 CPU logiche. I solve principali usano A/B/C/D con 3/2/3/2 worker da 3.300 kcal. BR-E06 ha 2.801 kcal, quindi A/B/C con 4/3/3 e D fuori perimetro. I solve ausiliari usano un worker. I worker condividono i core senza affinità. La somma delle configurazioni principali è 10, quindi da sola eguaglia il numero di core. Coordinatori, import, I/O e altri processi possono contenderseli. La traccia misura la sovrapposizione dei solve e il numero di worker configurati, senza misurare il loro utilizzo effettivo di CPU. Nei profili con quattro gradini, i quattro solver sono attivi insieme per 30,454–36,887 s, con picco di 10 worker configurati.

## Esito per caso

FEASIBLE indica un piano del gradino restituito al coordinatore, anche se il singolo solve di fattibilità usa lo stato nativo OPTIMAL. «non arrivato» indica un gradino avviato senza risposta utilizzabile dal coordinatore. «n/a» indica un gradino fuori perimetro. Il giudice si applica ai piani consegnati. In questa serie il verdetto sui criteri rigidi resta non applicabile in tutti i casi.

| Caso | kcal | Consegna | A | B | C | D | Concessioni dichiarate | Giudice | Violazioni | Generazione (s) | Giudice (s) | Totale (s) | Carico |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BR-A09/101 | 3895 | nessun piano | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | — | — | — | 57,301 | — | 57,301 | 2,471 |
| BR-A11/101 | 4475 | nessun piano | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | — | — | — | 57,055 | — | 57,055 | 3,982 |
| BR-A13/101 | 4483 | nessun piano | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | — | — | — | 57,314 | — | 57,314 | 3,918 |
| BR-A17/101 | 4925 | nessun piano | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | — | — | — | 57,020 | — | 57,020 | 3,843 |
| BR-A19/101 | 4124 | nessun piano | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | — | — | — | 57,315 | — | 57,315 | 3,761 |
| BR-C17/101 | 3971 | nessun piano | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | — | — | — | 57,318 | — | 57,318 | 3,861 |
| E05/101 | 4000 | nessun piano | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | — | — | — | 57,316 | — | 57,316 | 3,986 |
| E06/101 | 5000 | nessun piano | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | — | — | — | 57,033 | — | 57,033 | 3,794 |
| BR-E06/101 | 2801 | nessun piano | UNKNOWN | UNKNOWN | UNKNOWN | n/a | — | — | — | 57,290 | — | 57,290 | 3,918 |

## Ripartizione del tempo per gradino

La parete per gradino va dal lancio alla ricezione della risposta o al segnale di arresto. I tempi CP-SAT sommano i wall time nativi dei solve nel gradino, inclusi quelli ausiliari. L’asterisco indica che almeno un solve è stato troncato. Per quella parte si usa il tempo fra la chiamata e il segnale, in assenza di wall time nativo. Le righe dei vari gradini si sovrappongono.

Il tempo fuori da CP-SAT è ripartito fra avvio del gradino e preparazione pre-modello, costruzione, esportazione, avvio del processo isolato, rilettura, passaggio alla chiamata, ritorno della risposta e resto. Il resto include la preparazione tra i solve, la gestione degli hint, la validazione e la formattazione dove applicabili. La traccia non separa queste ultime voci. Per BR-E06/101 il residuo è 21,101–31,743 s a seconda del gradino. Per gli altri otto casi rimane fra 6,078 e 8,453 s per gradino.

| Caso | Gradino | Esito | Worker principali | Solve | Parete (s) | CP-SAT (s) | Fuori CP-SAT (s) | Pre-modello (s) | Modello (s) | Export (s) | Avvio CP (s) | Rilettura (s) | Pre-solve (s) | Risposta (s) | Resto (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BR-A09/101 | A | UNKNOWN | 3 | 12 | 56,460 | 37,565 | 18,896 | 0,485 | 3,487 | 0,959 | 3,619 | 1,885 | 0,004 | 1,068 | 7,389 |
| BR-A09/101 | B | UNKNOWN | 2 | 12 | 56,514 | 37,700 | 18,814 | 0,482 | 3,415 | 0,895 | 3,634 | 1,872 | 0,014 | 1,162 | 7,341 |
| BR-A09/101 | C | UNKNOWN | 3 | 12 | 56,995 | 37,530* | 19,465* | 0,480 | 3,584 | 0,957 | 3,667 | 1,916 | 0,004 | 1,028 | 7,830 |
| BR-A09/101 | D | UNKNOWN | 2 | 12 | 56,997 | 37,430* | 19,567* | 0,483 | 3,695 | 0,968 | 3,643 | 1,923 | 0,004 | 1,024 | 7,828 |
| BR-A11/101 | A | UNKNOWN | 3 | 12 | 56,713 | 37,034 | 19,679 | 0,490 | 3,988 | 1,139 | 3,557 | 2,033 | 0,004 | 1,033 | 7,435 |
| BR-A11/101 | B | UNKNOWN | 2 | 12 | 56,753 | 37,085 | 19,668 | 0,489 | 4,131 | 1,057 | 3,561 | 2,041 | 0,004 | 1,042 | 7,344 |
| BR-A11/101 | C | UNKNOWN | 3 | 12 | 56,744 | 36,702 | 20,042 | 0,489 | 3,964 | 1,179 | 3,658 | 2,021 | 0,004 | 1,166 | 7,560 |
| BR-A11/101 | D | UNKNOWN | 2 | 12 | 56,688 | 36,830 | 19,858 | 0,489 | 3,860 | 1,000 | 3,765 | 2,017 | 0,004 | 1,177 | 7,547 |
| BR-A13/101 | A | UNKNOWN | 3 | 13 | 57,020 | 39,544 | 17,476 | 0,477 | 3,090 | 0,916 | 3,973 | 1,820 | 0,004 | 1,117 | 6,078 |
| BR-A13/101 | B | UNKNOWN | 2 | 13 | 57,017 | 39,622 | 17,396 | 0,480 | 3,036 | 0,917 | 3,939 | 1,827 | 0,004 | 1,074 | 6,120 |
| BR-A13/101 | C | UNKNOWN | 3 | 13 | 57,016 | 39,353* | 17,663* | 0,475 | 3,281 | 0,879 | 3,891 | 1,902 | 0,005 | 1,049 | 6,182 |
| BR-A13/101 | D | UNKNOWN | 2 | 13 | 57,015 | 39,586* | 17,429* | 0,475 | 3,183 | 0,889 | 3,859 | 1,915 | 0,005 | 0,937 | 6,167 |
| BR-A17/101 | A | UNKNOWN | 3 | 12 | 56,725 | 38,192 | 18,533 | 0,487 | 3,717 | 0,858 | 3,618 | 1,982 | 0,004 | 1,044 | 6,823 |
| BR-A17/101 | B | UNKNOWN | 2 | 12 | 56,702 | 37,880 | 18,822 | 0,489 | 3,667 | 0,873 | 3,665 | 1,937 | 0,004 | 1,195 | 6,993 |
| BR-A17/101 | C | UNKNOWN | 3 | 12 | 56,697 | 37,601 | 19,096 | 0,485 | 3,775 | 0,875 | 3,607 | 2,002 | 0,004 | 1,115 | 7,233 |
| BR-A17/101 | D | UNKNOWN | 2 | 12 | 56,661 | 37,585 | 19,076 | 0,494 | 3,739 | 0,882 | 3,595 | 2,019 | 0,004 | 1,132 | 7,211 |
| BR-A19/101 | A | UNKNOWN | 3 | 10 | 57,000 | 37,558* | 19,442* | 0,484 | 3,698 | 0,764 | 3,282 | 1,678 | 0,003 | 1,078 | 8,453 |
| BR-A19/101 | B | UNKNOWN | 2 | 12 | 56,692 | 37,152 | 19,540 | 0,483 | 3,644 | 0,874 | 3,715 | 1,974 | 0,004 | 1,155 | 7,690 |
| BR-A19/101 | C | UNKNOWN | 3 | 12 | 56,667 | 36,810 | 19,857 | 0,481 | 3,806 | 0,875 | 3,656 | 2,082 | 0,004 | 1,005 | 7,947 |
| BR-A19/101 | D | UNKNOWN | 2 | 11 | 57,002 | 37,312* | 19,690* | 0,479 | 3,821 | 0,829 | 3,509 | 1,912 | 0,004 | 0,981 | 8,155 |
| BR-C17/101 | A | UNKNOWN | 3 | 11 | 56,431 | 37,407 | 19,023 | 0,486 | 3,697 | 0,798 | 3,354 | 1,855 | 0,004 | 1,012 | 7,819 |
| BR-C17/101 | B | UNKNOWN | 2 | 11 | 56,375 | 37,650 | 18,725 | 0,481 | 3,812 | 0,790 | 3,354 | 1,856 | 0,004 | 0,825 | 7,603 |
| BR-C17/101 | C | UNKNOWN | 3 | 11 | 57,013 | 37,526* | 19,487* | 0,482 | 3,682 | 0,845 | 3,585 | 1,849 | 0,005 | 1,026 | 8,012 |
| BR-C17/101 | D | UNKNOWN | 2 | 11 | 57,008 | 37,504* | 19,504* | 0,481 | 3,790 | 0,827 | 3,579 | 1,854 | 0,004 | 1,046 | 7,923 |
| E05/101 | A | UNKNOWN | 3 | 12 | 56,690 | 37,143 | 19,546 | 0,481 | 3,770 | 0,872 | 3,696 | 1,972 | 0,004 | 1,006 | 7,745 |
| E05/101 | B | UNKNOWN | 2 | 12 | 56,674 | 37,483 | 19,190 | 0,480 | 3,678 | 0,849 | 3,609 | 2,002 | 0,004 | 1,019 | 7,548 |
| E05/101 | C | UNKNOWN | 3 | 12 | 57,010 | 37,035* | 19,975* | 0,478 | 3,846 | 0,904 | 3,706 | 2,058 | 0,004 | 1,215 | 7,764 |
| E05/101 | D | UNKNOWN | 2 | 13 | 57,003 | 36,419* | 20,584* | 0,481 | 3,843 | 0,984 | 4,119 | 2,212 | 0,004 | 1,168 | 7,772 |
| E06/101 | A | UNKNOWN | 3 | 12 | 56,707 | 37,677 | 19,030 | 0,478 | 3,663 | 0,872 | 3,768 | 1,986 | 0,004 | 1,109 | 7,149 |
| E06/101 | B | UNKNOWN | 2 | 12 | 56,698 | 37,771 | 18,927 | 0,483 | 3,883 | 0,872 | 3,621 | 2,010 | 0,004 | 1,018 | 7,034 |
| E06/101 | C | UNKNOWN | 3 | 12 | 56,723 | 37,369 | 19,354 | 0,481 | 3,937 | 0,884 | 3,678 | 2,072 | 0,004 | 1,041 | 7,257 |
| E06/101 | D | UNKNOWN | 2 | 12 | 56,725 | 37,266 | 19,459 | 0,477 | 3,868 | 0,900 | 3,705 | 2,064 | 0,004 | 1,091 | 7,350 |
| BR-E06/101 | A | UNKNOWN | 4 | 5 | 56,976 | 19,710* | 37,266* | 0,462 | 2,300 | 0,245 | 1,625 | 0,565 | 0,002 | 0,324 | 31,743 |
| BR-E06/101 | B | UNKNOWN | 3 | 11 | 56,739 | 26,566 | 30,173 | 0,461 | 2,320 | 0,522 | 3,579 | 1,221 | 0,004 | 0,964 | 21,101 |
| BR-E06/101 | C | UNKNOWN | 3 | 13 | 56,984 | 24,865 | 32,118 | 0,459 | 2,320 | 0,619 | 4,204 | 1,450 | 0,006 | 1,077 | 21,985 |

## Concorrenza dei solve

| Caso | Picco processi CP-SAT simultanei | Picco worker configurati simultanei | Tempo con quattro processi CP-SAT attivi (s) |
| --- | --- | --- | --- |
| BR-A09/101 | 4 | 10 | 33,826 |
| BR-A11/101 | 4 | 10 | 34,464 |
| BR-A13/101 | 4 | 10 | 36,887 |
| BR-A17/101 | 4 | 10 | 34,935 |
| BR-A19/101 | 4 | 10 | 30,454 |
| BR-C17/101 | 4 | 10 | 33,775 |
| E05/101 | 4 | 10 | 34,600 |
| E06/101 | 4 | 10 | 35,165 |
| BR-E06/101 | 3 | 10 | 0,000 |

Il CSV riporta PID, worker effettivamente configurati, stato ed eventi per processo. Gli istanti sono secondi dall’avvio della richiesta sullo stesso orologio monotono. Una cella vuota indica un evento non osservato, per esempio quando il processo viene terminato prima della risposta.

[CSV dei processi e dei tempi](Generazione%20normale%20%E2%80%94%20processi%20CP-SAT.csv)
