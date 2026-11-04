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
