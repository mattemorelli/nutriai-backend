# Esiti dei pasti — funzione offline del servizio Python

La richiesta può contenere `storico_esiti`, una lista di oggetti con `dish_id` ed `esito`. Gli esiti ammessi sono `cucinato`, `cambiato`, `saltato`. Nessun dato viene scritto in un archivio o nel database: il chiamante passa lo storico a ogni richiesta.

```json
{
  "storico_esiti": [
    {"dish_id": "identificativo-del-piatto", "esito": "saltato"}
  ]
}
```

Saltati e cambiati ricevono una preferenza contraria. I cucinati ricevono un premio lieve. Un esito contrario prevale sui premi precedenti dello stesso piatto: non è corretto confondere l’abitudine con il gradimento attuale. I conteggi si saturano: premi da1a3; penalità da10a30. Sono scelte di progetto modificabili, documentate in decisioni-notte.md.

Tutte le alternative restano ammesse se compatibili con la persona. Se un piatto poco gradito serve per trovare una settimana valida, il servizio può usarlo e lo dichiara in `diagnostica.storico_esiti.piatti_da_evitare_presenti`. Dieta, allergie, sicurezza alimentare, nutrienti obbligatori e varietà non vengono allentati dallo storico.

Le colazioni componibili sono riconosciute dall’identificativo prodotto dal servizio: la preferenza riguarda la tripletta intera. Latte, cereale e frutto restano riutilizzabili in altre combinazioni. Un identificativo non presente nel catalogo o non ricostruibile viene elencato in `diagnostica.storico_non_riconosciuti`, senza inventare corrispondenze.

Il campo principale della richiesta prevale sull’eventuale copia nel profilo. Un campo malformato viene rifiutato. Non sono stati collegati l’app o `meal_outcomes` di produzione. La prova funzionale e i limiti del banco sono riportati nel resoconto della notte.
