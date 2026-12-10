# Fonti delle ricette italiane moderne

Il file `ricette-moderne.jsonl` contiene 278 righe raccolte per questo confronto. Sono 274 titoli distinti dopo la deduplicazione per nome normalizzato, 239 con famiglie di ingredienti riconosciute. La soglia di 5.000 ricette resta lontana. Nessuna fonte raccolta riporta il conteggio dei voti per singola ricetta.

| Fonte | Righe | Contenuto e licenza |
|---|---:|---|
| GRANITA, con ricette di GialloZafferano | 101 | Tutte le ricette compilate. Le quantità sono classi di peso relativo. Fossemò, Mignosi, Raggioli, Spezialetti e D’Asaro, CC BY 4.0. [Record Zenodo](https://zenodo.org/records/21068569) |
| Open Data Trentino | 49 | Tutto il CSV delle ricette tipiche, con ingredienti e quantità quando pubblicate. CC0 1.0. [CSV ufficiale](https://dati.trentino.it/it/dataset/ricette-tipiche-trentine/resource/02b7405b-4d74-474f-b521-e133de52cc2c) |
| Regione Puglia e ARET-Pugliapromozione | 25 | Ricette tipiche estratte dal CSV delle risorse territoriali. Escluse 193 voci di prodotti singoli. CC BY 4.0. [CSV ufficiale](https://dati.puglia.it/v2/dataset/prodotti-tipici-e-ricette/risorsa/29892636-33b4-4124-9b3b-893bf059cc84) |
| Comune di Apiro, Open Data Regione Marche | 35 | Titoli e link. Esclusi dal confronto per famiglie perché il CSV non riporta gli ingredienti. CC BY 4.0. [Dataset ufficiale](https://www.dati.gov.it/node/view-dataset/dataset?id=8e14b767-62ce-40b5-8897-b44c90988230) |
| Wikibooks, Libro di cucina | 68 | Campione italiano da 200 pagine dell’indice, con attribuzione ai contributori tramite gli URL delle ricette. CC BY-SA 4.0. Richieste distanziate di almeno 1,1 s. [Indice](https://it.wikibooks.org/wiki/Libro_di_cucina) · [robots.txt](https://it.wikibooks.org/robots.txt) · [Termini](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use) |

I dati delle fonti sono stati adattati mantenendo titolo, ingredienti, quantità disponibili, URL e attribuzione. Il campo dei voti è vuoto quando la fonte non pubblica il conteggio. Le licenze restano quelle indicate per le singole fonti.

Il CREA IV SCAI fornisce un controllo di contesto sui consumi, a partire da 1.969 partecipanti rilevati fra 2017 e 2020. A colazione i cereali e derivati forniscono il 54–60% dell’energia secondo l’età, e latte e derivati il 20–30%. A pranzo pasta e pane insieme forniscono circa il 60% dell’energia del gruppo cereali negli adulti e anziani. Sono dati per gruppi alimentari e occasioni di consumo. [CREA IV SCAI](https://www.crea.gov.it/web/alimenti-e-nutrizione/-/iv-scai-studio-sui-consumi-alimentari-in-italia)

## Fonti saltate

- Fatto in casa da Benedetta vieta l’estrazione automatizzata. Sale&Pepe riserva il text e data mining senza autorizzazione. Editoriale Domus richiede l’autorizzazione scritta per la riproduzione dei contenuti del Cucchiaio d’Argento. [Benedetta](https://digital.mondadori.it/docs/benedetta/condizioni-uso.html) · [Sale&Pepe](https://www.salepepe.it/note-legali/) · [Editoriale Domus](https://www.edidomus.it/policy/all-rights-reserved.html)
- I robots.txt di Misya, Cookist e Ricette della Nonna sono stati verificati con richieste in sola lettura. I termini d’uso ufficiali non sono stati trovati, quindi la raccolta è stata saltata. [Misya](https://www.misya.info/robots.txt) · [Cookist](https://www.cookist.it/robots.txt) · [Ricette della Nonna](https://www.ricettedellanonna.net/robots.txt)
- Per GialloZafferano è stata usata la pubblicazione su Zenodo. La raccolta diretta dei conteggi è stata saltata per le condizioni di partecipazione e il blocco di GPTBot. [Condizioni GialloZafferano](https://digital.mondadori.it/docs/giallozafferano/condizioni_di_partecipazione.html) · [robots.txt](https://ricette.giallozafferano.it/robots.txt)
- Il dataset HF di KanuSaru elenca 5.940 ricette attribuite a GialloZafferano senza una licenza dei dati verificabile e senza conteggi dei voti. Per tastyR manca una licenza dei dati Allrecipes separatamente verificata. Il dataset mediterraneo Zenodo non identifica un sottoinsieme italiano verificabile. [KanuSaru](https://huggingface.co/datasets/KanuSaru/italian-recipes) · [tastyR](https://cran.r-universe.dev/tastyR/doc/manual.html) · [Dataset mediterraneo](https://zenodo.org/records/17358497)

## Come leggere il confronto

`python3 -B ricette-fonti/script/popolarita.py` ricostruisce le 520 righe di `popolarita-piatti.csv`, usando la ricetta aggiornata per i piatti corretti il 10 dicembre e la versione del «prima» per i due piatti di riso rimossi. I 36 dolci sono marcati separatamente. Di questi, 32 appartenevano al perimetro del «prima» e quattro erano solo nel CSV della fase 3.

Per le ricette con ingredienti identificabili il confronto usa tipo e famiglie principali. Richiede due famiglie condivise per un piatto con due o tre famiglie principali e una per un piatto che ne ha una sola. Le quantità non confrontabili vengono usate come indizi di ordinamento, con le famiglie dubbie lasciate fuori. Si deduplicano i titoli normalizzati e si conserva al massimo un conteggio per fonte e titolo. Le varianti con titoli diversi possono restare distinte.

COMUNE include pronti e componibili previsti dal brief. Le altre ricette richiedono tre corrispondenze con voti per COMUNE e una o due per POCO COMUNE. Una corrispondenza senza voti resta NON VALUTABILE. NON TROVATO indica che il confronto non ha trovato una corrispondenza nel campione.

La raccolta per fonte e la verifica degli ingredienti sono state eseguite da agenti GPT-6 Luna. Il controllo indipendente è stato affidato al ruolo revisore con GPT-6.2 Sol. Codex ha integrato i dati e svolto correzioni e banco. Sonnet non è tra i modelli disponibili in questa sessione.

## Controllo indipendente

Il revisore ha verificato 100 abbinamenti di ingredienti. Ha trovato 4 errori certi e 6 casi dubbi. Sono stati corretti tuorli, albume, pomodori pelati e il doppio conteggio dell’alternativa acciughe o pasta di acciughe. I casi dubbi rimangono nel perimetro di verifica.
Nel campione di 20 COMUNE, tutti erano pronti o componibili. Nel campione di 20 NON TROVATO è emerso un falso negativo per Uvetta e noci, poi riclassificato come spuntino pronto. Il revisore ha trovato riscontri fuori dal campione anche per Insalata di finocchi e arance e Merluzzo al cartoccio con pomodorini e olive. [Comune di Cinisello Balsamo](https://www.comune.cinisello-balsamo.mi.it/IMG/pdf/ricette_contorni.odp.pdf#page=7) · [ASL Roma 2](https://www.aslroma2.it/attachments/article/903/Le%20ricette%20per%20la%20salute.pdf#page=140)
Il campione era stato congelato prima delle ultime correzioni, con seme 101 per classe.

| Classe del campione | ID | Nome |
|---|---|---|
| COMUNE | `d1000001-0000-0000-0000-000000000010` | Yogurt di soia con frutta |
| COMUNE | `b4a00001-0000-0000-0000-000000000002` | Pane con albicocche |
| COMUNE | `cccccccc-0000-0000-0000-000000000001` | Yogurt e mela |
| COMUNE | `c0000001-0000-0000-0000-000000000008` | Pane con mela e cannella |
| COMUNE | `c4000001-0000-0000-0000-000000000012` | Yogurt con uvetta e nocciole |
| COMUNE | `80a59d9d-562c-4d32-b939-4432b02393ea` | Yogurt di soia con frutta e semi |
| COMUNE | `f4000001-0000-0000-0000-000000000008` | Pane tostato con mandorle e banana |
| COMUNE | `c5000001-0000-0000-0000-000000000005` | More fresche |
| COMUNE | `b4a00001-0000-0000-0000-000000000006` | Fette biscottate con prugne |
| COMUNE | `e0d04f92-2280-4eaf-9704-027b1f50d34e` | Bevanda vegetale con fiocchi di mais senza glutine |
| COMUNE | `b4a00001-0000-0000-0000-000000000007` | Yogurt con cereali e pesche |
| COMUNE | `b5a00001-0000-0000-0000-000000000010` | Yogurt con prugne e mandorle |
| COMUNE | `c5000001-0000-0000-0000-000000000003` | Lamponi freschi |
| COMUNE | `f5000001-0000-0000-0000-000000000007` | Yogurt con banana e mandorle |
| COMUNE | `c0000001-0000-0000-0000-000000000005` | Yogurt con mandorle e miele |
| COMUNE | `c4000001-0000-0000-0000-000000000006` | Pane con miele e noci |
| COMUNE | `96de5354-7b07-4f5c-8f1e-2f9a2231cc14` | Fiocchi d'avena |
| COMUNE | `b5a00001-0000-0000-0000-000000000002` | Albicocche e mandorle |
| COMUNE | `a5900001-0000-0000-0000-000000000011` | Ananas con mandorle |
| COMUNE | `a4900001-0000-0000-0000-000000000003` | Cornflakes con uva |
| NON TROVATO | `c3000001-0000-0000-0000-000000000012` | Funghi champignon trifolati |
| NON TROVATO | `7c2eee64-043b-459d-bdaa-85f6e4da55e5` | Tacchino e verza in padella |
| NON TROVATO | `c2000001-0000-0000-0000-000000000058` | Merluzzo con indivia e timo |
| NON TROVATO | `b29d57e7-db25-4cdf-8329-e275de84c7eb` | Ceci e patate in umido |
| NON TROVATO | `c0000004-0000-0000-0000-000000000003` | Mela cotta con cannella |
| NON TROVATO | `25090ed6-64bc-5835-b8ec-4bb6ac3a28f7` | Borlotti con bietole al limone |
| NON TROVATO | `e1111111-0000-0000-0000-000000000001` | Farro con verdure e carciofi |
| NON TROVATO | `c1000001-0000-0000-0000-000000000036` | Polenta con verdure al forno |
| NON TROVATO | `8aff5843-2bf3-4f78-acc3-49d05945d35d` | Spinaci e uova in padella |
| NON TROVATO | `c5000001-0000-0000-0000-000000000012` | Uvetta e noci |
| NON TROVATO | `8d57b79e-34d4-40e6-80a3-581f86bc4dac` | Pollo alle erbe con broccoli |
| NON TROVATO | `a3900001-0000-0000-0000-000000000008` | Insalata di finocchi e arance |
| NON TROVATO | `c1000001-0000-0000-0000-000000000005` | Riso con lupini e verdure |
| NON TROVATO | `ecddb9b8-6aaf-44de-aebc-fee009e7a509` | Lenticchie e spinaci in padella |
| NON TROVATO | `874c343d-ca14-4d9e-bdd9-c95f002c7666` | Merluzzo al cartoccio con pomodorini e olive |
| NON TROVATO | `ae6cec5d-7cab-4030-b956-cdd0bc49e8c4` | Patate schiacciate all'olio e prezzemolo |
| NON TROVATO | `be1f3dbc-88b4-420e-8d41-8827fd93a4ce` | Baccalà con patate |
| NON TROVATO | `2b32550a-6d31-497f-a92c-89138f66f491` | Fagioli e cavolo riccio in padella |
| NON TROVATO | `a1900001-0000-0000-0000-000000000013` | Farro con sedano e carote |
| NON TROVATO | `7b13a60b-59b2-49ba-8abe-dd5c6444b399` | Tonno e fagioli con rucola |
