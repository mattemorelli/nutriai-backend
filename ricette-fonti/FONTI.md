# Fonti delle ricette italiane (Fase 2, catalogo Italia)

Scaricato il 2026-12-06 con `curl` (user-agent generico). Nessuno scraping di siti protetti.
I file scaricati stanno in `grezzi/` (esclusa da git con `.gitignore`); sono dati non fidati: letti solo con `python3 -I` e script in `script/`.
Per rifare tutto: `bash ricette-fonti/script/run.sh` dalla radice del repo.

## Fonti usate

### 1. GRANITA / Italian gastronomic recipes dataset (Zenodo)
- Record richiesto: 7265253 (DOI 10.5281/zenodo.7265253, pubblicato 2022-10-02). Versione piu' recente della stessa serie: **21068569, "GRANITA: Gastronomic Recipes And Nutritional preferences from ITAly", 2026-06-30** (DOI 10.5281/zenodo.21068569, concept DOI 10.5281/zenodo.7135196). Scaricata questa. Scaricato anche per confronto il record 14068000 (zip, 2022): il file `recipes.csv` e' identico byte per byte.
- Licenza (dai metadati Zenodo e da readme): **CC BY 4.0**.
- Autori: Daniele Fossemo, Filippo Mignosi, Luca Raggioli, Matteo Spezialetti (Univ. L'Aquila), Fabio Aurelio D'Asaro (Univ. Verona).
- Attribuzione richiesta (CC BY 4.0): citare gli autori, il titolo e il DOI sopra; indicare che i dati sono stati modificati (ingredienti rinominati in italiano e collegati agli alimenti di Quadrio).
- **Contenuto reale: solo 101 ricette** (non migliaia) prese da GialloZafferano: nome, categoria (primo, secondo, antipasto, piatto unico, torta salata), costo 1-5, difficolta' 1-4, tempo di preparazione in minuti, fino a 18 ingredienti per ricetta (277 nomi inglesi totali con classi), fino a 5 metodi di cottura (bollitura, rosolatura, frittura, marinatura, forno, cottura lenta, vapore, stufato). I pesi sono classi discrete, non grammi.
- Il dataset contiene anche indagini sulle preferenze (survey_answers, survey_of_return): non usate qui.

### 2. Artusi, "La scienza in cucina e l'arte di mangiar bene" (Project Gutenberg #59047)
- Testo UTF-8 da `https://www.gutenberg.org/cache/epub/59047/pg59047.txt`. Pubblico dominio (Artusi, 1891; Gutenberg non richiede attribuzione, ma e' buona norma citare).
- **790 ricette numerate** (titolo + testo), con la sezione dell'Artusi di appartenenza (brodi, minestre in brodo, minestre asciutte, principii, salse, uova, fritti, lesso, tramessi, umidi, rifreddi, erbaggi e legumi, pesce, arrosti, pasticceria, dolci, gelati, ...). Ingredienti ricavati dalla prosa con un lessico (vedi sotto).
- **32 menu** ("Note di pranzi"): 2 per ogni mese (24) piu' 8 per le feste (Befana, Berlingaccio, Quaresima, Pasqua di rose, Statuto, 15 agosto, 8 settembre, Natale), 232 portate, 284 riferimenti a ricette numerate (tutti ritrovati). Due menu sono "pranzo di magro". Il testo dell'Artusi dice "altre dieci solennita'" ma nel testo Gutenberg ce ne sono 8 con titolo proprio. Non estratte le "colazioni alla forchetta" (solo prosa, nessun menu).

### 3. Ricettari di supporto (facoltativi, Project Gutenberg, pubblico dominio)
- **Il piccolo focolare** (Giulia Lazzari-Turco, #65179): 561 ricette di cucina di casa economica.
- **La vera cuciniera genovese** (Emanuele Rossi, #51857): 654 ricette liguri (comprende anche conserve e liquori).
- Stesso metodo dell'Artusi (lessico sulla prosa). Il numero di ricette e' il numero di intestazioni trovate.

### Non usati
- GialloZafferano completo (~6.800 ricette): sito protetto, non scaricato.
- RecipeNLG e altri dataset in inglese (come da nota "Abbinamenti — ricerca e regole").

## File derivati in `dati/` (da committare)
| File | Contenuto |
|---|---|
| `ricette.json` | Tutte le 2106 ricette: fonte, id, numero, titolo, categoria/sezione, ingredienti (nomi canonici italiani); per GRANITA anche costo, difficolta', tempo, metodi di cottura, nomi originali inglesi |
| `foods-quadrio-snapshot.json` | Elenco `id, nome` dei 580 alimenti di Quadrio al 2026-12-06 (solo SELECT) |
| `collegamento-ingredienti.csv` | Tabella di collegamento: ingrediente (nome canonico) -> food_id, metodo (nome / dizionario / non collegato), se e' un sostituto approssimato, classe (principale o escluso e perche'), frequenza totale e per fonte, nomi inglesi GRANITA |
| `copertura-collegamento.json` | Copertura per fonte: % di occorrenze (ricetta, ingrediente) collegate, su tutte e sulle sole principali |
| `controllo-collegamento-round1/2/3.csv` | I 3 campioni controllati a mano (120 occorrenze ciascuno: 60 pesate per frequenza + 60 non pesate), con giudizio e motivo |
| `frequenze-ingredienti.csv` | In quante ricette compare ogni food_id (totale e per fonte), anche per quelli esclusi dalle coppie |
| `coppie-cooccorrenze.csv` | Per ogni coppia di food_id principali: ricette insieme (totale e per fonte), PMI e lift (calcolati sul totale; N = ricette con almeno 2 ingredienti principali collegati, vedi `ricette-per-fonte.json`) |
| `ricette-per-fonte.json` | Numero di ricette per fonte e N usato per PMI/lift |
| `artusi-menu.json` | I 32 menu con portate, testo, numeri di ricetta collegati, titoli e sezioni delle ricette |
| `menu-sequenze-portate.csv` | Quante volte una portata segue direttamente un'altra (minestra in brodo -> fritto -> ... -> dolce -> frutta e formaggio) |
| `menu-coppie-categorie.csv` | Coppie di sezioni di ricetta presenti nello stesso menu |
| `menu-coppie-ingredienti.csv` | Coppie di food_id principali in piatti diversi dello stesso menu (n. menu) |
| `menu-secondo-contorno.csv` | Per ogni menu con portata "erbaggi": ingrediente del secondo (lesso/arrosto/umido/fritto/rifreddo/tramesso) x ingrediente del contorno |

## Metodo di collegamento (script/lessico.py)
1. Testo normalizzato (minuscole, senza accenti, apostrofi tolti).
2. GRANITA: nome inglese -> nome canonico italiano (dizionario scritto a mano, 278 voci) -> food_id.
3. Prosa: lessico di 199 voci (radici e sinonimi, es. "pomidori/pomodori/pelati" -> pomodoro, "ramerino" -> rosmarino, "uva passa/sultanina" -> uvetta, "cignale" -> cinghiale). Ordine: voci specifiche prima delle generiche; il testo trovato viene cancellato (non si conta due volte). Frasi cancellate prima: "vitella di latte" (e' carne, non latte), misure ("quanto una noce", "grosse come nocciole"), "penna d'oca", "fagiano di mare", "pasta frolla/sfoglia", "pan di spagna".
4. "metodo" in tabella: `nome` se il nome canonico coincide col nome in foods, `dizionario` se serve un sinonimo, `non collegato` se Quadrio non ha l'alimento (non forzato: frattaglie, tartufi, canditi, selvaggina da penna, lepre, gnocchi, cotechino/zampone, ostriche, pesce generico, mele cotogne).
5. Sostituti approssimati (colonna `approssimato`): es. pollo -> petto di pollo, manzo -> manzo magro, maiale -> lonza, castrato -> agnello, semolino -> semola, fecola -> amido di mais. Quadrio non ha i tagli generici.

## Esclusioni dalle co-occorrenze (decisione dichiarata)
Escluso: olio, burro e strutto/lardo (grassi da cottura), sale, pepe, aglio, spezie, erbe aromatiche, acqua, brodo, aceto, vino e liquori, lievito/bicarbonato, zucchero e sciroppo (dolcificanti: stanno in ogni dolce e non dicono nulla), vaniglia, gelatina, salse pronte (ketchup, maionese, miso, pesto, soia). La nota "Abbinamenti" escludeva olio, sale, aglio, spezie; ho aggiunto burro, zucchero, aceto, vino e lievito per lo stesso motivo (compaiono ovunque). Restano: uova, farina, latte, pangrattato, limone, cipolla, sedano, carota (sono ingredienti veri; il PMI aiuta a ridimensionarli). Le frequenze singole degli esclusi sono comunque in `frequenze-ingredienti.csv`. Se Matteo vuole un'altra regola basta cambiare la classe in `lessico.py` e rilanciare.

## Controllo del collegamento
- Round 1 (seme 20261206): 14 errori su 120 = 11,7%. Dizionario corretto.
- Round 2 (nuovo campione, seme 20261207): 3 errori su 120 = 2,5%. Corretti anche questi 3.
- Round 3 (nuovo campione, seme 20261208): 4 errori su 120 = 3,3%. Corretti anche questi 4 (dopo di che non e' stato fatto un quarto campione).
- Il giudizio e' a mano, riga per riga, in base al contesto: sbagliato se il testo trovato non e' quell'ingrediente (es. "noccioli", "porrete", "penna d'oca") o se Quadrio ha un alimento piu' preciso e il dizionario ne sceglie uno diverso. Sostituti approssimati accettati sono marcati nel motivo.
- Limite: il controllo misura il collegamento, non quanto bene si estragga la lista ingredienti dalla prosa (un ingrediente solo menzionato nel testo, non usato, viene contato; uno scritto in modo insolito non viene trovato). Controllo informale su 10 ricette dell'Artusi: liste plausibili.

## Problemi aperti
- GRANITA e' piccolo (101 ricette): i pesi per cucina moderna (pasta + pancetta, pomodoro + mozzarella) vengono quasi solo da li'. L'Artusi e' dell'Ottocento (niente mozzarella, poca pasta moderna).
- Le coppie piu' frequenti sono dominate da dolci e preparati di base (uova + farina + latte): servono PMI/lift o esclusione degli ingredienti "di base" per usarle.
- Lessico scritto per l'italiano dell'Ottocento; non copre tutte le parole (es. "baccelli", "ribes", "cedrato").
