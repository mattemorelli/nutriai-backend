# Da fare — generatore Python

- Blocco 3b concluso: 108 casi Python sulla 2F; 34 profili PASSANO sui tre semi, P07 e P34 IMPOSSIBILI con minimo dimostrato sui tre semi, zero FALLISCE ed errori. Varietà settimanale e giornaliera, media calorica ±3%, suggerimento al 100%. Risultati banco/risultati/2026-11-04-1744; massimo piani 4,007605 s, impossibili con spiegazione 27,158072 s. Confronto e prove J1–J5 nel resoconto del blocco 3b.

- Esito storico del blocco 4: 108 casi Python sulla 2F, tutti i 36 profili PASSANO, zero impossibili e zero FALLISCE; sei conflitti temporanei con minimo dimostrato. Confronto con i 108 casi vecchi in generatore-py/confronto. Risultati Python banco/risultati/2026-11-03-2204, massimo 7,490907 s.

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


## Blocco A-B — STOP R4, 4 novembre 2026

Prima di procedere occorre una decisione di Matteo sulla non coincidenza fra fonte OMS e soglie di zuccheri liberi (media <10%, giorno <=12%), sale (media <=5 g, giorno <=6 g) e saturi (media <=10%, giorno <=12%). La fonte Healthy diet indica zuccheri liberi <10% dell'energia giornaliera, sale <5 g/giorno, saturi <=10% dell'energia. Occorre inoltre risolvere la classificazione al Livello 2 con fonte ufficiale di vincoli interni (calorie ±10%, olio 15/37 g, health_score >=6, occasionali). Dettagli e proposta non applicata in resoconti/blocco-AB.md. Nessuna modifica a banco, generatore o database.


## Blocco A-B — ripresa con correzioni approvate il 4 novembre 2026

Lo STOP R4 precedente è superato da brief/blocco-AB-correzioni.md. Non riaprire la richiesta sulle soglie già corrette.

Nuovi problemi misurati nella PARTE 0 (dettagli in fase-A/catalogo.md e spazio.md):
- Attrezzi: solo prototipo mockup/cosa-hai-in-cucina.html, non raccolti dall’onboarding né salvati dal backend; otto codici, fornelli e pentole impliciti e non disattivabili.
- Allenamenti API: array senza limite globale e duplicati ammessi, quindi nessun massimo finito del fabbisogno backend. L’app attuale, con otto sport distinti a 360 min intensi ciascuno, arriva a 22.804 kcal/giorno; minimo 1.200. Non modificati i limiti approvati.
- pasti_casa: la UI richiede almeno una cena, ma il backend accetta tutte le cene false; genera.js può poi sostituire giorni_cottura=[] con tutti i giorni.
- Il banco riduce i pranzi fuori ai feriali e imposta household_size=1; il Python non usa sesso/età, attrezzi o il calendario completo.
- Domande non nutrizionali: persone in casa servono alla spesa; consenso, nome, avatar, email, tema, notifiche, calendario e impronta dispositivo servono ad account/UI/accesso, non alla scelta nutrizionale dei piatti. Attività, obiettivo, antropometria e sport sono già usati a monte dal calcolo del target.
- Stagionalità: la voce 170000 (cipolle) ha commento Corn e mesi luglio–novembre; verificare prima del nuovo uso nel generatore.
- Provenienza pepe_nero_it: source dichiara FDC 171331, che in SR Legacy è poultry seasoning; il pepe nero è 170931. Non trasferire nutrienti dall’ID sbagliato.
- Salvia/maggiorana: stato fresco dichiarato e macro vicini alle spezie secche; verificare prima di arricchire i micronutrienti.
- Audit ricette: 431 piatti con almeno un conteggio IT/EN fuori 5–8; 131 con conteggi IT/EN diversi; sospetti semantici separati dai difetti certi in fase-A/catalogo-difetti.json.


## Blocco A-B — STOP PARTE 1.1: copertura micronutrienti, 5 novembre 2026

Soglia approvata 90% invariata. Sui 215 alimenti del perimetro IT: calcio187 (86,98%), ferro184 (85,58%), zinco172 (80,00%), folatiDFE157 (73,02%). Verifica indipendente: 700 valori confrontati con gli originali USDA/CREA, sei zeri effettivamente nelle fonti. Elenchi esatti e motivi in fase-A/micronutrienti-mancanti.md; dati non ancora scritti in fase-A/micronutrienti-staging.json. Occorre completare gli abbinamenti e le fonti dei campi mancanti; non usare NULL come zero e non abbassare la soglia. Nessuna migrazione, nessuna 2G. Parti1.2–4 non avviate dopo lo stop.


## Modalità notte — 5 novembre 2026
- Backend: limitare numero di sessioni, duplicati e carico globale di allenamento. Il massimoUI22804kcal deriva da8sport distinti contemporaneamente al massimo; la duplicazione non limitata nell'API rende il massimo illimitato. Non attribuire il massimoUI finito ai duplicati: sono due problemi separati. Per il bloccoA-B massimo5000kcal autorizzato.
- STOP1.1 precedente superato dal criterio ponderato e dalle stime autorizzate in chat. Nessun DB modificato: 2G/2H solo offline.

- Test storici del banco:59PASSA prima della revisione;dopo A-B34PASSA/25FALLISCE perché fixture/snapshot impongono regole precedenti e mancano i nuovi dati. Migrare a scenariA-B mantenendo i controlli sostanziali;non ridurre i nuovi criteri per farli passare.9testA-B dedicati già passano.

- Banco A-B completo in corso sul commit0cc1ac1:prima di cambiare ancora il risolutore conservare tutti i risultati e i tempi. P05/101ha già restituitoUNKNOWN;non è un'impossibilità dimostrata. Verificare il confine tecnico2800kcal del punto iniziale senza cambiare la regola del terzo spuntino,che resta soltanto sopra2800.
- FASE4e:contratto in integrazione/calibrazione.md;registrare la prova kcal richiesta2250contro vecchio profilo2400 prima di dichiarare l'integrazione verificata. Nessun collegamento alla produzione.

- Corretto nel Python l'inviluppo olio:al passo5usava ancora5g invece dei3g autorizzati. Tetti15/37g invariati.
- E29 ora ha prova minima discreta Avanzi+Ripetizioni e replay indipendente positivo;rifare il banco sul nuovo commit. Nessun declassamento dei micronutrienti giustificato dai soli timeout.
- Varietà sotto50%nel primo banco completo:P21,E10,E15,E24. Verificare dopo il nuovo suggerimento;non cambiare soglie o profili.

- SuitePython completa dopo le correzioni:53PASSA/2FALLISCE(solo durata nei test storici2FdiP34eP07,44,4/49,0s contro30). Sono in ripetizione senza altre generazioni concorrenti;non alzare la soglia per farli passare. I22testA-B/nuove regole passano.

- Revisione prudente sale:2G-revisione-sale a1d9f45b15afe4bb6f344449b5e34f52ef98ac1b80c84659ef0e0ddc1676649e. Sei conversioni sodio→sale corrette,fonte pepe corretta,tre succhi tolti dai componenti di frutta. Lupini in salamoia sospesi:saleNULLfinché non c’è una scheda ufficiale coerente. Nessuna scritturaDB.
- L’audit sale copre45alimenti con codiceUSDAesplicito;restano altri alimenti con fonti generiche/etichette da controllare. Non presumere che l’intero archivio macro sia stato verificato.
- Prototipo per nuclei numerici5000:proiezione necessaria step0INFEASIBLE,step7non dimostrato impossibile;E23step7FEASIBLE. Il nucleo sufficiente di7gruppi non è dimostrato minimo(due controproveUNKNOWN). Non autorizza concessioni. Esperimenti nello spaziowork della chat,non nel servizio.

- Misura indipendente della varietà:nel banco1649P20resta sotto50%(min21,43%). Non basta che il banco nutrizionale sia36/36;rifare la misura sui dati del sale rivisti prima di certificareK5.
- Opzione3spuntini a≤2800kcal:conflitto fra richiesta esplicitaL1e tettoL3che non autorizza quel terzo spuntino. Mai restituire2spuntini fingendo di rispettare la richiesta;spiegare l’incompatibilità e verificare il nucleo,senza alterare il giudiceR1. La copertura di questa opzione resta da risolvere nel banco1000/coppie.

- Banco2G-rivista1735:due abortC++inE32/101edE34/101,Check failed heuristics.fixed_search nel percorso MinimizeL1DistanceWithHint. Soluzione prudente:disattivare repair_hint(istruzione del manutentoreOR-Tools,https://groups.google.com/g/or-tools-discuss/c/AWIci28ChPM/m/L37GydgJAAAJ),conservando il normale punto iniziale e tutti i vincoli. Regressione dedicata da registrare.

- Fotografia2H: il banco standard2203 sul codice3922c66 ha20/36profili approvati e16con almeno una ricerca inconclusa,senza errori. La ricerca esplicita evita il percorso nativo difettoso ma richiede ancora lavoro;non dichiarare K4/K5veri. Non adottati gli esperimenti di budget esteso e linearizzazione0,salvati nello spazio work.
- Spazio sul Mac: copia temporanea fallita e secondo banco contemporaneo respinto dal controllo automatico;usare prove sequenziali con riserva512MiB e limiti di archivio dichiarati,senza eliminare file dell’utente. Il banco1000richiederà risultati compatti o lotti limitati.

## Blocco 5 — decisioni aperte dopo il controllo del 21 novembre 2026

1. **Consegna entro 45 s.** La precedenza di A può trattenere un B già pronto fino alla scadenza. Opzioni: trovare A prima mantenendo l’attesa, oppure accettare una scadenza anticipata con il gradino più alto già valido. Raccomandazione: mantenere la precedenza finché il compromesso non è misurato sul realistico.
2. **Collegamento a Node.** Il servizio JSONL locale esiste, ma i piani dell’app usano un contratto di salvataggio diverso. Opzioni: servizio persistente unico oppure avvio per generazione con servizio di sostituzione separato. Raccomandazione: un servizio persistente locale e prova del ripristino delle sessioni prima di commutare le rotte.
3. **Varietà delle colazioni componibili.** Nei modelli grandi una combinazione già scartata può tornare in ricerca. Opzioni: vincolo dopo il primo scarto o prima del solve. Raccomandazione: misurare prima il vincolo dopo lo scarto, lasciando invariata la soglia.
4. **Riuso contro lo spreco.** Con i principali fissi la preferenza può lasciare gli ingredienti invariati. Opzioni: mantenerla facoltativa, accenderla ovunque o permettere cambi ai principali. Raccomandazione: mantenerla facoltativa finché si misura un vantaggio ripetibile.
5. **Cucina di casa.** Un pasto tecnicamente ammesso può essere poco plausibile. Opzioni: audit dei menù prima di introdurre regole oppure lista chiusa di abbinamenti. Raccomandazione: audit su una settimana per profilo e decisione sui casi osservati.
6. **Attività giornaliera.** Il contratto attuale conosce i minuti settimanali, non la distribuzione sui giorni. Opzioni: totale verificato e istruzione nell’app oppure rilevazione per giorno. Raccomandazione: rilevare i giorni se il limite giornaliero deve essere verificato dal backend.
7. **Piano per la famiglia.** La spesa è scalabile, il piano copre un fabbisogno individuale. Opzioni: scalare la spesa o progettare porzioni e vincoli per persona. Raccomandazione: mantenere il piano individuale al lancio.
8. **Copertura del catalogo e minimo senza fonte.** Alcuni profili falliscono per tempo, altri potrebbero avere offerta insufficiente. Opzioni: verifica di capacità e fonte ufficiale, oppure allargamento sperimentale del catalogo. Raccomandazione: prova di capacità per ciascun profilo e sostituzione del minimo provvisorio solo con fonte approvata.
