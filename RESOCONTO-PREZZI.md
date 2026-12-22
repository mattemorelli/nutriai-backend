# Resoconto prezzi — ramo `quadrio/prezzi` (10/12/2026)

Obiettivo: dare a Quadrio un prezzo **vero** in euro per gli alimenti e misurare
cosa succede al generatore quando c'è un budget. Solo dati e misure: interfaccia
dell'app, `main`, ramo ricette di Codex e catalogo piatti **non toccati**.

## In breve

- **205 alimenti hanno un prezzo vero** (letto su siti di supermercati, con link
  e data). **25 non lo hanno** e sono in lista: nessun prezzo inventato.
- Una **settimana tipo costa circa 64 €** alla media italiana (da 44 a 99 € a
  seconda del profilo). Al discount (Eurospin) la mediana è **56 €**, nella catena
  più cara (Crai) **101 €**.
- Il **budget nel generatore** funziona solo come **limite rigido**. Una versione
  "morbida" (costo come preferenza) non cambiava nulla: misurato e scartato.
- Con un budget stretto il generatore a volte **usa una concessione** sulle
  regole per starci dentro. Questo va deciso da te (vedi Decisioni, punto 4).
- **Da verificare prima di andare in app:** se i numeri Altroconsumo si possono
  usare in un'app a pagamento.

## Fase 1 — Cosa c'era già

| Dove | Cosa | Usato? |
|---|---|---|
| `foods.prezzo_kg` | stime fatte dall'IA (`arricchisci-prezzi.js`) | **No**: per tua decisione non sono prezzi veri |
| `rilevazioni_prezzi` (29/09/2026) | rilevazione Quadrio per catena | Sì, solo per gli indici di Iper, Unes e Crai |
| `marche.fascia_indice` | indici Altroconsumo 2026 | Sì, stessi valori dei coefficienti |

## Fase 2 — Tabella `prezzi_alimenti`

- **File:** `prezzi/prezzi_alimenti.json` e `.csv`. Si rifanno con
  `python3 prezzi/costruisci.py`, partendo dai file di ricerca in
  `prezzi/ricerca/`.
- **Database:** migrazione `migrazioni/2026-12-10-prezzi.sql`, **applicata**.
  - Contiene 205 righe e due tabelle nuove; nessuna tabella esistente è stata
    toccata.
  - La protezione delle righe (RLS) è attiva come per `foods`: tutti possono
    leggere `prezzi_alimenti`, mentre `coefficienti_catena` la legge solo il
    server (vedi punto 1 delle Decisioni).
- **Ogni riga** ha prezzo, unità, fonte con link, data, le singole rilevazioni e
  delle note. 48 alimenti sono segnati come **stagionali**: il loro prezzo cambia
  molto durante l'anno.
- **Fonti** (rilevazioni per sito):

  | Sito | Rilevazioni |
  |---|---|
  | Carrefour online | 178 |
  | Coop a casa e UniCoop | 97 |
  | Bennet | 23 |
  | Pam | 23 |
  | Despar | 17 |
  | Iper | 15 |
  | Conad | 8 |
  | Altri siti | alcune per sito: Everli, Aldi, Cortilia, CraiGO, Open Food Facts Prices |

- **Attenzione:** quasi tutto viene da **due catene** (Carrefour e Coop), che sono
  più care della media. Per questo i prezzi sono **riportati alla media
  italiana** con un fattore 0,912: l'indice medio delle catene rilevate è 126,9,
  la media degli 11 indici Altroconsumo è 115,7.
- **10 prezzi sono "stimati"** e segnati così (`prezzo_stimato = true`). Sono
  tutti ricavati da un prezzo **vero**: nessuno viene da una stima dell'IA.

  | Alimento | Prezzo vero di partenza |
  |---|---|
  | Lenticchie rosse cotte | lenticchie secche diviso la resa in cottura |
  | Spelta | farro perlato |
  | Funghi cremini | champignon |
  | Granchio | polpa in scatola |
  | Gelato alla vaniglia | panna e gelato crema |
  | Barbabietole e rape rosse | precotte o bio |
  | Yogurt greco | vasetti piccoli |
  | Albicocche | prezzo senza mese |
  | **Sgombro, 30,68 €/kg** | **filetti** (lo sgombro intero non si trova online). Quasi certamente troppo alto: fa salire i piatti di sgombro in classifica. Serve la resa del filetto o un prezzo al banco del pesce. |

- **Senza prezzo (25)**, con il motivo per ognuno in `prezzi/senza-prezzo.json`:
  - Frutta: ciliegie, ciliegie dolci, anguria, melone cantalupo, fichi freschi,
    papaya, cocco fresco, albicocche secche, scorza di limone.
  - Verdura e funghi: piselli freschi, crescione, cavolo rapa, taccole, asparagi
    verdi, funghi porcini freschi, maggiorana.
  - Carne e pesce: salmone selvaggio, manzo magro, cinghiale, acciughe.
  - Dispensa: friselle, semi di lino, crema di riso, gallette di riso al sesamo,
    proteine del siero.
  - Quasi tutti sono freschi di stagione o prodotti poco comuni. Per molti esiste
    solo il prezzo all'ingrosso o di un'offerta, che non ho usato.

## Fase 3 — Tabella `coefficienti_catena`

Coefficiente = indice Altroconsumo 2026 della catena (classifica "prodotti più
economici") diviso la media degli 11 indici. 1 = media italiana.

| Catena | Coeff. | Catena | Coeff. |
|---|---|---|---|
| Eurospin | 0,865 | Despar | 1,089 |
| Lidl | 0,882 | Conad | 1,101 |
| Aldi | 0,891 | Selex | 1,120 |
| MD | 0,908 | Carrefour | 1,124 |
| Penny | 0,934 | Iper* | 1,163 |
| Coop | 1,042 | Unes* | 1,242 |
| Esselunga | 1,046 | Crai* | 1,566 |

\* Iper, Unes e Crai non sono nella classifica Altroconsumo: i loro indici
vengono dalla rilevazione Quadrio del 29/09/2026. Crai a 1,57 è molto lontana
dalle altre e va ricontrollata.

> [!warning] Da verificare: diritti d'uso dei dati Altroconsumo
> Le classifiche complete sono dietro abbonamento e le tabelle pubbliche sono
> immagini. Non sappiamo se possiamo usare questi indici dentro un'app a
> pagamento. **Alternative:**
> 1. una **rilevazione nostra**, come quella del 29/09 ma su tutte le catene;
> 2. i dati pubblici dell'**Osservatorio prezzi del MIMIT**, che sono open data
>    ma raccolti per città e per prodotto, non per catena;
> 3. chiedere ad Altroconsumo una **licenza**.
>
> Fino ad allora i coefficienti restano solo lato server.

## Fase 4 — Quanto costano piatti e settimane

Banco: 36 profili per 4 mesi (gennaio, aprile, luglio, ottobre), seme 101.

- **Piani:** 139 settimane su 144. Mancano P25 in tutti i mesi e P07 a ottobre,
  gli stessi casi senza piano che c'erano già prima.
- **Copertura:** in media il 97,6% dei grammi ha un prezzo, e mai meno
  dell'89%. I grammi senza prezzo contano zero, quindi i costi sono un po'
  **sottostimati**.
- **Costo di una settimana alla media italiana:** minimo 44,08 €, mediana
  64,45 €, massimo 99,23 €.

**Mediana per catena (€ alla settimana):**

| Catena | € | Catena | € | Catena | € |
|---|---|---|---|---|---|
| Eurospin | 55,75 | Coop | 67,16 | Selex | 72,18 |
| Lidl | 56,84 | Esselunga | 67,41 | Carrefour | 72,44 |
| Aldi | 57,42 | Despar | 70,19 | Iper | 74,96 |
| MD | 58,52 | Conad | 70,96 | Unes | 80,05 |
| Penny | 60,20 | | | Crai | 100,93 |

**Range da mostrare nell'onboarding** (€ alla settimana, per fascia di calorie):

| Calorie al giorno | Settimane | Mediana | Più economica (Eurospin) | Più cara senza Crai | Più cara (Crai) |
|---|---|---|---|---|---|
| sotto 1800 | 8 | 52,76 | 38,13 | 75,49 | 95,18 |
| 1800–2299 | 56 | 56,35 | 40,82 | 94,18 | 118,75 |
| 2300–2799 | 36 | 65,70 | 48,74 | 106,53 | 134,32 |
| 2800 e oltre | 39 | 77,37 | 58,35 | 123,24 | 155,39 |

Proposta per l'app: mostrare la fascia da "più economica" a "mediana per la
catena dell'utente", senza Crai finché il suo indice non è verificato.

- **Profili più cari e perché** (media in € alla settimana):
  - **P34** (3500 kcal, pescetariano): 90,91 €, per verdura, frutta e **pesce fresco**.
  - **P13** (2900 kcal, onnivoro): 86,79 €.
  - **P07** (3500 kcal, onnivoro): 85,84 €, per verdura e pesce fresco.
  - **P20** (3200 kcal, pescetariano): 81,72 €.
  - **P21** (2600 kcal, vegetariano): 78,54 €, per verdura, frutta e legumi. È il
    più caro **a parità di calorie** (4,32 € ogni 1000 kcal al giorno).
  - Il motivo è quasi sempre lo stesso: **molte calorie** e/o **pesce fresco**.
- **Profili più economici:** P01 49,64 €, P29 50,57 €, P31 51,49 €, P02 52,36 €.
- **Piatti più cari** (€ a porzione): baccalà con patate 5,71, tonno fresco e
  pomodorini 5,39, pasta con vongole 5,33, tonno fresco alla siciliana 5,21,
  polpo e patate 5,08. Diversi piatti di sgombro sono in alto per via del prezzo
  dei filetti (vedi sopra).
- **Piatti più economici:** fiocchi d'avena 0,05, fette biscottate 0,08, biscotti
  secchi 0,11, latte 0,12, pane 0,14, orzo perlato 0,14, pasta integrale 0,16.
- **Tutti i dati:** `prezzi/analisi-fase4.json`, che contiene anche la top 20
  completa.

## Fase 5 — Budget nel generatore

### Come funziona

- **Spento di default.** Si accende solo se il profilo contiene
  `budget_settimanale_eur`. Il campo `coefficiente_prezzi` è facoltativo: 1 vale
  media italiana, 0,865 vale Eurospin.
- **È un vincolo rigido.** Ogni gradino del generatore riceve la regola "costo
  della settimana ≤ budget". Tutte le regole di salute e le scelte dell'utente
  restano vincoli rigidi, esattamente come prima.
- **Il piano dice com'è andata.** Riceve il blocco `budget` con costo, esito
  (`nel_budget` o `budget_troppo_basso`) e i grammi senza prezzo.
- **Codice:** `generatore-py/quadrio_gen/budget_ab.py`, più due righe in `ab.py` e
  in `servizio_ab.py`. Ci sono 14 test in `tests/test_budget_ab.py`.

### Cosa ho provato e scartato

1. **Ottimizzare il costo in una fase extra dopo il piano.** Il generatore ha 60
   secondi in tutto per richiesta, e a quel punto restavano circa 3,5 secondi.
   Non bastavano: nessun miglioramento.
2. **Costo come penalità "morbida" nell'obiettivo**, sotto le regole di salute.
   **Nessun effetto**: P01 restava a 54,51 € anche con un peso enorme. La
   ricerca si ferma quasi sempre sulla prima soluzione valida, quindi le
   preferenze piccole non arrivano mai a contare.
3. **Vincolo rigido**: questo funziona. P01 con budget 46 € passa da 54,51 € a
   45,94 €, sempre senza concessioni.

### Misure sul banco

FASE5_RISULTATI

## Decisioni da prendere

1. **Diritti Altroconsumo:** possiamo usarli in un'app a pagamento? Se no, quale
   alternativa: rilevazione nostra, MIMIT o licenza?
2. **Quale classifica usare.** Ho usato "prodotti più economici" perché è la sola
   completa per tutte le catene. La "spesa mista" (marche note) è più vicina
   alla spesa vera, ma è pubblica solo per 4–5 insegne.
3. **Cosa vuol dire "media italiana".** Oggi è la media semplice degli 11 indici.
   Si potrebbe pesare ogni catena per la sua quota di mercato.
4. **Budget stretto e concessioni.** Quando il budget non entra nel gradino 0
   (nessuna concessione), oggi il generatore passa ai gradini con concessioni.
   Questo va contro la regola "salute e scelte prima del budget" se la
   concessione tocca la salute.

   | | Opzione A (consigliata) | Opzione B |
   |---|---|---|
   | Cosa fa | se serve una concessione solo per il budget, tiene il piano senza budget e risponde "budget troppo basso" con il costo del piano | accetta le concessioni |
   | Come si fa | far girare il gradino 0 anche senza budget | nessun lavoro in più |
   | Effetto | più tempo per richiesta | — |

5. **Costo minimo da mostrare.** Quando il budget è troppo basso, oggi il costo
   che mostriamo è solo quello trovato (`minimo_dimostrato: false`). Per avere il
   **minimo vero** serve una ricerca dedicata con più tempo.
6. **Pesce, sgombro e frutta di stagione senza prezzo:** completare con un giro di
   rilevazioni al banco (va fatto da persone, non si trova online).
7. **Risultati che cambiano da una prova all'altra.** Con lo stesso seme, P34 è
   costato 95,87 € in una prova e 73,66 € in un'altra: il generatore non dà sempre
   lo stesso piano. Inoltre il test
   `test_stesso_seme_stesso_piano_in_due_processi[P01-66]` **fallisce anche senza
   le mie modifiche**. Non l'ho toccato: è un problema nuovo, da mettere in lista.

## File

- **`prezzi/`:**
  - ricerca: `ricerca/`
  - costruzione delle tabelle: `costruisci.py`
  - analisi della fase 4: `analisi.py`, `analisi-fase4.json`
  - budget per profilo: `budget_profili.py`, `budget-profili.json`, `profili-*-budget-*.json`
  - confronto della fase 5: `confronto_budget.py`
  - log del banco: `corse/`
- **Database:** `migrazioni/2026-12-10-prezzi.sql`
- **Generatore:**
  - prezzi usati: `generatore-py/dati/prezzi-alimenti.json`
  - budget: `quadrio_gen/budget_ab.py`
  - test: `tests/test_budget_ab.py`
