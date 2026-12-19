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

## Da aggiungere nei blocchi 4-8

| Codice | Tipo |
|---|---|
| `BUDGET_TROPPO_BASSO` | Motivo |
| `VINCOLI_INCOMPATIBILI` | Motivo |
| `GRAVE_SOTTOPESO_MEDICO` | Motivo |
| `INPUT_FUORI_LIMITE` | Motivo |
| `TESTO_OTHER_NON_RICONOSCIUTO` | Avviso |
| `LIMITE_5000_KCAL_ATLETI` | Avviso |
