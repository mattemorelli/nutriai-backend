RIPRESA BLOCCO 3 — quote proteiche dalla fonte CREA 2018 (decisione in chat del 3 novembre 2026)

Prima azione: salva questo testo, parola per parola, in generatore-py/brief/blocco-3-quote.md.

PERCHÉ
L'arresto H6 era corretto. Le quote attuali erano scalate a 7 secondi a settimana, ma il banco le conta su 14 pasti: per vegetariani e pescetariani diventano impossibili. Il CREA prevede circa 15 porzioni proteiche a settimana, quindi le quote si riprendono dalla fonte senza scalarle.
Fonte: CREA, Linee guida per una sana alimentazione 2018, documento integrale, https://www.crea.gov.it/documents/59764/0/LINEE-GUIDA+DEFINITIVO.pdf, tabella "Porzioni standard e frequenze" pp. 130-132, più il testo su legumi ("2-4 porzioni a settimana … nulla vieta un consumo maggiore"), pesce ("almeno 2-3 volte a settimana") e uova ("2-4 uova a settimana"). Scarica il PDF e verifica tu i numeri: se anche uno solo è diverso da quelli qui sotto, FERMATI e chiedi.

Frequenze CREA, porzioni a settimana per 1500 / 2000 / 2500 kcal:
carne rossa 1/1/1; carne bianca 1/2/3; pesce fresco 2/2/3 + pesce conservato 0/1/1; uova 2/3/4 (uova singole); legumi 3/3/3; formaggi 3/3/3.

========================================
PARTE 1b — QUOTE NUOVE NEL BANCO (eccezione R1 autorizzata, solo questa)
========================================
In banco/soglie.json e banco/criteri.js, criterio "quote". Conteggio per pasto come oggi; un pasto conta per il gruppo proteico della sua portata principale, come già calcolato.
Rigido (min-max per settimana, in pasti):
- carne_rossa 0-1
- carne_bianca 1-3
- pesce 2-4 (fresco e conservato insieme)
- uova 1-2 (un pasto con uova = 2 uova, quindi 2-4 uova come il CREA)
- legumi almeno 2, NESSUN massimo
- formaggi 0-3: gruppo nuovo. Conta quando l'ingrediente-ancora del gruppo proteico (metrica F1, grammi di proteina) è un formaggio fresco o stagionato secondo i gruppi formaggio di gruppi-porzioni.js. Latte e yogurt NON contano. Nel resoconto scrivi quanti piatti principali della 2F risultano "formaggi".
Regole:
- un gruppo escluso dalla dieta vale 0, come oggi;
- NUOVA: se un non gradito preferibile copre un intero gruppo (P30 pesce, P31 legumi), il minimo di quel gruppo diventa 0. Il massimo resta. Se il non gradito è un singolo alimento, non cambia niente.
Registrato (non boccia): la frequenza consigliata, presa dalla colonna CREA più vicina alle kcal del profilo (sotto 1750 → 1500; da 1750 a 2250 → 2000; sopra 2250 → 2500), in pasti: carne rossa 1; carne bianca 1/2/3; pesce 2/3/4; uova 1/1,5/2; legumi 3; formaggi 3. Per le diete che escludono carne o pesce, la consigliata dei legumi è 3 più le porzioni consigliate dei gruppi esclusi (sostituzione indicata dal CREA).
Fonte di ogni valore: "CREA 2018, pp. 130-132; decisione di progetto, 3 novembre 2026".
Il controllo che oggi verifica che le quote del banco coincidano con QUOTE di genera.js (criteri.js, verso riga 22) va sostituito con un controllo sulla fonte CREA scritta in soglie.json. Il controllo su TETTO e tutti gli altri restano invariati.

Poi:
- test sintetici in banco/test: legumi senza massimo, formaggi, minimo azzerato per un gruppo non gradito, gruppo escluso dalla dieta;
- RIVALUTA senza rigenerare gli archivi vecchio 2F (2026-11-03-0120) e Python blocco 2 (2026-11-03-1428). Il criterio quote può cambiare; gli altri 16 criteri devono restare IDENTICI agli archivi, altrimenti FERMATI;
- commit "Banco 3b: quote CREA 2018" contenente SOLO i file del banco e il brief salvato. Il lavoro non committato della parte 2 resta fuori da questo commit.
Dopo questo commit banco/criteri.js e banco/soglie.json tornano intoccabili.

========================================
PARTE 2 — RIPRESA DEL GENERATORE
========================================
Riprendi il lavoro non committato della parte 2 dal punto in cui ti sei fermato.
- Aggiorna regole.py e i vincoli delle quote alle regole nuove: legumi senza massimo, formaggi, pesce fresco + conservato, minimo azzerato per i gruppi non graditi interi.
- La preferenza 4 dell'obiettivo usa la frequenza consigliata qui sopra (con la sostituzione per vegetariani e pescetariani).
- Completa tutto il resto del brief blocco-3.md: le altre preferenze nell'ordine dato, il suggerimento, il ricontrollo esatto, i test.
Tutto il resto del brief blocco-3.md resta valido senza modifiche: vincoli, H1-H6, esecuzione, resoconto. In H1 rientrano entrambi i commit del banco (3 e 3b). Nella tabella del resoconto aggiungi la colonna "vecchio 2F" e "Python blocco 2" rivalutati con le quote nuove.
Se più di 6 profili su 36 restano impossibili (H6), FERMATI di nuovo prima del commit finale e riportami quali, con seme e stato.

Alla fine scrivi "FINE BLOCCO 3" e FERMATI.
