# Blocco 2 — completo

G1–G6 sono tutti veri. Il blocco 2 è chiuso sul branch generatore-python. Il generatore completo resta ai blocchi successivi: il punteggio generale del banco è ancora 0/36 perché quote e ripetizioni sono soltanto misurate in questo blocco.

## Punto 0 e integrità

Avvio da f541104004c52f9bb77ae8b84c7516a1547d0f48. Brief copiato integralmente in generatore-py/brief/blocco-2.md, SHA-256 a0f550cf55755d8fbb6c66814208ce79ba00fe90b204a7a6f3587578445b42e8, poi invariato. Nessun SQL e nessuna nuova fotografia.

main.py accetta interi uint32 da 0 a 4294967295, conserva il seme originale nel JSON e usa seme % 2147483648 soltanto per CP-SAT. I semi 0, 2147483648 e 4294967295 sono testati con piani effettivi. La cartella non tracciata banco/risultati/2026-11-03-1319 è stata cancellata come richiesto, dopo aver verificato che non contenesse file tracciati. Le esecuzioni originali e i 12 ricette-cook restano identici e fuori dai commit.

Codice congelato PRIMA dell’esecuzione finale: **1535b3131996083099f22f9b26324742335bcb55**. Nessuna modifica a generatore, adattatore, test o classificazione dopo tale esecuzione; risultati e resoconto sono nel commit successivo.

Fotografia 2F: banco/catalogo/2026-11-03-2F.json, SHA-256 bf1d4b2af99b808ec9622cbdbac6fecc36047940c6d02ec1a4c0e76080dc4240. Identica nei confronti vecchio, Python blocco 1 e Python blocco 2. Soglie SHA-256 054d8b68adab4a96cc37995a2730a30be124b5e3a820fc544ca983044b1b39e8. Nessun JS del backend esistente, file del giudice o fotografia modificato; i brief precedenti e PIANO.md invariati.

## File creati o modificati

- `banco/adattatori/python.js`: Passa il JSON Python senza completare metadati; conserva la funzione pura dei target richiesta dal brief.
- `generatore-py/brief/blocco-2.md`: Brief salvato parola per parola, poi invariato.
- `generatore-py/decisioni-blocco-2.md`: Chiarimenti ricevuti su olio, trasportabilità, avanzi e suggerimento.
- `generatore-py/README.md`: Ambiente, modello unico, aritmetica, suggerimento e comandi.
- `generatore-py/DA-FARE.md`: Attività residue e problemi risolti; voce peso_pezzo_g identica.
- `generatore-py/dati/classificazione.json`: Classificazione offline dei 580 alimenti, hash della fotografia e delle fonti.
- `generatore-py/strumenti/esporta-classificazione.js`: Esporta la classificazione dalle funzioni esistenti sulla sola fotografia, senza database.
- `generatore-py/quadrio_gen/catalogo.py`: Legge/verifica fotografia e classificazione; filtra dieta, vincoli assoluti e perimetro Italia/mercato.
- `generatore-py/quadrio_gen/metadati.py`: Calcola gruppo proteico, componente pronto, minuti e modello in Python.
- `generatore-py/quadrio_gen/regole.py`: Soglie congelate con fonti e parametri tecnici separati e dichiarati.
- `generatore-py/quadrio_gen/modello.py`: Un unico CP-SAT settimanale con vincoli giornalieri e settimanali, trasportabilità e dipendenze degli avanzi.
- `generatore-py/quadrio_gen/suggerimento.py`: Punto iniziale deterministico autorizzato, senza cambiare variabili, domini, candidati, vincoli o obiettivo.
- `generatore-py/quadrio_gen/nutrienti.py`: Un fattore per i non oli, olio solo riducibile, porzione e nutrienti reali.
- `generatore-py/quadrio_gen/formato.py`: Uscita v1 con eccezione olio approvata e ricontrollo esatto prima di rispondere.
- `generatore-py/quadrio_gen/main.py`: Semi uint32, profilo completo e misura del tempo Python.
- `generatore-py/tests/test_core.py`: Hash, rifiuto dei nutrienti mancanti, formula originale, formula con olio ridotto e limiti dell’errore di arrotondamento.
- `generatore-py/tests/test_esiti.py`: Vero INFEASIBLE senza candidati obbligatori, con la nuova firma del modello.
- `generatore-py/tests/test_generazione.py`: F3/F5 invariati, semi alti e zero, struttura ora ammessa, porzioni reali e limite 10 s.
- `generatore-py/tests/test_suggerimento.py`: Verifica che il suggerimento non modifichi modello, candidati e domini.
- `generatore-py/tests/adattatore.test.cjs`: Ambiente minimo, JSON passato intatto, formato v1 e tutti i 12 criteri del blocco 2.
- `generatore-py/tests/metadati108.test.cjs`: Confronto indipendente dei metadati Python con ricostruisci/modello del banco su tutti i 108 piani.
- `banco/risultati/2026-11-03-1428/risultati.json`: 108 piani e tutte le valutazioni finali sul codice già committato.
- `banco/risultati/2026-11-03-1428/riassunto.md`: Riepilogo completo generato dal banco invariato.
- `generatore-py/resoconti/blocco-2.md`: Questo resoconto completo, che sostituisce il parziale.
- `generatore-py/resoconti/prove-sviluppo-blocco-2.json`: Conserva le misure precedenti, inclusa la prova da 20 s, e l’esito finale dopo l’autorizzazione.
- `generatore-py/resoconti/verifiche-blocco-2.json`: Verifiche finali, statistiche olio e controlli manuali con frazioni esatte.
- `generatore-py/resoconti/ripetizione-P20-seme101.json`: Secondo JSON completo di P20/101 per il confronto di riproducibilità.

## G1–G6

| Requisito | Esito | Prova |
|---|---|---|
| G1 | VERO | 108 generazioni, tutte esito piano; zero errori, zero impossibili, formato v1 accettato dal giudice invariato. |
| G2 | VERO | Zero violazioni dei 12 criteri richiesti in tutti i 108 piani; verifica indipendente di ogni portata e ingrediente. |
| G3 | VERO | Test F3 P01 invariato; ripetizione indipendente P20/101 identica al risultato finale escluso solo tempo_ms. Tutti i 36 profili hanno tre piani diversi nei giorni, uno per seme. Provati anche 0, 2147483648 e 4294967295. |
| G4 | VERO | Tempo massimo finale 1,417832042 s, entro 10 s; nessuna decomposizione. |
| G5 | VERO | Test dinamico F5 invariato e superato; metadati Python confrontati con quelli del banco su tutti i 108 piani e 7.203 portate. Adattatore restituisce esattamente il JSON ricevuto da Python. |
| G6 | VERO | Nessun profilo impossibile: 0/36, quindi non si attiva la soglia di arresto oltre 6. |

## Test e modifiche ai test

Eseguito da generatore-py con il .venv:

    .venv/bin/python -B -m pytest -p no:cacheprovider -q

Esito finale: **11 passati in 12,91 s**. Dal backend:

    node --test generatore-py/tests/adattatore.test.cjs

Esito: **1 passato**, durata 1,921 s. Dopo il banco completo:

    QUADRIO_RISULTATI=/Users/matte/Progetti/nutriai-backend/banco/risultati/2026-11-03-1428/risultati.json node --test generatore-py/tests/metadati108.test.cjs

Esito: **1 passato**, durata complessiva 0,148 s. Il test confronta gruppi degli ingredienti, categorie, nutrienti per 100 g, gruppo proteico, minuti, pronto, avanzo, ruoli, paese/profilo/generico e modello effettivo del pasto. Non confronta la vecchia quantità proporzionale dell’olio con la nuova quantità adattabile: l’eccezione è stata approvata e i grammi/nutrienti reali sono verificati separatamente.

I corpi di test_f3_riproducibilita_e_formato_reale e test_f5_assenza_letture_giudice_e_rete_bloccata sono identici a quelli del commit f541104, verificati con AST e confronto del testo. Restano il confronto dell’intero JSON escluso solo tempo_ms, la prova con seme diverso, il blocco effettivo del socket e delle letture vietate, e la whitelist dell’ambiente. Nessuna soglia del fatto-quando allentata.

Modifiche puntuali ai test, tutte motivate dal nuovo brief:

- test_core.py: il test dell’aritmetica a cifre è sostituito dal limite dell’errore di arrotondamento, perché il brief richiede di eliminare cifre e riporti. La formula originale conserva 150/30/180 g, 619,2 kcal, 18,6 g proteine e 8,4 g fibra; aggiunta prova con olio ridotto 150/10/180 g, porzione reale 340 g, 442,4 kcal e rifiuto di olio aumentato. Hash testato su copia della fotografia reale, perché la classificazione è legata allo stesso SHA; nutriente mancante sempre rifiutato.
- test_esiti.py: passato il profilo completo alla nuova firma; invariati vero INFEASIBLE e ricerca_esaurita=true.
- test_generazione.py: richiesta col profilo completo; sostituita la struttura fissa secondo+contorno con i tre modelli ora approvati. La porzione reale può essere non intera per la riduzione dell’olio: si controllano positività, somma ingredienti e lo stesso recinto 0,5–2. Aggiunto tempo_ms<=10000. Semi alti e zero aggiunti. F3, F5, soglie caloriche e tolleranze della formula non sono stati allentati.
- adattatore.test.cjs: aggiunto confronto della risposta restituita con il JSON grezzo del figlio, più tutti i 12 criteri del blocco 2; ambiente minimo e formato conservati.
- nuovi test_suggerimento.py e metadati108.test.cjs: il primo prova che il suggerimento non muta il modello; il secondo confronta tutti i metadati sulle 108 generazioni finali.

Durante lo sviluppo il test Node su P07 ha fallito perché il generatore rispondeva UNKNOWN senza suggerimento; corretto il codice del suggerimento, senza modificare quel test. Le prove storiche sono conservate, non cancellate dal resoconto.

## Esecuzione finale e confronto

    npm run banco -- --adattatore python --semi 101,202,303 --catalogo banco/catalogo/2026-11-03-2F.json

Risultati: banco/risultati/2026-11-03-1428. 108 piani, 0 errori, 0 impossibili, 36 profili eseguiti, nessuno parziale. L’uscita 1 del comando segnala le bocciature del banco su quote/ripetizioni, non errori di generazione.

Un profilo conta una volta per criterio se almeno uno dei tre semi lo viola. Il criterio tempo è tempo di cucina, distinto dal tempo di generazione.

| Criterio rigido | Vecchio 2F /36 | Python blocco 1 /36 | Python blocco 2 /36 |
|---|---:|---:|---:|
| scelte_utente | 0 | 36 | 0 |
| calorie | 0 | 0 | 0 |
| proteine_minime | 0 | 0 | 0 |
| porzioni | 36 | 36 | 0 |
| olio | 36 | 36 | 0 |
| pane | 33 | 36 | 0 |
| sale | 0 | 20 | 0 |
| saturi | 0 | 36 | 0 |
| tempo | 30 | 36 | 0 |
| ripetizioni | 6 | 2 | 36 |
| solo_italia | 0 | 36 | 0 |
| quote | 36 | 36 | 36 |
| spuntini | 20 | 0 | 0 |
| modelli | 35 | 36 | 0 |

Il punteggio totale resta **0/36**: ripetizioni e quote violano il banco per tutti i profili. Sono i soli criteri rigidi non richiesti da G2, non filtrati né ottimizzati in questo blocco. Nessuna correzione effettuata per migliorarli. Fibra, obiettivo proteico e non graditi restano misure del banco.

Impossibili: **nessuno**, per nessun profilo/seme. Nessun UNKNOWN è stato trasformato in INFEASIBLE; la risposta con piano richiede sempre FEASIBLE o OPTIMAL dell’intero modello.

| Tempi Python blocco 2 | Secondi |
|---|---:|
| minimo | 0.756753500 |
| mediana | 1.143918604 |
| massimo | 1.417832042 |

tempo_ms è misurato da Python e comprende lettura/hash, costruzione, suggerimento, unica risoluzione settimanale, formato e ricontrollo esatto. Esclude import delle librerie e avvio processo, e la valutazione Node. Nessuna misura nutrizionale è arrotondata prima dei controlli; le tabelle seguenti sono arrotondate soltanto per lettura.

## Olio adattabile

Su 2661 portate con olio nella ricetta, **2080 portate** hanno olio ridotto. Riduzione media sulle sole portate ridotte: **10.769042788 g**; massima: **25.970000000 g**. Ogni occorrenza profilo/seme/giorno/pasto è contata separatamente; più oli nella stessa portata sono sommati. La riduzione è rispetto ai grammi originali moltiplicati per il medesimo fattore usato per tutti gli altri ingredienti. Il massimo può superare 15 g perché misura olio eliminato, non olio servito. Ogni portata e pasto servito rispetta il proprio tetto.

## Verifica indipendente e controlli manuali

Ricalcolate dalla fotografia **7.203 portate e 17.536 ingredienti**, con un fattore unico per ogni piatto e oli reali. Controllati porzioni/tetti, nutrienti per 100 g, totali, calorie/proteine/sale/saturi giornalieri e settimanali, olio/pane, modelli, tempi, spuntini e massimo completi. Differenza numerica massima dei nutrienti rispetto al calcolo in frazioni: 1,1368683772161603×10⁻¹³. Nessuna sforatura nascosta da questa precisione numerica.

Verificati anche 43 usi di avanzi non pronti di P29: stesso dish_id preparato in un giorno di cucina precedente, non oltre 2 giorni prima, con minuti originali. Verificate 93 portate nei pranzi feriali di P28/P35: trasportabile=true, pranzo incluso nel fabbisogno. Il test G5 controlla i metadati contro la fonte esistente, non soltanto contro il generatore stesso.

### P20, seme 101, giorno 1

Nessun ingrediente con categorie carne_rossa, maiale, carne_bianca o glutine, verificato sui riferimenti della fotografia; le scelte passano anche il giudice. Pranzo e cena comprendono pane senza glutine.

| Pasto | Piatti | Olio g | Minuti / limite |
|---|---|---:|---:|
| colazione | Crema di riso con frutta | 0.000 | 8 / 15 |
| pranzo | Polenta, Sardine e finocchi in padella, Pane senza glutine, Broccoli e mandorle | 0.772 | 37 / 40 |
| cena | Pane senza glutine, Risotto ai frutti di mare | 15.000 | 30 / 40 |
| spuntino_1 | Banana e noci | 0.000 | 0 / 10 |
| spuntino_2 | Banana e mandorle | 0.000 | 0 / 10 |

Olio giornaliero **15.772 g / 37**; pane **114.840 g / 150**; sale **4.508025100 g / 6**. Il limite medio di sale della settimana è verificato separatamente a 5 g/die.

Formula: non oli = grammi ricetta × fattore unico; olio = grammi reali scelti entro il massimo proporzionale. Kcal = somma(grammi reali × kcal_100g / 100). Le frazioni complete sono in verifiche-blocco-2.json.

| Pasto / piatto | Alimento | Gruppo | g ricetta | Fattore | g reali | Tetto g | kcal/100 g | kcal ricalcolate |
|---|---|---|---:|---|---:|---:|---:|---:|
| colazione / Crema di riso con frutta | Banana | frutta_fresca | 100 | 707/500 | 141.400000000 | 225 | 89 | 125.846000000 |
| colazione / Crema di riso con frutta | Crema di riso, in polvere | cereali_colazione | 30 | 707/500 | 42.420000000 | 45 | 378 | 160.347600000 |
| colazione / Crema di riso con frutta | Latte di mandorla | latte | 150 | 707/500 | 212.100000000 | 250 | 24 | 50.904000000 |
| pranzo / Polenta | Polenta cotta | polenta | 200 | 1871/1000 | 374.200000000 | 582 | 85 | 318.070000000 |
| pranzo / Sardine e finocchi in padella | Aglio | null | 5 | 1073/1000 | 5.365000000 | nessun tetto | 149 | 7.993850000 |
| pranzo / Sardine e finocchi in padella | Olio di oliva | olio | 12 | 1073/1000 | 0.000000000 | 15 | 884 | 0.000000000 |
| pranzo / Sardine e finocchi in padella | Finocchi | verdura | 200 | 1073/1000 | 214.600000000 | 300 | 31 | 66.526000000 |
| pranzo / Sardine e finocchi in padella | Limone | null | 20 | 1073/1000 | 21.460000000 | nessun tetto | 29 | 6.223400000 |
| pranzo / Sardine e finocchi in padella | Sardine | pesce_fresco | 160 | 1073/1000 | 171.680000000 | 180 | 208 | 357.094400000 |
| pranzo / Pane senza glutine | Pane senza glutine | pane | 60 | 957/1000 | 57.420000000 | 60 | 260 | 149.292000000 |
| pranzo / Broccoli e mandorle | Broccoli | verdura | 150 | 1873/1000 | 280.950000000 | 300 | 34 | 95.523000000 |
| pranzo / Broccoli e mandorle | Olio di oliva | olio | 10 | 1873/1000 | 0.772000000 | 15 | 884 | 6.824480000 |
| pranzo / Broccoli e mandorle | Mandorle | frutta_secca | 15 | 1873/1000 | 28.095000000 | 30 | 579 | 162.670050000 |
| cena / Pane senza glutine | Pane senza glutine | pane | 60 | 957/1000 | 57.420000000 | 60 | 260 | 149.292000000 |
| cena / Risotto ai frutti di mare | Riso bianco | pasta_riso | 80 | 651/500 | 104.160000000 | 110 | 365 | 380.184000000 |
| cena / Risotto ai frutti di mare | Cipolle | verdura | 50 | 651/500 | 65.100000000 | 300 | 40 | 26.040000000 |
| cena / Risotto ai frutti di mare | Olio di oliva | olio | 15 | 651/500 | 15.000000000 | 15 | 884 | 132.600000000 |
| cena / Risotto ai frutti di mare | Cozze | crostacei_molluschi | 100 | 651/500 | 130.200000000 | 180 | 86 | 111.972000000 |
| cena / Risotto ai frutti di mare | Vongole | crostacei_molluschi | 100 | 651/500 | 130.200000000 | 180 | 74 | 96.348000000 |
| spuntino_1 / Banana e noci | Banana | frutta_fresca | 120 | 1757/1000 | 210.840000000 | 225 | 89 | 187.647600000 |
| spuntino_1 / Banana e noci | Noci | frutta_secca | 15 | 1757/1000 | 26.355000000 | 30 | 654 | 172.361700000 |
| spuntino_2 / Banana e mandorle | Banana | frutta_fresca | 120 | 1757/1000 | 210.840000000 | 225 | 89 | 187.647600000 |
| spuntino_2 / Banana e mandorle | Mandorle | frutta_secca | 15 | 1757/1000 | 26.355000000 | 30 | 579 | 152.595450000 |

Somma in frazioni: **310400313/100000 kcal**. Totale ricalcolato **3104.003130000000 kcal**; piano/banco **3104.003130000000 kcal**. Differenza 4.547473508864641e-13 kcal.

### P07, seme 101, giorno 1

Tutti gli ingredienti classificati sono sotto il tetto del proprio gruppo. I gruppi null restano senza un massimo inventato, come nel banco.

| Pasto | Piatti | Olio g | Minuti / limite |
|---|---|---:|---:|
| colazione | Macedonia con yogurt di soia | 0.000 | 0 / 15 |
| pranzo | Pane comune, Pasta con fave e pecorino, Insalata di carote e arance | 15.000 | 40 / 40 |
| cena | Couscous integrale, Pane carasau, Tacchino ai funghi | 1.579 | 30 / 40 |
| spuntino_1 | Yogurt con banana e mandorle | 0.000 | 0 / 10 |
| spuntino_2 | Banana e noci | 0.000 | 0 / 10 |

Olio giornaliero **16.579 g / 37**; pane **120.000 g / 150**; sale **3.831949350 g / 6**. Il limite medio di sale della settimana è verificato separatamente a 5 g/die.

Formula: non oli = grammi ricetta × fattore unico; olio = grammi reali scelti entro il massimo proporzionale. Kcal = somma(grammi reali × kcal_100g / 100). Le frazioni complete sono in verifiche-blocco-2.json.

| Pasto / piatto | Alimento | Gruppo | g ricetta | Fattore | g reali | Tetto g | kcal/100 g | kcal ricalcolate |
|---|---|---|---:|---|---:|---:|---:|---:|
| colazione / Macedonia con yogurt di soia | Banana | frutta_fresca | 80 | 47/25 | 150.400000000 | 225 | 89 | 133.856000000 |
| colazione / Macedonia con yogurt di soia | Kiwi | frutta_fresca | 80 | 47/25 | 150.400000000 | 225 | 61 | 91.744000000 |
| colazione / Macedonia con yogurt di soia | Mela | frutta_fresca | 80 | 47/25 | 150.400000000 | 225 | 52 | 78.208000000 |
| colazione / Macedonia con yogurt di soia | Uva | frutta_fresca | 60 | 47/25 | 112.800000000 | 225 | 69 | 77.832000000 |
| colazione / Macedonia con yogurt di soia | Yogurt di soia | yogurt | 100 | 47/25 | 188.000000000 | 188 | 51 | 95.880000000 |
| pranzo / Pane comune | Pane | pane | 50 | 6/5 | 60.000000000 | 60 | 265 | 159.000000000 |
| pranzo / Pasta con fave e pecorino | Pasta secca | pasta_riso | 100 | 11/10 | 110.000000000 | 110 | 371 | 408.100000000 |
| pranzo / Pasta con fave e pecorino | Olio di oliva | olio | 15 | 11/10 | 15.000000000 | 15 | 884 | 132.600000000 |
| pranzo / Pasta con fave e pecorino | Fave secche | legumi | 80 | 11/10 | 88.000000000 | 200 | 341 | 300.080000000 |
| pranzo / Pasta con fave e pecorino | Pecorino | formaggio_grasso | 30 | 11/10 | 33.000000000 | 50 | 380 | 125.400000000 |
| pranzo / Insalata di carote e arance | Carota | verdura | 150 | 2 | 300.000000000 | 300 | 41 | 123.000000000 |
| pranzo / Insalata di carote e arance | Olio di oliva | olio | 10 | 2 | 0.000000000 | 15 | 884 | 0.000000000 |
| pranzo / Insalata di carote e arance | Arancia | frutta_fresca | 100 | 2 | 200.000000000 | 225 | 47 | 94.000000000 |
| cena / Couscous integrale | Couscous integrale | pasta_riso | 70 | 357/250 | 99.960000000 | 100 | 376 | 375.849600000 |
| cena / Pane carasau | Pane carasau | pane | 30 | 2 | 60.000000000 | 60 | 383 | 229.800000000 |
| cena / Tacchino ai funghi | Funghi cremini | verdura | 200 | 937/1000 | 187.400000000 | 300 | 22 | 41.228000000 |
| cena / Tacchino ai funghi | Aglio | null | 5 | 937/1000 | 4.685000000 | nessun tetto | 149 | 6.980650000 |
| cena / Tacchino ai funghi | Petto di tacchino senza pelle | carne_bianca | 160 | 937/1000 | 149.920000000 | 150 | 114 | 170.908800000 |
| cena / Tacchino ai funghi | Olio di oliva | olio | 12 | 937/1000 | 1.579000000 | 15 | 884 | 13.958360000 |
| spuntino_1 / Yogurt con banana e mandorle | Yogurt bianco | yogurt | 125 | 188/125 | 188.000000000 | 188 | 61 | 114.680000000 |
| spuntino_1 / Yogurt con banana e mandorle | Banana | frutta_fresca | 80 | 188/125 | 120.320000000 | 225 | 89 | 107.084800000 |
| spuntino_1 / Yogurt con banana e mandorle | Mandorle | frutta_secca | 15 | 188/125 | 22.560000000 | 30 | 579 | 130.622400000 |
| spuntino_2 / Banana e noci | Banana | frutta_fresca | 120 | 15/8 | 225.000000000 | 225 | 89 | 200.250000000 |
| spuntino_2 / Banana e noci | Noci | frutta_secca | 15 | 15/8 | 28.125000000 | 30 | 654 | 183.937500000 |

Somma in frazioni: **339500011/100000 kcal**. Totale ricalcolato **3395.000110000000 kcal**; piano/banco **3395.000110000000 kcal**. Differenza 0 kcal.


## Scelte tecniche, interpretazioni e limiti

- La decisione successiva al brief autorizza l’eccezione olio soltanto per Python. Tutti i non oli conservano un fattore unico esatto; ogni olio può soltanto scendere. porzione_g somma i grammi reali. Non è stato modificato formato-piano.md né alcun altro file del giudice. La nota formato v2 resta in DA-FARE.
- I pranzi fuori P28/P35 sono portati da casa, trasportabili nei feriali, presenti nel piano e nei totali. P29 usa pronti o avanzi nei giorni senza cucina, con dipendenze vere nel modello entro due giorni e nessun tempo inventato. Sono le decisioni ricevute, registrate nel documento dedicato.
- Il modello è sempre un unico CP-SAT settimanale. Non ci sono risoluzioni giornaliere separate, né controlli della media settimanale usati soltanto a posteriori. Medie di calorie, sale e saturi sono vincoli del modello; il ricontrollo esatto è aggiuntivo.
- Classificazione esportata offline dalle fonti congelate: nessun gruppo reinventato o categoria allergenica modificata. In generazione Python legge soltanto fotografia e dati/classificazione.json; i riferimenti a soglie.json o banco nei commenti indicano le fonti, non letture. L’adattatore usa soltanto datiProfilo per i target, come richiesto, e passa il JSON intatto. Il test dimostra la rete bloccata e l’ambiente senza credenziali.
- Precisione tecnica: fattore intero in millesimi, oli in milligrammi, coefficienti nutrizionali arrotondati con scala 100.000.000. Tetti per ingredienti e recinto reale sono imposti con disuguaglianze intere esatte. Margini tecnici: 0,01 kcal, 0,001 g e 0,02 kcal sull’espressione dei saturi. Il massimo errore dei coefficienti è coperto dal test, usando 13 portate/die come maggiorazione, fattore massimo 2000 e olio totale massimo 37000 mg. Questi margini proteggono i limiti congelati, non li allargano. Se il ricalcolo esatto fallisce, si solleva un errore e non si restituisce un piano.
- Il suggerimento deterministico è stato autorizzato dopo l’arresto sulla prova da 20,015 s. Costruisce un punto iniziale ammissibile per la settimana; non modifica lo spazio del modello. La scelta delle quantità nel suggerimento usa energia e condizioni di ammissibilità, non introduce preferenze su quote, ripetizioni o fibra. Per trovare rapidamente un punto interno, sui fabbisogni da 2800 kcal parte vicino al 97% del target; l’obiettivo del modello resta la distanza dal 100% del fabbisogno con piccoli pesi casuali. Questo parametro tecnico è dichiarato, non una soglia del giudice.
- Il suggerimento attuale sceglie principalmente piatto unico/secondo_contorno e fino a due spuntini come punto iniziale. Il modello completo contiene anche il pasto completo, fino a due volte a settimana, e spuntini facoltativi. Nessuna variabile viene fissata al suggerimento: non sono regole aggiuntive del modello. La prova del suggerimento verifica identità completa del modello prima/dopo la sua preparazione.
- Budget tecnico deterministico 0,1 con suggerimento completo e 3 senza; un worker e seme CP-SAT derivato dal seme originale. Non si usa un limite legato all’orologio. Il risultato finale richiede FEASIBLE/OPTIMAL; si dichiara FEASIBLE senza promettere un ottimo dimostrato. Non si presenta l’euristica da sola come risposta del risolutore.
- Le prime prove UNKNOWN e il test Node fallito su P07 sono problemi di costruzione corretti nel nuovo codice. Nessun test indebolito per accettare UNKNOWN. L’errore del dominio OR-Tools era tecnico: l’indice -1 del contenitore non funzionava come in una lista, ora convertito esplicitamente. La classificazione era ignorata dal pattern dati/ già esistente, quindi è stata aggiunta esplicitamente al commit; .gitignore invariato.
- Nessun problema risolto nel catalogo: peso_pezzo_g e i doppioni delle rape restano per il lavoro futuro. I 12 ricette-cook e i dati del catalogo sono invariati. Nessuna scrittura o lettura SQL in questo blocco.

## Contenuto finale di DA-FARE.md

```markdown
# Da fare — generatore Python

- Blocco 3 già previsto: varietà, ripetizioni, quote proteiche, abbinamenti e non graditi preferibili. Non corretti nel blocco 2.
- La parte A ha allineato il solo campo testuale unita (mazzo → pezzi); peso_pezzo_g di rape_it resta 300, diverso da rapa_it=150, e va riesaminato nell’unificazione dei doppioni, senza cambiarlo ora.
- formato v2: documentare l'olio adattabile (decisione del 30 ottobre 2026)
- Minimo 0,5 provvisorio: manca la fonte. Nessuna fonte inventata; sostituire solo dopo approvazione.

## Problemi risolti durante la costruzione

- Blocco 1: avvio pytest dalla cartella corretta, suggerimento CP-SAT completo, ambiente ripulito da __CF_USER_TEXT_ENCODING e vero INFEASIBLE senza candidati obbligatori. Nessun test allentato.
- Blocco 2: chiarimenti ricevuti su olio, pranzi trasportabili e avanzi entro due giorni, registrati in decisioni-blocco-2.md. File del giudice invariati.
- Prestazioni: dopo la prova da 20,015 s, Matteo ha autorizzato un suggerimento deterministico senza fissare variabili o ridurre candidati. Risolto mantenendo un unico modello settimanale; massimo finale 1,417832042 s.
- OR-Tools domain non gestiva l'indice negativo come una lista Python: conversione esplicita in lista nel solo suggerimento, senza modificare il modello.
- generatore-py/dati era ignorata dalla regola dati/ esistente: classificazione.json incluso esplicitamente nel commit, senza cambiare .gitignore.
```

FINE BLOCCO 2
