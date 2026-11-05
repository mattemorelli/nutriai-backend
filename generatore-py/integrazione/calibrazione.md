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

Verifica da aggiungere al banco dell'integrazione: inviare un profilo con `profilo.kcal = 2400` e `kcal = 2250`, verificare i grammi reali rispetto a 2250 e assicurarsi che nessun vincolo della persona cambi. La richiesta di prova è preparata nello spazio di lavoro; l'esecuzione completa è ancora da registrare. Non considerare questa documentazione una prova di tutte le funzioni della FASE 4.
