# Blocco A-B — stato verificabile del 5 novembre 2026

Il blocco non è ancora concluso. Il riferimento corrente è la fotografia offline `banco/catalogo/2026-11-05-2G-revisione-sale.json`, SHA-256 `a1d9f45b15afe4bb6f344449b5e34f52ef98ac1b80c84659ef0e0ddc1676649e`. Il nuovo banco completo è in corso. Database, app, server.js e genera.js non sono stati modificati.

| Condizione | Stato | Prova e limite |
| --- | --- | --- |
| K1 — inventario | VERO | PARTE 0 già committata in aad21ed; inventario, spazio, catalogo e fonti in fase-A. Non rifatta. |
| K2 — dati | VERO nella modalità offline autorizzata | Fotografia 2G originale conservata, backup e verifica indipendente; revisione del sale verificata separatamente. Calcio, ferro e zinco noti sul 99,97773% dei grammi e su tutti gli alimenti obbligatori. Folati 99,52563%, ma due obbligatori senza dato: solo misurati con avviso, come autorizzato. Nessuna connessione DB. |
| K3 — banco a livelli | VERO | Soglie v4, 52 estremi, 36 profili originali intatti. Criteri congelati prima del generatore; hash R1 ricontrollati e invariati. |
| K4 — zero fallimenti | FALSO | Il banco sui dati rivisti non è ancora concluso. I risultati sui dati precedenti non certificano il sale corretto. |
| K5 — varietà e tempi | FALSO | Test funzionale tra settimane P04: 14 principali nuovi su 14. Il controllo indipendente di tutti i semi sul banco storico1649 trova P20 sotto50%; da verificare nuovamente sulla revisione. Tempi e riproducibilità dell'intero banco corrente da consolidare. |
| K6 — minimo esatto e verifica | FALSO | Censiti i filtri finiti, ma mancano tutte le altre coppie, quote su due settimane, AR nei casi più stretti, minimo globale e banco con catalogo fittizio. |

## Dati e salute

La PARTE 1 ha aggiunto micronutrienti e provenienze, zuccheri liberi, attrezzi, freddo e componenti della colazione su una copia offline. Le alternative vegetali sono non arricchite. I valori ignoti restano NULL; i totali dei micronutrienti sono minimi noti, con la quota di grammi non verificabili. Folati, B12, iodio, vitamina D ed EPA+DHA producono gli avvisi previsti. Nessun altro nutriente è stato declassato sulla base di un timeout.

Un controllo successivo ha trovato errori nei dati preesistenti del sale. La revisione corregge sei valori da sodio USDA ×2,5, il riferimento del pepe e i tre succhi che erano componenti di frutta fresca. I componenti ammessi diventano54. Il sale dei lupini in salamoia non è quantificato dalla fonte disponibile: NULL e sospensione esplicita delle ricette, senza inventare una riduzione da risciacquo. Il loader conserva l'elenco delle ricette escluse. La vecchia fotografia rimane identica.

Fonti: [OMS Healthy diet,26gennaio2026](https://www.who.int/news-room/fact-sheets/detail/healthy-diet), USDA SR Legacy2018-04 con codice per alimento, [CREA004600](https://www.alimentinutrizione.it/tabelle-nutrizionali/004600). La scheda CREA non pubblica sodio per i lupini ammollati. I dettagli e i controlli numerici sono in fase-A/audit-sale-fonti-AB.json, revisione-sale-AB.json, fonti-sale-USDA-AB.json e verifica-indipendente-revisione-sale.json. L'audit automatico del sale ha confrontato45alimenti con un codice esplicito: non è una verifica completa di tutti i macro del catalogo.

## Generatore e banco

Il servizio Python applica i limiti giornalieri, il calendario, gli attrezzi, la colazione componibile e il modello freddo_veloce. Una ricerca UNKNOWN resta inconclusa e viene bocciata; non autorizza concessioni. La scala degli allentamenti conserva l'ordine approvato e richiede nuclei minimi ricontrollati. Per E29 è stata dimostrata sul catalogo precedente l'incompatibilità minima fra avanzi e ripetizioni; i tre replay separati passano. Anche questa prova deve essere ricontrollata sulla revisione.

| Archivio | Perimetro | Risultato storico | Significato |
| --- | --- | --- | --- |
| 0140 /0203 | 36profili+52estremi ×3semi,vecchia2G | 29/36 e43/52;0errori | Primo banco completo;28ricerche inconcluse. |
| 1328 | 20profili di regressione ×3 | 13/20;0errori | Tutti gli8ordinari selezionati passano;E29poi ricontrollato separatamente. |
| 1604 | 36ordinari ×3,vecchia2G | 33/36;0errori | Tre ricerche scadute,poi corrette. |
| 1645 | P05,P15,P35 ×3 | 3/3;0errori | Punto iniziale energetico ripristinato. |
| 1649 | 36ordinari ×3,vecchia2G | 36/36;0errori | P95=14,05s,max18,64s;varietà35/36,P20sotto50%. |
| Banco corrente | 36ordinari+52estremi ×3,sale rivisto | In corso | Solo questo riferimento può sostenere la prossima certificazione. |

Le tabelle criterio per criterio restano negli archivi banco/risultati. Non sono stati sovrascritti gli esiti negativi. Il riesame del banco1649con il sale rivisto trova47giorni con totale noto≥5g e54giorni non verificabili per i lupini: il36/36storico non è una certificazione sanitaria della revisione. I casi sono elencati in resoconti/riesame-sale-banchi-2G.json.

## Copertura e piano di scrittura

Sulla revisione:65.536combinazioni dieta/allergeni/attrezzi,con tutti i minuti10–180,pari a11.206.656casi;2016famiglie e917.504relazioni di monotonia verificate.448ricette superano i filtri comuni. Le carenze peggiori sono6principali complessivi,26principali entro10min,10freddi veloci e2colazioni. Non vanno sommate: un piatto può coprire più carenze. Non è ancora il minimo globale.

Piatti nuovi accettati0;scartati0;ricette corrette0. Nell'audit originale434ricette hanno almeno un difetto certo. Preparati e provati validatore dei lotti, costruttore2Hcon backup e verifica indipendente:13test passano. Nessuna2Hancora creata e nessun lotto effettivo inserito.

## Verifiche e lavoro restante

28testPython mirati di dati e regole passano, più2test della misura indipendente della varietà.9test del giudiceA-B e2dei profili casuali erano già passati. La suite storica completaPython ha avuto53passati e2fallimenti di durata;entrambi passati nella ripetizione isolata. Nel bancoJavaScript storico34/59passano,25fixture precedenti da migrare: non sono nascosti e i criteri non sono stati indeboliti.

Restano da chiudere K4,K5,K6. Poi: lotti reali e correzioni fino alla copertura, banco2H e settimane leggibili, funzioniPython di blocco/sostituzione/storico/riuso, prova del contratto di calibrazione sui dati aggiornati, banco1000più coppie e semplificazione verificata. I1000profili casuali sono salvati,ma il banco grande non è stato eseguito. La documentazione di calibrazione esiste e il passaggio2250kcal contro vecchio profilo2400ha passato la prova funzionale sulla vecchia fotografia.

DA-FARE.md e decisioni-notte.md conservano problemi, opzioni e scelte. La relazione di chiusura della notte deve includere integralmente queste decisioni e il punto esatto di ripresa.
