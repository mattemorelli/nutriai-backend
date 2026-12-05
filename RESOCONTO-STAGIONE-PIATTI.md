# Stagionalità dei piatti

- Prima, a gennaio i piatti estivi totalizzavano **126 presenze in 33/36 profili**, a luglio quelli invernali **54 presenze in 29/36 profili**.
- La regola ha eliminato tutte le presenze vietate misurate. Piani trovati con la regola: gennaio 36/36, aprile 36/36, luglio 36/36, ottobre 36/36.
- La diagnosi dei candidati non ha individuato un buco di portata o di quota da colmare con nuove ricette.

Base B2 `d612e70`. I 36 profili standard, il seme 101, l’adattatore `python-due-fasi` e la telemetria disattivata sono gli stessi del confronto precedente. Sono state riusate le corse B2 salvate di aprile e luglio. Le settimane iniziano il 12 gennaio, il 13 aprile, il 13 luglio e il 12 ottobre. La tolleranza è di due promossi.

Il mese è quello della data del singolo pasto. I piatti invernali sono esclusi da giugno a settembre, gli estivi da novembre a marzo. Aprile, maggio e ottobre ammettono tutti i piatti. Le fotografie storiche senza etichetta hanno come valore predefinito `sempre`. Il calendario degli ingredienti mantiene il ruolo di preferenza.

## Conteggio delle etichette

Il conteggio riguarda tutta la fotografia 2I. Fra primi e secondi, le ricette che coprono sia la base amidacea sia la proteina principale sono contate una sola volta come piatto unico. Colazioni, spuntini e dolci sono inclusi nella riga finale delle altre portate.

| Portata | Inverno | Estate | Sempre | Totale |
|---|---:|---:|---:|---:|
| Primo | 72 | 23 | 179 | 274 |
| Secondo | 36 | 33 | 717 | 786 |
| Piatto unico | 21 | 5 | 184 | 210 |
| Contorno | 26 | 20 | 356 | 402 |
| Altre portate | 0 | 0 | 537 | 537 |
| Totale | 155 | 81 | 1973 | 2209 |

## Prima della regola

Ogni portata servita conta una volta, compresi gli avanzi serviti di nuovo. Il denominatore dei profili è 36.

### Gennaio, piatti etichettati `estate`

126 presenze in 33/36 profili. 19 nomi distinti.

| Piatto | Presenze |
|---|---:|
| Cannellini con sedano e carota | 16 |
| Cannellini con pomodorini e cipolla | 11 |
| Lenticchie con peperoni e carota | 11 |
| Ceci con sedano e pomodorini | 10 |
| Ceci con rucola e carota | 9 |
| Insalata di rucola e pomodorini | 9 |
| Borlotti con sedano e carota | 8 |
| Lenticchie con rucola e pomodorini | 8 |
| Lenticchie con finocchi e limone | 7 |
| Lenticchie con pomodori e cetrioli | 7 |

### Luglio, piatti etichettati `inverno`

54 presenze in 29/36 profili. 15 nomi distinti.

| Piatto | Presenze |
|---|---:|
| Fagioli e cavolo riccio in padella | 13 |
| Borlotti con verza e pomodorini | 7 |
| Cavolo e mele | 7 |
| Cavolo nero saltato | 6 |
| Zuppa di lenticchie | 6 |
| Cavolo verza e carote | 3 |
| Cavoletti saltati | 2 |
| Cavolfiore gratinato al forno | 2 |
| Cavolo verza saltato | 2 |
| Polenta con funghi champignon | 1 |

## Banco con la regola

| Mese | Promossi B2 | Promossi con la regola | Differenza | Profili senza piano con la regola | Durata media B2 / regola |
|---|---:|---:|---:|---|---:|
| Gennaio | 14 | 16 | +2 | Nessuno | 21,81 s / 21,75 s |
| Aprile | 17 | 16 | -1 | Nessuno | 20,96 s / 21,95 s |
| Luglio | 19 | 14 | -5 (calo oltre 2) | Nessuno | 20,90 s / 24,90 s |
| Ottobre | 15 | 13 | -2 | Nessuno | 21,72 s / 22,03 s |

La durata media è il tempo a parete dell’adattatore per generazione. I profili senza piano sono contati a parte dal giudizio del banco.

## Disponibilità dopo i vincoli del profilo

Candidati distinti nel modello prima delle concessioni. Le portate e i gruppi sono riportati da B2 alla regola. Per i gruppi proteici, la quota è indicata tra parentesi. Un numero alto di piatti candidabili non garantisce una combinazione settimanale fattibile.

### Luglio

| Profilo | primo | secondo | piatto unico | contorno | carne rossa | carne bianca | pesce | uova | legumi | formaggi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P02 | 40 → 34 | 180 → 169 | 32 → 31 | 94 → 83 | 20 → 19 (0) | 39 → 36 (1) | 79 → 76 (2) | 17 → 16 (1) | 55 → 51 (2) | 0 → 0 (0) |
| P08 | 40 → 34 | 65 → 60 | 9 → 9 | 94 → 83 | 0 → 0 (0) | 0 → 0 (0) | 0 → 0 (0) | 17 → 16 (1) | 55 → 51 (2) | 0 → 0 (0) |
| P16 | 36 → 30 | 180 → 169 | 32 → 31 | 92 → 81 | 20 → 19 (0) | 39 → 36 (1) | 79 → 76 (2) | 17 → 16 (1) | 55 → 51 (2) | 0 → 0 (0) |
| P21 | 18 → 13 | 65 → 60 | 4 → 4 | 83 → 73 | 0 → 0 (0) | 0 → 0 (0) | 0 → 0 (0) | 17 → 16 (1) | 52 → 48 (2) | 0 → 0 (0) |
| P26 | 40 → 34 | 65 → 60 | 9 → 9 | 92 → 82 | 0 → 0 (0) | 0 → 0 (0) | 0 → 0 (0) | 17 → 16 (1) | 55 → 51 (2) | 0 → 0 (0) |
| P30 | 40 → 34 | 128 → 119 | 25 → 25 | 94 → 83 | 20 → 19 (0) | 39 → 36 (1) | 20 → 20 (0) | 17 → 16 (1) | 55 → 51 (2) | 0 → 0 (0) |
| P36 | 36 → 30 | 65 → 60 | 9 → 9 | 92 → 81 | 0 → 0 (0) | 0 → 0 (0) | 0 → 0 (0) | 17 → 16 (1) | 55 → 51 (2) | 0 → 0 (0) |

- P02. Portata meno servita per pasto: piatto unico, minimo 29 → 28 candidati. Criteri contestati: modelli — Colazione componibile non ammessa.
  Colazione, candidati B2 → regola: ricette 45 → 45, latticino 10 → 10, base amidacea 8 → 8, frutta 33 → 33.
- P08. Portata meno servita per pasto: piatto unico, minimo 9 → 9 candidati. Criteri contestati: modelli — Colazione componibile non ammessa.
  Colazione, candidati B2 → regola: ricette 45 → 45, latticino 10 → 10, base amidacea 8 → 8, frutta 33 → 33.
- P16. Portata meno servita per pasto: piatto unico, minimo 29 → 28 candidati. Criteri contestati: modelli — Colazione componibile non ammessa.
  Colazione, candidati B2 → regola: ricette 38 → 38, latticino 9 → 9, base amidacea 8 → 8, frutta 33 → 33.
- P21. Portata meno servita per pasto: piatto unico, minimo 4 → 4 candidati. Criteri contestati: modelli — Colazione componibile non ammessa.
  Colazione, candidati B2 → regola: ricette 26 → 26, latticino 10 → 10, base amidacea 3 → 3, frutta 33 → 33.
- P26. Portata meno servita per pasto: piatto unico, minimo 0 → 0 candidati. Criteri contestati: modelli — Colazione componibile non ammessa.
  Colazione, candidati B2 → regola: ricette 45 → 45, latticino 10 → 10, base amidacea 8 → 8, frutta 33 → 33.
- P30. Portata meno servita per pasto: piatto unico, minimo 22 → 22 candidati. Criteri contestati: modelli — Colazione componibile non ammessa.
  Colazione, candidati B2 → regola: ricette 45 → 45, latticino 10 → 10, base amidacea 8 → 8, frutta 33 → 33.
- P36. Portata meno servita per pasto: piatto unico, minimo 9 → 9 candidati. Criteri contestati: modelli — Colazione componibile non ammessa.
  Colazione, candidati B2 → regola: ricette 38 → 38, latticino 9 → 9, base amidacea 8 → 8, frutta 33 → 33.

A luglio sette profili hanno perso la promozione e due l’hanno guadagnata. Tutte le nuove bocciature sono dovute a colazioni componibili. Nelle bocciature, il giudice classifica i biscotti secchi del catalogo come uova e lo yogurt o il latte di soia come legumi. In quelle combinazioni non riconosce quindi la base amidacea o il componente latte/yogurt atteso. Nessuna colazione è stata esclusa dalla nuova regola.

## Piatti nuovi

Nei sette profili di luglio, ogni pranzo e cena conserva almeno un candidato per la portata principale. La capacità stimata raggiunge il minimo di ogni gruppo con quota positiva. Il piatto unico può mancare in singole caselle di P26 già in B2, dove resta possibile un altro modello di pasto. Le opzioni di colazione sono identiche tra B2 e la regola.

La diagnosi lascia quindi invariato il catalogo dopo l’etichettatura. Non è stato lanciato un secondo banco con nuove ricette. Resta il calo di cinque promossi a luglio, con tutte le nuove bocciature concentrate sulla colazione componibile.

## Etichette dubbie lasciate su `sempre`

- Agnello con cavolini di Bruxelles e pinoli (`c5000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Agnello con cavolini di Bruxelles e semi di zucca (`c5000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Agnello con patate e cavolfiore (`cd000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Agnello con riso e cavolfiore (`cd000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Aringa con cavolini di Bruxelles e timo (`c2000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Barbabietola e cetriolo in insalata (`95657ff4`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Barbabietola in insalata con aceto di mele (`b620825c`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Barbabietole in insalata (`b3a00001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Borlotti al forno con melanzane e origano (`475aadde`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Borlotti con finocchi e arancia (`0a3bec6f`). Insalata di legumi con finocchi, arance o radicchio; gli ingredienti e il servizio suggeriscono stagioni diverse.
- Borlotti con peperoni arrostiti, aneto e senape (`584e1323`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Bowl di fagioli neri e avocado (`ade19e44`). La descrizione non chiarisce se si serva freddo o se prevalga una preparazione calda.
- Bowl di lupini e verdure (`c1000001`). La descrizione non chiarisce se si serva freddo o se prevalga una preparazione calda.
- Bowl di quinoa e pollo (`4d1312c8`). La descrizione non chiarisce se si serva freddo o se prevalga una preparazione calda.
- Broccoli aglio e peperoncino (`d08437a4`). La ricetta è una frittata, un contorno semplice o un primo ordinario; la verdura da sola non determina chiaramente la stagione del piatto.
- Canguro con patate e cavolfiore (`cd000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Cannellini con finocchi al limone (`3ce62e8f`). Insalata di legumi con finocchi, arance o radicchio; gli ingredienti e il servizio suggeriscono stagioni diverse.
- Cannellini con passata e basilico (`7ad22269`). Preparazione cotta o stufata leggera, senza elementi sufficienti per la classe dei piatti sostanziosi invernali.
- Cannellini con radicchio e cipollotto (`9c337cb4`). Insalata di legumi con finocchi, arance o radicchio; gli ingredienti e il servizio suggeriscono stagioni diverse.
- Capesante con cavolini di Bruxelles e salvia (`c2000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Caponata leggera (`eb83768a`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Cavolo rapa in insalata con limone (`caa301ef`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Ceci e melanzane grigliate con salsa criolla (`5a68e9c6`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Ceci saltati con cavolo riccio e limone (`24766332`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Cipolle stufate (`f3000001`). Preparazione cotta o stufata leggera, senza elementi sufficienti per la classe dei piatti sostanziosi invernali.
- Edamame allo zenzero e lime con cavolo e carote (`e9ea17ac`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Fagioli all'uccelletto (`77eff15b`). Preparazione cotta o stufata leggera, senza elementi sufficienti per la classe dei piatti sostanziosi invernali.
- Fagioli con verdure (`33333333`). Preparazione cotta o stufata leggera, senza elementi sufficienti per la classe dei piatti sostanziosi invernali.
- Fagioli neri e cavolo in padella (`7a97edba`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Fagioli rossi all'aceto di mele con cavolo rosso e mela (`35a43858`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Frittata di cavolfiore (`321c9301`). La ricetta è una frittata, un contorno semplice o un primo ordinario; la verdura da sola non determina chiaramente la stagione del piatto.
- Gaji namul (melanzane coreane al vapore) (`ab000001`). La descrizione di questa preparazione di melanzane non precisa la temperatura di servizio.
- Gamberi con cavolo e erbe fresche (`d2000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Gamberi con peperoni e lime (`f6c7480b`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Gamberi e cavolo al lime (`e0f9c12f`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Gamberi e cavolo cinese (`4107fd0e`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Gamberi e cavolo riccio in padella (`d465f073`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Halibut con cavolini di Bruxelles e macadamia (`c5000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Halibut con cavolini di Bruxelles e semi di zucca (`c5000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Insalata di barbabietole e arancia (`c9000001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di barbabietole e noci macadamia (`b8000001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di barbabietole e rucola (`b3a00001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di carote e arance (`f3000001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di cavolo cappuccio e carote (`233e950e`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di cavolo e carota (`7e3827ff`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di cavolo e mela (coleslaw alternativo) (`f0000001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di cavolo e mele (`c3b6273c`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di crauti e mela (`421311d5`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di farro con kale (`c1000001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di finocchio e arancia (`cbf7d298`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di finocchio, mela e noci (`ae56879c`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di manzo e rucola (`f75dc464`). La descrizione non chiarisce se si serva freddo o se prevalga una preparazione calda.
- Insalata di patate alla greca (`81e0c352`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di patate alla senape (`3d2179de`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di patate tiepida (`315d1b6b`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di quinoa e cavolini di Bruxelles (`c1000001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di scarola e finocchi (`b3a00001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di sedano rapa e mele (`9337a40d`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata di zucca kabocha alla coreana (`ab000001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Insalata mista (`dddddddd`). È un contorno misto ordinario e il nome non individua il pomodoro come ingrediente protagonista.
- Insalata tiepida di borlotti con cipolla rossa (`53a4eb0d`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Kartoffelsalat (insalata di patate tedesca) (`f970a62d`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Lupini al forno con cavolini di Bruxelles e rosmarino (`c0000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Lupini con broccoli, aglio e peperoncino (`ff0f5f1e`). La ricetta è una frittata, un contorno semplice o un primo ordinario; la verdura da sola non determina chiaramente la stagione del piatto.
- Mahi mahi al forno con peperone giallo e rosmarino (`c0000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Mahi mahi e peperoni in padella (`3d435737`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Maiale saltato con cavolo (`0ff0a47d`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Maiale saltato con cavolo e semi di cumino (`4df38ed4`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Mais con peperoni e lime (`b9000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Mais dolce con petto di tacchino e cavolo (`d3000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Manzo e cavolini al forno (`61097b0c`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Manzo e cavolo saltati (`a2837a8d`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Manzo e cavolo verde in padella (`b04d1722`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Manzo e peperoni in padella (`15b8cfbd`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Melanzane a funghetto (`33713408`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Melanzane al forno (`f3000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Melanzane al forno con mozzarella (`19b48973`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Melanzane al forno con timo (`3ecc527b`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Melanzane arrosto con aglio (`8ec3de75`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Melanzane grigliate (`c0000002`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Melanzane ripiene al forno (`6da03221`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Melanzane ripiene di ceci (`63956a81`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Melitzanosalata, crema di melanzane (`f095ec1e`). La descrizione di questa preparazione di melanzane non precisa la temperatura di servizio.
- Merluzzo con peperoni al forno (`bcd2cd76`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Merluzzo con peperoni e chimichurri (`ba000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Merluzzo con peperoni e cipolla (`f1c75d50`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Merluzzo con peperoni e coriandolo (`ba000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Merluzzo con quinoa e cavolfiore (`cd000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Merluzzo e cavolini al forno (`09f95d01`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Merluzzo e peperoni al chimichurri (`b2dddfb5`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Merluzzo e peperoni saltati (`48704317`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Merluzzo e slaw di cavolo (`66ed58c1`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Okonomiyaki (pancake di cavolo giapponese) (`ac000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Parmigiana di melanzane (`40780324`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Pasta con broccoli e peperoncino (`e1111111`). La ricetta è una frittata, un contorno semplice o un primo ordinario; la verdura da sola non determina chiaramente la stagione del piatto.
- Pasta con melanzane e peperoni (`f1000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Pasta con melanzane e pomodoro (`e1111111`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Pasta e ceci (`11111111`). La preparazione calda è cremosa e mantecata; il testo non descrive un servizio brodoso.
- Pasta integrale con melanzane (`b1a00001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Patate al forno con petto di tacchino e cavolo (`d3000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Patate al forno con pollo e cavolo (`d3000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Patate al forno con salmone e cavolo (`d3000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Patate al forno con tacchino macinato e cavolo (`d3000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Peperonata con uova (`53ac22fe`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Peperoni arrostiti all olio (`20628eb9`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Peperoni arrostiti con feta (`38eb17e4`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Peperoni e cipolle (`a3900001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Peperoni e cipolle saltati (`bb000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Peperoni in padella (`ff6d9cd1`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Peperoni saltati (`c0000002`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Petto di anatra con cavolini di Bruxelles e rosmarino (`c2000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Petto di tacchino al forno con cavolo verde e rosmarino (`c0000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Petto di tacchino al forno con peperone giallo e rosmarino (`c0000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Petto di tacchino al forno con peperone rosso e salvia (`c0000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Petto di tacchino con cavolo e erbe fresche (`d2000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Platano con peperoni e coriandolo (`b9000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Platano con peperoni e lime (`b9000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Pollo al forno con peperone rosso e rosmarino (`c0000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Pollo alla griglia con insalata di cavolo (`0c7d0052`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Pollo alla piastra con cavolo riccio (`45d4cde5`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Pollo con peperoni e cipolla (`7cd362f2`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Pollo con peperoni e jalapeno (`ba000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Pollo con quinoa e cavolfiore (`cd000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Pollo e cavolini di Bruxelles (`b0060cc7`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Pollo e cavolo cinese in padella (`5dd6b1af`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Pollo e melanzane in padella (`d64479dd`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Pollo e peperoni al forno (`1f95e5df`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Pollo e peperoni in padella (`74cc6128`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Porri stufati (`a3900001`). Preparazione cotta o stufata leggera, senza elementi sufficienti per la classe dei piatti sostanziosi invernali.
- Potato salad (insalata di patate americana, versione leggera) (`b6000002`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Quaglia con cavolini di Bruxelles e semi di zucca (`c5000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Quinoa rossa con peperoni e chimichurri (`b9000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Ratatouille (stufato di verdure francese) (`b3000002`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Riso con peperoni e jalapeno (`b9000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Rote-Bete-Salat (insalata di barbabietola alla tedesca) (`6cb9274e`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Salmone con cavolfiore (`77777777`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Salmone con riso e cavolfiore (`cd000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Salmone e cavolo cinese al vapore (`78e4b9b1`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Salmone e cavolo verde in padella (`cc23649e`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Salmone e insalata di cavolo (`b29c662b`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Salmone selvaggio con cavolini di Bruxelles e pinoli (`c5000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Salmone selvaggio con cavolini di Bruxelles e semi di zucca (`c5000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Scalogno stufato (`c3000001`). Preparazione cotta o stufata leggera, senza elementi sufficienti per la classe dei piatti sostanziosi invernali.
- Selleriesalat (insalata di sedano alla senape, tedesca) (`98c56cc7`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Sgombro alla plancha con peperoni (`dd462c35`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Soia gialla saltata al lime con peperoni e anacardi (`7e658a9c`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tacchino alla plancha con peperoni (`b8274ea8`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tacchino e cavolo cinese saltati (`808e2b8d`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Tacchino e cavolo riccio in padella (`5d0b300d`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Tacchino e melanzane in padella (`0a141969`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tempeh al lime e peperoni (`6889d0ef`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tempeh alla senape con cavolini di Bruxelles (`99334d9b`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Tempeh con peperoni (`b2a00001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tempeh e cavolo al forno (`717d30ee`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Tempeh e cavolo cinese (`67a1904f`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Tempeh e peperoni in padella (`489642b0`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tofu alle erbe con peperoni e olive (`ef4cf3da`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tofu e cavolini di Bruxelles (`94ae3cc4`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Tofu e cavolo riccio al forno (`7849a140`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Tofu e melanzane in padella (`a619fb6c`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tofu grigliato al chimichurri con peperoni arrostiti (`7325e6c6`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tonkatsu al forno con insalata di cavolo (`ac000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Tonno con peperoni e coriandolo (`ba000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Tortilla di mais con salmone e cavolo (`d3000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Tsukemono di cavolo napa (`ab000001`). L’insalata è tiepida, a base di verdure da clima fresco o con un servizio poco specificato.
- Uova e peperoni alla latina (`522efdf8`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Uova e peperoni in padella (`4d4581d4`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Uova strapazzate con peperoni (`512e9d66`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Vitello magro con cavolini di Bruxelles e rosmarino (`c2000001`). Il cavolo accompagna un altro ingrediente principale o non caratterizza chiaramente un piatto invernale.
- Yuca con peperoni e coriandolo (`b9000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.
- Yuca con peperoni e lime (`b9000001`). Melanzane o peperoni cotti; la ricetta non identifica chiaramente un piatto servito fresco.

## Verifiche

I 24 test esistenti del giudice A-B sono passati. I controlli mirati hanno verificato l’esclusione in luglio, l’ammissibilità a ottobre e due settimane a cavallo di un cambio di mese.
