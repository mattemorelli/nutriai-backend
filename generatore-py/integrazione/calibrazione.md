# Fabbisogno aggiornato — contratto del servizio Python

Il servizio Python riceve già il fabbisogno aggiornato nel campo `kcal` della richiesta. Non calcola la calibrazione e non legge il database. In `quadrio_gen.servizio_ab.esegui` il valore della richiesta prevale sull'eventuale vecchio `profilo.kcal` prima di costruire il modello. Si applicano a questo nuovo obiettivo sia la tolleranza giornaliera sia quella settimanale.

Il collegamento futuro dovrà usare il risultato confermato di `calibra.js`: soltanto quando restituisce `calibrato: true`, passare il suo `kcal` alla prossima richiesta Python. La funzione restituisce anche `tdee`, `tdeeMisurato` e `giorni`; questi sono dati di calibrazione, non sostituiscono il campo `kcal` del generatore. Nessun collegamento è stato aggiunto questa notte.

Esempio dei soli campi che cambiano, con un vecchio obiettivo di 2400 kcal e un nuovo obiettivo di 2250:

```json
{
  "kcal": 2250,
  "protein_g_min": 90,
  "profilo": {
    "kcal": 2400
  }
}
```

La richiesta reale mantiene tutti gli altri campi: profilo completo, seme, percorso e SHA-256 della fotografia. Il servizio usa 2250, anche se il vecchio valore è ancora nel profilo. Dieta, allergie, intolleranze, attrezzi e calendario restano vincoli della persona.

`protein_g_min` è l'obiettivo proteico già preparato dal chiamante. Se cambiano peso o allenamento, il chiamante deve aggiornarlo usando `proteineTarget` di `fabbisogno.js`, insieme a `peso_kg`, `altezza_cm` e `forza_min_settimana`. Il minimo sanitario del generatore resta distinto dall'obiettivo proteico e segue le regole A-B per età e peso di riferimento.

Per questo banco il perimetro autorizzato è 1200–5000 kcal. Il servizio rifiuta un valore esterno invece di correggerlo silenziosamente. Questo intervallo delimita il lavoro A-B; non è una nuova modifica a `calibra.js` o alla produzione. Il problema delle sessioni duplicate resta nel DA-FARE.

Verifica funzionale eseguita sulla fotografia2H `03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6`, codice `df58418`: richiesta `kcal=2250` con `profilo.kcal=2400`, media effettiva2182,511kcal, tutti i criteri del giudice approvati in6,392s. La media è entro la tolleranza settimanale±3% riferita a2250. Dettagli, grammi e piano sono in `resoconti/prova-funzioni-2H.json`, caso `calibrazione_2250`. Nessun collegamento alla produzione.
