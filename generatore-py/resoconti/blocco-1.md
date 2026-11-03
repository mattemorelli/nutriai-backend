# Blocco 1 — completo

F1–F5 sono tutti veri. Il blocco 1 è chiuso sul branch generatore-python. Il generatore completo resta ai blocchi successivi: il punteggio del banco su tutti i criteri è 0/36 per entrambi gli adattatori.

Codice congelato prima delle due esecuzioni finali: 5d95b27dafaf329142152d20ce6ae5fe686f5e83. Nessuna modifica al codice di generazione dopo le esecuzioni. Questo resoconto e i risultati sono nel commit successivo. Semi 101, 202, 303, 36 profili, 108 generazioni per adattatore.

## Parte A già chiusa: riepilogo delle verifiche salvate

La parte A non è stata ripetuta in questa ripresa. Nessuna query o scrittura nel database nella parte B e nessuna fotografia rifatta. Riferimento: commit a07d5daf4ac9b6d4f5d18d2aaa52e519478eb4d7 su banco-di-prova; banco/backup/catalogo-pre-3A.json e banco/backup/verifica-catalogo-3A.json.

| Riga/campo | Prima | Dopo |
|---|---|---|
| foods.rape_it.name_en | Turnip greens | Turnips |
| foods.rape_it.sinonimi | rape, cima di rapa, broccoletto | rape, rapa |
| foods.rape_it.unita | mazzo | pezzi, come rapa_it |
| Orzo con rape, b1a00001-0000-0000-0000-000000000016, name_en | Barley with turnip greens | Barley with turnips |
| Rape e finocchi, b3a00001-0000-0000-0000-000000000012, name_en | Turnip greens and fennel | Turnips and fennel |
| Rape saltate, b3a00001-0000-0000-0000-000000000003, name_en | Pan-tossed Turnips | invariato |

Prima della scrittura furono verificate le due righe foods e gli unici tre usi di rape_it. Una sola transazione via db.js, con verifica completa e lettura indipendente dopo il commit: un alimento e due nomi inglesi modificati. Otto colonne nutrizionali, ingredienti, passi, nomi italiani, paese, profilo e altri dati invariati. rapa_it e Rape saltate invariati. I trigger hanno portato la versione interna da 42 a 44. Le tre attività richieste sono già in banco/da-fare.md: unificazione dei doppioni, riscrittura dei passi dei tre piatti, aggiunta futura delle vere cime di rapa.

peso_pezzo_g di rape_it resta 300, rapa_it resta 150: nessuna correzione ora.

Fotografia 2F già esistente: banco/catalogo/2026-11-03-2F.json, SHA-256 bf1d4b2af99b808ec9622cbdbac6fecc36047940c6d02ec1a4c0e76080dc4240. Usata identica per entrambe le esecuzioni; 580 alimenti, 2.181 piatti, 8.906 righe ingredienti.

## Prerequisito Python

Eseguita l’installazione approvata di python@3.14 con Homebrew, senza auto-update né pulizia automatica. Installato Python 3.14.10 affiancato. Il collegamento /opt/homebrew/bin/python3 continua a puntare allo stesso Python 3.15.0: non sostituito né rimosso. Homebrew ha aggiornato le dipendenze openssl@4 da 4.0.3 a 4.1.0 e sqlite da 3.54.0 a 3.54.1.

.venv creato con python3.14; requirements.txt installato con successo: ortools==9.15.6755, pytest==9.0.2. Wheel OR-Tools cp314 macOS arm64. README spiega il requisito Python 3.14, perché per il 3.15 presente sul Mac mancava una wheel compatibile. Usato soltanto OR-Tools CP-SAT.

Il marcatore BLOCCA IL BLOCCO 1 è stato rimosso solo dopo l’avvio effettivo di pytest dalla cartella corretta. La voce su peso_pezzo_g è identica, byte per byte.

## File creati o aggiornati nella parte B

- `.gitignore`: Unico file preesistente modificato nella parte B, per escludere .venv e cache, come richiesto dal brief.
- `generatore-py/README.md`: Python 3.14, installazione, comandi, modello e confini dell’adattatore.
- `generatore-py/PIANO.md`: Piano copiato parola per parola, senza alterarne la riga vuota finale.
- `generatore-py/DA-FARE.md`: Attività future e problemi risolti che bloccavano questo blocco; voce peso_pezzo_g invariata.
- `generatore-py/requirements.txt`: OR-Tools 9.15.6755 e pytest 9.0.2 fissati.
- `generatore-py/brief/blocco-1.md`: Brief originale salvato integralmente e mantenuto invariato.
- `generatore-py/quadrio_gen/__init__.py`: Identificazione del pacchetto.
- `generatore-py/quadrio_gen/catalogo.py`: Lettura della fotografia, verifica SHA-256 e dati numerici obbligatori.
- `generatore-py/quadrio_gen/regole.py`: Regole del blocco 1 con fonti e parametri tecnici dichiarati.
- `generatore-py/quadrio_gen/nutrienti.py`: Grammi e nutrienti ricostruiti dagli ingredienti senza arrotondamenti.
- `generatore-py/quadrio_gen/modello.py`: CP-SAT con tutti i candidati degli slot richiesti, calorie esatte e porzioni intere.
- `generatore-py/quadrio_gen/formato.py`: Risposta nel formato v1 e stati del risolutore.
- `generatore-py/quadrio_gen/main.py`: Protocollo JSON, rete bloccata, ambiente minimo e misura del tempo.
- `generatore-py/tests/test_core.py`: Hash corretto/errato, nutrienti mancanti, formula manuale e aritmetica esatta.
- `generatore-py/tests/test_generazione.py`: F3, F5, struttura dei giorni, porzioni, calorie, rete e ambiente.
- `generatore-py/tests/test_esiti.py`: Prova del vero INFEASIBLE senza candidati per gli slot obbligatori.
- `generatore-py/tests/adattatore.test.cjs`: Formato v1, target, nutrienti e ambiente del processo Python attraverso Node.
- `banco/adattatori/python.js`: Calcola i target con datiProfilo, avvia Python e completa i soli metadati dopo la ricerca.
- `banco/risultati/2026-11-03-0120/risultati.json`: 108 piani e valutazioni del vecchio generatore sulla 2F.
- `banco/risultati/2026-11-03-0120/riassunto.md`: Riepilogo leggibile della stessa esecuzione vecchio.
- `banco/risultati/2026-11-03-0123/risultati.json`: 108 piani e valutazioni del generatore Python sulla stessa 2F.
- `banco/risultati/2026-11-03-0123/riassunto.md`: Riepilogo leggibile della stessa esecuzione Python.
- `generatore-py/resoconti/blocco-1.md`: Resoconto completo che sostituisce quello parziale.
- `generatore-py/resoconti/verifiche-blocco-1.json`: Conteggi, tempi, hash, integrità, F1–F5 e calcolo indipendente di P07.
- `generatore-py/resoconti/ripetizione-P07-seme-101.json`: Seconda risposta completa dell’adattatore, confrontabile con il risultato finale escludendo solo tempo_ms.

La parte A, già committata, aveva aggiunto banco/backup/catalogo-pre-3A.json (backup), banco/backup/applica-catalogo-3A.sql (transazione approvata), banco/backup/verifica-catalogo-3A.json (verifica), banco/catalogo/2026-11-03-2F.json (fotografia) e le note in banco/da-fare.md. Non sono stati riscritti.

## F1–F5 e test

| Requisito | Esito | Prova |
|---|---|---|
| F1 | VERO | Tutte le 108 generazioni Python: esito piano, zero errori, formato v1 accettato dal banco. Nessun impossibile e nessun profilo parziale. |
| F2 | VERO | Criterio calorie PASSA in tutte le 108 valutazioni: 0 profili su 36 con violazioni. Ricalcolo indipendente da ricette e foods conferma i limiti giornalieri e settimanali. |
| F3 | VERO | Test P01: due risposte uguali escludendo solo tempo_ms, seme 202 con giorni diversi da 101. Ulteriore ripetizione completa di P07/101 identica al risultato finale escluso solo tempo_ms. Tutti i 36 profili hanno tre piani con giorni diversi fra i tre semi. |
| F4 | VERO | Tempo massimo Python 3,834850958 s, inferiore a 10 s. Misura effettuata da Python attorno alla generazione. |
| F5 | VERO | Test dinamico installa un audit che impedisce l’apertura di soglie.json e criteri.js; verifica che l’audit funzioni e poi genera un piano vero senza alcuna lettura vietata. Nessun riferimento a tali file o banco/ in quadrio_gen. |

pytest eseguito da generatore-py con il suo .venv:

    .venv/bin/python -B -m pytest -p no:cacheprovider -q

Esito: 6 test passati in 16,23 s. Node eseguito dal backend:

    node --test generatore-py/tests/adattatore.test.cjs

Esito: 1 test passato, durata complessiva 4,076 s. Il test Node chiama il vero adattatore su P07, valida il formato con il giudice esistente, verifica il criterio calorie e controlla che l’ambiente passato al figlio contenga soltanto PATH e TZ. Il test Python tenta davvero di creare un socket e ne verifica il blocco, oltre al controllo delle variabili di ambiente.

Nessun test già scritto è stato modificato o indebolito: test_core.py, test_generazione.py e adattatore.test.cjs coincidono con la prima stesura. Aggiunto soltanto test_esiti.py per verificare il vero INFEASIBLE quando mancano candidati obbligatori. Il problema di importazione iniziale era un errore di cartella, risolto senza modificare test o brief.

## Esecuzioni finali e confronto dei 14 criteri rigidi

Eseguiti entrambi i comandi npm run banco con --semi 101,202,303, --catalogo banco/catalogo/2026-11-03-2F.json e rispettivamente --adattatore vecchio e --adattatore python. codice_commit è quello del codice già congelato in entrambi i JSON; fotografia e SHA delle soglie coincidono. L’uscita 1 del comando indica le bocciature dei criteri, non errori di esecuzione.

Vecchio: banco/risultati/2026-11-03-0120. Python: banco/risultati/2026-11-03-0123. Entrambi 108 piani, 0 errori, 0 impossibili dichiarati, 0/36 promossi sul complesso dei criteri.

Un profilo è contato una sola volta per criterio se almeno uno dei tre semi lo viola. Il criterio tempo della tabella misura il tempo di cucina, distinto dal tempo di generazione F4.

| Criterio rigido | Vecchio 2F: profili con violazioni /36 | Python 2F: profili con violazioni /36 |
|---|---:|---:|
| scelte_utente | 0 | 36 |
| calorie | 0 | 0 |
| proteine_minime | 0 | 0 |
| porzioni | 36 | 36 |
| olio | 36 | 36 |
| pane | 33 | 36 |
| sale | 0 | 20 |
| saturi | 0 | 36 |
| tempo | 30 | 36 |
| ripetizioni | 6 | 2 |
| solo_italia | 0 | 36 |
| quote | 36 | 36 |
| spuntini | 20 | 0 |
| modelli | 35 | 36 |

Gli altri 13 criteri sono stati misurati senza filtrarli né ottimizzarli. Diete/allergie e perimetro Italia risultano infatti violati: è il comportamento previsto dal brief di questo blocco. Nessuna bocciatura del giudice è stata contestata o aggirata. Nessun criterio è stato disattivato. I JSON conservano tutte le violazioni con valori, limiti e piatti.

| Generatore | Minimo (s) | Mediana (s) | Massimo (s) |
|---|---:|---:|---:|
| vecchio | 0.220409500 | 0.825982667 | 6.153521125 |
| python | 3.669556417 | 3.750989146 | 3.834850958 |

tempo_ms include lettura e verifica della fotografia, costruzione del modello, sette risoluzioni e costruzione del formato in Python. Esclude importazioni iniziali delle librerie, avvio del processo e valutazione Node. Le cifre mostrate qui sono arrotondate soltanto per lettura; risultati e confronti non lo sono.

## Ricalcolo indipendente e controllo a mano P07

Verificate tutte le 4.555 portate dei 108 piani Python e 16.207 ingredienti: porzioni intere fra 0,5 e 2 volte il peso base, composizione giornaliera prescritta, ingredienti e valori per 100 g presi dalla fotografia. Ricalcolati tutti e cinque i nutrienti, senza usare come fonte i totali del piano: differenza massima dei totali di portata 0.0 nel confronto numerico. Verificati anche i totali giornalieri.

Lo scarto calorico massimo indipendente è 0,179182% sul giorno e 0,037107% sulla media settimanale, entro i limiti invariati ±10% e ±5%.

P07, seme 101, giorno 1, fabbisogno 3.500 kcal. Formula usata per ogni ingrediente dalla ricetta originale:

    grammi serviti = grammi ricetta × porzione del piatto / somma grammi ricetta
    kcal ingrediente = grammi serviti × kcal_100g dell’alimento / 100

Esempio: albicocche secche, ricetta 30 g su peso base 305 g, porzione 545 g. Grammi serviti = 30×545/305 = 3270/61 g. Kcal = (3270/61)×241/100 = 78807/610 = 129,19180327868852. Il conteggio non usa i grammi o le kcal dichiarati nel piano come fonte: li confronta dopo il ricalcolo.

| Pasto / piatto | Ingrediente | g ricetta | Peso base g | Porzione g | g serviti | kcal/100 g | kcal ingrediente |
|---|---|---:|---:|---:|---:|---:|---:|
| colazione / Muesli con latte e albicocche secche | Albicocche secche | 30 | 305 | 545 | 53.606557377049 | 241 | 129.191803278689 |
| colazione / Muesli con latte e albicocche secche | Fiocchi di avena | 60 | 305 | 545 | 107.213114754098 | 389 | 417.059016393443 |
| colazione / Muesli con latte e albicocche secche | Latte parzialmente scremato | 200 | 305 | 545 | 357.377049180328 | 46 | 164.393442622951 |
| colazione / Muesli con latte e albicocche secche | Noci | 15 | 305 | 545 | 26.803278688525 | 654 | 175.293442622951 |
| pranzo / Mahi mahi con kale e hoisin (stile asiatico) | Olio di oliva | 10 | 320 | 571 | 17.843750000000 | 884 | 157.738750000000 |
| pranzo / Mahi mahi con kale e hoisin (stile asiatico) | Cavolo riccio | 150 | 320 | 571 | 267.656250000000 | 49 | 131.151562500000 |
| pranzo / Mahi mahi con kale e hoisin (stile asiatico) | Mahi mahi | 150 | 320 | 571 | 267.656250000000 | 109 | 291.745312500000 |
| pranzo / Mahi mahi con kale e hoisin (stile asiatico) | Salsa hoisin | 10 | 320 | 571 | 17.843750000000 | 220 | 39.256250000000 |
| pranzo / Insalata di mango e avocado | Olio di oliva | 10 | 205 | 366 | 17.853658536585 | 884 | 157.826341463415 |
| pranzo / Insalata di mango e avocado | Avocado | 80 | 205 | 366 | 142.829268292683 | 160 | 228.526829268293 |
| pranzo / Insalata di mango e avocado | Lime | 15 | 205 | 366 | 26.780487804878 | 30 | 8.034146341463 |
| pranzo / Insalata di mango e avocado | Mango | 100 | 205 | 366 | 178.536585365854 | 60 | 107.121951219512 |
| cena / Merluzzo con patate e zucchine | Zucchina | 100 | 410 | 732 | 178.536585365854 | 17 | 30.351219512195 |
| cena / Merluzzo con patate e zucchine | Patate bianche | 150 | 410 | 732 | 267.804878048780 | 69 | 184.785365853659 |
| cena / Merluzzo con patate e zucchine | Olio di oliva | 10 | 410 | 732 | 17.853658536585 | 884 | 157.826341463415 |
| cena / Merluzzo con patate e zucchine | Merluzzo | 150 | 410 | 732 | 267.804878048780 | 82 | 219.600000000000 |
| cena / Puerros a la plancha | Olio di oliva | 14 | 314 | 561 | 25.012738853503 | 884 | 221.112611464968 |
| cena / Puerros a la plancha | Limone | 20 | 314 | 561 | 35.732484076433 | 29 | 10.362420382166 |
| cena / Puerros a la plancha | Porri | 280 | 314 | 561 | 500.254777070064 | 61 | 305.155414012739 |
| spuntino_1 / Mela e nocciole | Mela | 150 | 170 | 304 | 268.235294117647 | 52 | 139.482352941176 |
| spuntino_1 / Mela e nocciole | Nocciole | 20 | 170 | 304 | 35.764705882353 | 628 | 224.602352941176 |

| Pasto | Piatto | Porzione g | kcal ricalcolate |
|---|---|---:|---:|
| colazione | Muesli con latte e albicocche secche | 545 | 885.937704918033 |
| pranzo | Mahi mahi con kale e hoisin (stile asiatico) | 571 | 619.891875000000 |
| pranzo | Insalata di mango e avocado | 366 | 501.509268292683 |
| cena | Merluzzo con patate e zucchine | 732 | 592.562926829268 |
| cena | Puerros a la plancha | 561 | 536.630445859873 |
| spuntino_1 | Mela e nocciole | 304 | 364.084705882353 |

Somma esatta in frazioni: 37387535344851 / 10680270400 kcal. Totale ricalcolato: **3500,6169267822097 kcal**. Totale del piano/banco: **3500,6169267822097 kcal**. Differenza: **0,0 kcal**. Le frazioni complete per ingrediente sono in verifiche-blocco-1.json. La ripetizione P07 è conservata integralmente e coincide con il piano dell’esecuzione finale, escluso tempo_ms.

## Contenuto di DA-FARE.md

```markdown
# Da fare — generatore Python

- Blocco 2, già previsto dal brief: applicare dieta, allergie, perimetro Italia, tetti e tempi. Il blocco 1 non deve filtrarli né ottimizzarli.
- La parte A ha allineato il solo campo testuale unita (mazzo → pezzi); peso_pezzo_g di rape_it resta 300, diverso da rapa_it=150, e va riesaminato nell’unificazione dei doppioni, senza cambiarlo ora.

## Problemi risolti perché bloccavano questo blocco

- Avvio pytest dal backend: ModuleNotFoundError su quadrio_gen. Risolto eseguendo pytest dalla cartella generatore-py, come da brief; test invariati.
- Ricerca iniziale senza soluzione entro il limite deterministico: completato il suggerimento CP-SAT anche con le variabili aritmetiche, senza fissarle o ridurre i candidati. Budget finale 0,3 per giorno dopo una prova di sviluppo sopra 10 s; F4 invariato.
- macOS aggiungeva __CF_USER_TEXT_ENCODING: ripulito l'ambiente nel processo Python; test su ambiente e rete invariati.
- Catalogo di test privo di slot obbligatori: evitata la scelta casuale da una lista vuota; il modello ora restituisce il vero INFEASIBLE. Aggiunto test_esiti.py, senza modificare gli altri test.
```

## Interpretazioni e scelte tecniche dichiarate

- Il chiarimento dell’utente permette di correggere il codice nuovo fino a F1–F5. Sono stati corretti solo file nuovi del generatore e dell’adattatore; nessuna modifica al giudice. Le soglie nutrizionali sono quelle del brief, annotate in regole.py. I soli parametri tecnici scelti sono budget deterministico 0,3 per giornata, peso casuale 0,001 e rappresentazione in base 1.000.000.
- Tutti i 1.734 piatti negli slot prescritti restano candidati: 276 colazioni, 865 secondi, 402 contorni, 191 spuntini. Nessun filtro su dieta, allergie, Italia/mercato, tetti, salute/voti o tempi. Gli altri slot sono esclusi perché il brief prescrive secondo + contorno. Categorie e ruoli letti dal catalogo sono metadati, non filtri di ricerca.
- Sette risoluzioni con la stessa logica giornaliera. Il prefisso delle kcal limita soltanto l’energia residua necessaria per rispettare la media settimanale richiesta; non aggiunge quote, varietà o regole sulle ripetizioni. Lo stesso seme inizializza i pesi casuali e CP-SAT, con un solo worker. Nessun limite di ricerca basato sull’orologio.
- Il denominatore comune delle densità energetiche supera int64; i vincoli sono rappresentati con cifre intere e riporti. Nessuna kcal viene arrotondata per renderla ammissibile. L’obiettivo usa l’API floating point di CP-SAT, separatamente dai vincoli esatti; una soluzione FEASIBLE non equivale a un ottimo dimostrato e non viene presentata come tale.
- Un suggerimento iniziale sceglie piatti con casualità deterministica e scala le porzioni per avvicinarsi alle kcal. L’unico round è sui grammi della variabile intera, mai sui nutrienti. Completa anche le variabili di riporto. Non fissa alcuna variabile, non riduce i candidati e non viene restituito come piano: serve sempre una risposta FEASIBLE/OPTIMAL del modello completo. In assenza di un nuovo suggerimento, la soluzione precedente può essere riusata soltanto se ancora compatibile; non impone ripetizioni.
- Il limite deterministico è stato calibrato sul codice nuovo dopo una prova di sviluppo sopra 10 s. F4 è rimasto 10 s, senza modificare test o giudice. Nessun risolutore alternativo. INFEASIBLE produce ricerca_esaurita=true, UNKNOWN produce false e il motivo conserva lo status del risolutore; MODEL_INVALID è un errore.
- L’adattatore usa datiProfilo, la stessa funzione pura del vecchio. Dopo il ritorno di Python, le funzioni comuni del banco completano gruppo dell’alimento, gruppo proteico, minuti effettivi/pronto e modello effettivo del pasto. Questo completamento è descrittivo e avviene dopo la ricerca: controlla ma conserva grammi, nutrienti e tempo restituiti da Python. Le configurazioni del giudice non sono inviate a Python. Il solo uso del giudice durante la costruzione è nei test e nelle valutazioni finali richieste.
- Processo avviato con PATH e TZ=Europe/Rome, nessuna credenziale. main.py disattiva socket all’avvio e pulisce nuovamente l’ambiente dopo le importazioni per rimuovere __CF_USER_TEXT_ENCODING introdotta da macOS. Il test non è stato allentato.
- Il controllo del seme ammette interi CP-SAT non negativi a 32 bit. I semi richiesti sono accettati senza trasformazioni.
- Il primo comando pytest dalla cartella backend dava ModuleNotFoundError: quadrio_gen. Ripetuto correttamente da generatore-py; non era una bocciatura del generatore. Le successive prove di sviluppo hanno evidenziato UNKNOWN per suggerimento aritmetico incompleto e l’ambiente aggiunto da macOS; corretti nel nuovo codice. Il caso senza candidati obbligatori è stato corretto nel costruttore e coperto dal nuovo test aggiuntivo.
- git diff --check segnala la riga vuota finale in PIANO.md, conservata per rispettare la copia parola per parola. Il controllo whitespace sugli altri file passa; nessun testo del piano o del brief modificato per eliminare il segnale.
- Le nuove cartelle di risultati sono quelle espressamente richieste dalla sezione ESECUZIONE; oltre a esse l’unica aggiunta in banco nella parte B è adattatori/python.js. .gitignore è aggiornato come espressamente richiesto per .venv. I file ausiliari aggiuntivi sono __init__.py e le prove in resoconti, tutti elencati sopra.

## Integrità e limiti della verifica

Confronto SHA-256 con l’inventario prima della parte B: 427 file tracciati, unico file preesistente modificato .gitignore per l’esclusione richiesta. Nessun JS del backend esistente cambiato; soglie, criteri, profili, formato e tutte le fotografie precedenti sono identici. Brief e PIANO hanno lo stesso SHA-256 iniziale. I 12 ricette-cook non tracciati sono identici e restano fuori da entrambi i commit. .venv e cache sono ignorati. Nessuna chiamata al database nella parte B.

Le prove F3 comprendono il test P01 e la ripetizione indipendente P07; non sono una dimostrazione matematica di riproducibilità su qualunque macchina/versione. Le versioni sono fissate e i 36 profili hanno effettivamente piani diversi per i tre semi. F4 vale sui tempi misurati in questa esecuzione sul Mac, non è una garanzia per qualsiasi hardware.

FINE BLOCCO 1
