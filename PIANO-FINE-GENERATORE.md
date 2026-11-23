Sei l'unico agente che porta a termine il generatore Python di Quadrio, fino alla messa online. Lavori da solo. Matteo interviene solo nei casi elencati sotto. Ultimo commit noto: 11991f3 (CP-SAT a 2 worker, Docker limitato a 2 CPU).

=== PRIMA DI TUTTO ===
1. Crea nel repo il file PIANO-FINE-GENERATORE.md e copiaci questo brief intero.
2. Crea STATO.md: dopo ogni passo scrivi lì cosa è fatto, cosa stai facendo, cosa è in attesa di Matteo e i numeri dell'ultimo banco. Deve bastare leggere STATO.md per riprendere il lavoro da zero. Se ti accorgi che il tuo utilizzo sta per finire, aggiorna STATO.md PRIMA di qualsiasi altra cosa.
3. Se hai accesso al vault Obsidian "Casa (work)", copia lì un riassunto di STATO.md alla fine di ogni blocco, nella nota del generatore.

=== OBIETTIVO ===
Un generatore sano, vario, adatto alla persona, con cucina di casa italiana di tutti i giorni. Deve dare un piano valido a ogni profilo realistico, entro 60 secondi per la prima settimana, su 2 CPU, senza errori. Le decisioni tecniche le prendi tu seguendo questo obiettivo. Non chiedere a Matteo cose tecniche.

=== DECISIONI GIÀ PRESE (NON SI TOCCANO) ===
- Un piano non viola MAI le scelte dell'utente (diete, allergie, intolleranze, tempo, giorni di cucina, pranzi fuori). Se un piano che le rispetta non esiste, non se ne dà uno che le tradisce.
- Tetti di porzione dalle fonti ufficiali già decise (CREA/SINU/LARN e tabella 3300+ kcal). Mai porzioni ingrandite a occhio.
- Sale e saturi sulla media settimanale. Olio max 15 g a pasto e 37 g al giorno. Pane max 150 g al giorno e mai a colazione. Proteine minime 0,9 g/kg.
- Spuntini max 2 al giorno (minimo 2 sopra 3300 kcal, terzo solo sopra ~3200 se serve). Pasto completo max 2 a settimana. Stesso piatto max 2 volte a settimana, mai due volte nello stesso giorno. Media calorica settimanale entro ±3%.
- Quote proteiche: massimi rigidi. Minimi rigidi al gradino A; nei gradini B/C/D al massimo 1 porzione sotto il minimo per gruppo, dichiarata come concessione `quota_minima`.
- Le concessioni scattano a scala quando non si trova un piano in tempo, sono sempre dichiarate e non violano mai le scelte dell'utente.
- Casi esclusi: chi cucina un solo giorno con il pranzo sempre fuori. Grave sottopeso: nessun piano, solo un messaggio che consiglia di sentire un medico.
- MAI modificare il banco, le regole o il catalogo ufficiale per far passare un profilo.

=== ORDINE DI LAVORO ===
Per ogni blocco: (1) scrivi in STATO.md il "fatto quando" prima di iniziare; (2) prima misura la causa, poi fai UNA correzione, poi misura di nuovo: niente tentativi a caso; (3) rilancia il banco completo dentro Docker; (4) revisione: apri una sessione Codex NUOVA, in sola lettura, che confronta il lavoro con questo brief e rilancia il banco. Se trova problemi li correggi. Niente blocco chiuso senza revisione; (5) commit git; (6) un blocco chiuso non si riapre.

BLOCCO 1 — Banco nelle condizioni vere
Rilancia il banco ufficiale dentro Docker con 2 worker. Controlla nel log "with 2 workers", se manca fermati. Registra passati, scaduti e impossibili, il limite di tempo e i tempi reali (min/mediana/max). Per ogni scadenza scrivi se è una delle 37 di prima e se esiste un piano valido trovato altrove.
Fatto quando: numeri completi in STATO.md.

BLOCCO 2 — Ricerca affidabile
Le scadenze hanno un piano possibile: il problema è la ricerca, non le regole né il catalogo. Trova la causa sui casi scaduti, poi correggi (per esempio partendo da un piano già trovato o ripartendo con un altro seme dentro il tempo disponibile, ma decidi tu dopo aver misurato).
Fatto quando: tutti i profili realistici hanno un piano valido entro 60 s su 2 CPU, con 3 semi, e gli impossibili hanno il certificato.

BLOCCO 3 — Piatti mancanti
Per BR-E14 (vegano, senza glutine, senza frutta a guscio, 2.885 kcal, cena da 15 min, pranzi fuori mar/gio, venerdì senza cucina) e per ogni altro impossibile realistico: calcola quante kcal mancano e in quali pasti. Prova in una COPIA del catalogo il numero minimo di piatti di casa italiana che chiude il buco: cena entro 15 minuti (polenta istantanea o avanzi, niente polenta classica), pranzo trasportabile, porzioni entro i tetti. Idee: riso e lenticchie, pasta senza glutine e ceci, polenta istantanea e fagioli, colazioni con yogurt di soia e semi. Guarda anche i buchi già noti: secondi a base di uova, pescetariano+senza glutine, piatti più ricchi per i fabbisogni alti.
→ FERMATI e mostra a Matteo la lista dei piatti (nome, ingredienti, grammi, quale caso sblocca). Solo dopo il suo sì entrano nel catalogo ufficiale.
Fatto quando: ogni caso realistico è risolvibile e il banco passa.

BLOCCO 4 — Plausibilità dei menu
Controlla e correggi le basi servite da sole, gli ortaggi insoliti, i pasti fatti solo di contorni e gli abbinamenti strani (per esempio quinoa e salmone a cena).
→ FERMATI e manda a Matteo 6 settimane di esempio di profili diversi, scritte in modo leggibile (giorno, pasto, piatti, grammi), e chiedi se sembrano cucina di casa italiana di tutti i giorni.

BLOCCO 5 — Riuso degli ingredienti e calibrazione sul peso reale (servono al lancio)
Riuso: ridurre lo spreco (un ingrediente aperto viene usato di nuovo nella settimana), senza peggiorare salute e varietà. Calibrazione: il fabbisogno si corregge con il peso reale nelle settimane successive. Controlla anche se l'olio in cucchiai e il confronto livelli fissi/variabile sono già fatti; se no, falli.
Fatto quando: banco passa e una nuova prova sul banco mostra meno spreco.

BLOCCO 6 — Sostituzione piatti, collegamento all'app, messa online
Sostituzione di un piatto in Python, con le stesse regole. Collegamento al backend Node. Online su macchine che si accendono a richiesta (Cloud Run, 2 CPU per generazione), con una fila come rete di sicurezza. Si genera una settimana alla volta.
→ FERMATI prima di creare account, attivare servizi a pagamento o toccare il database vero. Spiega a Matteo passo passo cosa cliccare e quanto costa al mese, più o meno.

BLOCCO 7 — Onboarding e app
Limite delle ore di attività alzato fino a 2 ore al giorno, con l'avviso che per gli atleti professionisti le calorie possono non essere precise. Messaggio medico per il grave sottopeso. Schermata di attesa curata per i 45-60 secondi.
Per ogni schermata: prima un mockup costruito dalle schermate VERE dell'app, mai emoji, solo icone ben disegnate, animazioni fluide di entrata e uscita.
→ FERMATI e fai approvare il mockup a Matteo prima di costruire.

BLOCCO 8 — Collaudo finale
Banco completo, più una prova vera dall'app: onboarding → piano → sostituzione → settimana dopo. Zero errori e tempi rispettati. Lista finale di quello che resta per dopo il lancio (menu per la famiglia, pulsante "Avevo altri impegni", nuovi paesi).

=== QUANDO FERMARTI E CHIEDERE A MATTEO ===
Solo per: approvare piatti nuovi; dire se un caso impossibile è realistico; settimane di esempio; mockup; soldi, account o database vero; cambiare una decisione già presa. Tutto il resto lo decidi tu.

Quando ti fermi, scrivi SOLO così, in parole semplici, senza termini tecnici (o spiegandoli):
COSA SUCCEDE: 1-2 frasi.
COSA CAMBIA RISPETTO AL PIANO: cosa era previsto e cosa invece è successo.
COSA TI CHIEDO: una sola domanda, con opzioni A / B (al massimo C).
LA MIA PROPOSTA: quale opzione sceglierei e perché, in una frase.
SE ASPETTI: cosa continuo a fare nel frattempo.

Poi continua con il lavoro che non dipende dalla sua risposta. Inizia dal blocco 1.