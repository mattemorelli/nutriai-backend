# Risultati del generatore

| Esito | Significato |
|---|---|
| `piano` | La risposta contiene il piano verificato in `giorni`, con gli eventuali `avvisi`. `motivo` è nullo. |
| `impossibile` | La risposta contiene `motivo` e `giorni` è vuoto. L'app tratta questo esito come `nessun_piano`. |
| `errore_input` | La richiesta contiene dati mancanti o fuori formato. Nel comando Python gli errori di validazione escono su stderr con codice di uscita 1. L'app può rappresentarli come `errore_input`. |

## Motivi di un esito senza piano

- `vincoli_in_conflitto` indica un conflitto dimostrato. I campi `gruppi` e `spiegazione` identificano le regole coinvolte.
- `ricerca_non_conclusa` indica che la risposta non contiene un piano né un conflitto isolato. I campi `status` e `chiusura` distinguono una ricerca interrotta o scaduta da un'impossibilità già dimostrata senza isolare i vincoli.
- `CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI` indica che il limite superiore calorico dimostrato, calcolato anche con gli spuntini, è sotto il minimo. In questo caso il generatore risponde prima della ricerca ordinaria, con HTTP 422 nel servizio locale.
- `VINCOLI_INCOMPATIBILI` con una scelta diversa da `tutti` è una risposta definitiva: sono stati esclusi sia il calendario senza spuntini sia quello con spuntini. `stato_ricerca` vale `impossibilita_dimostrata`.
- `VINCOLI_INCOMPATIBILI` può indicare che il controllo di capacità ha dimostrato l'assenza di un menu compatibile con le scelte. Il messaggio spiega l'incompatibilità in italiano e inglese. In questo caso manca una quantità massima da riportare.

### Calorie non raggiungibili con i pasti scelti

Il motivo ha due testi per l'app, `frase` in italiano e `frase_en` in inglese. `kcal_massime_giorno` è il limite superiore nel giorno con il margine più basso rispetto al suo minimo. `kcal_massime_media_settimana` è il limite superiore medio sui sette giorni, compresi quelli senza pasti scelti. Sono limiti superiori provati. Le regole omesse dal controllo possono ridurre ancora le calorie ottenibili.

Il controllo rapido usa prima il limite aritmetico e poi un modello intero rilassato, con una finestra di quattro secondi complessivi per la verifica e l'eventuale ripetizione con spuntini. Il modello usa le porzioni, le portate, la proteina minima del generatore, le quote settimanali, i tetti del pane e dell'olio, il numero di pasti completi e gli amidi per pasto dei gradini ammessi. Applica la stagionalità obbligatoria dei piatti e le esclusioni del profilo, il calendario e gli attrezzi. Usa il gradino più permissivo per dare una prova valida anche quando sono previste concessioni. Un tempo scaduto o un limite compatibile con l'obiettivo lascia proseguire la ricerca ordinaria.

Il campo `criterio` indica quale confronto ha dimostrato l'impossibilità. `kcal_minime_richieste` si riferisce al giorno indicato da `giorno` quando il criterio è `giorno`, oppure alla media sui sette giorni quando è `media_settimanale`. `modalita_spuntini` vale `true` perché il limite finale include gli spuntini ammessi.

Esempio dei campi principali della risposta

```json
{
  "esito": "impossibile",
  "stato_ricerca": "impossibilita_dimostrata",
  "ricerca_esaurita": true,
  "giorni": [],
  "motivo": {
    "codice": "CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI",
    "status": "IMPOSSIBILE_CAPACITA",
    "chiusura": "impossibile_capacita",
    "criterio": "giorno",
    "giorno": 1,
    "kcal_massime_giorno": 980,
    "kcal_massime_media_settimana": 950,
    "kcal_minime_richieste": 1044,
    "modalita_spuntini": true,
    "frase": "Con i pasti che hai scelto, anche aggiungendo spuntini, non riusciamo a raggiungere le calorie minime.",
    "frase_en": "We cannot reach the minimum calorie target with your selected meals, even with added snacks.",
    "spiegazione": ["Con i pasti che hai scelto, anche aggiungendo spuntini, non riusciamo a raggiungere le calorie minime."]
  }
}
```

## Spuntini aggiunti per i pasti scelti

Il generatore può provare ad aggiungere spuntini quando dimostra che la richiesta è incompatibile con i pasti scelti senza spuntini, anche quando il vincolo decisivo è il budget. Se la prova del calendario senza spuntini arriva dalla ricerca (senza budget), le altre ricerche si fermano e il tempo rimasto va alla variante con spuntini. In questo caso `diagnostica.ordinario_impossibile_dimostrato` vale `true`. Se la variante con spuntini resta aperta, la risposta invita a riprovare. Questa modalità vale per una scelta diversa da `tutti`. Può inserire al massimo 2 spuntini per giorno con pasti scelti. Il massimo sale a 3 da 3200 kcal giornaliere di profilo. Da 3300 kcal servono almeno 2 spuntini per ogni giorno con pasti scelti.

## Avvisi

- `SPUNTINO_AGGIUNTO` compare in `avvisi[].codice` quando il piano parziale contiene almeno uno spuntino. Il messaggio italiano è «Abbiamo aggiunto degli spuntini per raggiungere le calorie previste per i pasti scelti.» Quello inglese, in `frase_en`, è «We added snacks to reach the calorie target for your selected meals.» Le calorie degli spuntini contano verso l'obiettivo dei pasti scelti. Le quote del 20% per la colazione e del 40% per ciascuno dei due pasti principali restano le stesse.
- Quando la prova iniziale riguarda il budget, lo stesso avviso riporta «Abbiamo aggiunto degli spuntini per rispettare il budget dei pasti scelti.» e «We added snacks to stay within the budget for your selected meals.»
- `spuntini_minimi` compare in `avvisi[].campo` per la scelta `tutti` quando il profilo è da almeno 3300 kcal e l'utente aveva chiesto zero o uno spuntino. Il piano porta a due il numero richiesto.
- `TESTO_OTHER_NON_RICONOSCIUTO`, `TESTO_OTHER_ESCLUSIONE_PRUDENTE` e `VINCOLO_SENZA_ALIMENTI` compaiono in `avvisi[].codice` con `frase` e `frase_en`; i campi sono descritti in «Campo Other» e «Vincoli alimentari».
- Gli altri avvisi già presenti riguardano obiettivi nutrizionali e dati degli ingredienti. L'app può visualizzarne il testo.

## Cambiare un pasto

Il comando `PYTHONPATH=generatore-py generatore-py/.venv/bin/python -m quadrio_gen.cambio_pasto`
legge una richiesta JSON e scrive una risposta JSON. La richiesta contiene
`piano_corrente`, `giorno`, `pasto`, `oggi` e, facoltativamente,
`nuovo_stato` (predefinito `fuori`). Il pasto è `colazione`, `pranzo` o
`cena`. Gli stati sono `a_casa`, `da_portare`, `fuori`, `non_richiesto` e `libero`.

Nella richiesta lunedì è 0 e domenica è 6. Dentro il piano i giorni vanno da
1 a 7. Con `oggi: 2` tutto mercoledì è fisso. Con
`oggi: {"giorno": 2, "pasto": "pranzo"}` mercoledì sono fissi la colazione,
lo spuntino 1 e il pranzo. Lo spuntino 2 viene tra pranzo e cena, lo spuntino 3
dopo cena.

Per un cambio futuro servono `profilo`, `kcal`, `fotografia` (percorso locale)
e `fotografia_sha256` usati per generare il piano. La funzione Python
`cambia_pasto` accetta anche il catalogo già caricato come `catalogo`.

L'app deve ripassare `storico_esiti` e `bloccati` aggiornati a ogni cambio. Un piatto con esito `cambiato` nello storico non rientra nei pasti rigenerati (i pasti fissi, già passati, restano intatti).
Se omette lo storico, un piatto già rifiutato può tornare. Dopo due esiti
`non_piaciuto` il piatto è vietato anche qui, salvo dove è bloccato o già
passato. Un piatto con esito `saltato` per altri motivi può restare. `bloccati` indica i piatti da conservare nella posizione
e con le quantità indicate.

| Esito | Significato |
|---|---|
| `piano` | `piano` contiene la settimana e `motivo` è nullo. Per un pasto già trascorso o in corso, `registrato` contiene `giorno` (da 0 a 6), `pasto` e `stato`. La settimana ricevuta resta identica. Per un cambio futuro, `registrato` è nullo. |
| `nessun_piano` | `motivo` contiene `codice`, `frase`, `frase_en`, `giorno`, `pasto`, `stato` e lo stato della ricerca in `status`. `VINCOLI_INCOMPATIBILI` indica un conflitto con le scelte o i blocchi. `ricerca_non_conclusa` indica che la ricerca o il ricontrollo non ha confermato un piano. |
| `errore_input` | `motivo` contiene `codice`, `frase` e `frase_en`. I codici sono `INPUT_NON_VALIDO`, `PASTO_GIA_FUORI`, `PASTO_NON_RICHIESTO` e `PASTO_GIA_LIBERO`. |

`motivo.dettaglio`, quando presente, contiene il messaggio tecnico del
conflitto, del ricontrollo o dell'errore di validazione. Può essere `null`
quando la ricerca termina senza una diagnosi. Per i messaggi all'utente
l'app usa `motivo.frase` o `motivo.frase_en`.

### Esempio JSON di cambio futuro

La richiesta sposta fuori casa la cena di domenica. Gli oggetti
`piano_corrente` e `profilo` sono abbreviati nell'esempio. L'app invia
il piano settimanale e il profilo completi.

```json
{
  "piano_corrente": {"esito": "piano", "seme": 101},
  "giorno": 6,
  "pasto": "cena",
  "nuovo_stato": "fuori",
  "oggi": 5,
  "profilo": {"sesso": "F", "eta": 34, "dieta": "onnivoro"},
  "kcal": 1500,
  "fotografia": "banco/catalogo/2026-12-18-lancio-italia.json",
  "fotografia_sha256": "12ba6f8c86ed3cbcb75154552eecd922e23ee50200ca83345f8d4ef31bcf8783",
  "storico_esiti": [],
  "bloccati": []
}
```

Esempio di risposta quando il solutore dimostra che i vincoli sono
incompatibili con il cambio.

```json
{
  "esito": "nessun_piano",
  "motivo": {
    "codice": "VINCOLI_INCOMPATIBILI",
    "giorno": 6,
    "pasto": "cena",
    "stato": "fuori",
    "frase": "Con questo cambio e le tue scelte non possiamo organizzare i pasti rimanenti.",
    "frase_en": "With this change and your choices, we cannot plan the remaining meals.",
    "status": "INFEASIBLE",
    "dettaglio": "I vincoli dei pasti rimanenti sono incompatibili (INFEASIBLE)."
  },
  "tempo_ms": 1240
}
```

### Modificare una settimana già cambiata

Dopo un cambio o uno sgarro, `prepara_sostituzioni` deve ricevere anche
`calendario_origine`, il calendario con cui la settimana è nata, oltre a
`profilo.calendario` con lo stato attuale. Se la settimana era nata intera, la
fascia calorica per singolo pasto vale solo nei giorni con un pasto tolto. Ogni
giorno resta entro il 10% del suo obiettivo. La media settimanale resta nella
sua fascia oppure, se ne era già fuori, non può allontanarsene. Senza
`calendario_origine` la fascia per pasto vale per tutta la settimana e la
risposta può essere `piano_non_preparabile`.

Uno sgarro impostato dopo un «mangio fuori» conserva i pasti rimasti com'erano.

### Calcio basso dopo che la persona toglie dei pasti

Decisione di Matteo del 25/12/2026. Con `cambia_pasto` verso `fuori` o `non_richiesto` il generatore cerca prima
una settimana che arriva al minimo di calcio dei pasti rimasti. Se non la trova, tiene quella che ne ha di più e
mette in `piano.avvisi` il codice `CALCIO_BASSO_DOPO_CAMBIO`, con `frase`, `frase_en`, `calcio_previsto_mg` e
`calcio_minimo_mg` (totali della settimana). Tutte le altre regole restano rigide. Piani nuovi, sostituzioni,
spostamenti e sgarro (`libero`) devono sempre arrivare al minimo.

`POST /salta` accetta sempre il salto. Se la settimana senza i piatti saltati è sotto il minimo, la risposta
contiene `avviso` con gli stessi campi e il piano salvato lo riporta fra gli avvisi. Il conto è fatto
dall'operazione Python `controlla_calcio` (`piano`, `profilo`, fotografia), che non cambia il piano.
Finché ci sono piatti saltati o c'era già l'avviso, si ricalcola anche dopo un piatto rimesso, `/sposta` e
`/sostituisci/applica`, che lo riportano in `avviso`. Se il controllo non risponde, l'avviso di prima resta.

Una settimana con questo avviso resta modificabile: Node manda `calcio_avvisato: true` a `prepara_sostituzioni`,
che lo accetta solo se `calendario_origine` mostra pasti tolti. Le proposte devono comunque arrivare al minimo.

### Spostare un piatto

`POST /sposta` prova prima lo scambio a grammi fermi. Se nessuno riesce, manda a `prepara_sostituzioni`
`giorni_modificabili: [a, b]` (due giorni diversi da 1 a 7): in quei giorni i piatti restano fissi e le porzioni
cambiano il meno possibile; gli altri giorni e i piatti bloccati restano identici e valgono tutte le regole.
La risposta riporta `porzioni_cambiate`, una voce per piatto cambiato: `item_id`, `giorno`, `pasto`, `nome` e
`ingredienti` con `food_id`, `nome`, `grammi_prima`, `grammi_dopo`. A grammi fermi l'elenco è vuoto. Se nemmeno
così si può, la risposta è 422 `spostamento_non_compatibile` e il piano non cambia. La spesa segue i grammi nuovi.

### Contenuto del piano rigenerato

Per il futuro, `piano.copertura.giorni` riporta il nuovo stato. Un pasto
`fuori`, `non_richiesto` o `libero` non contiene piatti. I giorni già fissi e i pasti
fissi del giorno in corso restano identici. Le calorie dei pasti modificabili
di ciascun giorno devono rientrare nel ±3% delle quote dei pasti ancora da
pianificare (`generatore-py/dati/quote-pasti.json`, per fascia di calorie).
Gli eventuali spuntini modificabili contano verso questa quota. Un pasto grande
già fatto (per esempio una colazione oltre il 23% delle calorie) lascia posto a
un solo spuntino o a nessuno, e lo stesso vale se la persona ne chiede meno di
due: la parte degli spuntini che non ci stanno si divide in proporzione fra i
tre pasti principali, e qui conta solo quella dei pasti ancora da pianificare.
Per esempio a 1.500 kcal, senza spuntini, la cena vale 33/88 e non 33/100. Se nel giorno restano solo spuntini
e i pasti principali sono già fissi, gli spuntini esistenti restano fissi.
Ogni pasto principale modificabile ha una fascia del ±20% della sua quota
se il piano di partenza è parziale oppure il giorno risultante ha una quota
inferiore al 100%. Le calorie del pasto tolto non si spostano sugli altri
pasti o giorni.

`piatti_totali_modificabili` conta i piatti del piano precedente nei pasti
ancora modificabili e coperti. `piatti_invariati` conta quanti di questi
hanno ancora lo stesso identificativo nello stesso pasto, anche quando
cambiano i grammi. Entrambi valgono zero per una semplice registrazione.

`differenza_spesa.tolti` e `differenza_spesa.aggiunti` contengono il saldo
per ingrediente, con righe `{food_id, grammi}` e grammi positivi per una
persona, compresi gli avanzi. Per una semplice registrazione entrambe le
liste sono vuote. `tempo_ms` misura la durata del cambio.

Il banco completo si avvia con `node banco/esegui-cambi.js`. Per una sola
coppia profilo e seme usa `node banco/esegui-cambi.js --profili P01 --semi 101`.
Il riepilogo JSON viene scritto in `banco/risultati/`.

## Sgarro

Per la generazione, assegna `libero` al pasto scelto in
`profilo.calendario.stati`. Le chiavi dei giorni del calendario vanno da
`"1"` (lunedì) a `"7"` (domenica). In uscita, se il piano contiene almeno
un pasto libero, tutte le righe di `copertura.giorni` espongono la lista
`libero`. La lista è vuota nei giorni senza sgarro.

Come per `fuori`, un pasto libero è escluso dai piatti e dall'obiettivo
calorico coperto. Nessuna sua caloria viene recuperata negli altri pasti
o giorni. La rigenerazione segue le fasce del cambio pasto descritte sopra.
Nella generazione diretta, un calendario con almeno un pasto libero è
parziale e segue le stesse fasce di un calendario con pasti fuori. Il totale
di ciascun giorno deve rientrare nel ±10% della somma delle quote dei pasti
richiesti per quel giorno. Il totale della settimana deve rientrare nel ±3%
della somma degli obiettivi giornalieri coperti (`copertura.target_coperto_kcal`).
Ogni pasto principale pianificato deve rientrare nel ±20% della sua quota
ordinaria, anche nei giorni con tutti i pasti richiesti.

### Applicazione

`cambia_pasto` accetta `nuovo_stato: "libero"` per un singolo pasto.
Per applicare più sgarri insieme usa `imposta_sgarro(piano_corrente, giorni,
pasto="cena", oggi=..., ...)` o il comando Python
`python -m quadrio_gen.sgarro` con `PYTHONPATH=generatore-py` e richiesta JSON
su stdin. Il campo `giorni` accetta da 1 a 3 indici distinti da 0 a 6.
`oggi`, i dati originali, i blocchi e lo storico hanno il formato del
cambio pasto.

I pasti trascorsi o in corso vengono registrati come eventi. Tutti i
pasti futuri richiesti vengono applicati con un'unica rigenerazione.
Se la richiesta è valida ma il piano non si può confermare, l'esito è
`nessun_piano` con il motivo del cambio pasto. `motivo.giorno` è il primo
giorno futuro richiesto. Con esito `piano`, `registrati` contiene gli
eventi dei pasti trascorsi o in corso e gli altri campi seguono il
contratto di cambio pasto. Il cambio singolo continua a usare il campo
`registrato`.

| Codice di `errore_input` | Condizione |
|---|---|
| `SGARRO_GIORNI_NON_VALIDI` | Lista vuota, più di tre giorni, un indice ripetuto o un valore fuori formato. |
| `PASTO_NON_RICHIESTO` | Il pasto è escluso dalla scelta del piano. |
| `PASTO_GIA_FUORI` | Lo stesso pasto del giorno è già fuori. Un altro pasto fuori nello stesso giorno è ammesso. |
| `PASTO_GIA_LIBERO` | Lo stesso pasto è già libero nel piano. |
| `INPUT_NON_VALIDO` | Un altro dato della richiesta è mancante o fuori formato. |

Esempio dei campi di una richiesta, con il piano abbreviato. Con
`oggi: 4`, venerdì viene registrato e domenica viene rigenerata.

```json
{
  "piano_corrente": {"esito": "piano", "seme": 101},
  "giorni": [4, 6],
  "pasto": "cena",
  "oggi": 4,
  "profilo": {"sesso": "F", "eta": 34, "dieta": "onnivoro"},
  "kcal": 2000,
  "fotografia": "banco/catalogo/2026-12-18-lancio-italia.json",
  "fotografia_sha256": "12ba6f8c86ed3cbcb75154552eecd922e23ee50200ca83345f8d4ef31bcf8783",
  "bloccati": [],
  "storico_esiti": []
}
```

### Previsione

`previsione_sgarro(piano_corrente, giorni, pasto="cena", kcal=...)` e
`imposta_sgarro` sono funzioni indipendenti. La previsione legge il
calendario corrente, anche per pasti già segnati liberi, e lascia il piano
intatto. La funzione non usa `oggi` e stima anche i pasti già trascorsi.
Valida giorni e pasto come sopra e risponde con `previsione` oppure
`errore_input`.

`sgarri` contiene, per ogni giorno richiesto, il pasto, la quota ordinaria
(`kcal × percentuale / 100`), la stima del pasto libero e il surplus, cioè
la stima meno la quota. Per pranzo e cena, il valore centrale è 1205 kcal
e l'intervallo va da 977 a 1205 kcal, usando le medie dei due studi. La
colazione assume il 20% di kcal di profilo e quindi surplus zero.
`surplus_settimanale_kcal` somma le stime con segno e
`variazione_peso_kg` divide il totale per 7700 kcal/kg. Stime, surplus e
variazione di peso espongono `centrale`, `min` e `max`. Il campo
`da_confermare` segnala le ipotesi da confermare con Matteo e `fonti`
riporta identificativi, riferimenti, URL e valori delle pubblicazioni.

- Urban et al., J Acad Nutr Diet, 2016, 1205 ± 465 kcal per i pasti dei ristoranti non di catena. [PMID 26803805](https://pubmed.ncbi.nlm.nih.gov/26803805/)
- Robinson et al., BMJ, 2018, 977 kcal per i piatti principali nelle catene britanniche. [PMC6290483](https://pmc.ncbi.nlm.nih.gov/articles/PMC6290483/)

Esempio dei campi principali per una cena libera con 2000 kcal giornaliere.

```json
{
  "esito": "previsione",
  "sgarri": [{
    "giorno": 6,
    "pasto": "cena",
    "quota_normale_kcal": 800,
    "stima_kcal": {"centrale": 1205, "min": 977, "max": 1205},
    "surplus_kcal": {"centrale": 405, "min": 177, "max": 405}
  }],
  "surplus_settimanale_kcal": {"centrale": 405, "min": 177, "max": 405},
  "variazione_peso_kg": {"centrale": 0.052597402597402594, "min": 0.022987012987012986, "max": 0.052597402597402594},
  "da_confermare": "Da confermare con Matteo: 1205 kcal come stima centrale di un pasto libero, 7700 kcal/kg per la variazione di peso e la quota ordinaria del 20% per la colazione libera, priva di una fonte specifica."
}
```

## Budget della spesa

`profilo.budget_fascia` accetta `bassa`, `media` o `alta`. Le soglie in
`generatore-py/dati/budget/fasce.json` hanno unità `EUR/1000_kcal`. Il tetto
della persona è la soglia moltiplicata per `copertura.target_coperto_kcal / 1000`.
Le kcal pianificate sono la somma delle quote del target calorico per i pasti a
casa e da portare. Fuori, sgarri e pasti non richiesti riducono la copertura.
Il generatore ricalcola il limite quando cambia il calendario. Le soglie
misurate il 2026-12-20 sono **4,07 €** (bassa, P10), **4,75 €** (media, P50)
e **6,58 €** (alta, P90) per 1.000 kcal pianificate. I percentili sono
arrotondati per eccesso al centesimo. La misura usa il solo seme 101 e la
sola settimana del 2026-12-14, con 33 rapporti completi su 36 profili.
P06, P10 e P26 sono esclusi dalla misura perché le lenticchie rosse cotte
sono prive di prezzo. Le soglie numeriche sono utilizzabili con stato
`da_confermare`. Una soglia nulla produce un errore esplicito.

La richiesta può usare in alternativa `profilo.budget_settimanale_eur`, un
numero maggiore di zero e fino a 10000. L'importo è il tetto settimanale fisso
della persona e vale anche con un calendario parziale. Un campo assente,
`null` o `false` lascia spento il budget quando anche l'altro campo è assente,
nullo o falso. Con il budget spento il piano conserva il formato ordinario.

Il costo somma le quantità servite per una persona, inclusi olio, spuntini
pianificati e porzioni di avanzo consumate. Il listino locale registra
fonti, date e prezzi riportati alla media italiana con fattore 0,9116.
Con il budget attivo, ogni gradino avvia la ricerca ordinaria e verifica
il costo effettivo del primo piano trovato. Il piano può uscire solo con
tutti i prezzi verificati e a un costo entro il tetto. Ogni percorso
confronta il costo esatto calcolato sulle quantità servite con il tetto,
con tolleranza zero. Nel tempo residuo
il generatore può riequilibrare le porzioni del piano, riaprendo i pasti
con ricette prive di prezzo, e cercare altri menu con il tetto nel
modello. Il modello con tetto esclude le ricette prive di prezzo
verificabile, comprese quelle bloccate.

La scala di concessioni, la precedenza dei gradini e i limiti nutrizionali
e delle quote sono quelli ordinari. Ogni piano dichiara `gradino` e
`concessioni`. La ricerca e i ricontrolli condividono il limite di 60 s.

`budget_fascia` è `null` quando la richiesta usa un importo fisso.
`budget_limite_euro_settimana` è il limite effettivo della persona e
`costo_piano_euro_settimana` è il costo del menu servito. Il blocco `budget`
mantiene gli stessi dati e la quota calorica per compatibilità. Per un
cambio futuro o per preparare sostituzioni da un piano esistente, passa il
piano e il profilo con il budget originale. Il generatore verifica il
costo originale e usa il gradino del piano.

Esempio illustrativo per un importo esplicito di 24 € e una copertura del 40%.

```json
{
  "esito": "piano",
  "motivo": null,
  "budget_fascia": null,
  "budget_limite_euro_settimana": 24.0,
  "costo_piano_euro_settimana": 22.54,
  "budget": {
    "fascia": null,
    "quota_calorie": 0.4,
    "limite_eur": 24.0,
    "costo_eur": 22.54
  }
}
```

`BUDGET_TROPPO_BASSO` si riferisce ai menu senza le ricette prive di prezzo.
Richiede una prova che il tetto impedisce un piano nei gradini applicabili
e un piano verificato a costo noto sopra il tetto. La controprova usa il
tempo residuo per cercare un piano senza il tetto, anche minimizzando il
costo. Un candidato verificato entro il tetto può ancora diventare il piano.

`costo_minimo_eur` riporta il costo del piano meno caro trovato. Con
`minimo_dimostrato: false`, il valore è un limite superiore al minimo
effettivo. `frase` e `frase_en` comunicano il costo settimanale con
«Abbiamo trovato un piano da X € a settimana» e «We found a plan that
costs €X per week». Con `minimo_dimostrato: true` il prezzo minimo è
provato tra i gradini applicabili.

Il controllo rapido del costo usa gli stessi prezzi razionali del modello e confronta gli importi in interi esatti, con tolleranza zero. Solo nel rilassamento assegna costo zero agli ingredienti senza quotazione, così il valore ottenuto è sempre un limite inferiore. Se il limite supera il tetto, la ricerca cerca comunque un piano effettivo con costo verificabile, come per la controprova ordinaria. Quando lo trova, `motivo.costo_minimo_necessario_eur` riporta il limite inferiore provato e `motivo.costo_minimo_eur` il prezzo del piano trovato. In questo esito i testi IT e EN mostrano il costo del piano arrotondato per eccesso al centesimo. `minimo_dimostrato` distingue il prezzo ottimo del problema completo dal costo di un testimone. Se la verifica riguarda sia i pasti con spuntini sia quelli senza, l'ottimo di una sola modalità non basta per dichiarare il minimo comune.
Quando anche il modello ordinario risulta impossibile senza tetto e senza
esclusioni di listino, il risultato è quello della ricerca senza budget.
Una ricerca interrotta o priva di una prova sufficiente conserva l'esito
inconcluso e la relativa motivazione. Il server locale risponde con HTTP
422 per `BUDGET_TROPPO_BASSO` dimostrato.

Esempio illustrativo per un tetto di 24 € e un piano verificato a 27,42 €.

```json
{
  "esito": "impossibile",
  "stato_ricerca": "impossibilita_dimostrata",
  "ricerca_esaurita": true,
  "giorni": [],
  "motivo": {
    "codice": "BUDGET_TROPPO_BASSO",
    "status": "INFEASIBLE",
    "chiusura": "impossibilita_dimostrata",
    "limite_eur": 24.0,
    "costo_minimo_eur": 27.42,
    "minimo_dimostrato": true,
    "frase": "Con il budget indicato non riusciamo a preparare una settimana che rispetti le tue esigenze. Abbiamo trovato un piano da 27,42 € a settimana.",
    "frase_en": "We could not plan a week that meets your needs within this budget. We found a plan that costs €27.42 per week."
  }
}
```

## Vincoli alimentari

`profilo.vincoli` è una lista. Ogni voce ha `tipo` (`allergia`, `intolleranza`, `altro`, `non_gradito`), `severita` (`assoluto`, oppure `preferibile` per `non_gradito`) e `categoria` o `alimento` (un id della fotografia). Una voce assoluta toglie dal piano ogni piatto che contiene l'alimento o un alimento della categoria. Il piano non viola mai un vincolo assoluto.

Le categorie accettate sono i 14 allergeni del Regolamento UE 1169/2011, più lattosio, latticini, i gruppi di carne e i legumi. Il codice è quello della fotografia: `glutine`, `crostacei`, `uova`, `pesce`, `arachidi`, `soia`, `proteine_latte`, `frutta_guscio`, `sedano`, `senape`, `sesamo`, `solfiti`, `lupini`, `molluschi`, `lattosio`, `latticini`, `carne_rossa`, `carne_bianca`, `carne_processata`, `maiale`, `legumi`. L'ingresso accetta anche il nome dell'allergene: `latte` e `milk` valgono `proteine_latte` (latte animale e tutto ciò che lo contiene: formaggi, yogurt; i latti vegetali restano ammessi), `frutta a guscio` vale `frutta_guscio`, `anidride solforosa` e `anidride solforosa e solfiti` valgono `solfiti`. Il glutine segue la linea prudente: avena, orzo, farro, spelta, couscous e pangrattato sono esclusi; i prodotti senza glutine restano ammessi.

Una categoria che esiste ma non ha alimenti nella fotografia di lancio (oggi `arachidi`, `lupini`, `carne_processata`) è un vincolo valido che non toglie niente. L'avviso `VINCOLO_SENZA_ALIMENTI` lo dice. Una categoria sconosciuta resta un errore di validazione.

Avviso `VINCOLO_SENZA_ALIMENTI`: compare in `avvisi[]` con `codice`, `categorie` (la lista con il codice), `testo`, `frase` in italiano e `frase_en` in inglese.

```json
{"codice": "VINCOLO_SENZA_ALIMENTI", "categorie": ["arachidi"], "testo": "arachidi",
 "frase": "Nel catalogo non ci sono alimenti con arachidi: per questa scelta non c'è niente da togliere.",
 "frase_en": "The catalogue has no foods with arachidi: there is nothing to remove for this choice."}
```

### Nessun piano per le esclusioni alimentari

Quando la persona ha scelte alimentari assolute (una dieta diversa da `onnivoro` o un vincolo assoluto) e l'impossibilità è dimostrata, `motivo` ha in più `codice_app: "VINCOLI_INCOMPATIBILI"`, `frase` e `frase_en`. Vale per un conflitto minimo che include le scelte (`motivo.codice` resta `vincoli_in_conflitto`) e per il limite di capacità certificato (`motivo.codice` resta `ricerca_non_conclusa`, `chiusura` `impossibile_capacita`). Il servizio locale risponde 422 con `messaggio` uguale a `frase`. Una ricerca finita senza prova non riceve il campo. Il cambio di un pasto usa già `VINCOLI_INCOMPATIBILI` come `motivo.codice`.

```json
{
  "esito": "impossibile",
  "giorni": [],
  "motivo": {
    "codice": "ricerca_non_conclusa",
    "chiusura": "impossibile_capacita",
    "codice_app": "VINCOLI_INCOMPATIBILI",
    "frase": "Con le tue esclusioni alimentari e le altre regole non riusciamo a preparare una settimana di pasti.",
    "frase_en": "With your food exclusions and the other rules we cannot plan a week of meals."
  }
}
```

## Campo Other (`profilo.testo_other`)

`profilo.testo_other` è un testo libero (massimo 200 caratteri) o una lista di al massimo 10 testi, per esempio `"niente funghi, odio il coriandolo"`. Un campo assente, vuoto o fatto di sole parole di cortesia lascia la richiesta identica a prima. Un valore che non è un testo o una lista di testi dà un errore di validazione.

Il generatore trasforma il testo in esclusioni assolute (voci `tipo: "altro"`, `origine: "testo_other"`). Usa nomi, sinonimi e categorie della fotografia, singolare e plurale, italiano e inglese, maiuscole e un errore di battitura, più l'elenco scritto a mano `generatore-py/dati/testo-other.json` (con la fonte). Non c'è un modello di linguaggio. Il testo si divide in pezzi (`e`, `o`, virgola, `and`). Il rumore all'inizio e alla fine ("niente", "odio il", "allergico alle", "I hate") si toglie. Un derivato si esclude con la sua fonte: «olio di arachide» è `arachidi`, mentre «latte di cocco» non esclude il latte (il cocco non è nel catalogo e l'avviso nomina «cocco»).

Regola prudente: in dubbio si esclude e lo si dice. Compare `TESTO_OTHER_ESCLUSIONE_PRUDENTE` quando l'esclusione è più larga della parola: «cipolla cruda» toglie tutte le cipolle, «pomodoro» toglie anche pomodorini e passata, un errore di battitura è stato corretto, un derivato è letto come la sua fonte. Una parola che il catalogo non capisce non viene ignorata: torna come `TESTO_OTHER_NON_RICONOSCIUTO` con la `parola`. Gli avvisi non bloccano il piano. Una frase che sembra una preferenza positiva ("mi piace il pesce") non esclude e torna come non riconosciuta.

Con il testo presente la risposta ha anche `testo_other.interpretazioni`: per ogni pezzo `testo`, `categorie`, `alimenti` (`id` e `nome_it`), `non_capite`, `prudente`, `note`. La stessa espansione vale per il cambio pasto e per la preparazione delle sostituzioni, che ricevono il profilo originale.

Richiesta e risposta di esempio (campi abbreviati):

```json
{"profilo": {"dieta": "onnivoro", "testo_other": "niente funghi, allergico alle arachidi, latte di cocco"}}
```

```json
{
  "esito": "piano",
  "testo_other": {"interpretazioni": [
    {"testo": "niente funghi", "categorie": [], "prudente": false, "non_capite": [],
     "alimenti": [{"id": "168434", "nome_it": "Funghi cremini"},
                  {"id": "funghi_champignon_it", "nome_it": "Funghi champignon"},
                  {"id": "funghi_porcini_it", "nome_it": "Funghi porcini"}]},
    {"testo": "allergico alle arachidi", "categorie": ["arachidi"], "alimenti": [], "prudente": false, "non_capite": []},
    {"testo": "latte di cocco", "categorie": [], "alimenti": [], "non_capite": ["cocco"]}]},
  "avvisi": [
    {"codice": "VINCOLO_SENZA_ALIMENTI", "categorie": ["arachidi"], "testo": "allergico alle arachidi",
     "frase": "Nel catalogo non ci sono alimenti con arachidi: per questa scelta non c'è niente da togliere.",
     "frase_en": "The catalogue has no foods with arachidi: there is nothing to remove for this choice."},
    {"codice": "TESTO_OTHER_NON_RICONOSCIUTO", "parola": "cocco", "testo": "latte di cocco",
     "frase": "Non abbiamo capito «cocco»: per questa parola non abbiamo escluso nulla. Puoi sceglierla dall'elenco.",
     "frase_en": "We did not understand \"cocco\": nothing was excluded for this word. You can pick it from the list."}]
}
```

Esempio di esclusione prudente (`"no peperoni e cipolla cruda"`):

```json
{"codice": "TESTO_OTHER_ESCLUSIONE_PRUDENTE", "testo": "cipolla cruda", "categorie": [],
 "esclusi": ["Cipolle", "Cipolla rossa"],
 "motivo": ["«cruda» non cambia l'esclusione: abbiamo tolto tutto «cipolla», anche cotto o crudo"],
 "frase": "Per sicurezza, da «cipolla cruda» abbiamo escluso: Cipolle, Cipolla rossa. «cruda» non cambia l'esclusione: abbiamo tolto tutto «cipolla», anche cotto o crudo.",
 "frase_en": "To be safe, from \"cipolla cruda\" we excluded: Cipolle, Cipolla rossa."}
```

## Riuso degli ingredienti

`riuso_ingredienti` è un booleano facoltativo della richiesta di generazione. Il valore predefinito è `false`. Campo assente e `false` seguono la generazione ordinaria.

```json
{"riuso_ingredienti": true}
```

Con `true`, il generatore parte da un piano già valido e cerca di ridurre il numero di ingredienti distinti o gli avanzi delle confezioni di riferimento. Mantiene i principali e ricontrolla fibra, frutta e verdura, varietà per portata, frequenze di ripetizione e qualità nutrizionale. La ricerca del candidato ha un limite nominale di 2,5 s e usa il tempo residuo. Il tempo misurato comprende anche costruzione e ricontrollo. Se manca un miglioramento confermato, mantiene il menu iniziale. Il limite di spesa resta rigido e viene ricalcolato sui grammi effettivi. Un candidato fuori tetto viene scartato a favore del piano iniziale se questo supera il ricontrollo.

Il riuso è una preferenza spenta di default e ha un'efficacia limitata. Conserva sempre il menu di partenza se la qualità peggiora o il budget sfora. Sull'ultimo banco ha migliorato 3 coppie su 35 (P18, P22, P25), con 2 ingredienti distinti e 100,75 g di avanzi in meno in totale. Questi numeri valgono solo per i 19 alimenti con confezione documentata in [confezioni-riuso.json](../generatore-py/dati/confezioni-riuso.json). Circa 160 alimenti senza formato documentato non sono misurati. Non va presentato come una riduzione garantita di ingredienti o avanzi.

`diagnostica.riuso_ingredienti` riporta `applicato`, `status`, i conteggi `prima` e `dopo`, `avanzi_confezioni_prima_g`, `avanzi_confezioni_dopo_g` e `tempo_ms`. Gli avanzi stimati sono la differenza tra la massa delle confezioni minime intere e la quantità usata nel piano, sommata per ingrediente. Usa solo i formati con peso, prodotto, fonte e data nel [file delle confezioni](../generatore-py/dati/confezioni-riuso.json). Gli altri ingredienti contribuiscono al conteggio dei distinti. `profilo.household_size` scala le quantità per questa misura, lasciando il piano nutrizionale individuale.

## Scelta sostenibile

`sostenibili` è un booleano facoltativo della richiesta di generazione. Il valore predefinito è `false`. Campo assente e `false` seguono la generazione ordinaria e omettono il riepilogo.

```json
{"sostenibili": true}
```

Con `true`, tutti i gradini escludono gli ingredienti elencati in [sostenibili.json](../generatore-py/dati/sostenibili.json) e ogni piatto che li contiene. La lista è riferita alle voci della fotografia italiana di lancio. Comprende specie Vulnerabili o Quasi minacciate nelle valutazioni citate. I casi che richiedono dati ulteriori su specie, provenienza o stock sono raccolti nei [dubbi](../generatore-py/dati/sostenibili-dubbi.md).

La risposta riporta `sostenibili.alimenti_esclusi` con ID, nome, specie, motivo e fonti e `sostenibili.piatti_esclusi` con `dish_id`, `nome` e gli ID degli ingredienti che determinano l'esclusione in `food_id`. Il ricalcolo dei pasti e la sostituzione di un piatto conservano le esclusioni del piano sostenibile. Il ripristino le conserva per un piano salvato con questo riepilogo, a meno che la nuova richiesta indichi esplicitamente `sostenibili: false`.

Se un blocco di piatto è incompatibile, o la ricerca dimostra che non esiste un piano, la risposta ha `esito: "impossibile"`, `giorni: []`, il riepilogo delle esclusioni e il codice app `SOSTENIBILI_INCOMPATIBILI`. Il server locale risponde 422. In caso di ricerca inconclusa, la risposta mantiene il motivo della ricerca, il messaggio in entrambe le lingue e lo stato HTTP 503. Una prova specifica sul budget mantiene il proprio codice e messaggio.

```json
{
  "esito": "impossibile",
  "giorni": [],
  "motivo": {
    "chiusura": "piatto_bloccato_non_sostenibile",
    "codice_app": "SOSTENIBILI_INCOMPATIBILI",
    "frase": "Un piatto bloccato contiene un alimento escluso dalla scelta sostenibile.",
    "frase_en": "A locked dish contains a food excluded by the sustainability setting."
  }
}
```

## Limiti di input e avvisi (Blocco 8)

Il generatore controlla i dati dell'utente prima di cercare un piano. Per dati dentro i limiti la risposta non cambia. I campi assenti non vengono controllati. Il codice è in `generatore-py/quadrio_gen/limiti_input.py`. Le soglie sono scelte di prodotto di Matteo, non derivano da una fonte clinica.

| Campo (in `profilo` o nella richiesta) | Ammesso | Fuori limite |
|---|---|---|
| `eta` | da 18 a 100 anni, estremi inclusi | `errore_input` / `INPUT_FUORI_LIMITE` |
| `peso_kg` | da 40 a 220 kg, estremi inclusi | `errore_input` / `INPUT_FUORI_LIMITE` |
| `altezza_cm` | da 140 a 210 cm, estremi inclusi | `errore_input` / `INPUT_FUORI_LIMITE` |
| `attivita_ore_giorno` | fino a 2 ore al giorno, 2 incluso | `errore_input` / `INPUT_FUORI_LIMITE` |
| `obiettivo` = `dimagrire` (o `dimagrimento`) | solo con BMI di almeno 18,5 (18,5 incluso) | `errore_input` / `INPUT_FUORI_LIMITE`, proposta `mantenere` |
| BMI (peso / altezza al quadrato) | da 16 in su (16 incluso) | `impossibile` / `GRAVE_SOTTOPESO_MEDICO` |
| `kcal` | fino a 5.000 | piano a 5.000 con avviso `LIMITE_5000_KCAL_ATLETI` |

Ordine dei controlli: età, peso, altezza, attività, poi BMI sotto 16, poi `dimagrire` sotto BMI 18,5. Si segnala il primo che scatta. Il BMI è confrontato in aritmetica esatta, quindi 74 kg a 200 cm (18,5 esatto) è ammesso per dimagrire e 73,9 kg no.

### `INPUT_FUORI_LIMITE` (esito `errore_input`)

`motivo` contiene `codice`, `campo`, `valore`, `limite_min` e `limite_max` (per l'obiettivo `bmi_minimo_dimagrire`), `frase` in italiano, `frase_en` in inglese e `proposta`. Per l'obiettivo la proposta è `{"obiettivo": "mantenere"}`: l'app può offrire di rifare la richiesta con quel valore. Per gli altri campi la proposta è `{"azione": "correggere_il_valore"}`. Il piano non viene cercato e `giorni` è vuoto.

```json
{
  "esito": "errore_input",
  "giorni": [],
  "motivo": {
    "codice": "INPUT_FUORI_LIMITE",
    "campo": "obiettivo",
    "valore": "dimagrire",
    "bmi_minimo_dimagrire": 18.5,
    "frase": "Con il tuo peso e la tua altezza non possiamo proporre un piano per dimagrire: sarebbe meglio non perdere altro peso. Ti proponiamo un piano per mantenere il peso.",
    "frase_en": "With your weight and height we cannot offer a weight-loss plan: it would be better not to lose more weight. We suggest a plan to maintain your weight instead.",
    "proposta": {"obiettivo": "mantenere"}
  }
}
```

Esempio per un valore numerico (`eta` = 17): `campo` `eta`, `valore` 17, `limite_min` 18, `limite_max` 100, frase «Il valore di età (17 anni) è fuori dall'intervallo che possiamo gestire, da 18 a 100 anni. Controlla di averlo scritto bene.»

### `CENA_TROPPO_BREVE` (esito `impossibile`, nessun piano)

Per chi ha meno di 20 minuti a cena ed esclusioni assolute, quando è dimostrato che la cena non arriva alle sue kcal minime (`stato_ricerca` `impossibilita_dimostrata`, risposta 422). `motivo` contiene `cena_min`, `giorno`, `kcal_massime_cena`, `kcal_minime_cena`, `frase` e `frase_en`. `proposta` (`{"cena_min": 20, "attrezzi_aggiunti": ["frullatore"]}`) c'è solo se con quelle scelte è stato trovato davvero un piano. Una ricerca finita per tempo non dà mai questo codice.

### `COLAZIONE_NON_BASTA` (esito `impossibile`, nessun piano)

Per chi sceglie la sola colazione con esclusioni assolute, quando la ricerca vera ha dimostrato che non c'è un piano ed è dimostrato che mancano le calorie (`stato_ricerca` `impossibilita_dimostrata`, risposta 422). `motivo` contiene `criterio` (`giorno` o `media_settimanale`), `kcal_massime_colazione`, `kcal_minime_colazione`, `frase` e `frase_en`. Nessuna proposta. Una ricerca finita per tempo non dà mai questo codice.

### `COLAZIONE_POCHI_NUTRIENTI` (esito `impossibile`, nessun piano)

Come il precedente, quando la sola colazione non può dare abbastanza di uno o più nutrienti (`stato_ricerca` `impossibilita_dimostrata`, risposta 422). `motivo` contiene `frase`, `frase_en` (nominano al massimo tre nutrienti, coi numeri) e `mancano`, l'elenco completo: `nutriente`, `nutriente_en`, `unita`, `criterio` (`giorno` o `media_settimanale`), `massimo` e `minimo` al giorno. Per ogni voce è dimostrato che `massimo` è sotto `minimo`. Nessuna proposta. Una ricerca finita per tempo non dà mai questo codice.

### `GRAVE_SOTTOPESO_MEDICO` (esito `impossibile`, nessun piano)

Con BMI sotto 16 il generatore non prepara un piano e consiglia un medico, con tono gentile. `stato_ricerca` vale `nessun_piano`, `giorni` è vuoto.

```json
{
  "esito": "impossibile",
  "stato_ricerca": "nessun_piano",
  "giorni": [],
  "motivo": {
    "codice": "GRAVE_SOTTOPESO_MEDICO",
    "bmi_soglia": 16,
    "consiglio": "consultare_un_medico",
    "frase": "Con il peso e l'altezza che hai indicato non ti proponiamo un piano: ti consigliamo di parlarne con un medico, che può seguirti con calma e nel modo giusto per te.",
    "frase_en": "With the weight and height you entered we are not offering a plan: we recommend talking to a doctor, who can support you in the way that is right for you."
  }
}
```

### Avviso `LIMITE_5000_KCAL_ATLETI`

Se `kcal` supera 5.000, la ricerca usa 5.000 e il piano contiene in `avvisi[]` (in prima posizione) `codice` `LIMITE_5000_KCAL_ATLETI`, `kcal_richieste`, `kcal_piano` (sempre 5000), `frase` e `frase_en`. Esattamente 5.000 non genera l'avviso. Il tetto vale sia nel ramo offline (`genera_due_fasi`) sia nel ramo di `main.esegui` per fotografie vecchie senza `origine_offline`, dove l'avviso è aggiunto in testa a `avvisi[]`. NaN e infinito in età, peso, altezza, attività e kcal sono rifiutati come `INPUT_FUORI_LIMITE` con `valore` null.

```json
{"codice": "LIMITE_5000_KCAL_ATLETI", "kcal_richieste": 6200, "kcal_piano": 5000,
 "frase": "Le calorie richieste superano le 5.000 al giorno: abbiamo preparato il piano a 5.000, il massimo che gestiamo. Se la tua attività richiede di più, valuta con un professionista.",
 "frase_en": "The calories requested are above 5,000 per day: we prepared the plan at 5,000, the maximum we handle. If your activity needs more, please check with a professional."}
```

## Calibrazione del fabbisogno sulle pesate (Blocco 8)

Funzione pura `calibra(pesate, kcal_attuali, obiettivo, *, minimo_kcal=1200, basale_kcal=None, ultima_correzione=None)` in `generatore-py/quadrio_gen/calibrazione_fabbisogno.py`. Non tocca database né piani: l'app la chiama quando ha le pesate e decide se salvare le kcal corrette. Il Blocco 9 la collega al backend locale attraverso il servizio JSONL. La modalità precedente continua a usare `calibra.js`.

Ingresso: `pesate` è una lista di `{"data": "AAAA-MM-GG", "kg": 80.2}` (anche `"80,2"` come testo; più pesate nello stesso giorno si mediano), `kcal_attuali` le kcal pianificate, `obiettivo` uno fra `dimagrire`, `mantenere`, `aumentare` (accettati anche `dimagrimento`, `mantenimento`, `massa` di `fabbisogno.js`).

Metodo: media mobile a 7 giorni sulle pesate (solo finestre intere, con almeno 3 pesate). La tendenza è la differenza fra la prima e l'ultima media mobile divisa per il tempo fra i baricentri temporali delle due finestre (data media delle loro pesate), in kg al giorno: dividere per le date delle pesate sottostimava la tendenza di circa il 13%. Su una serie lineare senza rumore dà la pendenza esatta. Si moltiplica per 7.700 kcal/kg per avere il bilancio osservato. La spesa stimata è kcal attuali meno bilancio osservato. Le kcal ideali sono la spesa stimata più il bilancio voluto dall'obiettivo (dimagrire -0,6% del peso a settimana, mantenere 0, aumentare +0,25%, gli stessi ritmi di `fabbisogno.js`). La correzione è al massimo di 100 kcal al giorno per chiamata; l'app deve chiamare la calibrazione al massimo una volta a settimana. Per renderlo esplicito si può passare `ultima_correzione` (data o `AAAA-MM-GG`): se fra quella data e l'ultima pesata passano meno di 7 giorni, nessuna correzione (`NESSUNA_CORREZIONE_TROPPO_PRESTO`). La correzione è arrotondata a 10 kcal, e si ignora se sotto 50 kcal. Il risultato non scende sotto 1.200 kcal (minimo clinico di `fabbisogno.js`) né sotto il basale, se fornito, e non supera 5.000.

Quando NON corregge (`correzione` falso, `kcal` uguale a `kcal_attuali`):

| `motivo` | Quando |
|---|---|
| `NESSUNA_CORREZIONE_DATI_INSUFFICIENTI` | meno di 14 giorni fra la prima e l'ultima pesata, meno di 6 pesate, o nessuna finestra intera di 7 giorni con almeno 3 pesate |
| `NESSUNA_CORREZIONE_BUCHI` | più di 7 giorni fra due pesate consecutive |
| `NESSUNA_CORREZIONE_DATI_STRANI` | peso fuori da 40-220 kg (refuso come 7,5 al posto di 75), salto di oltre 3 kg fra pesate a meno di 8 giorni, scarto dalla media mobile superiore a 1 kg (deviazione standard), bilancio osservato oltre 1.500 kcal al giorno |
| `NESSUNA_CORREZIONE_GIA_IN_LINEA` | la correzione calcolata è sotto 50 kcal |
| `NESSUNA_CORREZIONE_MINIMO_SICURO` | ridurre porterebbe sotto il minimo sicuro e le kcal attuali sono già al minimo |
| `NESSUNA_CORREZIONE_TROPPO_PRESTO` | `ultima_correzione` a meno di 7 giorni dall'ultima pesata |
| `NESSUNA_CORREZIONE_KCAL_OLTRE_LIMITE` | `kcal_attuali` già sopra 5.000: non si trasforma in un taglio |
| `NESSUNA_CORREZIONE_DATI_NON_VALIDI` | pesate illeggibili (data mancante o di tipo non valido compresa), kcal non valide, obiettivo sconosciuto |

Con correzione, `motivo` è `CALIBRAZIONE_APPLICATA`, `correzione` vero, `kcal` il nuovo valore e `delta_kcal` la differenza. Ogni esito ha `frase` e `frase_en` gentili, `dettagli` (tendenza in kg a settimana, bilancio osservato, spesa stimata, minimo usato) e `fonti`.

```json
{"correzione": true, "kcal": 2100, "delta_kcal": 100, "motivo": "CALIBRAZIONE_APPLICATA",
 "frase": "Abbiamo aggiustato le tue calorie giornaliere in base all'andamento del tuo peso, con un piccolo passo.",
 "dettagli": {"kcal_attuali": 2000, "pesate": 21, "giorni": 20, "tendenza_kg_settimana": -0.906, "bilancio_osservato_kcal": -996, "spesa_stimata_kcal": 2996, "minimo_sicuro_kcal": 1200}}
```

Fonti, verificate su Europe PMC il 2026-12-20:

- Wishnofsky M. «Caloric equivalents of gained or lost weight.» Am J Clin Nutr 1958;6(5):542-546. PMID 13594881. DOI 10.1093/ajcn/6.5.542. Origine della regola di circa 7.700 kcal per kg.
- Hall KD, Sacks G, Chandramohan D, Chow CC, Wang YC, Gortmaker SL, Swinburn BA. «Quantification of the effect of energy imbalance on bodyweight.» Lancet 2011;378(9793):826-837. PMID 21872751. DOI 10.1016/S0140-6736(11)60812-X. Mostra che la regola statica sovrastima la variazione nel lungo periodo: per questo la correzione è a passi piccoli e ripetibili.

Da verificare con Matteo: i valori 100 kcal di passo massimo, 50 kcal di zona morta, 3 kg di salto, 7 giorni di buco e 1 kg di rumore sono scelte prudenziali di progetto, non ricavate da uno studio.

## Backend dell’app in locale (Blocco 9)

Avvio dal backend con Node 22.13 o successivo e l’ambiente Python già predisposto:

```sh
QUADRIO_GENERATORE_PYTHON=1 npm start
```

Con il flag attivo, `server.js` ascolta su `127.0.0.1` e usa gli stessi token
di sessione dell’app. Per provare su un telefono nella stessa rete Wi-Fi si aggiunge
`QUADRIO_GENERATORE_RETE_LOCALE=1`: il server ascolta su `0.0.0.0`, con gli stessi
controlli di accesso. Il backend legge il profilo e le pesate di quell’utente
da Supabase. Il trasporto Supabase accetta solo GET e HEAD. Le rotte di scrittura
sono bloccate, compresa la vecchia anteprima di Other che registra un log.
Le anteprime locali di onboarding e generazione sono disponibili a tutti gli
utenti autenticati. Senza il flag valgono rotte, controlli di accesso, risposte
e salvataggi precedenti.

### Richieste

`POST /genera-piano` accetta questi campi al primo livello del JSON. Anche
l’anteprima su `POST /onboarding` accetta le opzioni di generazione oltre alle
risposte di onboarding già previste. L’anteprima non registra profilo, peso
o dispositivo.

| Campo | Valore |
| --- | --- |
| `seme` | Intero senza segno a 32 bit. Se omesso, lo sceglie il backend. |
| `calendario` | Griglia completa dei giorni da 1 a 7 nel formato Python. Gli stati `fuori` e `libero` segnano rispettivamente pasti fuori casa e pasti liberi nella nuova settimana. |
| `pasti_scelti` | `tutti`, `solo_colazione`, `solo_pranzo`, `solo_cena` o `pranzo_e_cena`. Se presente prevale su `calendario.scelta`. Senza una griglia il backend adatta le abitudini già salvate. |
| `budget_fascia` oppure `budget_settimanale_eur` | Fascia o tetto in euro come nella sezione Budget. |
| `sostenibili`, `riuso_ingredienti` | Booleani facoltativi per la nuova settimana. |
| `testo_other` | Testo o lista di testi da valutare in Python, con interpretazioni e avvisi nella risposta. |
| `vincoli` | Lista nel formato Python aggiunta ai vincoli già letti. Dieta, attrezzi, misure e target vengono dal profilo. |
| `attivita_ore_giorno` | Numero non negativo. Se assente, ore medie degli allenamenti registrati. Python verifica il limite superiore. |
| `obiettivo` | `dimagrire`, `mantenere` o `aumentare`. Sono accettati anche `dimagrimento`, `mantenimento` e `massa`. Se assente usa il dato salvato. Un obiettivo diverso ricalcola il target dal dispendio registrato quando disponibile. |
| `bloccati`, `storico_esiti` | Liste nel formato Python. Un evento di `storico_esiti` è `cucinato`, `cambiato`, `saltato` o `non_piaciuto`: dopo due `non_piaciuto` il piatto non viene più proposto, salvo dove è bloccato o già nel piano da modificare. In una nuova generazione `mantieni_bloccati: false` esclude i blocchi inviati. |

Per segnare un pasto fuori su un piano esistente, inviare a `POST /genera-piano`
`operazione: "cambia_pasto"`, `piano_corrente`, `giorno`, `pasto` e `oggi`.
Per segnare giorni liberi, usare `operazione: "imposta_sgarro"`, `giorni` e gli
altri campi della sezione Sgarro. Passare sempre il piano Python ricevuto
(per un cambio precedente, l’oggetto dentro `piano`), la scelta dei pasti,
le opzioni originali e i blocchi e lo storico aggiornati. Si usa il target
calorico del piano originale e, se presente nel piano, il filtro sostenibile.
L’ottimizzazione del riuso si applica alla nuova settimana.
Per il cambio, `giorno` e `giorni` usano indici da 0 a 6.

### Risposte e salvataggio

| HTTP | `esito` | Dati |
| --- | --- | --- |
| 200 | `piano` | Payload Python intero, con `giorni`, `avvisi`, concessioni, grammi e diagnostica quando presenti. Per cambi e sgarri, piano dentro `piano`, registrazioni e differenza della spesa nei campi originali. |
| 422 | `nessun_piano` | Rifiuto o impossibilità dimostrata, anche quando la prova è solo in `motivo.chiusura` (`impossibilita_dimostrata`, `impossibile_capacita`). `motivo` mantiene codice, eventuale `codice_app`, testi IT/EN e dati della prova o della proposta. |
| 503 | `nessun_piano` | Ricerca inconclusa. Restano disponibili stato e dettagli di ricerca. Il client riconosce `esito` nel corpo e mostra `motivo.frase`: non è un server in avvio e non va ripetuta da sola. |
| 400 | `errore_input` | Richiesta non valida. Restano i campi del motivo di Python, compresa la proposta di correzione. |

`/genera-piano` traduce l’etichetta Python `impossibile` in `nessun_piano`.
Se il motivo manca di testo IT o EN, il backend completa le lingue mancanti.
Un problema di trasporto ha un 503 con `errore: "generatore_locale_non_disponibile"`.

Per impostazione predefinita i piani tornano con `salvato: false`. Con
`QUADRIO_GENERATORE_SALVA_LOCALE=1`, dopo un esito `piano` Node registra tutta
la risposta in un solo INSERT atomico su `dati/generatore-locale/archivio.sqlite`
e restituisce `salvato: true` e `id_locale`. Il proprietario può rileggerla con
`GET /piano-locale/:id`. I lettori dei piani legacy continuano a usare i propri
identificativi. La bozza `migrazioni/2026-12-20-piani-python.sql` propone una
tabella e una RPC remote distinte per conservare il JSON completo, riusando il
controllo del contesto prima dell’INSERT. È fuori dal percorso di esecuzione
locale. L’RPC legacy richiede portate per sette giorni e non rappresenta
tutte le colazioni composte e le quantità del formato Python.

### Calibrazione locale

`POST /calibra` in modalità Python accetta `attivita_ore_giorno` e `obiettivo`.
Node legge le pesate degli ultimi 28 giorni e riserva atomicamente il tentativo
per quella persona mentre attende Python. La riserva usa lo stesso SQLite
anche con salvataggio dei piani spento e scade dopo due minuti in caso di
interruzione. Solo `CALIBRAZIONE_APPLICATA` avvia l’attesa di sette periodi
di 24 ore. A ogni altro esito o errore Node libera la riserva in corso.
Python riceve anche
`ultima_correzione`, se presente, e il basale. L’esito `calibrazione` contiene
codice, esito della correzione, kcal, testi, dettagli e fonti quando restituiti
da Python. La successiva generazione usa le kcal corrette per lo stesso
target e obiettivo, purché compatibili con il basale corrente.
