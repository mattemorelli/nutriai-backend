BLOCCO 4 — allergie nelle quote, spiegazione degli impossibili, confronto col vecchio

Prima azione: salva questo brief, parola per parola, in generatore-py/brief/blocco-4.md. Branch: generatore-python, dal commit 957be3e.

REGOLE
R1-R4 come nei blocchi precedenti, con UNA eccezione autorizzata limitata alla PARTE 0. Dopo il commit della PARTE 0, banco/criteri.js e banco/soglie.json tornano intoccabili.
Nessun SQL; si lavora sulla fotografia 2F. I 12 file ricette-cook restano fuori dai commit.
Gli errori di comando, percorso o ambiente li risolvi da solo; il tuo codice nuovo lo correggi liberamente; i test del "fatto quando" non si allentano mai.

========================================
PARTE 0 — MINIMI DELLE QUOTE E ALLERGIE (eccezione R1 autorizzata, decisione in chat del 3 novembre 2026)
========================================
Problema: P17 (allergia assoluta alle uova) è impossibile solo perché la quota impone almeno un pasto di uova. P18 (allergia a pesce e crostacei) è costretto a 3-4 pasti di molluschi a settimana per coprire il minimo del pesce.
Regola nuova, al posto di quelle attuali sui minimi azzerati:
- Il MINIMO di un gruppo di quota vale 0 quando una scelta dell'utente riguarda la categoria che dà il nome al gruppo. Vale qualunque scelta: dieta, allergia, intolleranza o non gradito, di qualunque severità. Le categorie sono: carne_rossa, carne_bianca, pesce, uova, legumi, formaggi. Per il gruppo pesce conta la categoria pesce: l'esclusione dei soli crostacei o molluschi non azzera il minimo.
- Il MASSIMO resta quello di oggi. I gruppi esclusi dalla dieta restano a 0 come oggi. Gli ingredienti vietati restano vietati dal criterio scelte_utente.
- Una scelta su un singolo alimento (non su una categoria) non azzera niente.
- Quando un minimo è azzerato per un'allergia o un'intolleranza, la frequenza consigliata di quel gruppo passa ai legumi, come già succede per le diete.
Fonte: "decisione di progetto, 3 novembre 2026".
Poi:
- test sintetici in banco/test, con un caso per allergia, intolleranza, non gradito e alimento singolo;
- RIVALUTA senza rigenerare l'archivio finale del blocco 3 (banco/risultati/2026-11-03-2055) e i due archivi storici. Può cambiare solo il criterio quote; gli altri 16 devono restare identici, altrimenti FERMATI;
- commit "Banco 4: minimi delle quote e allergie", che contiene solo i file del banco e il brief.
Poi aggiorna nel generatore la stessa regola (quote.py, regole.py) e i suoi test.

========================================
PARTE 1 — SPIEGARE PERCHÉ UN PIANO È IMPOSSIBILE
========================================
Quando il risolutore risponde INFEASIBLE, il motivo deve dire quali regole sono in conflitto, in modo che l'app possa spiegarlo all'utente.
- Raggruppa i vincoli in gruppi con nome, ognuno attivato da un'assumption CP-SAT: scelte_utente, solo_italia, porzioni, olio (tetti), olio_minimo, pane, sale, saturi, calorie, proteine_minime, tempo, trasportabili, avanzi_giorni_senza_cucina, ripetizioni, spuntini, modelli, amido_unico, ingrediente_giornaliero, e una quota per gruppo proteico (quota_uova, quota_pesce, ecc., separando minimo e massimo). La struttura di base del pasto (quali portate esistono) non è un gruppo: resta sempre attiva.
- Dopo l'INFEASIBLE usa sufficient_assumptions_for_infeasibility. Poi rendi l'insieme MINIMO: togli un gruppo alla volta e ricontrolla; se senza quel gruppo resta impossibile, quel gruppo esce dall'insieme. Ogni controllo usa lo stesso limite deterministico. Se un controllo finisce UNKNOWN, il gruppo resta nell'insieme e il motivo lo dichiara ("insieme non dimostrato minimo").
- motivo = {codice: "vincoli_in_conflitto", gruppi: [...], minimo_dimostrato: true/false, spiegazione: [una frase in italiano semplice per gruppo]}.
- Le frasi vengono da un modello per gruppo in regole.py e citano il dato del profilo quando serve. Esempio: "Con l'allergia alle uova e la regola di almeno un pasto di uova a settimana non esiste un piano." Niente gergo tecnico nelle frasi.
- Il formato v1 resta valido: motivo è già un oggetto libero con codice. Se pensi che non basti, FERMATI e chiedi.
Prove con profili TEMPORANEI, solo nei test, senza modificare banco/profili.json. Almeno sei casi con cause diverse:
1. P17 con la regola vecchia (minimo uova 1 e allergia alle uova);
2. P31 con i legumi in esclusione assoluta;
3. una cena di 5 minuti;
4. 1200 kcal con proteine minime alte (peso 120 kg);
5. vegetariano + senza glutine + senza lattosio + allergia alla frutta a guscio;
6. pranzo fuori tutti i giorni + cucina solo un giorno a settimana.
Per ognuno che risulta INFEASIBLE: verifica con un test che l'insieme sia davvero minimo, cioè che togliendo un qualunque gruppo dell'insieme esista un piano. Se un caso risulta fattibile, scrivilo nel resoconto e sostituiscilo con un altro caso che sia davvero impossibile.

========================================
PARTE 2 — CONFRONTO COL VECCHIO GENERATORE
========================================
- Esegui entrambi gli adattatori sulla 2F, semi 101, 202, 303, con il banco della PARTE 0: npm run banco -- --adattatore vecchio … e --adattatore python ….
- Crea generatore-py/confronto/ con un file markdown per ognuno di questi casi, seme 101: P04 (onnivoro 2400), P08 (vegetariana 2000), P20 (pescetariano senza glutine 3200), P07 (3500 kcal), P18 (allergia pesce e crostacei).
- Ogni file mette affiancate la settimana del vecchio e quella del Python, giorno per giorno e pasto per pasto. Per ogni piatto: nome, grammi della porzione, minuti. Per ogni giorno: kcal, proteine, olio. Niente JSON: deve leggersi come un menu.
- In confronto/README.md metti la tabella dei 17 criteri (profili con violazioni, vecchio contro Python), i tempi minimo/mediana/massimo di entrambi, il numero di profili promossi e gli impossibili con la loro spiegazione.

========================================
FATTO QUANDO (blocco 4)
========================================
I1. PARTE 0 committata prima di ogni altra modifica al generatore; nelle rivalutazioni cambia solo il criterio quote.
I2. 108 generazioni Python sulla 2F: zero errori; ogni profilo PASSA con tutti e tre i semi oppure è IMPOSSIBILE DICHIARATO; zero FALLISCE.
I3. Ogni INFEASIBLE, sia nel banco sia nei casi di prova, ha motivo "vincoli_in_conflitto" con gruppi, spiegazione in italiano e minimo_dimostrato=true, verificato da test.
I4. Confronto completo: README e i cinque file di settimana.
I5. Restano veri G3-G5: riproducibilità e semi uint32, tempo ≤ 10 s per i piani, indipendenza dal giudice, metadati uguali al banco. Per le risposte impossibili, spiegazione compresa, tempo ≤ 30 s.
I6. Se più di 3 profili su 36 risultano impossibili, FERMATI prima del commit finale e riportami quali, con la loro spiegazione.

========================================
ESECUZIONE E RESOCONTO
========================================
Test (pytest da generatore-py con il suo .venv; node --test per adattatore, banco/test e i test Node del generatore) → commit del codice → le due esecuzioni del banco → commit di risultati, confronto e resoconto.
Resoconto in italiano semplice, in generatore-py/resoconti/blocco-4.md e in chat:
- PARTE 0: regola implementata, esito delle rivalutazioni, cosa cambia per P17 e P18 (quanti pasti di molluschi ha ora P18);
- i sei casi impossibili con insieme minimo e frasi;
- I1-I6: VERO/FALSO con la prova;
- tabella dei 17 criteri vecchio contro Python, tempi, profili promossi;
- file creati o modificati, una riga ciascuno;
- il contenuto di DA-FARE.md;
- ogni scelta o interpretazione.
Scrivi "FINE BLOCCO 4" e FERMATI.