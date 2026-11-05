# Riuso degli ingredienti — preferenza facoltativa

La richiesta di generazione accetta `riuso_ingredienti: true`. Il servizio prima trova una settimana valida e poi cerca di ridurre gli ingredienti diversi. A parità di numero cerca di usare per intero gli alimenti con `unita: "pezzi"` e `peso_pezzo_g` disponibile. Confezioni, barattoli e mazzi non vengono trattati come singoli pezzi da finire.

È una preferenza. Le ricette principali rimangono quelle del piano iniziale, comprese le portate del piatto unico: così il riuso non riduce la diversità dei principali fra semi e settimane. La ricerca riguarda gli altri piatti e le quantità, privilegiando gli alimenti già presenti. I blocchi continuano a valere. Non si modificano nutrienti, soglie o ingredienti delle ricette.

Il servizio accetta il risultato soltanto se migliora il conteggio o, a conteggio uguale, il resto nominale dei pezzi. Ricontrolla varietà per tipo di piatto, voto salute, quota integrale, indicatori giornalieri e micronutrienti noti rispetto agli obiettivi. Non aumenta carni trasformate o rosse, la quota di grammi ignoti o gli alimenti a pezzi senza peso misurabile. Gli eventuali dati mancanti non diventano un risparmio.

In assenza di un miglioramento confermato restituisce esattamente il menu iniziale. Non concede allentamenti e non dichiara impossibilità a causa dell’ottimizzazione. La ricerca ha al massimo2,5s e usa soltanto il tempo rimasto nel limite della generazione.

`diagnostica.riuso_ingredienti` registra ingredienti prima/dopo, resto nominale prima/dopo, durata ed esito del tentativo. Il resto è una misura nominale, non una quantità di cibo certamente sprecata: i pezzi reali hanno pesi diversi. `household_size`, se presente nel profilo, moltiplica solo le quantità usate per questa misura della spesa; il piano nutrizionale resta individuale.

La funzione è disattivata quando il campo non è presente, per consentire il confronto con la generazione iniziale. L’app futura potrà inviarlo automaticamente. Nessun collegamento è stato aggiunto. Misure effettive e limiti del miglioramento sono nel resoconto della notte.
