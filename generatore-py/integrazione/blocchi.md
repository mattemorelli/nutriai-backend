# Rigenerazione con blocchi — servizio Python offline

Il campo facoltativo `bloccati` contiene giorni interi o singoli piatti già generati. Il chiamante passa gli oggetti ricevuti dal servizio: non deve ricostruire a mano grammi o fattori. Nessun collegamento all’app o al database è stato aggiunto.

Per bloccare un giorno, inserire un oggetto con `giorno` e `pasti`, copiando tutti i pasti di quel giorno dal piano. Restano fissi anche il numero dei piatti e degli spuntini. Per bloccare un piatto, inserire `giorno`, `pasto`, `posizione` e `piatto`, copiando l’oggetto del piatto. `posizione` parte da zero all’interno del pasto.

Esempio in JavaScript del futuro chiamante, prima di inviare la richiesta Python:

```js
const giorno = piano.giorni[0];
const altroGiorno = piano.giorni[3];
const cena = altroGiorno.pasti.find(p => p.id === 'cena');
richiesta.bloccati = [
  { giorno: giorno.giorno, pasti: giorno.pasti },
  { giorno: altroGiorno.giorno, pasto: 'cena', posizione: 0, piatto: cena.piatti[0] }
];
```

Il servizio blocca ricetta, grammi di ogni ingrediente, olio effettivo e posizione. Le colazioni componibili conservano separatamente le tre quantità e tornano come un unico piatto. Tutto il resto può cambiare e viene nuovamente verificato nella settimana completa. Una verifica finale confronta i piatti e i grammi restituiti con i blocchi richiesti.

Dieta, allergie, intolleranze, disponibilità, sicurezza, nutrienti e tutte le altre regole continuano a valere. Non si sblocca un piatto per ottenere una soluzione. Un blocco con ingredienti diversi dalla ricetta corrente, quantità non rappresentabili o un piatto non ammesso dal nuovo profilo produce un errore di ingresso esplicito; il chiamante dovrà mostrarlo alla persona. Una ricerca inconclusa resta distinta da un’impossibilità dimostrata.

Il campo della richiesta prevale sull’eventuale copia `profilo.bloccati`. Blocchi duplicati o sovrapposti allo stesso giorno intero vengono rifiutati. I fattori esatti restano nel formato del piano; le piccole tolleranze numeriche servono soltanto a rileggere i numeri decimali già restituiti, non a modificare una quantità richiesta.

I blocchi sono vincoli della persona, nello stesso gruppo non allentabile delle sue altre scelte. Non cambia la scala degli allentamenti A-B. I risultati della prova funzionale sono in resoconti/prova-funzioni-2H.json quando disponibile; i test unitari comprendono anche il contrasto con un divieto e l’aggiunta indebita di uno spuntino in un giorno interamente bloccato.
