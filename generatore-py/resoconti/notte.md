# Notte — avanzamento del5novembre2026

Il lavoro prosegue. Database mai contattato né scritto in questa modalità;server.js,genera.js eapp invariati. Caffeinate attivo per il lavoro in corso.

- PARTE0già completata,non rifatta.
- PARTE1offline completata:2G,backup e verifica indipendente;calcio/ferro/zinco coperti sul99,98%dei grammi;folati sul99,53%ma solo misurati per due alimenti obbligatori ancora senza dato.
- PARTE2completata:giudice a livelli,52estremi,criteri congelati.
- PARTE3implementata e banco completo264esecuzioni registrato:29/36profili e43/52estremi passano tutti i semi;0errori;28singole ricerche ancora inconcluse. K4FALSO.
- Varietà:P21,E10,E15,E24sotto50%in almeno una coppia di semi. P95circa20,19s,da correggere. K5FALSO.
- PARTE4avviata:65536combinazioni dei filtri finiti e11206656casi con tutti i minuti10–180;2016famiglie e917504relazioni di monotonia verificate. Il minimo esatto dei nuovi piatti e la verifica con catalogo fittizio non sono ancora completati. K6FALSO.
- FASE2preparata soltanto nell'adattatore Cook offline:2test passano usando il validatore originale e0connessioni. Piatti nuovi0,scartati0,correzioni ricette0;2Hnon ancora costruita.
- FASE3su2Hnon eseguita.
- FASE4:documentato il passaggio del fabbisogno aggiornato;blocchi,sostituzioni,storico,riuso e prova di calibrazione ancora da completare.
- FASE5:1000profili casuali riproducibili preparati,seme20261105,data fissa;2test di rappresentabilità e riproducibilità passano. Banco1000e coppie esaustive ancora da eseguire.

Prove mirate:12testPython,9testgiudiceA-B,2testCookoffline,2testprofili casuali passano. I25test storici non ancora migrati restano segnalati;non sono stati nascosti.

Decisioni registrate integralmente in decisioni-notte.md;nel resoconto di chiusura saranno riportate anche qui.

Ripresa operativa attuale:ridurre i timeout senza cambiare i criteri;completare le prove minime per i casi strutturali(E29)e per gli estremi;poi correggere varietà,finirePARTE4e procedere con i lotti offline2H. Le richieste di sviluppo e i dati intermedi restano nello spazio work/della chat.

## Aggiornamento dopo la continuazione

Regressione1328:60esecuzioni,13/20profili passano tutti i semi,7falliscono,0errori. Tutti gli8profili ordinari selezionati passano. E29 è ricontrollato separatamente senza rigenerare:tre prove minime accettate in7,47–7,58s;il precedente archivio mantiene i timeout. Restano E01,E05,E06,E23,E51,E52 da risolvere.

Varietà corretta nei tre casi residui:nel banco1600 tutti e9i piani passano,diversità minima P21=64,3%,E10=50%,E24=50%. Da rifare il banco completo sul codice aggiornato.23test mirati Python passano. La ripetizione isolata dei due test storici falliti per tempo è passata;non equivale a una nuova esecuzione completa della suite storica.

Banco1604 completo sul codice1a7bdb2:33/36profili passano,3falliscono(P05/101,P15/202,P35/202,UNKNOWN),0errori. P95=18,44s,massimo19,79s. Nei33profili riusciti la varietà tra i tre semi è≥50%. ProvaP04 tra settimane:14principali nuovi su14,0ripetuti,tutti i criteri passano. Calibrazione:richiesta2250con vecchio profilo2400,media ottenuta2220,02kcal,criteri passati. Esiti completi conservati.

Preparazione lotti:validatore,backup e costruttore2Hofflinesu file più verifica indipendentePython;12test passano. Nessun piatto effettivo ancora aggiunto,nessuna2Hcreata. La preparazione non concludeFASE2.

## Revisione dei dati del sale

Il banco1649ha concluso36/36profili ordinari con tutti i semi e0errori,sulla vecchia2G. Non lo considero una certificazione sanitaria della revisione:il riesame con i valori corretti trova47giorni con sale noto≥5g e54giorni con sale non verificabile dei lupini.

Nuova fotografia2G-revisione-sale,hasha1d9f45b15afe4bb6f344449b5e34f52ef98ac1b80c84659ef0e0ddc1676649e:sei valori del sale ricalcolati da fontiUSDA,un riferimento del pepe corretto,tre succhi esclusi dai componenti di frutta fresca,sale dei lupini in salamoiaNULLcon sospensione esplicita delle ricette.2Goriginale eR1immutati. Verifica indipendente positiva,28testPython mirati e13test della filiera offline passano. Il banco definitivo deve ripartire da questa revisione.

Il banco sui dati del sale rivisti è completo:1717ordinari34/36con2ricercheUNKNOWN,0errori;1735estremi35/52PASSA,1impossibile dimostrato(E29),16FALLISCE,con2abortC++. P95ordinari15,41s,max19,77s;estremi19,77s,max24,55s(sui154piani restituiti). La regressione2103disattiva repair_hint:0abortsu6prove,restano ricerche inconcluse. Le soglie non sono cambiate.

Preparato il primo lotto reale di20ricette (10fredde,10calde),0scarti,0correzioni di ricette esistenti. Tutte20passano Cook,ruoli,voto econtrolli automatici;nessun alimento nuovo.2Hdi prova SHA d856c58196513c63632aa24d8046327d2132e34a142e7eed41684ba69d894766,verifica indipendente positiva. Rimangono carenze di6principali rapidi e2colazioni nel censimento dei filtri;non è il minimo globale.
