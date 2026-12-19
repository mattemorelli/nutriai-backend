# Risultati del generatore

| Esito | Significato |
|---|---|
| `piano` | La risposta contiene il piano verificato in `giorni`, con gli eventuali `avvisi`. `motivo` è nullo. |
| `impossibile` | La risposta contiene `motivo` e `giorni` è vuoto. L'app tratta questo esito come `nessun_piano`. |
| `errore_input` | La richiesta contiene dati mancanti o fuori formato. Nel comando Python gli errori di validazione escono su stderr con codice di uscita 1. L'app può rappresentarli come `errore_input`. |

## Motivi di un esito senza piano

- `vincoli_in_conflitto` indica un conflitto dimostrato. I campi `gruppi` e `spiegazione` identificano le regole coinvolte.
- `ricerca_non_conclusa` indica che la risposta non contiene un piano né un conflitto isolato. I campi `status` e `chiusura` distinguono una ricerca interrotta o scaduta da un'impossibilità già dimostrata senza isolare i vincoli.
- `CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI` indica che il limite aritmetico, calcolato anche con gli spuntini, è sotto il minimo. In questo caso il generatore risponde prima della ricerca.

### Calorie non raggiungibili con i pasti scelti

Il motivo ha due testi per l'app, `frase` in italiano e `frase_en` in inglese. `kcal_massime_giorno` è il limite superiore nel giorno con il margine più basso rispetto al suo minimo. `kcal_massime_media_settimana` è il limite superiore medio sui sette giorni, compresi quelli senza pasti scelti. Sono limiti aritmetici, quindi le altre regole possono ridurre ancora le calorie ottenibili.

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

Il generatore può aggiungere spuntini per raggiungere il minimo calorico solo con una scelta diversa da `tutti`. Quando attiva questa modalità, può inserire al massimo 2 spuntini per giorno con pasti scelti. Il massimo sale a 3 da 3200 kcal giornaliere di profilo. Da 3300 kcal servono almeno 2 spuntini per ogni giorno con pasti scelti.

## Avvisi

- `SPUNTINO_AGGIUNTO` compare in `avvisi[].codice` quando il piano parziale contiene almeno uno spuntino. Il messaggio italiano è «Abbiamo aggiunto degli spuntini per raggiungere le calorie previste per i pasti scelti.» Quello inglese, in `frase_en`, è «We added snacks to reach the calorie target for your selected meals.» Le calorie degli spuntini contano verso l'obiettivo dei pasti scelti. Le quote del 20% per la colazione e del 40% per ciascuno dei due pasti principali restano le stesse.
- `spuntini_minimi` compare in `avvisi[].campo` per la scelta `tutti` quando il profilo è da almeno 3300 kcal e l'utente aveva chiesto zero o uno spuntino. Il piano porta a due il numero richiesto.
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
Se omette lo storico, un piatto già rifiutato può tornare. Anche con lo
storico presente, il cambio può mantenere un piatto con esito `cambiato`
o `saltato`, perché il solutore cerca di conservare gli identificativi
già pianificati. `bloccati` indica i piatti da conservare nella posizione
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

### Contenuto del piano rigenerato

Per il futuro, `piano.copertura.giorni` riporta il nuovo stato. Un pasto
`fuori`, `non_richiesto` o `libero` non contiene piatti. I giorni già fissi e i pasti
fissi del giorno in corso restano identici. Le calorie dei pasti modificabili
di ciascun giorno devono rientrare nel ±3% delle quote dei pasti ancora da
pianificare (20% colazione, 40% pranzo, 40% cena). Gli eventuali spuntini
modificabili contano verso questa quota. Se nel giorno restano solo spuntini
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

Imposta `profilo.budget_fascia` a `bassa`, `media` o `alta`. I limiti
settimanali in euro sono **da confermare con Matteo** e sono registrati in
`generatore-py/dati/budget/fasce.json` con i percentili misurati. La
richiesta può usare in alternativa `profilo.budget_settimanale_eur`, un
numero maggiore di zero e fino a 10000. Un campo assente, `null` o `false`
lascia spento il budget quando anche l'altro campo è assente, nullo o falso.
Con il budget spento il piano conserva il formato ordinario.

Il limite è moltiplicato per la quota di calorie coperta dal calendario
(`copertura.D / 7`). Il costo è la somma delle quantità servite per una
persona, incluse le quantità specifiche di olio, gli spuntini pianificati e
le porzioni di avanzo consumate. Si contano i pasti a casa e da portare.
I prezzi provengono dal listino locale con fonti e date, tutti riportati
alla media italiana con il fattore 0,9116. Le ricette con un
ingrediente senza prezzo verificabile sono escluse quando il budget è attivo.

La ricerca ordinaria in due fasi applica il limite di costo come vincolo
duro in entrambe le fasi. Con il budget usa solo il gradino `AB_0`, con i
minimi di fibra, frutta e verdura e le quote. L'obiettivo mantiene le
preferenze morbide per i piatti rifiutati o recenti, lo scarto di calorie
e la varietà. Un piatto bloccato dall'utente che contiene un ingrediente
senza prezzo può dare un `nessun_piano` generico. Se il ricontrollo finale
del costo fallisce, il candidato viene scartato. Le fasce in euro sono da
confermare con Matteo. Il piano
espone il costo in `budget.costo_eur`, il limite effettivo in
`budget.limite_eur` e la quota in `budget.quota_calorie`. La fascia è
`null` se la richiesta usa un importo esplicito. Per un cambio futuro o
per preparare sostituzioni da un piano esistente, passa il budget originale
insieme al profilo.

```json
{
  "esito": "piano",
  "motivo": null,
  "budget": {
    "fascia": null,
    "quota_calorie": 0.4,
    "limite_eur": 24.0,
    "costo_eur": 22.54
  }
}
```

Se la ricerca con il tetto termina senza un piano verificato, CP-SAT usa
il tempo residuo per minimizzare il costo su una copia di `AB_0` senza
tetto, mantenendo le esclusioni per i prezzi mancanti. Un candidato
verificato entro il tetto può ancora diventare il piano. Il codice
`BUDGET_TROPPO_BASSO` richiede sia la prova che il costo supera il tetto
sia un piano `AB_0` con costo verificabile. `costo_minimo_eur` è il costo
più basso trovato. `minimo_dimostrato` vale `true` solo se CP-SAT ha
restituito `OPTIMAL`. Se manca la prova o il costo di un piano ammissibile,
la ricerca può restare inconclusa.

`BUDGET_RICHIEDE_CONCESSIONI` indica che CP-SAT ha dimostrato `INFEASIBLE`
anche su `AB_0` senza tetto e senza esclusioni dovute ai prezzi mancanti.
Per trovare un piano servirebbero concessioni sulle regole, che la modalità
budget non ammette. L'esito ha `stato_ricerca: impossibilita_dimostrata`,
`ricerca_esaurita: true`, `motivo.status: INFEASIBLE`, `giorni: []` e
`concessioni: []`. Espone `frase` e `frase_en` per l'utente. L'app
tratta questi esiti `impossibile` come `nessun_piano`. Il server locale
risponde con HTTP 422 per entrambi i codici dimostrati.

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
    "frase": "Con questo budget non riusciamo a preparare una settimana che rispetti le tue esigenze.",
    "frase_en": "We could not plan a week that meets your needs within this budget."
  }
}
```

## Da aggiungere nei blocchi successivi

| Codice | Tipo |
|---|---|
| `GRAVE_SOTTOPESO_MEDICO` | Motivo |
| `INPUT_FUORI_LIMITE` | Motivo |
| `TESTO_OTHER_NON_RICONOSCIUTO` | Avviso |
| `LIMITE_5000_KCAL_ATLETI` | Avviso |
