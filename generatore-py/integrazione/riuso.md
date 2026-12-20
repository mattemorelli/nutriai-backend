# Riuso degli ingredienti — preferenza facoltativa

La richiesta di generazione accetta `riuso_ingredienti: true`. Il servizio prima trova una settimana valida e poi cerca di ridurre gli ingredienti diversi. Cerca anche di finire le confezioni di riferimento documentate in [confezioni-riuso.json](../dati/confezioni-riuso.json).

È una preferenza. Le ricette principali rimangono quelle del piano iniziale, comprese le portate del piatto unico: così il riuso non riduce la diversità dei principali fra semi e settimane. La ricerca riguarda gli altri piatti e le quantità, privilegiando gli alimenti già presenti. I blocchi continuano a valere. Non si modificano nutrienti, soglie o ingredienti delle ricette.

Il servizio accetta il risultato soltanto se riduce il conteggio o gli avanzi stimati e mantiene o migliora l’altra misura. Ricontrolla varietà per tipo di piatto, ripetizioni, voto salute, quota integrale, indicatori giornalieri e micronutrienti noti rispetto agli obiettivi. Non aumenta carni trasformate o rosse, la quota di grammi ignoti o gli alimenti a pezzi senza peso misurabile. Gli eventuali dati mancanti non diventano un risparmio.

In assenza di un miglioramento confermato restituisce esattamente il menu iniziale. Non concede allentamenti e non dichiara impossibilità a causa dell’ottimizzazione. La ricerca del candidato ha un limite nominale di 2,5 s e usa il tempo residuo. La diagnostica comprende il tempo di costruzione e ricontrollo.

Il riuso è una preferenza spenta di default e ha un'efficacia limitata. Conserva sempre il menu di partenza se la qualità peggiora o il budget sfora. Sull'ultimo banco ha migliorato 3 coppie su 35 (P18, P22, P25), con 2 ingredienti distinti e 100,75 g di avanzi in meno in totale. Questi numeri valgono solo per i 19 alimenti con confezione documentata in `dati/confezioni-riuso.json`. Circa 160 alimenti senza formato documentato non sono misurati. Non promettere riduzioni di ingredienti o avanzi.

`diagnostica.riuso_ingredienti` registra ingredienti prima/dopo, avanzi stimati delle confezioni prima/dopo, durata ed esito del tentativo. La misura assume confezioni intere del formato documentato. Quantità già in dispensa e formati diversi cambiano gli avanzi effettivi. `household_size`, se presente nel profilo, moltiplica solo le quantità usate per questa misura della spesa; il piano nutrizionale resta individuale.

La funzione è disattivata quando il campo non è presente, per consentire il confronto con la generazione iniziale. Il [contratto dei risultati](../../docs/contratto-risultati.md#riuso-degli-ingredienti) descrive i campi e il ricontrollo del budget.
