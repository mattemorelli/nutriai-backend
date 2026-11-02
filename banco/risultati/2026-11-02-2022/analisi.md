# PARTE 2C — confronto con 2B

36 profili, semi 101/202/303, adattatore `vecchio`. Risultato: **0/36 promossi**, 36 falliscono, 0 impossibili dichiarati, 0 errori di esecuzione. Piani prodotti: **107/108** (2B: 104/108).

P07/303 non produce un piano: raggiunto il limite di passi, ricerca non esaurita. Non è una prova di impossibilità. P34 ora produce tre piani, tutti bocciati. I criteri non sono valutabili sui tentativi senza piano: uno zero di violazioni non certifica quel tentativo.

## Cambiamenti applicati

- Solo nel banco: nuovo riconoscimento del piatto unico; il principale deve contenere insieme proteina e base amidacea, con verdura dentro o nel contorno facoltativo. Un contorno proteico non convalida il pasto. Gli altri modelli e il massimo di due completi settimanali restano invariati.
- Otto assegnazioni per food_id: gallette di riso → fette_biscottate (30 g); bietola/pastinaca → verdura; grano saraceno/miglio/spelta → pasta_riso; crema di riso → cereali_colazione; latte di mandorla → latte. Fonte: decisione di progetto, 2 novembre 2026. Categorie allergeniche e ruoli del catalogo non modificati.
- Pranzo feriale 40 minuti, cena feriale dal profilo, weekend min(60, max(40, cena_min + 15)); colazione 15 e spuntino 10 invariati.
- Database: backup completo prima della scrittura, una transazione via db.js, verifica successiva 28/28 righe. 27 cambi paese, una rinomina italiana/inglese (sulla stessa riga già fra le 27), una rimozione di it dal Salmorejo. Totale 28 piatti distinti. Ingredienti, sei piatti protetti e hash degli altri dati controllati invariati. Il trigger interno ha aumentato automaticamente la versione catalogo da 36 a 39.
- Nessun piano o utente salvato. Nessun file fuori banco modificato; vecchie fotografie e risultati intatti. Test del banco: 25/25 superati. I 12 file ricette-cook già non tracciati restano esclusi dal commit.

Verifiche dettagliate: `../../backup/verifica-catalogo-2C.json` e `verifica-integrita.json`. Backup: `../../backup/catalogo-pre-2C.json`. SQL effettivamente eseguito: `../../backup/applica-catalogo-2C.sql`.

## Profili con almeno una violazione, su 36

| Criterio rigido | 2B | 2C |
|---|---:|---:|
| scelte_utente | 0 | 0 |
| calorie | 0 | 0 |
| proteine_minime | 0 | 0 |
| porzioni | 35 | 36 |
| olio | 35 | 36 |
| pane | 34 | 34 |
| sale | 0 | 0 |
| saturi | 0 | 0 |
| tempo | 35 | 31 |
| ripetizioni | 4 | 4 |
| solo_italia | 35 | 35 |
| quote | 35 | 36 |
| spuntini | 20 | 26 |
| modelli | 35 | 34 |

Il confronto combina le decisioni approvate e una fotografia diversa; non isola l’effetto della sola modifica del modello o del tempo. Inoltre in 2C ci sono tre piani valutabili in più. Fibra, obiettivo proteico, non graditi, diagnostica e attrezzi restano misure registrate, senza bocciatura; attrezzi non verificabili con i dati attuali.

## Pasti con modello non riconosciuto

**240** (2B: 269): 231 pranzi, 9 cene, in 34 profili. Le altre 24 violazioni di modelli sono settimane con troppi pasti completi.

| Composizione effettiva | Occorrenze | Esempi |
|---|---:|---|
| contorno + primo | 226 | Grano saraceno con carciofi + Zucchine e menta (P01/202, giorno 7); Orzo con cavolo rapa + Spinaci saltati (P01/303, giorno 6) |
| pane + secondo | 6 | Fettine di tacchino ai ferri + Pane (P23/202, giorno 4); Scaloppine di pollo al limone + Gallette di riso al sesamo (P23/303, giorno 5) |
| base amidacea + secondo | 3 | Fettine di tacchino ai ferri + Gallette di riso (P23/101, giorno 4); Fettine di tacchino ai ferri + Gallette di riso (P23/303, giorno 4) |
| contorno proteico + primo | 2 | Farro perlato con pomodoro + Taccole saltate (P06/303, giorno 4); Pasta con zucchine e mandorle + Taccole saltate (P15/202, giorno 5) |
| contorno + primo proteico | 2 | Lenticchie in umido con carote + Cetrioli in insalata (P19/202, giorno 7); Lenticchie in umido con carote + Broccoli e mandorle (P20/303, giorno 5) |
| base amidacea + primo proteico | 1 | Lenticchie in umido con carote + Patate al forno (P23/303, giorno 5) |

Nei due primi proteici con contorno manca il ruolo base_amidacea nel principale (Lenticchie in umido con carote); nel caso con patate la base è in una portata diversa. Non soddisfano la nuova definizione. I contorni proteici sono Taccole saltate: 2 occorrenze (P06/303 giorno 4; P15/202 giorno 5), etichetta da correggere, non corretta qui. Germogli di soia saltati resta etichettato proteico nel catalogo ma non compare in questa esecuzione. Nessun ruolo è stato dedotto dalle categorie allergeniche.

50 pranzi hanno primo proteico + contorno: 48 sono ora piatto_unico, gli altri due sono quelli senza base amidacea nel principale. Il riconoscimento usa banco/catalogo.js; modelli-pasto.js originale resta invariato.

## Altri risultati e dubbi

Tempi di generazione: minimo 0.218 s, mediana 0.920 s, massimo 8.757 s (incluso il tentativo senza piano).

Italia: 132 occorrenze fuori perimetro (2B: 317), 21 piatti distinti (2B: 33). La correzione dei 27 piatti non esaurisce il problema: il catalogo nuovo cambia anche le scelte del generatore. Questi piatti sono solo segnalati:

| dish_id | Piatto | Paese | Profilo culinario | Occorrenze |
|---|---|---|---|---:|
| c1000001-0000-0000-0000-000000000006 | Farro con soia e verdure | mediterraneo_generico | mediterraneo | 51 |
| c2000001-0000-0000-0000-000000000066 | Halibut con indivia e rosmarino | mediterraneo_generico | mediterraneo | 14 |
| 759d8f87-e0f8-4ed1-8ac5-eba765226014 | Tempeh alle erbe in padella | mediterraneo_generico | mediterraneo | 12 |
| 53fafcd9-8d17-425c-95f8-e3c09a04cd8a | Uova e cavolo verza | mediterraneo_generico | mediterraneo | 8 |
| 33a16ffd-8333-4672-90e4-75718b384269 | Merluzzo con cavolo nero | mediterraneo_generico | mediterraneo | 7 |
| c2000001-0000-0000-0000-000000000043 | Halibut con scarola e rosmarino | mediterraneo_generico | mediterraneo | 6 |
| 29902941-37b1-4ad2-8eac-e2e6e371fb74 | Tofu all'aceto di mele con erba cipollina e mela | mediterraneo_generico | europeo-leggero | 6 |
| b2a00001-0000-0000-0000-000000000010 | Tempeh con peperoni | mediterraneo_generico | mediterraneo | 6 |
| 5ec9b0d2-d57e-4ab7-8c95-6fd94bd0541f | Merluzzo e broccoli al forno | mediterraneo_generico | mediterraneo | 4 |
| f7eaa72a-08b3-4124-b0a6-11519288465a | Tacchino ai funghi | mediterraneo_generico | mediterraneo | 3 |
| 8d57b79e-34d4-40e6-80a3-581f86bc4dac | Pollo alle erbe con cavolfiore | mediterraneo_generico | mediterraneo | 3 |
| 2d83ecf8-642e-4b34-a46f-c2004822aef5 | Tempeh e verdure al forno | mediterraneo_generico | mediterraneo | 2 |
| 7a7fdbe0-9e8e-4d6d-88de-e27a69d5b686 | Ceci e spinaci in padella | mediterraneo_generico | mediterraneo | 2 |
| 82196ad1-441e-451d-9326-e2603423016f | Tacchino e carciofi in padella | mediterraneo_generico | mediterraneo | 1 |
| a2900001-0000-0000-0000-000000000004 | Polpo con patate | mediterraneo_generico | mediterraneo | 1 |
| 77777777-0001-0002-0001-000000000002 | Salmone con cavolfiore | mediterraneo_generico | mediterraneo | 1 |
| 2bff380e-430e-4315-b04e-39cef7d60997 | Insalata di tonno e fagioli | mediterraneo_generico | mediterraneo | 1 |
| 0ef5df81-a692-4f0c-b2b2-b4976236c57f | Sardine e finocchi in padella | mediterraneo_generico | mediterraneo | 1 |
| 46c211d5-aabf-4b97-a428-453441e8337c | Salmone e cavolo verza | mediterraneo_generico | mediterraneo | 1 |
| 33333333-0001-0002-0001-000000000002 | Fagioli con verdure | mediterraneo_generico | mediterraneo | 1 |
| 7ec6212f-a46a-4361-a375-4cf5fab03e67 | Ceci arrostiti al timo con zucca e balsamico | mediterraneo_generico | europeo-leggero | 1 |

Salmorejo assente da tutti i piani; le 27 righe riclassificate non compaiono più tra le violazioni Italia. I sei piatti protetti restano invariati.

Pane a colazione: 189 occorrenze, tutte di Pane/Pane integrale/Pane senza glutine. Le gallette di riso oggetto della 2B non attivano più quel divieto. La voce distinta Gallette di riso al sesamo conserva il gruppo originale pane: nessuna estensione ad altri food_id è stata introdotta. La sua presenza negli esempi sopra riguarda una cena senza verdura.

36 alimenti senza gruppo nei piani (2B: 41); condimenti e alimenti in proposta restano senza tetto. Il sale continua a essere contato nei nutrienti. Aumenti di porzioni/olio/quote/spuntini nel conteggio dei profili non significano soglie inasprite: sono cambiati i piani e P34 è ora valutabile. Le frequenze proteiche per quote restano calcolate con la regola precedente; l’esclusione dei contorni proteici richiesta qui riguarda il riconoscimento del modello.

## Proposte di tetto — non applicate

Dettagli, punto esatto delle fonti e motivazioni in `../../proposte-tetti.md`. I numeri sono porzioni standard ufficiali proposte come tetti tecnici: le fonti non li dichiarano massimi per ingrediente.

| Gruppo/alimento | Proposta | Fonte |
|---|---:|---|
| Datteri/fichi/albicocche essiccati, uvetta | 30 g | CREA 2018, tab. 9.1 p. 131 |
| Farina di ceci | 50 g secca | SINU LARN V, Legumi p. 10 |
| Farine mais/riso/00/mais per polenta | 80 g secche | SINU LARN V, tab. 2 p. 16 |
| Olive | 30 g edibili | CREA schede 008810/008820 |
| Marmellata | 10 g | SINU LARN V, tab. 2 p. 17 |
| Miele | 5 g | SINU LARN V, tab. 2 p. 17 |
| Cioccolato fondente | 10 g | SINU LARN V, voce generale cioccolato, tab. 2 p. 17 |
| Cacao amaro in polvere | 30 g | CREA scheda 508010 |
| Zucchero | 5 g | SINU LARN V, tab. 2 p. 17 |

Il riferimento CREA per il cacao è ampio rispetto al normale uso come aroma: non ho inventato un limite più basso. Richiede una decisione prima di diventare un tetto.

## Riproducibilità

Fotografia 2C: `banco/catalogo/2026-11-02-2C.json`; SHA-256 `c21409ee4bedd6db5ef1296e1f0acfb2dd044036609b5b868ecc623f993d7096`.

Fotografia 2B conservata: SHA-256 `482ba68eea06cd49612662540bb3fc4efa15adafb1a774d3f76c7595a1ba0a13`.

Comando: `npm run banco -- --adattatore vecchio --semi 101,202,303 --catalogo banco/catalogo/2026-11-02-2C.json`. Uscita 1 prevista perché i profili falliscono i criteri, senza errori di esecuzione.

Il campo codice_commit dei risultati indica il commit iniziale 2B, perché la prova è stata eseguita prima del commit 2C. Gli hash dei sorgenti banco effettivamente usati e delle soglie sono conservati in verifica-integrita.json; i risultati e il codice vengono committati insieme.
