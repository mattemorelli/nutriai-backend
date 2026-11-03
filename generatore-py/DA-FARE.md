# Da fare — generatore Python

- Blocco 2, già previsto dal brief: applicare dieta, allergie, perimetro Italia, tetti e tempi. Il blocco 1 non deve filtrarli né ottimizzarli.
- La parte A ha allineato il solo campo testuale unita (mazzo → pezzi); peso_pezzo_g di rape_it resta 300, diverso da rapa_it=150, e va riesaminato nell’unificazione dei doppioni, senza cambiarlo ora.

## Problemi risolti perché bloccavano questo blocco

- Avvio pytest dal backend: ModuleNotFoundError su quadrio_gen. Risolto eseguendo pytest dalla cartella generatore-py, come da brief; test invariati.
- Ricerca iniziale senza soluzione entro il limite deterministico: completato il suggerimento CP-SAT anche con le variabili aritmetiche, senza fissarle o ridurre i candidati. Budget finale 0,3 per giorno dopo una prova di sviluppo sopra 10 s; F4 invariato.
- macOS aggiungeva __CF_USER_TEXT_ENCODING: ripulito l'ambiente nel processo Python; test su ambiente e rete invariati.
- Catalogo di test privo di slot obbligatori: evitata la scelta casuale da una lista vuota; il modello ora restituisce il vero INFEASIBLE. Aggiunto test_esiti.py, senza modificare gli altri test.

## Blocco 2 — stato corrente

- Prestazioni: dopo la prova da 20,015 s Matteo ha autorizzato il suggerimento deterministico sul modello unico entro 10 s, senza fissare variabili o ridurre candidati. La verifica preliminare sui 36 profili/seme 101 passa i 12 criteri del blocco 2; resta la verifica finale sui tre semi.
- formato v2: documentare l'olio adattabile (decisione del 30 ottobre 2026)
- Minimo 0,5 provvisorio: manca la fonte. Sostituire solo quando sarà approvata una fonte; nessun minimo inventato.
- Implementati e verificati preliminarmente, in attesa dell'esecuzione completa: metadati Python, 12 criteri rigidi del blocco 2, pranzi trasportabili P28/P35, avanzi P29 entro 2 giorni.
- I chiarimenti su olio e calendari sono stati ricevuti e applicati; non sono più punti in attesa di decisione.

- Risolto nel suggerimento: il contenitore domain di OR-Tools non gestiva l’indice negativo come una lista; convertito esplicitamente in lista, senza cambiare il modello.
