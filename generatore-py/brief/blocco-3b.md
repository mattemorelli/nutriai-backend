BLOCCO 3b — varietà del menu

Prima azione: salva questo brief, parola per parola, in generatore-py/brief/blocco-3b.md. Branch: generatore-python, dal commit 96a3cbc.

PERCHÉ
Il banco promuove 36/36, ma le settimane lette "da cuoco" sono monotone, perché le ripetizioni sono limitate solo per primi e secondi. Esempi da generatore-py/confronto:
- P07 ha "Broccoli e mandorle" 8 volte in una settimana, anche a pranzo e a cena dello stesso giorno;
- polenta a 5 pranzi su 7 per P20; couscous integrale a 5 pranzi su 7 per P07; pane carasau a quasi tutte le cene;
- "Macedonia con yogurt di soia" 6 colazioni su 7;
- lo stesso spuntino due volte nello stesso giorno;
- calorie sempre al 97% del fabbisogno, perché il suggerimento mira al 97% e l'obiettivo non lo corregge.

REGOLE
R1-R4 come nei blocchi precedenti, con UNA eccezione autorizzata limitata alla PARTE 0. Dopo il commit della PARTE 0, banco/criteri.js e banco/soglie.json tornano intoccabili.
Nessun SQL; fotografia 2F. I 12 file ricette-cook restano fuori dai commit.
Errori di comando, percorso o ambiente li risolvi da solo; il tuo codice nuovo lo correggi liberamente; i test del "fatto quando" non si allentano mai.

========================================
PARTE 0 — CRITERI NEL BANCO (eccezione R1 autorizzata, decisione in chat del 3 novembre 2026)
========================================
Fonte di ogni modifica: "decisione di progetto, 3 novembre 2026".

18. varieta_settimanale (rigido)
- Ogni dish_id compare al massimo 2 volte nella settimana, in qualunque pasto e slot: contorni, amidi a parte, colazioni, spuntini, pane speciale come il carasau.
- Le portate con avanzo=true non si contano: conta la preparazione, non l'avanzo.
- Primi, secondi e piatti unici restano limitati a 1 dal criterio ripetizioni, che non cambia.
- Esclusi solo i piatti di pane semplice: pane comune, pane integrale, pane senza glutine. Ricava dalla 2F i loro dish_id e scrivili in un elenco esplicito in soglie.json. Pane carasau, friselle, gallette e simili NON sono esclusi. Nel resoconto riporta l'elenco con i nomi.

19. varieta_giornaliera (rigido)
- In ogni giorno ogni dish_id compare al massimo una volta, con la stessa esclusione dei piatti di pane semplice.

Calorie (criterio esistente, modifica di un solo valore)
- Media settimanale entro ±3% del fabbisogno invece di ±5%. La tolleranza giornaliera di ±10% resta invariata.

Poi:
- test sintetici in banco/test per 18, 19 e la nuova media calorica, con un caso che passa e uno che viola;
- RIVALUTA senza rigenerare l'archivio Python del blocco 4 (banco/risultati/2026-11-03-2204) e quello del vecchio (2026-11-03-2200). Possono cambiare solo calorie, varieta_settimanale e varieta_giornaliera; gli altri 16 devono restare identici, altrimenti FERMATI. Riporta quanti profili violano i criteri nuovi;
- commit "Banco 3b-varietà: varietà del menu e media calorica", con solo i file del banco e il brief.

========================================
PARTE 1 — IL GENERATORE
========================================
- Aggiungi al modello i vincoli 18, 19 e la nuova media calorica, ricopiati in regole.py con la loro fonte.
- Il suggerimento iniziale deve mirare al 100% del fabbisogno, non più al 97%, e rispettare la nuova varietà.
- Aggiungi i gruppi varieta_settimanale e varieta_giornaliera alla spiegazione degli impossibili (conflitti.py), con le loro frasi in italiano. Ora la media calorica è ±3%: aggiorna anche la frase delle calorie.
- Preferenze e pesi del blocco 3 invariati.

========================================
FATTO QUANDO (blocco 3b)
========================================
J1. PARTE 0 committata prima di ogni modifica al generatore; nelle rivalutazioni cambiano solo calorie, varieta_settimanale e varieta_giornaliera.
J2. 108 generazioni Python sulla 2F: zero errori; ogni profilo PASSA con tutti e tre i semi su tutti i 19 criteri rigidi, oppure è IMPOSSIBILE DICHIARATO con spiegazione minima dimostrata; zero FALLISCE.
J3. Restano veri G3-G5 e I3: riproducibilità e semi uint32, piani entro 10 s, impossibili con spiegazione entro 30 s, indipendenza dal giudice, metadati uguali al banco, i sei casi di prova del blocco 4 ancora impossibili con insieme minimo dimostrato.
J4. Rigenera generatore-py/confronto con lo stesso formato del blocco 4 (P04, P08, P20, P07, P18, seme 101, vecchio affiancato al Python). Aggiungi a confronto/README.md, per tutti i 105+ piani Python:
- il massimo di presenze settimanali di uno stesso piatto, per slot;
- il numero medio di piatti diversi per settimana;
- la media settimanale delle kcal in percentuale del fabbisogno, minima, mediana e massima fra i profili;
- i 10 piatti più frequenti in tutto il banco.
J5. Se più di 3 profili su 36 risultano impossibili, FERMATI prima del commit finale e riportami quali, con la loro spiegazione.

========================================
ESECUZIONE E RESOCONTO
========================================
Test (pytest da generatore-py con il .venv; node --test per adattatore, banco/test e test Node del generatore) → commit del codice → npm run banco -- --adattatore python --semi 101,202,303 --catalogo banco/catalogo/2026-11-03-2F.json → rigenerazione del confronto → commit di risultati, confronto e resoconto.
Resoconto in italiano semplice, in generatore-py/resoconti/blocco-3b.md e in chat:
- PARTE 0: criteri implementati, elenco dei piatti di pane semplice esclusi, esito delle rivalutazioni;
- J1-J5: VERO/FALSO con la prova;
- tabella dei 19 criteri: vecchio, Python blocco 4 rivalutato, Python blocco 3b;
- le misure di varietà e calorie di J4;
- tempi minimo/mediana/massimo;
- file creati o modificati, una riga ciascuno;
- il contenuto di DA-FARE.md;
- ogni scelta o interpretazione.
Scrivi "FINE BLOCCO 3b" e FERMATI.