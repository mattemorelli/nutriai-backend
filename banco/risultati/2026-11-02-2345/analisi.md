# PARTE 2E — applicazione della revisione Italia

**0 profili promossi su 36**, 36 falliscono, 0 impossibili dichiarati. Eseguite tutte le 108 combinazioni con semi 101, 202, 303, adattatore vecchio e nuova fotografia 2E. Tutte le 108 generazioni producono un piano (2D: 107); nessun errore di esecuzione.

## Decisioni e conteggi verificati

Il documento banco/revisione-italia-decisioni.md è stato creato prima della scrittura nel database. Tutte le 288 righe della revisione 2D sono riconosciute, con nomi/identificativi verificati, una sola azione finale per piatto e copertura esatta dei cinque gruppi di DUBBI. La revisione originale e la fotografia 2D sono conservate inalterate.

| Azione finale | Piatti | Operazione effettiva |
|---|---:|---|
| Portati a Italia | 110 | paese=italia: 86 approvati italiani + 8 correzioni classificate italiane + 16 cereali |
| Tolti dal mercato italiano | 20 | rimosso solo it da mercati: 16 non italiani + 4 esclusioni dai dubbi |
| Destinati a neutro | 158 | 30 profili aggiornati; 128 già neutri e senza UPDATE di classificazione |
| Totale destinazioni | 288 | una destinazione per ogni riga |
| Correzioni di ricetta, comprese sopra | 12 | 3 rimozioni di olio + 9 rinomine bilingui |

Le colazioni Cereali con latte di soia (004) e Yogurt di soia con frutta (033) erano già neutre: rimangono nel mercato italiano e non sono state aggiornate. Dei 30 profili resi neutri, 29 erano i dolci con profilo NULL e uno era Frittelle di banana. I 128 già neutri comprendono i 120 originari, le due eccezioni con soia, quattro correzioni e due dei tre ulteriori neutri.

Totale effettivo: **166 righe dishes modificate** e **3 righe dish_ingredients eliminate**. Le categorie sopra si sovrappongono alle correzioni e alle etichette, quindi non si sommano per ricavare il numero dei piatti modificati. Nessun’altra riga di ingrediente modificata.

## Le 12 correzioni di ricetta

| Riga | Prima | Dopo | Destinazione |
|---:|---|---|---|
| 005 | Cereali con latte e kiwi; olio 10 g | Cereali con latte e kiwi; olio assente | NEUTRO |
| 011 | Fette biscottate con marmellata; olio 10 g | Fette biscottate con marmellata; olio assente | ITALIA |
| 014 | Latte e cacao con pane; olio 10 g | Latte e cacao con pane; olio assente | ITALIA |
| 016 | Pane con crema e albicocche | Pane con marmellata e albicocche | NEUTRO |
| 055 | Finocchi gratinati | Finocchi al forno | NEUTRO |
| 080 | Rape rosse e finocchi | Rape e finocchi | NEUTRO |
| 156 | Orzo con rape rosse | Orzo con rape | ITALIA |
| 161 | Riso con cavoletti e pancetta | Riso con cavoletti | ITALIA |
| 177 | Fagioli e cavolo nero in padella | Fagioli e cavolo riccio in padella | ITALIA |
| 189 | Merluzzo con cavolo nero | Merluzzo con cavolo riccio | ITALIA |
| 201 | Pollo alle erbe con cavolfiore | Pollo alle erbe con broccoli | ITALIA |
| 207 | Pollo e cavolfiore al forno | Pollo e broccoli al forno | ITALIA |

Aggiornamenti dei nove nomi inglesi:

| Riga | name_en prima | name_en dopo |
|---:|---|---|
| 016 | Bread with cream and apricots | Bread with jam and apricots |
| 055 | Gratinéed fennel | Baked fennel |
| 080 | Beets and fennel | Turnip greens and fennel |
| 156 | Barley with red turnips | Barley with turnip greens |
| 161 | Rice with Brussels sprouts and pancetta | Rice with Brussels sprouts |
| 177 | Beans with kale | Beans and curly kale in a pan |
| 189 | Cod with kale | Cod with curly kale |
| 201 | Herb chicken with cauliflower | Herb chicken with broccoli |
| 207 | Baked chicken with cauliflower | Baked chicken and broccoli |

Nelle righe 080 e 156 il food_id verificato è rape_it. Foods lo distingue da tutti gli identificativi di barbabietola; name_en è Turnip greens e i sinonimi sono rape/cima di rapa/broccoletto. Le traduzioni nuove seguono questa identificazione del catalogo. Nessun alimento, valore nutrizionale di foods o ingrediente di queste due ricette è stato cambiato.

## Ricalcolo dei nutrienti

Dishes non contiene colonne di nutrienti salvati: lo schema reale è stato verificato prima della scrittura. Il progetto calcola i valori dalla ricetta con la funzione pura arricchisciPiattiDaCache, in `/Users/matte/Progetti/nutriai-backend/genera.js:1013`, usata da caricaPiatti e caricaPiattiPerId. Per ogni ingrediente somma grammi × valore_100g / 100. Ho richiamato la stessa funzione prima e dopo, non una formula sostitutiva per il generatore; la generazione 2E la usa sulla nuova fotografia.

| Ricetta base | Peso prima → dopo | kcal prima → dopo | Grassi prima → dopo |
|---|---:|---:|---:|
| Cereali con latte e kiwi | 340 → 330 g | 348.5 → 260.1 | 13.84 → 3.84 g |
| Fette biscottate con marmellata | 60 → 50 g | 260.8 → 172.4 | 12.48 → 2.48 g |
| Latte e cacao con pane | 270 → 260 g | 335.7 → 247.3 | 15.17 → 5.17 g |

Per ogni ricetta ho verificato anche proteine, saturi, fibra e sale: ogni differenza corrisponde esattamente ai nutrienti dei 10 g di olio eliminati, entro il solo errore numerico floating point. Nessuna normalizzazione dei grammi rimasti e nessun valore nutritivo di foods modificato. Tutti i numeri senza arrotondamento sono nella verifica del database. Le istruzioni di queste tre ricette non contenevano olio e sono rimaste invariate.

## Etichette proteiche e piatti protetti

| dish_id | Piatto | ruoli_coperti | ruolo_primario |
|---|---|---|---|
| a4000001-0000-0000-0000-000000000079 | Germogli di soia saltati con zenzero | ["proteina_principale"] → [] | proteina_principale → verdura |
| ab000001-0000-0000-0000-000000000003 | Kongnamul (germogli di soia conditi) | ["proteina_principale"] → [] | proteina_principale → verdura |
| c3000001-0000-0000-0000-000000000006 | Taccole saltate | [] → [] | proteina_principale → verdura |
| c3000001-0000-0000-0000-000000000013 | Germogli di soia saltati | [] → [] | proteina_principale → verdura |

Rimosso proteina_principale da ruoli_coperti soltanto nei due contorni con zenzero/Kongnamul; Taccole saltate e Germogli di soia saltati lo avevano già rimosso in 2D. Ruolo primario verdura per tutti e quattro, valore già usato nel catalogo e ammesso dal campo text senza enum/check restrittivo sui ruoli. Non aggiunti altri ruoli coperti.

Tutti i 10 contorni con piselli freschi o secchi e i loro ingredienti sono invariati. Green bean casserole leggera (Ringraziamento), b6000002-0000-0000-0000-000000000010, è integralmente invariata e resta fuori dal mercato italiano. La nota esatta richiesta è stata aggiunta nel nuovo banco/da-fare.md.

## Scrittura e verifica

Backup completo prima della scrittura: banco/backup/catalogo-pre-2E.json, con tutti i campi di 290 piatti e 860 righe ingrediente prima dell’operazione, più i riferimenti di controllo. Comprende anche i piatti verificati e lasciati invariati. Il SQL congelato è in banco/backup/applica-catalogo-2E.sql.

Un’unica transazione di scrittura via db.js: una UPDATE di 166 dishes e una DELETE mirata delle tre righe di olio. Confronto completo con il backup prima di modificare, verifica completa degli attesi dentro la transazione, poi lettura indipendente: **290/290 piatti verificati**, 857/857 righe ingrediente rimaste conformi, tre eliminazioni esatte. I dati non autorizzati, i piatti protetti e le altre tabelle del catalogo sono invariati. I trigger hanno aumentato automaticamente la versione interna da 40 a 42. Nessun utente o piano scritto.

La transazione è stata letta da file per superare il limite di lunghezza degli argomenti del sistema e passata al db.js originale tramite process.argv[2]; db.js non è stato modificato. Tutti i file preesistenti, comprese le soglie, i profili e i risultati precedenti, sono identici agli hash iniziali. I 12 file ricette-cook non tracciati sono invariati ed esclusi dal commit.

Prove dettagliate: banco/backup/verifica-catalogo-2E.json e verifica-integrita.json di questa esecuzione.

## Profili con almeno una violazione: 2D contro 2E

| Criterio rigido | 2D | 2E |
|---|---:|---:|
| scelte_utente | 0 | 0 |
| calorie | 0 | 0 |
| proteine_minime | 0 | 0 |
| porzioni | 36 | 36 |
| olio | 36 | 36 |
| pane | 31 | 33 |
| sale | 0 | 0 |
| saturi | 0 | 0 |
| tempo | 30 | 30 |
| ripetizioni | 3 | 6 |
| solo_italia | 35 | 0 |
| quote | 36 | 36 |
| spuntini | 25 | 20 |
| modelli | 35 | 35 |

Conteggi su 36 profili, aggregando i tre semi. In 2D un tentativo senza piano era non valutabile; in 2E tutti i piani sono valutabili. Il catalogo cambia le scelte del generatore: il confronto non isola una singola modifica. Fibra, obiettivo proteico, non graditi, diagnostica e attrezzi restano misure registrate; attrezzi non verificabili con i dati disponibili. Nessuna soglia o regola del banco è stata cambiata.

## Solo Italia

**0 occorrenze residue, nessun piatto fuori perimetro nei 108 piani.** In 2D erano 128 occorrenze, in 35 profili. Nella fotografia 2E il mercato italiano contiene 329 piatti con paese italia e 158 generici, tutti con profilo neutro. La verifica ha riguardato anche l’intero catalogo del mercato italiano, non solo i piatti estratti dai piani.

## Riproducibilità

Fotografia: banco/catalogo/2026-11-02-2E.json; SHA-256 `81b1ff7e86cbb695ff49d4463ebec3b8d5ad382130c1fad28201bb6a44af532e`.

Comando: `npm run banco -- --adattatore vecchio --semi 101,202,303 --catalogo banco/catalogo/2026-11-02-2E.json`. Uscita 1 attesa perché i criteri falliscono, senza errori di esecuzione.

Tempi del generatore: minimo 0.216 s, mediana 0.821 s, massimo 6.179 s.

Il campo codice_commit dei risultati indica il commit 2D iniziale perché l’esecuzione precede il commit 2E. Le sorgenti esistenti sono inalterate; risultati, fotografia, backup, decisioni e nuovi strumenti dell’operazione vengono committati insieme.
