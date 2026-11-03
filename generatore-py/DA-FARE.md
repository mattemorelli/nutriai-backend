# Da fare — generatore Python

- Blocco 2, già previsto dal brief: applicare dieta, allergie, perimetro Italia, tetti e tempi. Il blocco 1 non deve filtrarli né ottimizzarli.
- La parte A ha allineato il solo campo testuale unita (mazzo → pezzi); peso_pezzo_g di rape_it resta 300, diverso da rapa_it=150, e va riesaminato nell’unificazione dei doppioni, senza cambiarlo ora.

## Problemi risolti perché bloccavano questo blocco

- Avvio pytest dal backend: ModuleNotFoundError su quadrio_gen. Risolto eseguendo pytest dalla cartella generatore-py, come da brief; test invariati.
- Ricerca iniziale senza soluzione entro il limite deterministico: completato il suggerimento CP-SAT anche con le variabili aritmetiche, senza fissarle o ridurre i candidati. Budget finale 0,3 per giorno dopo una prova di sviluppo sopra 10 s; F4 invariato.
- macOS aggiungeva __CF_USER_TEXT_ENCODING: ripulito l'ambiente nel processo Python; test su ambiente e rete invariati.
- Catalogo di test privo di slot obbligatori: evitata la scelta casuale da una lista vuota; il modello ora restituisce il vero INFEASIBLE. Aggiunto test_esiti.py, senza modificare gli altri test.
