# Punto H2 — P09, pasti scelti

## Le sei risposte archiviate

Tutti i JSON di H per P09/solo_pranzo e P09/solo_cena con semi 101, 202 e 303 contengono `esito=impossibile`, `motivo.codice=ricerca_non_conclusa`, `motivo.status=INFEASIBLE` e `motivo.chiusura=impossibilita_dimostrata`. Al livello superiore risultano `stato_ricerca=ricerca_inconclusa` e `ricerca_esaurita=false`, senza `codice_app` o messaggio specifico. Il classificatore dell’app restituisce HTTP 503 per 6/6. Il banco li giudica messaggi definitivi. I sei piani testimone del 20 dicembre passano il giudice corrente in entrambe le settimane.

Il percorso della doppia prova avviato da `4576b12` richiede esplicitamente `scelta == 'pranzo_e_cena'`. Nessuno dei sei JSON contiene `prove_modello_integrale`. Il coordinatore ha promosso a esito finale l’`INFEASIBLE` del primo solve di AB_6, sul calendario ordinario. La protezione introdotta da `fe90adf` in chiusura copriva solo pranzo e cena senza budget. Il modello ordinario rappresenta una parte della richiesta, perché esclude la variante con spuntini ammessa dalle regole.

## Diagnosi

Il confronto diretto usa tre processi isolati per scelta e versione sul seme 202, sullo stesso Mac e nella settimana del 21 dicembre. I worktree usano la fotografia e la classificazione corrispondenti a ciascuna revisione. Tra `505df10` e `4b29c05` la fotografia aggiorna l’impronta di `fabbisogno.js`. Nel coordinatore, `4b29c05` riduce da 4 a 1 s la finestra che decide se avviare gli spuntini.

La diagnosi isolata del punto H ha misurato lo stesso meccanismo per entrambe le scelte e settimane. Il limite aritmetico ordinario è 1.189,56 kcal medie contro un minimo di 1.125,20. In 1,005–1,013 s, la prova estesa si ferma a 1.163,37 kcal. In 3,245–3,268 s, la finestra di 4 s prova un massimo di 1.122,96 kcal, poi controlla la variante con spuntini e la lascia aperta. Su `505df10`, tutte le sei corse isolate attivano questa variante. Il solve iniziale AB_0 con spuntini dura 9,726–10,403 s e consegna il piano senza fasi 1 e 2.

[Prove e testimoni del punto H](../../banco/risultati/2026-12-21-punto-H)

## Repliche storiche P09/202

Tempi a parete in secondi. `PIANO` indica un piano promosso dal giudice. Le 24 risposte `INFEASIBLE` hanno gli stessi campi di chiusura delle sei risposte archiviate di H.

| Versione | Scelta | Replica 1 | Replica 2 | Replica 3 |
| --- | --- | --- | --- | --- |
| 505df10 | solo_pranzo | PIANO · 14.842 | PIANO · 14.762 | PIANO · 15.043 |
| 505df10 | solo_cena | PIANO · 15.190 | PIANO · 15.188 | PIANO · 15.223 |
| 4b29c05 | solo_pranzo | INFEASIBLE · 57.257 | INFEASIBLE · 57.244 | INFEASIBLE · 57.240 |
| 4b29c05 | solo_cena | INFEASIBLE · 57.250 | INFEASIBLE · 57.237 | INFEASIBLE · 57.250 |
| fe90adf | solo_pranzo | INFEASIBLE · 57.247 | INFEASIBLE · 57.255 | INFEASIBLE · 57.274 |
| fe90adf | solo_cena | INFEASIBLE · 57.275 | INFEASIBLE · 57.259 | INFEASIBLE · 57.266 |
| 4576b12 | solo_pranzo | INFEASIBLE · 57.261 | INFEASIBLE · 57.262 | INFEASIBLE · 55.942 |
| 4576b12 | solo_cena | INFEASIBLE · 56.009 | INFEASIBLE · 57.266 | INFEASIBLE · 57.268 |
| e71e0df | solo_pranzo | INFEASIBLE · 57.277 | INFEASIBLE · 57.254 | INFEASIBLE · 57.271 |
| e71e0df | solo_cena | INFEASIBLE · 57.256 | INFEASIBLE · 55.939 | INFEASIBLE · 55.886 |

La perdita compare in `4b29c05`, prima di entrambi gli interventi del punto D. Nelle sei repliche di `4b29c05`, il solve ordinario AB_6 prova `INFEASIBLE` in 4,909–5,236 s, con risposta del gradino entro 7,466 s dall’avvio della richiesta. AB_2 resta `UNKNOWN` per circa 57,09 s. Il coordinatore usa la prova AB_6 senza aver avviato un modello con spuntini. Il target P09 è 2.900 kcal e 96 g di proteine in tutti i checkout.

## Correzione

Per solo pranzo e solo cena, la prima prova può usare la finestra storica del precontrollo se il limite calorico aritmetico settimanale è entro il 18% dal minimo. Il limite breve resta di un secondo quando il margine è superiore. Se la prima prova esclude il calendario ordinario, la finestra storica lascia tempo per controllare gli spuntini e, se possibile, cercare il piano con quella variante. La chiusura dei tre percorsi con pasti principali restituisce `UNKNOWN` quando la ricerca ha escluso il solo calendario ordinario e il precontrollo non ha escluso gli spuntini. Vale anche per una prova di budget del solo calendario ordinario. La doppia prova di pranzo e cena mantiene la sua condizione di ingresso e il calendario «tutti» continua a partire senza precontrollo.

## Q8 e ripristino dei sei piani

I 16 test selezionati su HEAD danno 7 fallimenti e 9 passaggi. I fallimenti coprono il precontrollo vicino al minimo e la chiusura prematura, anche quando la controprova senza budget resta confinata al calendario ordinario. La suite mirata del candidato dà 108 passaggi e 2 test lenti deselezionati.

Tutte le 18 repliche P09 con un solo pasto principale trovano un piano valido con 9–14 spuntini. Dal marcatore di avvio, il precontrollo attiva gli spuntini in 3,487–3,561 s e trova lo stesso limite ordinario di 1.122,96 kcal. Il gradino AB_0 restituisce il piano entro altri 7,126–12,747 s. I tempi a parete sono 10,690–16,320 s.

[Checkpoint, tracce e log dei test](../../banco/risultati/2026-12-22-punto-H2)

## Repliche isolate del candidato

Tempi a parete in secondi. Per P09 pranzo e cena, `INFEASIBLE` richiede entrambe le prove AB_6, `VINCOLI_INCOMPATIBILI` e la chiusura `impossibilita_dimostrata`. Per P18 si conta il piano valido.

| Profilo | Scelta | Seme | Replica 1 | Replica 2 | Replica 3 | Esiti attesi |
| --- | --- | ---: | --- | --- | --- | ---: |
| P09 | solo_pranzo | 101 | PIANO · 10.849 | PIANO · 10.962 | PIANO · 11.138 | 3/3 |
| P09 | solo_pranzo | 202 | PIANO · 15.714 | PIANO · 16.124 | PIANO · 15.818 | 3/3 |
| P09 | solo_pranzo | 303 | PIANO · 11.360 | PIANO · 11.283 | PIANO · 10.958 | 3/3 |
| P09 | solo_cena | 101 | PIANO · 10.690 | PIANO · 11.077 | PIANO · 11.140 | 3/3 |
| P09 | solo_cena | 202 | PIANO · 16.320 | PIANO · 16.159 | PIANO · 15.982 | 3/3 |
| P09 | solo_cena | 303 | PIANO · 10.954 | PIANO · 11.241 | PIANO · 11.250 | 3/3 |
| P09 | pranzo_e_cena | 101 | INFEASIBLE · 43.301 | INFEASIBLE · 43.062 | INFEASIBLE · 43.012 | 3/3 |
| P09 | pranzo_e_cena | 202 | INFEASIBLE · 43.060 | INFEASIBLE · 43.099 | INFEASIBLE · 43.030 | 3/3 |
| P09 | pranzo_e_cena | 303 | INFEASIBLE · 43.177 | INFEASIBLE · 43.187 | INFEASIBLE · 43.343 | 3/3 |
| P22 | pranzo_e_cena | 101 | PIANO · 34.853 | PIANO · 34.886 | PIANO · 34.866 | 3/3 |
| P22 | pranzo_e_cena | 202 | PIANO · 34.831 | PIANO · 34.849 | PIANO · 34.813 | 3/3 |
| P22 | pranzo_e_cena | 303 | PIANO · 37.406 | PIANO · 37.369 | PIANO · 37.329 | 3/3 |
| P18 | pranzo_e_cena | 303 | PIANO · 57.095 | UNKNOWN · 57.225 | PIANO · 57.152 | 2/3 |

P09 e P22 riproducono il punto D in 9/9 repliche ciascuno. P22 trova sempre il piano nella seconda prova, con spuntini, dopo un esito ordinario `UNKNOWN`. P18/303 trova 2/3 piani, quindi ricade nel rumore secondo la soglia decisa. Il piano e l'esito inconcluso arrivano entrambi a circa 57 s.

## Budget e Q4

Sei repliche isolate del banco budget con calendario «tutti», seme 101, settimana del 14 dicembre e fasce C3.

| Caso | Replica 1 (s) | Replica 2 (s) | Replica 3 (s) | Piani | Soglia |
| --- | --- | --- | --- | ---: | ---: |
| P26 media | 42,019 | 56,700 | 41,921 | 3/3 | ≥2/3 |
| P35 bassa | UNKNOWN · 56,808 | UNKNOWN · 56,766 | UNKNOWN · 56,786 | 0/3 | ≥1/3 |

Zero violazioni. Q4 confronta quattro output di P01/101, prima e dopo, con il calendario esplicito e implicito. I quattro menu coincidono e condividono l’impronta dei giorni `4e065fbad30e`. Il banco ordinario approva entrambi i menu del percorso implicito. Il giudice delle quattro scelte, usato sul calendario esplicito, riproduce i 14 scarti `calorie_pasto` già registrati al punto D da entrambi i lati. Passano anche i quattro confronti del modello della suite mirata.

## Controllo di capacità

La CLI originale `banco/verifica-capacita.py` ha verificato 1.660 piani su 608 richieste distinte, con 0 falsi impossibili, 0 file mancanti e un massimo di 4,018 s per controllo. Tra i piani verificati, 680 sono di pasti scelti. La verifica di capacità controlla le prove sui piani salvati. Il riscontro delle sei chiusure end-to-end usa il confronto con i piani testimone e le repliche sopra.

## Rilancio appaiato di P35 bassa

Il primo 0/3 ha sospeso il campione. Ho ripetuto P35 bassa tre volte su HEAD e tre volte sul candidato, alternando le revisioni e usando lo stesso launcher e la stessa traccia per entrambi.

| Versione | Replica 1 (s) | Replica 2 (s) | Replica 3 (s) | Piani |
| --- | --- | --- | --- | ---: |
| `e71e0df` | UNKNOWN · 56,759 | PIANO · 56,727 | UNKNOWN · 56,818 | 1/3 |
| Candidato | UNKNOWN · 56,793 | PIANO · 56,776 | UNKNOWN · 56,752 | 1/3 |

Zero violazioni. In tutte e sei le tracce i gradini partono direttamente. I due piani provengono da AB_6, hanno lo stesso menu e costano entrambi 75,0125 € a settimana. Nelle corse inconcluse il gradino AB_6 esaurisce ricerca con tetto e controprova senza trovare un piano. La variazione si riproduce prima della correzione, e il candidato raggiunge la soglia decisa di 1/3 nel rilancio. Il 2/3 storico di C3 resta superiore alle due serie attuali.

## Campione a tre scelte

Profili richiesti P09, P22 e P18, più P35, P14 e P06 estratti dagli altri profili con seme 20261222. Totale 54 terne, tre semi per ciascuna delle tre scelte con pasti principali. Le misure del candidato usano il diff archiviato in `banco/risultati/2026-12-22-punto-H2/riproduzione/candidato.diff` sopra `e71e0df`, come registrato nei checkpoint.

Il campione restituisce 31 piani validi, 9 messaggi chiari e 14 ricerche inconcluse. Le 14 segnalazioni del giudice riguardano il solo criterio di esito `UNKNOWN`. Zero violazioni dei piani e zero falsi impossibili nei confronti con entrambi gli archivi. Massimo a parete 57,286 s.

Tutti i 25 piani di H si ritrovano e i sei piani P09 mancanti in H tornano disponibili. Rispetto al 20 dicembre, quattro terne guadagnano un piano al primo passaggio, P22 sui tre semi e P18/101, mentre P18/303 resta inconcluso nel campione. Le repliche isolate P18/303 danno 2/3 piani, quindi la perdita ricade nel rumore secondo R6.

Nove risposte definitive del banco H passano a `UNKNOWN`. Sono i tre semi P06 solo pranzo, i tre semi P06 solo cena e i tre semi P35 solo pranzo. Il calendario ordinario prova `INFEASIBLE` e la variante con spuntini resta aperta. Per queste nove terne gli archivi del confronto non contengono piani testimone. La verifica analoga di solo colazione resta aperta fuori dal perimetro di H2.

### Confronto per terna

| Profilo | Scelta | Seme | 20/12 | H | H2 |
| --- | --- | ---: | --- | --- | --- |
| P06 | pranzo_e_cena | 101 | FALLISCE | FALLISCE | FALLISCE |
| P06 | pranzo_e_cena | 202 | FALLISCE | FALLISCE | FALLISCE |
| P06 | pranzo_e_cena | 303 | FALLISCE | FALLISCE | FALLISCE |
| P06 | solo_cena | 101 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | FALLISCE |
| P06 | solo_cena | 202 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | FALLISCE |
| P06 | solo_cena | 303 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | FALLISCE |
| P06 | solo_pranzo | 101 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | FALLISCE |
| P06 | solo_pranzo | 202 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | FALLISCE |
| P06 | solo_pranzo | 303 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | FALLISCE |
| P09 | pranzo_e_cena | 101 | FALLISCE | FALLISCE | MESSAGGIO CHIARO |
| P09 | pranzo_e_cena | 202 | FALLISCE | FALLISCE | MESSAGGIO CHIARO |
| P09 | pranzo_e_cena | 303 | FALLISCE | FALLISCE | MESSAGGIO CHIARO |
| P09 | solo_cena | 101 | PASSA | MESSAGGIO CHIARO | PASSA |
| P09 | solo_cena | 202 | PASSA | MESSAGGIO CHIARO | PASSA |
| P09 | solo_cena | 303 | PASSA | MESSAGGIO CHIARO | PASSA |
| P09 | solo_pranzo | 101 | PASSA | MESSAGGIO CHIARO | PASSA |
| P09 | solo_pranzo | 202 | PASSA | MESSAGGIO CHIARO | PASSA |
| P09 | solo_pranzo | 303 | PASSA | MESSAGGIO CHIARO | PASSA |
| P14 | pranzo_e_cena | 101 | PASSA | PASSA | PASSA |
| P14 | pranzo_e_cena | 202 | PASSA | PASSA | PASSA |
| P14 | pranzo_e_cena | 303 | PASSA | PASSA | PASSA |
| P14 | solo_cena | 101 | PASSA | PASSA | PASSA |
| P14 | solo_cena | 202 | PASSA | PASSA | PASSA |
| P14 | solo_cena | 303 | PASSA | PASSA | PASSA |
| P14 | solo_pranzo | 101 | PASSA | PASSA | PASSA |
| P14 | solo_pranzo | 202 | PASSA | PASSA | PASSA |
| P14 | solo_pranzo | 303 | PASSA | PASSA | PASSA |
| P18 | pranzo_e_cena | 101 | FALLISCE | PASSA | PASSA |
| P18 | pranzo_e_cena | 202 | FALLISCE | FALLISCE | FALLISCE |
| P18 | pranzo_e_cena | 303 | PASSA | FALLISCE | FALLISCE |
| P18 | solo_cena | 101 | PASSA | PASSA | PASSA |
| P18 | solo_cena | 202 | PASSA | PASSA | PASSA |
| P18 | solo_cena | 303 | PASSA | PASSA | PASSA |
| P18 | solo_pranzo | 101 | PASSA | PASSA | PASSA |
| P18 | solo_pranzo | 202 | PASSA | PASSA | PASSA |
| P18 | solo_pranzo | 303 | PASSA | PASSA | PASSA |
| P22 | pranzo_e_cena | 101 | FALLISCE | PASSA | PASSA |
| P22 | pranzo_e_cena | 202 | FALLISCE | PASSA | PASSA |
| P22 | pranzo_e_cena | 303 | FALLISCE | PASSA | PASSA |
| P22 | solo_cena | 101 | PASSA | PASSA | PASSA |
| P22 | solo_cena | 202 | PASSA | PASSA | PASSA |
| P22 | solo_cena | 303 | PASSA | PASSA | PASSA |
| P22 | solo_pranzo | 101 | PASSA | PASSA | PASSA |
| P22 | solo_pranzo | 202 | PASSA | PASSA | PASSA |
| P22 | solo_pranzo | 303 | PASSA | PASSA | PASSA |
| P35 | pranzo_e_cena | 101 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | MESSAGGIO CHIARO |
| P35 | pranzo_e_cena | 202 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | MESSAGGIO CHIARO |
| P35 | pranzo_e_cena | 303 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | MESSAGGIO CHIARO |
| P35 | solo_cena | 101 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | MESSAGGIO CHIARO |
| P35 | solo_cena | 202 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | MESSAGGIO CHIARO |
| P35 | solo_cena | 303 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | MESSAGGIO CHIARO |
| P35 | solo_pranzo | 101 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | FALLISCE |
| P35 | solo_pranzo | 202 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | FALLISCE |
| P35 | solo_pranzo | 303 | MESSAGGIO CHIARO | MESSAGGIO CHIARO | FALLISCE |
