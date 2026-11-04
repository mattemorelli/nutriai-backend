# Micronutrienti — stop della PARTE 1.1

Esecuzione proseguita il 5 novembre 2026. Decisioni e correzioni del brief: 4 novembre 2026.

Il brief impone di fermarsi se la copertura di calcio, ferro, zinco o folati è inferiore al 90%. La copertura verificata dei dati raccolti non raggiunge quella soglia. La migrazione non è stata eseguita.

Il denominatore comprende i 215 alimenti distinti usati nei 487 piatti ammessi nel mercato italiano: 329 Italia e 158 mediterraneo_generico/neutro. Il controllo del perimetro del generatore restituisce gli stessi 487 piatti; non sono stati inclusi altri paesi nel denominatore.

| Nutriente | Verificati | Alimenti del perimetro | Copertura | Mancanti | Altri alimenti da documentare per arrivare al 90% |
| --- | --- | --- | --- | --- | --- |
| Calcio | 187 | 215 | 86.98% | 28 | 7 |
| Ferro | 184 | 215 | 85.58% | 31 | 10 |
| Zinco | 172 | 215 | 80.00% | 43 | 22 |
| Folati (DFE) | 157 | 215 | 73.02% | 58 | 37 |

## Fonti e metodo

- USDA SR Legacy, release aprile 2018: archivio ufficiale scaricato da https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_json_2018-04.zip e indicizzato per FDC ID. La disponibilità del download è verificabile in https://fdc.nal.usda.gov/download-datasets/ .
- CREA, Tabelle di composizione 2019: indice ufficiale di 900 alimenti da https://www.alimentinutrizione.it/tabelle-nutrizionali/ricerca-per-alimento . Le ricerche pubbliche per nutriente forniscono codice alimento, codice nutriente e valore per 100 g; sono conservate con hash e indirizzo di provenienza.
- Prima si verificano gli ID FDC espliciti; poi gli abbinamenti espliciti per identità e stato dell'alimento; per gli alimenti italiani senza equivalente USDA certo, la scheda CREA. Le stime da un alimento simile sono separate, marcate e motivate per ogni valore.
- La ricerca per somiglianza dei macronutrienti è stata usata per trovare candidati, non come prova dell'identità dell'alimento. Codici errati, fortificazione non specificata, miscele senza proporzioni e stato fresco/secco ambiguo non sono stati risolti inventando un valore.
- Per USDA i folati usano il nutriente 1190, Folate DFE. Per CREA, ove disponibile, 1 µg di folato naturale equivale a 1 µg DFE negli alimenti non fortificati della scheda standard. Se la conversione non è certa, il valore resta NULL.
- I valori assenti sono NULL. Non sono zeri nutrizionali. Gli unici zeri conteggiati provengono dalle fonti ufficiali.
- La verifica indipendente in Node.js riconta gli alimenti e confronta direttamente 700 valori obbligatori con i JSON originali, senza importare il programma di staging. Sei di questi valori sono zeri presenti nelle fonti.

La copertura qui riportata è quella degli abbinamenti verificati in questa esecuzione. Non dimostra che un valore manchi in ogni altra fonte esistente. I collegamenti non risolti restano distinguibili dai nutrienti non pubblicati nella scheda scelta. La soglia non viene aggirata assegnando automaticamente valori da un altro alimento.

## File di prova

- micronutrienti-staging.json: tutti i 215 alimenti, valori per campo, provenienza, unità, stima e ragione della mancanza; nessun dato di questo file è stato scritto nel database.
- micronutrienti-collegamenti.json: abbinamenti espliciti alle schede ufficiali.
- copertura-micronutrienti.json: numeratore, denominatore ed elenco esatto delle mancanze per ciascuno dei quattro nutrienti obbligatori.
- verifica-indipendente-copertura.json: esito del ricontrollo indipendente.
- fonti-micronutrienti/: risposte ufficiali CREA e sottoinsieme degli originali USDA impiegati; manifest con URL, SHA-256 e date di acquisizione ricavabili dai file di lavoro.

## Alimenti senza valore verificato, per nutriente

### Calcio

| food_id | Alimento | Motivo della mancata verifica |
| --- | --- | --- |
| aceto_vino_it | Aceto di vino | Nessun collegamento accettato in questa esecuzione. Colore/tipo del vino non specificato; non scegliere un aceto diverso perché numericamente simile. |
| anatra_petto_it | Petto di anatra | Nessun collegamento accettato in questa esecuzione. Petto: stato della pelle non specificato; schede USDA specifiche del petto sono cotte, non trasferibili a crudo senza una conversione documentata. |
| couscous_integrale_it | Couscous integrale | Nessun collegamento accettato in questa esecuzione. USDA/CREA disponibili per couscous generico; integrale non identificato in modo certo. |
| crema_riso_it | Crema di riso, in polvere | Nessun collegamento accettato in questa esecuzione. Prodotto in polvere non identificato né fortificazione documentata; prodotto branded CREAM OF RICE non equivalente certo. |
| fiocchi_mais_sg_it | Fiocchi di mais senza glutine | Nessun collegamento accettato in questa esecuzione. Prodotto SG e fortificazione non identificati; non trasferire valori da corn flakes branded. |
| friselle_it | Friselle | Nessun collegamento accettato in questa esecuzione. Nessuna scheda CREA/USDA esatta con ricetta e stato documentati. |
| frutti_bosco_it | Frutti di bosco | Nessun collegamento accettato in questa esecuzione. Miscela senza proporzioni dichiarate; nessuna media arbitraria delle singole bacche. |
| granchio_it | Granchio | Nessun collegamento accettato in questa esecuzione. Specie non specificata; più schede USDA con minerali molto diversi. |
| kale_it | Cavolo riccio | Nessun collegamento accettato in questa esecuzione. Record USDA presente con revisione compositiva diversa; abbinamento da riesaminare prima di aggiungere micronutrienti. |
| latte_mandorla_it | Latte di mandorla | Nessun collegamento accettato in questa esecuzione. Fortificazione e zuccheratura non specificate; il calcio non può essere preso da una bevanda fortificata arbitraria. |
| maggiorana_it | Maggiorana | Nessun collegamento accettato in questa esecuzione. Dichiarata fresca; USDA soltanto secca e fonte CREA specifica non trovata. Nessuna conversione senza fattore. |
| manzo_magro_arg_it | Manzo magro | Nessun collegamento accettato in questa esecuzione. Taglio e grado di grasso del manzo argentino non identificati con certezza. |
| marmellata_it | Marmellata | Nessun collegamento accettato in questa esecuzione. Frutto/ricetta non specificati; scheda jams and preserves è una media non identificabile col prodotto. |
| orata_it | Orata | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pane_carasau_it | Pane carasau | Nessun collegamento accettato in questa esecuzione. Scheda specifica CREA/USDA non trovata nelle fonti consultate; non usare cracker o pretzel. |
| pane_senza_glutine_it | Pane senza glutine | Nessun collegamento accettato in questa esecuzione. Ricetta del pane SG non definita: riso,mais,tapioca e fortificazione cambiano i micronutrienti. |
| pasta_integrale_it | Pasta integrale | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| platessa_it | Platessa | Nessun collegamento accettato in questa esecuzione. Specie di flatfish non specificata; evitare halibut/pike numericamente vicini. |
| sardine_it | Sardine | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| scalogno_it | Scalogno | Nessun collegamento accettato in questa esecuzione. Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| scampi_it | Scampi | Nessun collegamento accettato in questa esecuzione. Scheda precisa per scampo non trovata; non assimilare al granchio o al gambero senza una base documentata. |
| tacchino_macinato_it | Tacchino macinato | Nessun collegamento accettato in questa esecuzione. 93/7 dichiarato; la scheda generica ground turkey ha tenore di grasso diverso: occorre abbinamento certo. |
| uvetta_it | Uvetta | Nessun collegamento accettato in questa esecuzione. Varietà golden/dark non specificata; valore da identificare nella fonte originale. |
| vino_bianco_it | Vino bianco | Nessun collegamento accettato in questa esecuzione. Varietà non specificata; le corrispondenze numeriche non identificano un vitigno. |
| vitello_it | Vitello | Nessun collegamento accettato in questa esecuzione. Taglio non specificato; scheda USDA composite meat non collegabile con certezza al record italiano. |
| vitello_magro_it | Vitello magro | Nessun collegamento accettato in questa esecuzione. Fesa: scheda CREA trovata per filetto e USDA per altri tagli; non sostituire il taglio. |
| yogurt_soia_it | Yogurt di soia | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| zucca_delicata_it | Zucca delicata | Nessun collegamento accettato in questa esecuzione. Cultivar delicata senza scheda certa USDA/CREA; non usare squash generico senza giustificazione. |

### Ferro

| food_id | Alimento | Motivo della mancata verifica |
| --- | --- | --- |
| aceto_vino_it | Aceto di vino | Nessun collegamento accettato in questa esecuzione. Colore/tipo del vino non specificato; non scegliere un aceto diverso perché numericamente simile. |
| anatra_petto_it | Petto di anatra | Nessun collegamento accettato in questa esecuzione. Petto: stato della pelle non specificato; schede USDA specifiche del petto sono cotte, non trasferibili a crudo senza una conversione documentata. |
| cinghiale_it | Cinghiale | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| couscous_integrale_it | Couscous integrale | Nessun collegamento accettato in questa esecuzione. USDA/CREA disponibili per couscous generico; integrale non identificato in modo certo. |
| crema_riso_it | Crema di riso, in polvere | Nessun collegamento accettato in questa esecuzione. Prodotto in polvere non identificato né fortificazione documentata; prodotto branded CREAM OF RICE non equivalente certo. |
| fiocchi_mais_sg_it | Fiocchi di mais senza glutine | Nessun collegamento accettato in questa esecuzione. Prodotto SG e fortificazione non identificati; non trasferire valori da corn flakes branded. |
| friselle_it | Friselle | Nessun collegamento accettato in questa esecuzione. Nessuna scheda CREA/USDA esatta con ricetta e stato documentati. |
| frutti_bosco_it | Frutti di bosco | Nessun collegamento accettato in questa esecuzione. Miscela senza proporzioni dichiarate; nessuna media arbitraria delle singole bacche. |
| granchio_it | Granchio | Nessun collegamento accettato in questa esecuzione. Specie non specificata; più schede USDA con minerali molto diversi. |
| kale_it | Cavolo riccio | Nessun collegamento accettato in questa esecuzione. Record USDA presente con revisione compositiva diversa; abbinamento da riesaminare prima di aggiungere micronutrienti. |
| latte_mandorla_it | Latte di mandorla | Nessun collegamento accettato in questa esecuzione. Fortificazione e zuccheratura non specificate; il calcio non può essere preso da una bevanda fortificata arbitraria. |
| maggiorana_it | Maggiorana | Nessun collegamento accettato in questa esecuzione. Dichiarata fresca; USDA soltanto secca e fonte CREA specifica non trovata. Nessuna conversione senza fattore. |
| manzo_magro_arg_it | Manzo magro | Nessun collegamento accettato in questa esecuzione. Taglio e grado di grasso del manzo argentino non identificati con certezza. |
| marmellata_it | Marmellata | Nessun collegamento accettato in questa esecuzione. Frutto/ricetta non specificati; scheda jams and preserves è una media non identificabile col prodotto. |
| orata_it | Orata | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pane_carasau_it | Pane carasau | Nessun collegamento accettato in questa esecuzione. Scheda specifica CREA/USDA non trovata nelle fonti consultate; non usare cracker o pretzel. |
| pane_senza_glutine_it | Pane senza glutine | Nessun collegamento accettato in questa esecuzione. Ricetta del pane SG non definita: riso,mais,tapioca e fortificazione cambiano i micronutrienti. |
| passata_pomodoro_it | Passata di pomodoro | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| platessa_it | Platessa | Nessun collegamento accettato in questa esecuzione. Specie di flatfish non specificata; evitare halibut/pike numericamente vicini. |
| salvia_it | Salvia | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| sardine_it | Sardine | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| scalogno_it | Scalogno | Nessun collegamento accettato in questa esecuzione. Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| scampi_it | Scampi | Nessun collegamento accettato in questa esecuzione. Scheda precisa per scampo non trovata; non assimilare al granchio o al gambero senza una base documentata. |
| tacchino_macinato_it | Tacchino macinato | Nessun collegamento accettato in questa esecuzione. 93/7 dichiarato; la scheda generica ground turkey ha tenore di grasso diverso: occorre abbinamento certo. |
| uvetta_it | Uvetta | Nessun collegamento accettato in questa esecuzione. Varietà golden/dark non specificata; valore da identificare nella fonte originale. |
| vino_bianco_it | Vino bianco | Nessun collegamento accettato in questa esecuzione. Varietà non specificata; le corrispondenze numeriche non identificano un vitigno. |
| vitello_it | Vitello | Nessun collegamento accettato in questa esecuzione. Taglio non specificato; scheda USDA composite meat non collegabile con certezza al record italiano. |
| vitello_magro_it | Vitello magro | Nessun collegamento accettato in questa esecuzione. Fesa: scheda CREA trovata per filetto e USDA per altri tagli; non sostituire il taglio. |
| vongole_it | Vongole | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| yogurt_soia_it | Yogurt di soia | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| zucca_delicata_it | Zucca delicata | Nessun collegamento accettato in questa esecuzione. Cultivar delicata senza scheda certa USDA/CREA; non usare squash generico senza giustificazione. |

### Zinco

| food_id | Alimento | Motivo della mancata verifica |
| --- | --- | --- |
| aceto_vino_it | Aceto di vino | Nessun collegamento accettato in questa esecuzione. Colore/tipo del vino non specificato; non scegliere un aceto diverso perché numericamente simile. |
| anatra_petto_it | Petto di anatra | Nessun collegamento accettato in questa esecuzione. Petto: stato della pelle non specificato; schede USDA specifiche del petto sono cotte, non trasferibili a crudo senza una conversione documentata. |
| baccala_it | Baccalà | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| biscotti_secchi_it | Biscotti secchi | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| cinghiale_it | Cinghiale | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| couscous_integrale_it | Couscous integrale | Nessun collegamento accettato in questa esecuzione. USDA/CREA disponibili per couscous generico; integrale non identificato in modo certo. |
| crema_riso_it | Crema di riso, in polvere | Nessun collegamento accettato in questa esecuzione. Prodotto in polvere non identificato né fortificazione documentata; prodotto branded CREAM OF RICE non equivalente certo. |
| farina_00_it | Farina 00 | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| fave_it | Fave | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| fette_biscottate_it | Fette biscottate | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| fiocchi_mais_sg_it | Fiocchi di mais senza glutine | Nessun collegamento accettato in questa esecuzione. Prodotto SG e fortificazione non identificati; non trasferire valori da corn flakes branded. |
| friselle_it | Friselle | Nessun collegamento accettato in questa esecuzione. Nessuna scheda CREA/USDA esatta con ricetta e stato documentati. |
| frutti_bosco_it | Frutti di bosco | Nessun collegamento accettato in questa esecuzione. Miscela senza proporzioni dichiarate; nessuna media arbitraria delle singole bacche. |
| funghi_porcini_it | Funghi porcini | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| granchio_it | Granchio | Nessun collegamento accettato in questa esecuzione. Specie non specificata; più schede USDA con minerali molto diversi. |
| kale_it | Cavolo riccio | Nessun collegamento accettato in questa esecuzione. Record USDA presente con revisione compositiva diversa; abbinamento da riesaminare prima di aggiungere micronutrienti. |
| latte_mandorla_it | Latte di mandorla | Nessun collegamento accettato in questa esecuzione. Fortificazione e zuccheratura non specificate; il calcio non può essere preso da una bevanda fortificata arbitraria. |
| latte_soia_it | Latte di soia non zuccherato | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| maggiorana_it | Maggiorana | Nessun collegamento accettato in questa esecuzione. Dichiarata fresca; USDA soltanto secca e fonte CREA specifica non trovata. Nessuna conversione senza fattore. |
| manzo_magro_arg_it | Manzo magro | Nessun collegamento accettato in questa esecuzione. Taglio e grado di grasso del manzo argentino non identificati con certezza. |
| marmellata_it | Marmellata | Nessun collegamento accettato in questa esecuzione. Frutto/ricetta non specificati; scheda jams and preserves è una media non identificabile col prodotto. |
| mascarpone_it | Mascarpone | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| orata_it | Orata | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pane_carasau_it | Pane carasau | Nessun collegamento accettato in questa esecuzione. Scheda specifica CREA/USDA non trovata nelle fonti consultate; non usare cracker o pretzel. |
| pane_comune_crea | Pane | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pane_integrale_it | Pane integrale | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pane_senza_glutine_it | Pane senza glutine | Nessun collegamento accettato in questa esecuzione. Ricetta del pane SG non definita: riso,mais,tapioca e fortificazione cambiano i micronutrienti. |
| pangrattato_it | Pangrattato | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| passata_pomodoro_it | Passata di pomodoro | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| platessa_it | Platessa | Nessun collegamento accettato in questa esecuzione. Specie di flatfish non specificata; evitare halibut/pike numericamente vicini. |
| polenta_taragna_it | Farina di mais per polenta | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| rombo_it | Rombo | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| salvia_it | Salvia | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| savoiardi_it | Savoiardi | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| scalogno_it | Scalogno | Nessun collegamento accettato in questa esecuzione. Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| scampi_it | Scampi | Nessun collegamento accettato in questa esecuzione. Scheda precisa per scampo non trovata; non assimilare al granchio o al gambero senza una base documentata. |
| tacchino_macinato_it | Tacchino macinato | Nessun collegamento accettato in questa esecuzione. 93/7 dichiarato; la scheda generica ground turkey ha tenore di grasso diverso: occorre abbinamento certo. |
| uvetta_it | Uvetta | Nessun collegamento accettato in questa esecuzione. Varietà golden/dark non specificata; valore da identificare nella fonte originale. |
| vino_bianco_it | Vino bianco | Nessun collegamento accettato in questa esecuzione. Varietà non specificata; le corrispondenze numeriche non identificano un vitigno. |
| vitello_it | Vitello | Nessun collegamento accettato in questa esecuzione. Taglio non specificato; scheda USDA composite meat non collegabile con certezza al record italiano. |
| vitello_magro_it | Vitello magro | Nessun collegamento accettato in questa esecuzione. Fesa: scheda CREA trovata per filetto e USDA per altri tagli; non sostituire il taglio. |
| yogurt_soia_it | Yogurt di soia | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| zucca_delicata_it | Zucca delicata | Nessun collegamento accettato in questa esecuzione. Cultivar delicata senza scheda certa USDA/CREA; non usare squash generico senza giustificazione. |

### Folati (DFE)

| food_id | Alimento | Motivo della mancata verifica |
| --- | --- | --- |
| 172240 | Aceto di vino rosso | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| aceto_balsamico_it | Aceto balsamico | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| aceto_vino_it | Aceto di vino | Nessun collegamento accettato in questa esecuzione. Colore/tipo del vino non specificato; non scegliere un aceto diverso perché numericamente simile. |
| anatra_petto_it | Petto di anatra | Nessun collegamento accettato in questa esecuzione. Petto: stato della pelle non specificato; schede USDA specifiche del petto sono cotte, non trasferibili a crudo senza una conversione documentata. |
| baccala_it | Baccalà | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| biscotti_secchi_it | Biscotti secchi | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| branzino_it | Branzino | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| cinghiale_it | Cinghiale | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| cioccolato_fondente_it | Cioccolato fondente | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| cornflakes_it | Cornflakes | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| couscous_integrale_it | Couscous integrale | Nessun collegamento accettato in questa esecuzione. USDA/CREA disponibili per couscous generico; integrale non identificato in modo certo. |
| crema_riso_it | Crema di riso, in polvere | Nessun collegamento accettato in questa esecuzione. Prodotto in polvere non identificato né fortificazione documentata; prodotto branded CREAM OF RICE non equivalente certo. |
| fagioli_cannellini_it | Fagioli cannellini | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| fave_it | Fave | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| fette_biscottate_it | Fette biscottate | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| fiocchi_mais_sg_it | Fiocchi di mais senza glutine | Nessun collegamento accettato in questa esecuzione. Prodotto SG e fortificazione non identificati; non trasferire valori da corn flakes branded. |
| friselle_it | Friselle | Nessun collegamento accettato in questa esecuzione. Nessuna scheda CREA/USDA esatta con ricetta e stato documentati. |
| frutti_bosco_it | Frutti di bosco | Nessun collegamento accettato in questa esecuzione. Miscela senza proporzioni dichiarate; nessuna media arbitraria delle singole bacche. |
| funghi_porcini_it | Funghi porcini | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| granchio_it | Granchio | Nessun collegamento accettato in questa esecuzione. Specie non specificata; più schede USDA con minerali molto diversi. |
| kale_it | Cavolo riccio | Nessun collegamento accettato in questa esecuzione. Record USDA presente con revisione compositiva diversa; abbinamento da riesaminare prima di aggiungere micronutrienti. |
| latte_mandorla_it | Latte di mandorla | Nessun collegamento accettato in questa esecuzione. Fortificazione e zuccheratura non specificate; il calcio non può essere preso da una bevanda fortificata arbitraria. |
| latte_soia_it | Latte di soia non zuccherato | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| maggiorana_it | Maggiorana | Nessun collegamento accettato in questa esecuzione. Dichiarata fresca; USDA soltanto secca e fonte CREA specifica non trovata. Nessuna conversione senza fattore. |
| manzo_magro_arg_it | Manzo magro | Nessun collegamento accettato in questa esecuzione. Taglio e grado di grasso del manzo argentino non identificati con certezza. |
| marmellata_it | Marmellata | Nessun collegamento accettato in questa esecuzione. Frutto/ricetta non specificati; scheda jams and preserves è una media non identificabile col prodotto. |
| mascarpone_it | Mascarpone | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| nasello_it | Nasello | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| orata_it | Orata | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pane_carasau_it | Pane carasau | Nessun collegamento accettato in questa esecuzione. Scheda specifica CREA/USDA non trovata nelle fonti consultate; non usare cracker o pretzel. |
| pane_comune_crea | Pane | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pane_integrale_it | Pane integrale | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pane_senza_glutine_it | Pane senza glutine | Nessun collegamento accettato in questa esecuzione. Ricetta del pane SG non definita: riso,mais,tapioca e fortificazione cambiano i micronutrienti. |
| pangrattato_it | Pangrattato | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| passata_pomodoro_it | Passata di pomodoro | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pasta_integrale_it | Pasta integrale | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| pecorino_it | Pecorino | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| platessa_it | Platessa | Nessun collegamento accettato in questa esecuzione. Specie di flatfish non specificata; evitare halibut/pike numericamente vicini. |
| polenta_it | Polenta cotta | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| polenta_taragna_it | Farina di mais per polenta | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| ricotta_it | Ricotta | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| riso_basmati_it | Riso basmati | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| riso_venere_it | Riso venere | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| rombo_it | Rombo | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| salvia_it | Salvia | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| sardine_it | Sardine | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| savoiardi_it | Savoiardi | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| scalogno_it | Scalogno | Nessun collegamento accettato in questa esecuzione. Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| scampi_it | Scampi | Nessun collegamento accettato in questa esecuzione. Scheda precisa per scampo non trovata; non assimilare al granchio o al gambero senza una base documentata. |
| scarola_it | Scarola | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| tacchino_macinato_it | Tacchino macinato | Nessun collegamento accettato in questa esecuzione. 93/7 dichiarato; la scheda generica ground turkey ha tenore di grasso diverso: occorre abbinamento certo. |
| uvetta_it | Uvetta | Nessun collegamento accettato in questa esecuzione. Varietà golden/dark non specificata; valore da identificare nella fonte originale. |
| vino_bianco_it | Vino bianco | Nessun collegamento accettato in questa esecuzione. Varietà non specificata; le corrispondenze numeriche non identificano un vitigno. |
| vitello_it | Vitello | Nessun collegamento accettato in questa esecuzione. Taglio non specificato; scheda USDA composite meat non collegabile con certezza al record italiano. |
| vitello_magro_it | Vitello magro | Nessun collegamento accettato in questa esecuzione. Fesa: scheda CREA trovata per filetto e USDA per altri tagli; non sostituire il taglio. |
| vongole_it | Vongole | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| yogurt_soia_it | Yogurt di soia | Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0. |
| zucca_delicata_it | Zucca delicata | Nessun collegamento accettato in questa esecuzione. Cultivar delicata senza scheda certa USDA/CREA; non usare squash generico senza giustificazione. |

## Effetto dello stop

- Nessuna ALTER TABLE, UPDATE o altra scrittura nel database.
- Nessun backup di migrazione o fotografia 2G: non essendoci una transazione da eseguire, questi passaggi non sono stati avviati.
- Attrezzi, freddo e componente_colazione non aggiunti al database; le parti 1.2–1.4 restano da eseguire.
- Banco, soglie e generatore invariati. Parti 2–4 non avviate.
- Nessuna rivalutazione dell'archivio 2026-11-04-1744, nessun nuovo profilo estremo e nessuna esecuzione con i semi 101/202/303.
- Non è stato calcolato il numero minimo di ricette nuove; non è stata eseguita una verifica con piatti fittizi.

FINE BLOCCO A-B
