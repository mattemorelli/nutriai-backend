# Blocco 4 — resoconto completo

**Python: 36 profili PASSANO, 0 IMPOSSIBILI DICHIARATI, zero FALLISCE e zero errori**, nei 108 casi sulla fotografia 2F. Vecchio: 0 PASSANO, 0 impossibili, 36 FALLISCONO. Semi 101, 202, 303 per tutti i 36 profili di entrambi.

Branch generatore-python, partenza 957be3e. Parte 0 nel commit `c33f704`, titolo esatto «Banco 4: minimi delle quote e allergie», prima di ogni modifica al generatore. Codice usato dai due archivi: `88dea809a5ff70f583ed908a2d29365cf39f2f03`. Fonti definitive: `banco/risultati/2026-11-03-2200/risultati.json` e `banco/risultati/2026-11-03-2204/risultati.json`. Fotografia invariata, SHA-256 `bf1d4b2af99b808ec9622cbdbac6fecc36047940c6d02ec1a4c0e76080dc4240`. Nessun SQL o accesso al database, nessun dato del catalogo modificato. I 12 file ricette-cook sono intatti e fuori dai commit. Il giudice è identico byte per byte al commit c33f704.

## Parte 0 — minimi, allergie e rivalutazioni

Il minimo della quota vale zero quando una scelta riguarda esattamente la categoria omonima: carne_rossa, carne_bianca, pesce, uova, legumi, formaggi. Vale per ogni tipo e severità. Il singolo alimento non azzera; crostacei/molluschi da soli non azzerano pesce. Massimi invariati; gruppi esclusi dalla dieta ancora min=max=0. Gli alimenti vietati restano vietati. Fonte registrata in soglie.json: «decisione di progetto, 3 novembre 2026».

Per allergia/intolleranza la consigliata del gruppo passa ai legumi, una sola volta e senza duplicare la sostituzione già effettuata dalla dieta. Se il gruppo è già legumi, il trasferimento a sé stesso è un’operazione identica: la consigliata dei legumi non sparisce. Per i non graditi non viene trasferita. I limiti numerici CREA, tutti i massimi e gli altri sedici criteri non cambiano. Il conteggio formaggi e la distinzione da latte/yogurt restano quelli del blocco 3. La preferenza per i gruppi non graditi mantiene la sua semantica; l’allergia non diventa un non gradito.

324 esiti rivalutati SENZA generare, in banco/risultati/2026-11-03-2117-rivalutazione4: finale Python 3 (2026-11-03-2055), storico vecchio 2F (piani 2026-11-03-0120) e Python 2 (piani 2026-11-03-1428). Per i due storici il confronto usa le rivalutazioni CREA già archiviate del blocco 3b, conservando gli stessi piani originali. Identici tutti gli altri sedici esiti, violazioni e misure non relative alle quote, piano per piano. Anche i conteggi per quote restano 32/36 per vecchio, 36/36 per Python 2, 0 per i piani Python 3: cambia la regola, non vengono inventati piani in una rivalutazione. P17 nell’archivio resta quindi un esito storico impossibile; serve rigenerare per misurare l’effetto nuovo.

P17 ora ha minimo uova zero, massimo 2 invariato; a 2200 kcal la consigliata di 1,5 pasti passa ai legumi (da 3 a 4,5). P18 ha minimo pesce zero, massimo 4 invariato; a 2400 kcal la consigliata pesce di 4 passa ai legumi (da 3 a 7). Pesce e crostacei restano esclusi; i molluschi restano ammessi, senza imporne una frequenza minima.

| Seme | P18 molluschi Python 3 | P18 molluschi Python 4 | P18 molluschi vecchio |
| --- | --- | --- | --- |
| 101 | 3 | 1 | 3 |
| 202 | 4 | 0 | 3 |
| 303 | 4 | 2 | 3 |

Si contano pasti con almeno un ingrediente della categoria molluschi, non righe di ingrediente; dettagli e nomi in misure-confronto-blocco-4.json. Gli allergeni dichiarati dai profili restano esclusi.

## Spiegazioni e sei prove di impossibilità

Il percorso ordinario conserva i filtri equivalenti con tutte le regole attive, per non costruire ogni volta i candidati esclusi. Dopo un INFEASIBLE viene costruito lo stesso sistema con tutti i candidati strutturalmente compatibili, ripristinando quelli esclusi da scelte, Italia, pane, tempo e trasportabilità. Questi divieti diventano vincoli attivati da assumptions; le porzioni ripristinano un dominio tecnico più ampio per le controprove. La struttura obbligatoria resta attiva: una colazione e una principale proteica per ciascun pranzo/cena, con gli slot strutturali ammessi. Il nucleo viene sempre ricavato dal modello diagnostico completo, non dai filtri irreversibili del percorso rapido.

Gruppi: scelte_utente, solo_italia, porzioni, olio, olio_minimo, pane, sale, saturi, calorie, proteine_minime, tempo, trasportabili, avanzi_giorni_senza_cucina, ripetizioni, spuntini, modelli, amido_unico, ingrediente_giornaliero; quota_carne_rossa/carne_bianca/pesce/uova/legumi/formaggi, ognuna separata in _min e _max. Il massimo dei legumi non aggiunge alcun limite. Il vincolo che richiede una precedente principale per dichiarare l’avanzo è assegnato a ripetizioni, come fa il giudice; età dell’avanzo e giorni di cucina sono nel gruppo dedicato.

Dopo sufficient_assumptions_for_infeasibility si elimina un gruppo alla volta. Gli altri gruppi esterni al nucleo sono spenti: minimo significa irriducibile per inclusione, non il minor numero possibile fra tutti i nuclei. Ogni controllo usa lo stesso budget deterministico 1,0, un worker, seme deterministico e nessun obiettivo. Se UNKNOWN, il gruppo rimane e minimo_dimostrato=false, con frase esplicita. Un test di errore simulato verifica questo ramo, senza confonderlo con i sei casi effettivi.

La composizione effettiva è definita indipendentemente dal gruppo modelli: spegnere modelli non altera i tetti pasta/riso o il conteggio dei contorni nel piatto unico. Accelerazioni diagnostiche: capacità di ricette distinte e rapporto proteine/energia derivati dai dati e dai coefficienti, ciascuna guardata da tutte le premesse necessarie. Non sono nuove soglie. Nelle sole controprove con porzioni spente il fattore ha dominio tecnico fino a 100; nei piani resta 0,5–2 e comanda ogni tetto. I conflitti raccolti derivano da disponibilità, tempi o rapporti nutritivi e hanno testimoni espliciti per ogni rimozione.

Formato v1 invariato: motivo è già un oggetto libero. Contiene codice=vincoli_in_conflitto, gruppi, minimo_dimostrato e spiegazione. Le frasi vengono dai modelli in regole.py, riportano i dati del profilo e non usano gergo del risolutore. Il dettaglio tecnico resta nella diagnostica, fuori dalle frasi destinate all’app.

| Caso temporaneo | Gruppi del nucleo minimo | Secondi per costruzione e spiegazione |
| --- | --- | --- |
| P17_vecchia_quota | scelte_utente, quota_uova_min | 4.889 |
| P31_legumi_assoluti | scelte_utente, ripetizioni, quota_carne_rossa_max, quota_carne_bianca_max, quota_pesce_max, quota_uova_max | 6.625 |
| cena_5_minuti | tempo | 4.373 |
| 200_kcal_120_kg | calorie, proteine_minime | 6.387 |
| vegetariano_multi_allergie | scelte_utente, solo_italia, ripetizioni, quota_uova_max | 5.549 |
| fuori_7_giorni_cucina_1 | avanzi_giorni_senza_cucina | 4.462 |

### P17_vecchia_quota

- Le scelte alimentari (onnivoro, allergia uova) escludono ingredienti necessari insieme alle altre regole indicate.
- Il gruppo uova richiede almeno un pasto nella settimana.

Minimo dimostrato: sì. Rimozioni verificate con testimoni fattibili: 2, oltre alla prova INFEASIBLE del nucleo. Il test controlla l’intero assegnamento contro ogni vincolo attivo, poi ricalcola dalla fotografia i nutrienti e verifica le regole pertinenti alla composizione effettiva.

### P31_legumi_assoluti

- Le scelte alimentari (onnivoro, non gradito legumi) escludono ingredienti necessari insieme alle altre regole indicate.
- Le portate principali non si ripetono nella settimana, salvo avanzi; ogni spuntino si ripete al massimo tre volte.
- Il gruppo carne rossa ammette al massimo un pasto nella settimana.
- Il gruppo carne bianca ammette al massimo 3 pasti nella settimana.
- Il gruppo pesce ammette al massimo 4 pasti nella settimana.
- Il gruppo uova ammette al massimo 2 pasti nella settimana.

Minimo dimostrato: sì. Rimozioni verificate con testimoni fattibili: 6, oltre alla prova INFEASIBLE del nucleo. Il test controlla l’intero assegnamento contro ogni vincolo attivo, poi ricalcola dalla fotografia i nutrienti e verifica le regole pertinenti alla composizione effettiva.

### cena_5_minuti

- Il pranzo feriale ha al massimo 40 minuti; la cena ha 5 minuti, con l’estensione prevista nel weekend.

Minimo dimostrato: sì. Rimozioni verificate con testimoni fattibili: 1, oltre alla prova INFEASIBLE del nucleo. Il test controlla l’intero assegnamento contro ogni vincolo attivo, poi ricalcola dalla fotografia i nutrienti e verifica le regole pertinenti alla composizione effettiva.

### 200_kcal_120_kg

- Il piano deve coprire 200.0 kcal: entro il 10% ogni giorno e il 5% di media.
- Il peso e l’altezza del profilo richiedono almeno 57.6 grammi di proteine ogni giorno.

Minimo dimostrato: sì. Rimozioni verificate con testimoni fattibili: 2, oltre alla prova INFEASIBLE del nucleo. Il test controlla l’intero assegnamento contro ogni vincolo attivo, poi ricalcola dalla fotografia i nutrienti e verifica le regole pertinenti alla composizione effettiva.

### vegetariano_multi_allergie

- Le scelte alimentari (vegetariano, allergia glutine, intolleranza lattosio, allergia frutta a guscio, allergia legumi) escludono ingredienti necessari insieme alle altre regole indicate.
- I piatti devono appartenere al mercato e alla cucina italiana ammessa.
- Le portate principali non si ripetono nella settimana, salvo avanzi; ogni spuntino si ripete al massimo tre volte.
- Il gruppo uova ammette al massimo 2 pasti nella settimana.

Minimo dimostrato: sì. Rimozioni verificate con testimoni fattibili: 4, oltre alla prova INFEASIBLE del nucleo. Il test controlla l’intero assegnamento contro ogni vincolo attivo, poi ricalcola dalla fotografia i nutrienti e verifica le regole pertinenti alla composizione effettiva.

### fuori_7_giorni_cucina_1

- Nei giorni senza cucina (martedì, mercoledì, giovedì, venerdì, sabato, domenica) servono componenti pronti o avanzi preparati nei due giorni precedenti della stessa settimana.

Minimo dimostrato: sì. Rimozioni verificate con testimoni fattibili: 1, oltre alla prova INFEASIBLE del nucleo. Il test controlla l’intero assegnamento contro ogni vincolo attivo, poi ricalcola dalla fotografia i nutrienti e verifica le regole pertinenti alla composizione effettiva.

Due casi originali sono fattibili e sono conservati con piani completi in prove-fattibili-blocco-4.json: 1200 kcal/120 kg, e vegetariano + senza glutine + senza lattosio + allergia alla frutta a guscio. Nel primo si eredita l’altezza di P01, 160 cm: la correzione BMI già congelata porta il minimo rigido a 57,6 g, non a 108 g. Sono stati sostituiti, come richiesto, da 200 kcal/120 kg (prova sintetica del conflitto calorie/proteine) e dalla stessa combinazione vegetariana con ulteriore allergia ai legumi. Nessun profilo del banco modificato. Il caso dei sette pranzi fuori usa un calendario esplicito solo nel profilo temporaneo; il booleano preesistente conserva i feriali.

## I1–I6 e verifiche

| Requisito | Esito | Prova |
| --- | --- | --- |
| I1 | VERO | c33f704 prima del generatore; 324 esiti con gli altri sedici criteri identici. |
| I2 | VERO | 108 generazioni; 36 PASSANO, 0 impossibili, zero FALLISCE/errori. |
| I3 | VERO | Sei casi impossibili, seme 101, con codice richiesto, frasi italiane e minimo_dimostrato=true; ogni rimozione ha un testimone verificato. Stesso controllo per ogni eventuale impossibile della campagna. |
| I4 | VERO | confronto/README.md e P04.md, P08.md, P20.md, P07.md, P18.md; sette giorni e tutti i pasti affiancati, porzioni, minuti e totali. |
| I5 | VERO | Test di riproducibilità, uint32, rete e giudice bloccati; metadati su 108 esiti. Piani ≤10 s e impossibili con spiegazione ≤30 s nelle prove. |
| I6 | VERO | 0 profili impossibili, non oltre 3. |

Test: 26 pytest passati da generatore-py con .venv, senza cache; 4 test Node su adattatore/quote/H4, 54 banco/test, più il controllo dei metadati sui 108 esiti nuovi. Semi 0, 2147483648 e 4294967295 conservati; stesso JSON salvo tempo_ms con stesso seme; semi diversi danno piani diversi. Confronto Python/banco su tutti i 36 assetti di quota e 2113 ricette. La rete e le letture del giudice restano bloccate nei test; il codice di generazione non importa il banco. I commenti riportano soltanto le fonti. I test che dipendono dal nuovo archivio vengono eseguiti dopo la campagna.

Ripetuti P07/303, P34/101 e P17/101 rispetto agli archivi finali: JSON identico salvo tempo_ms. Ripetuto due volte anche P31 temporaneo assoluto/101: identici risposta impossibile, gruppi, frasi e diagnostica, salvo tempo_ms; entrambe con minimo_dimostrato=true e sotto 30 s.

Ricontrollo esterno di tutti i piani, dalla fotografia e dai fattori razionali: grammi non olio proporzionali, olio mai sopra il proporzionale e mai sotto il minimo, massa reale entro 0,5–2, nutrienti effettivi, tetti, pane, sale e saturi per giorno e settimana, calorie, proteine rigide, quote, ripetizioni, ingredienti giornalieri, amido, tempi, trasportabilità e avanzi. Non vengono letti i totali del piano per concedere il PASSA. Restano soltanto i margini numerici del blocco 2 nel modello intero; nessuna soglia allargata. La somma di float JSON è confrontata a 10^-10 g per la sola rappresentazione, mentre i limiti fisici usano frazioni esatte.

## Vecchio contro Python

| Criterio | Vecchio: profili con violazioni /36 | Python: profili con violazioni /36 |
| --- | --- | --- |
| scelte_utente | 0 | 0 |
| calorie | 0 | 0 |
| proteine_minime | 0 | 0 |
| porzioni | 36 | 0 |
| olio | 36 | 0 |
| pane | 33 | 0 |
| sale | 0 | 0 |
| saturi | 0 | 0 |
| tempo | 30 | 0 |
| ripetizioni | 6 | 0 |
| solo_italia | 0 | 0 |
| quote | 32 | 0 |
| spuntini | 20 | 0 |
| modelli | 35 | 0 |
| amido_unico | 19 | 0 |
| olio_minimo | 0 | 0 |
| ingrediente_giornaliero | 17 | 0 |

| Tempo in secondi | Vecchio | Python |
| --- | --- | --- |
| minimo | 0.215025 | 1.836139 |
| mediana | 0.828325 | 3.268535 |
| massimo | 6.192709 | 7.490907 |

Tempi dei piani misurati dal generatore: includono modello, suggerimento, risoluzione, formato e controlli; escludono avvio/import del processo e valutazione Node. Per gli impossibili Python includono la costruzione e minimizzazione della spiegazione. Le controprove dei test richiedono tempo ulteriore per ricontrollare l’assegnamento e non sono il tempo della risposta del servizio.

Impossibili vecchio:
Nessuno.

Impossibili python:
Nessuno.

Le settimane affiancate sono menu leggibili, non JSON. Porzioni e totali sono arrotondati solo nella presentazione; gli archivi mantengono i dati integrali. La vecchia esecuzione usa esattamente il generatore JS preesistente, senza correggerlo per confrontarlo col Python.

## Modifiche ai test ed errori di costruzione

- Aggiunti test sintetici del banco per allergia, intolleranza, ogni severità, non gradito, singolo alimento, crostacei/molluschi, dieta e sostituzione senza duplicati. Nessun test preesistente del banco modificato.
- Nuovi test Python: sei conflitti effettivi, testimoni per ogni rimozione, controllo indipendente dell’intero assegnamento, nutrienti e composizione effettiva; caso UNKNOWN simulato; due casi originali fattibili. Nessun controllo su F3/F5, formula, rete o semi allentato.
- H4 aggiornato soltanto alle decisioni approvate: minimo legumi zero anche per esclusione assoluta; codice vincoli_in_conflitto e minimo_dimostrato=true; 30 s per le risposte impossibili. Restano entrambe le varianti storiche e tutti e tre i semi. Metadati108 aggiornato allo stesso motivo, mantenendo i confronti di ogni campo e aggiungendo minimalità e tempo.
- Comandi inizialmente avviati dalla cartella sbagliata (.venv non trovato e import quadrio_gen) corretti autonomamente e rieseguiti; non conteggiati come test falliti. Ruoli null dei piatti riaperti nella diagnosi gestiti come elenco vuoto, come nel formato.
- I budget diagnostici iniziali 0,1 e 0,5 davano UNKNOWN in una controprova: gruppo mantenuto e minimo non dichiarato. Portato uniformemente a 1,0, usando la linearizzazione quando sono attive le calorie, senza cambiare regole o aspettative. Disattivata la sola fase preliminare del risolutore diagnostico, perché consumava il budget prima della prova; candidati e vincoli conservati. La lettura del vettore dei testimoni è stata ottimizzata mantenendo tutti i controlli.
- Prima del commit del codice è stata corretta la dipendenza fra classificazione effettiva e gruppo modelli, e assegnata al gruppo ripetizioni la verifica della precedente principale richiesta dal giudice. Poi suite e prove ripetute. Nessuna modifica al giudice per far passare il generatore.

## File creati o modificati

- `banco/criteri.js`: nuova regola dei minimi e trasferimento delle consigliate, congelato dopo c33f704.
- `banco/risultati/2026-11-03-2117-rivalutazione4/confronto16.json`: rivalutazione dei piani storici e confronto invariato degli altri sedici criteri.
- `banco/risultati/2026-11-03-2117-rivalutazione4/python2-rivalutato.json`: rivalutazione dei piani storici e confronto invariato degli altri sedici criteri.
- `banco/risultati/2026-11-03-2117-rivalutazione4/python3-rivalutato.json`: rivalutazione dei piani storici e confronto invariato degli altri sedici criteri.
- `banco/risultati/2026-11-03-2117-rivalutazione4/riassunto.md`: rivalutazione dei piani storici e confronto invariato degli altri sedici criteri.
- `banco/risultati/2026-11-03-2117-rivalutazione4/vecchio-rivalutato.json`: rivalutazione dei piani storici e confronto invariato degli altri sedici criteri.
- `banco/risultati/2026-11-03-2200/riassunto.md`: nuova esecuzione completa del banco e riepilogo.
- `banco/risultati/2026-11-03-2200/risultati.json`: nuova esecuzione completa del banco e riepilogo.
- `banco/risultati/2026-11-03-2204/riassunto.md`: nuova esecuzione completa del banco e riepilogo.
- `banco/risultati/2026-11-03-2204/risultati.json`: nuova esecuzione completa del banco e riepilogo.
- `banco/soglie.json`: fonte e descrizione della sola decisione parte 0, altri valori invariati.
- `banco/test/quote-4.test.js`: otto test sintetici della parte 0.
- `generatore-py/DA-FARE.md`: stato finale e problemi lasciati aperti.
- `generatore-py/README.md`: comportamento, limiti e scelte del blocco 4.
- `generatore-py/brief/blocco-4.md`: testo utente copiato parola per parola.
- `generatore-py/confronto/P04.md`: confronto leggibile richiesto dal brief.
- `generatore-py/confronto/P07.md`: confronto leggibile richiesto dal brief.
- `generatore-py/confronto/P08.md`: confronto leggibile richiesto dal brief.
- `generatore-py/confronto/P18.md`: confronto leggibile richiesto dal brief.
- `generatore-py/confronto/P20.md`: confronto leggibile richiesto dal brief.
- `generatore-py/confronto/README.md`: confronto leggibile richiesto dal brief.
- `generatore-py/quadrio_gen/conflitti.py`: assumptions, nucleo sufficiente, riduzione, controprove e frasi.
- `generatore-py/quadrio_gen/formato.py`: nuovo oggetto motivo nel formato v1 invariato.
- `generatore-py/quadrio_gen/metadati.py`: calendario esplicito dei pranzi fuori per i profili temporanei.
- `generatore-py/quadrio_gen/modello.py`: vincoli nominati, modalità diagnostica, composizione effettiva e richiamo spiegazione.
- `generatore-py/quadrio_gen/quote.py`: stessa nuova regola del giudice.
- `generatore-py/quadrio_gen/regole.py`: fonte parte 0, gruppi, budget e frasi italiane.
- `generatore-py/quadrio_gen/vincoli_settimana.py`: gruppi rigidi indipendenti, composizione reale e indice efficiente degli avanzi.
- `generatore-py/resoconti/blocco-4.md`: resoconto completo o prova verificabile dell’esito indicato nel nome.
- `generatore-py/resoconti/integrita-blocco-4.json`: resoconto completo o prova verificabile dell’esito indicato nel nome.
- `generatore-py/resoconti/misure-confronto-blocco-4.json`: resoconto completo o prova verificabile dell’esito indicato nel nome.
- `generatore-py/resoconti/prove-H4-blocco-4.json`: resoconto completo o prova verificabile dell’esito indicato nel nome.
- `generatore-py/resoconti/prove-conflitti-blocco-4.json`: resoconto completo o prova verificabile dell’esito indicato nel nome.
- `generatore-py/resoconti/prove-fattibili-blocco-4.json`: resoconto completo o prova verificabile dell’esito indicato nel nome.
- `generatore-py/resoconti/riproducibilita-blocco-4.json`: resoconto completo o prova verificabile dell’esito indicato nel nome.
- `generatore-py/resoconti/verifiche-piani-blocco-4.json`: resoconto completo o prova verificabile dell’esito indicato nel nome.
- `generatore-py/tests/h4.test.cjs`: aspettative aggiornate alla sola regola e al motivo approvati.
- `generatore-py/tests/metadati108.test.cjs`: nuovo motivo e limite impossibili, confronti mantenuti.
- `generatore-py/tests/test_conflitti.py`: sei nuclei minimi, interi assegnamenti, controprove e due casi fattibili.

## Contenuto finale di DA-FARE.md

# Da fare — generatore Python

- Blocco 4 concluso: 108 casi Python sulla 2F, tutti i 36 profili PASSANO, zero impossibili e zero FALLISCE; sei conflitti temporanei con minimo dimostrato. Confronto con i 108 casi vecchi in generatore-py/confronto. Risultati Python banco/risultati/2026-11-03-2204, massimo 7,490907 s.

- Esito storico del blocco 3: 108 casi sulla 2F, 35 profili PASSANO, P17 IMPOSSIBILE sui tre semi, zero FALLISCE; H1–H6 verificati. Risultati definitivi in banco/risultati/2026-11-03-2055; massimo 7,563215 s.
- La parte A ha allineato il solo campo testuale unita (mazzo → pezzi); peso_pezzo_g di rape_it resta 300, diverso da rapa_it=150, e va riesaminato nell’unificazione dei doppioni, senza cambiarlo ora.
- formato v2: documentare l'olio adattabile (decisione del 30 ottobre 2026)
- Minimo 0,5 provvisorio: manca la fonte. Nessuna fonte inventata; sostituire solo dopo approvazione.

- Primo arresto H6: superato dalla revisione quote CREA 2018 (commit 13e53c5); non cambiare le regole per aggirare eventuali nuove impossibilità.
- Catalogo 2F: farina_ceci_it non ha categoria legumi. La preferenza/esclusione per categoria non la intercetta; il gruppo proteico della Farinata resta legumi. Da rivedere nel catalogo, senza correzioni in questo blocco.

- Formaggi nella 2F: 12 primi/secondi con ancora di formaggio, 3 con ruolo proteina_principale; nel perimetro italiano 5 e 1. Quattro principali italiani con ancora di formaggio non sono utilizzabili come principale proteica con i modelli congelati. Da riesaminare nel catalogo, senza cambiare ruoli in questo blocco.

## Problemi risolti durante la costruzione

- Blocco 1: avvio pytest dalla cartella corretta, suggerimento CP-SAT completo, ambiente ripulito da __CF_USER_TEXT_ENCODING e vero INFEASIBLE senza candidati obbligatori. Nessun test allentato.
- Blocco 2: chiarimenti ricevuti su olio, pranzi trasportabili e avanzi entro due giorni, registrati in decisioni-blocco-2.md. File del giudice invariati.
- Prestazioni del blocco 2: dopo la prova da 20,015 s, Matteo ha autorizzato un suggerimento deterministico senza fissare variabili o ridurre candidati. Risolto mantenendo un unico modello settimanale; massimo finale 1,417832042 s.
- OR-Tools domain non gestiva l'indice negativo come una lista Python: conversione esplicita in lista nel solo suggerimento, senza modificare il modello.
- generatore-py/dati era ignorata dalla regola dati/ esistente: classificazione.json incluso esplicitamente nel commit, senza cambiare .gitignore.

FINE BLOCCO 4
