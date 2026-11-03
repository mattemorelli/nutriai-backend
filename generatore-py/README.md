# Generatore Python — blocco 4

Il servizio richiede Python 3.14: OR-Tools 9.15.6755 dispone della wheel macOS arm64 cp314 usata dal .venv; il Python 3.15 del Mac resta al suo posto. Versioni fissate in requirements.txt. Brief in brief/blocco-3.md e brief/blocco-3-quote.md; decisioni precedenti in brief/blocco-2.md e decisioni-blocco-2.md.

Un unico CP-SAT per tutti i sette giorni contiene i vincoli del blocco 2 e aggiunge ripetizioni, quote CREA 2018, amido unico, olio minimo e limite giornaliero per ingrediente. Regole e fonti sono copie offline in quadrio_gen/regole.py. Le quote dei legumi non hanno massimo; i formaggi sono distinti da latte e yogurt tramite l'ancora proteica della ricetta base. Il minimo di un intero gruppo non gradito preferibile è zero. Tutti i candidati compatibili con le regole restano nel modello.

La funzione obiettivo aggiunge, nell'ordine: evitare non graditi, distanza dall'obiettivo proteico, distanza dalla fibra, distanza dalle frequenze consigliate, modelli e alternanza, health_score, calorie e piccolo peso casuale. Pesi dichiarati in regole.py. La preferenza dichiarata per un gruppo intero penalizza anche crostacei/molluschi nel gruppo pesce e ogni portata classificata nel gruppo; tutti restano candidati del modello. Proteine e fibra usano lo scostamento assoluto; la fibra segue max(25 g, energia reale × 0,014). Sono preferenze, non nuovi vincoli.

Un suggerimento deterministico costruisce il punto iniziale dell'intera settimana, ribilancia le quantità nei limiti ammessi e può sostituire una o due portate compatibili. Non modifica candidati, domini, vincoli o obiettivo e non fissa variabili. La scelta di gruppi, giorni e piatti nel suggerimento non diventa una regola del modello. CP-SAT deve comunque accettare tutto il piano. Le risposte FEASIBLE non certificano l'ottimo globale delle preferenze.

Un solo fattore per tutti gli ingredienti non olio, in millesimi. Olio in milligrammi, fra il minimo prescritto e la quantità proporzionale; mai sopra. porzione_g è la somma dei grammi reali, entro 0,5–2 volte il peso base. Coefficienti nutrizionali a scala 100000000, con margini tecnici dichiarati. Dopo il solve tutti i vincoli sono ricontrollati sui grammi reali con frazioni esatte. Nessun piano che fallisce il ricontrollo viene restituito.

Un worker, seme uint32 originale nel JSON e seme CP-SAT modulo 2147483648. Budget deterministico 0,1 con punto ammissibile, 2 per ripararlo, 3 senza suggerimento; nessuna scomposizione della settimana. UNKNOWN non prova impossibilità: ricerca_esaurita è vero soltanto per INFEASIBLE.

Durante la generazione si leggono soltanto fotografia e classificazione locale legata al suo SHA-256, mai soglie o criteri del giudice. Metadati calcolati da Python. L'adattatore passa il JSON senza completamenti, con ambiente del figlio PATH e TZ; la rete è bloccata all'avvio.

Test da generatore-py: .venv/bin/python -B -m pytest -p no:cacheprovider. Dal backend: node --test generatore-py/tests/adattatore.test.cjs generatore-py/tests/quote.test.cjs generatore-py/tests/h4.test.cjs e node --test banco/test/*.test.js. Dopo il banco: QUADRIO_RISULTATI=<risultati.json> node --test generatore-py/tests/metadati108.test.cjs.

Esecuzione: npm run banco -- --adattatore python --semi 101,202,303 --catalogo banco/catalogo/2026-11-03-2F.json.

Il tempo_ms include lettura/hash, costruzione, suggerimento, unica risoluzione, formato e ricontrolli; esclude import delle librerie, avvio del processo e valutazione Node. Il resoconto finale documenta H1–H6, tempi, preferenze e controllo manuale.

## Blocco 4

Il minimo di una quota è zero per qualunque scelta sulla categoria omonima, di qualunque severità; alimento singolo e soli crostacei/molluschi non azzerano pesce. Allergie e intolleranze trasferiscono la consigliata ai legumi. Massimi, divieti e tutti gli altri criteri restano invariati. Fonte: brief/blocco-4.md, decisione di progetto del 3 novembre 2026.

Quando il modello completo è INFEASIBLE, viene ricostruito lo stesso sistema di regole con tutti i candidati strutturalmente compatibili della fotografia, incluse le ricette escluse dai filtri di scelte, Italia, tempo, pane e trasportabilità. Ogni regola è allora attivata da un'assumption. Il percorso ordinario mantiene i filtri equivalenti con tutte le regole attive, per rispettare il limite dei piani. I test confrontano le regole e controllano l'intero assegnamento delle controprove.

Il nucleo sufficiente restituito da CP-SAT viene ridotto per inclusione: i gruppi esterni al nucleo sono spenti, poi si toglie ciascun gruppo e si ricontrolla. Ogni controllo usa lo stesso budget deterministico di 1,0, un worker e nessun obiettivo; con calorie attive viene usata la linearizzazione del risolutore; non si confonde UNKNOWN con impossibilità. In caso di UNKNOWN il gruppo rimane e minimo_dimostrato è false. Quando è true, ogni gruppo è necessario al nucleo, senza pretendere il numero minimo di gruppi fra tutti i nuclei possibili.

Il motivo v1 ha codice vincoli_in_conflitto, gruppi, minimo_dimostrato e spiegazione, con frasi italiane da regole.py. Nessuna modifica al formato congelato del banco. I limiti massimi vengono separati dai minimi per ogni quota. La struttura obbligatoria dei pasti resta sempre attiva. Nelle sole controprove senza il gruppo porzioni il fattore ha dominio tecnico fino a 100, mentre nei piani restano 0,5–2 e tutti i tetti approvati. Le accelerazioni diagnostiche sono conseguenze dei coefficienti e della disponibilità, guardate dalle assumptions da cui dipendono.

I sei casi I3 sono temporanei nei test; profili.json resta invariato. Il calendario opzionale pranzo_fuori_giorni consente il caso temporaneo di sette pranzi fuori; senza questo campo il booleano conserva i soli feriali. I piani ordinari devono restare entro 10 s, le risposte impossibili con spiegazione entro 30 s nelle verifiche del brief.
