# Parte 0.1 — inventario delle regole

Stato iniziale, prima di qualsiasi modifica al banco/Python/database. Precedenza: correzioni4novembre > bloccoA-B > brief precedenti. Le fonti di salute in questa parte sono dichiarate e vanno verificate prima dell’implementazione.

| Regola e descrizione | genera.js / moduli | Banco | Python | Livello finale | Fonte | Decisione A-B |
| --- | --- | --- | --- | --- | --- | --- |
| dieta: Esclude categorie della dieta, con categorie contenute; quattro diete compreso vegano. | genera.js:417 | banco/criteri.js:57 | generatore-py/quadrio_gen/catalogo.py:54 | 1 | scelta utente; brief A-B | Invariata; tutte le diete nei profili estremi. |
| allergie_intolleranze: Vincoli assoluti risolti a food_id o categoria; riferimenti mancanti non verificabili. | genera.js:1425 | banco/criteri.js:102 | generatore-py/quadrio_gen/catalogo.py:58 | 1 | scelta utente; vincoli-verificabili.js | Mai allentare; distinguere allergene e ruolo nutrizionale. |
| non_graditi: Preferenze preferibili distinte dai vincoli assoluti, anche su un intero gruppo. | genera.js:1435 | banco/criteri.js:103 | generatore-py/quadrio_gen/quote.py:33 | 3 preferenza | decisione di progetto, 3 novembre 2026; brief parte 3 | Priorità più alta dell’obiettivo; non trasformare preferibile in allergia. |
| solo_italia: Mercato it e Italia oppure generici con profilo neutro. | genera.js:59 | banco/criteri.js:88 | generatore-py/quadrio_gen/catalogo.py:69 | 1 | decisione di progetto; brief A-B | Conservare il perimetro; audit culinario separato, senza riclassificare i piatti. |
| calorie_giorno: Energia entro ±10% del target. | genera.js:338 | banco/soglie.json:12 | generatore-py/quadrio_gen/regole.py:10 | 3 senza allentamento | decisione di progetto; correzioni 4 novembre 2026 | Valore invariato; non attribuire all’OMS. |
| calorie_media: Media energetica settimanale ±3%. | ASSENTE come soglia ±3% | banco/soglie.json:13 | generatore-py/quadrio_gen/regole.py:11 | 3 allentabile 1 | decisione di progetto, 3 novembre 2026 | ±3%→±5% solo con INFEASIBLE e prova minima. |
| proteine_minime: 0,9 g/kg/die; sopra BMI30 peso a BMI25. | genera.js:247 | banco/soglie.json:20 | generatore-py/quadrio_gen/regole.py:12 | 2 valore da verificare / 3 se interno | LARN dichiarati; correzioni regola generale | Verificare valore per età e separare la correzione BMI interna dalla fonte. |
| obiettivo_proteico: 1,2/1,4/1,6 g/kg secondo minuti di forza, riferimento BMI. | fabbisogno.js:92 | banco/soglie.json:370 | generatore-py/quadrio_gen/obiettivo.py:18 | 3 preferenza | decisione di progetto, 9 ottobre 2026 | Seconda priorità dell’obiettivo; non confondere obiettivo e minimo. |
| porzioni: Tetti per ingrediente/portata e pasta 100/110g secondo modello. | gruppi-porzioni.js:69 | banco/soglie.json:27 | generatore-py/quadrio_gen/regole.py:53 | 2 dove ufficiale / 3 senza allentamento per tetti interni | CREA/SINU per porzioni standard; decisioni progetto per moltiplicatori | Verificare ogni numero; una porzione standard ufficiale non è automaticamente un massimo ufficiale. |
| fattore_porzione: Fattore ricetta 0,5–2 e massa reale dopo riduzione olio. | genera.js:170 | banco/criteri.js:180 | generatore-py/quadrio_gen/regole.py:8 | 3 senza allentamento | decisione di progetto; minimo0,5 provvisorio già in DA-FARE | Conservare senza attribuzione scientifica; scale JS e Python sono differenti. |
| olio: Massimo 15g/pasto,37g/die; olio riducibile indipendentemente dagli altri ingredienti. | genera.js:9 | banco/soglie.json:41 | generatore-py/quadrio_gen/regole.py:15 | 3 senza allentamento | decisione di progetto, 30 ottobre e2 novembre2026 | Valori invariati, etichetta corretta. |
| olio_minimo: Minimo min(5g,olio proporzionale) per ricetta con olio. | ASSENTE come criterio5g | banco/soglie.json:421 | generatore-py/quadrio_gen/regole.py:81 | 3 allentabile 5 | decisione di progetto,3 novembre2026 | 5→3g solo con prova; conservare proporzionalità degli altri ingredienti. |
| pane: Massimo150g/die e0 a colazione attuali. | Tetti diversi in limitiDi | banco/soglie.json:30 | generatore-py/quadrio_gen/regole.py:17 | 2 valoreCREA da verificare; divieto colazione3 senza allentamento | CREA2018pp130–132; decisione di progetto | Passare a125/175/225g per fasce kcal se confermati come derivazione; specificare fonte vs scelta. |
| sale: Attuale media5g,tetto6g. | genera.js:321 | banco/soglie.json:151 | generatore-py/quadrio_gen/regole.py:18 | 2 | OMS Healthy diet26gennaio2026 | Sostituire con <5g OGNI giorno; confronto strettamente inferiore. |
| saturi: Attuale media10%,tetto12%. | genera.js:321 | banco/soglie.json:159 | generatore-py/quadrio_gen/regole.py:20 | 2 | OMS Healthy diet26gennaio2026 | Sostituire con ≤10% energia OGNI giorno. |
| fibra: Registrata: max25g,0,014g/kcal; preferenza in Python. | genera.js:313 | banco/soglie.json:362 | generatore-py/quadrio_gen/regole.py:98 | 2 minimo;3 preferenza ulteriore | EFSA2017 tabella2 | Minimo25g OGNI giorno; la maggiorazione per kcal è interna. |
| frutta_verdura: Frutta fresca+verdura, patate escluse. | ASSENTE | ASSENTE | ASSENTE | 2 | OMS Healthy diet | Almeno400g OGNI giorno. |
| zuccheri_liberi: Zuccheri aggiunti più miele,sciroppi,succhi. | ASSENTE | ASSENTE | ASSENTE | 2 | OMS Healthy diet | <10%energia OGNI giorno;<5% preferenza. |
| carni_trasformate: Massimo1 pasto/settimana di carne_processata. | ASSENTE | ASSENTE | ASSENTE | 2 se fonte numerica,altrimenti3 senza allentamento | CREA2018 consumo occasionale; brief | Distinguere occasionalità dalla soglia interna di1pasto. |
| micronutrienti_AR: Calcio,ferro,zinco,folati secondo sesso/età. | ASSENTE | ASSENTE | ASSENTE | 2 | EFSA2017 tabelle4,6,8,10 | Media settimanale≥AR; STOP se oltre3profili impossibili. |
| micronutrienti_PRI: Copertura PRI degli obbligatori. | ASSENTE | ASSENTE | ASSENTE | 3 preferenza | EFSA2017 | Terza priorità dell’obiettivo. |
| micronutrienti_AI: B12,iodio,D,EPA+DHA. | ASSENTE | ASSENTE | ASSENTE | 3 obiettivo e avviso | EFSA2017 | Mai vincolo; NULL=non verificabile,mai zero. |
| attrezzi: Tutti gli attrezzi richiesti dal piatto devono essere posseduti. | ASSENTE | banco/soglie.json:390 disattivato | ASSENTE | 1 | scelta utente;mockup app | Attivare; otto codici del prototipo; fornelli/pentole impliciti,non disattivabili. |
| freddo_veloce: Principale proteico freddo+amido+verdura,tutti freddi,≤10min. | ASSENTE | ASSENTE | ASSENTE | 3 modello senza allentamento | decisione29ottobre2026;brief | Aggiungere dati e modello. |
| colazione_componibile: Latte/yogurt o alternative+base secca+frutta;accessori con tetto. | ASSENTE | ASSENTE | ASSENTE | 3 modello senza allentamento | decisione30ottobre2026;brief | Aggiungere come alternativa al piatto; pane escluso. |
| principali_recenti: Evitare principali della settimana precedente. | ASSENTE | ASSENTE | ASSENTE | 3 preferenza forte | brief A-B parte3 | Nuovo input facoltativo,test dedicato. |
| integrali: Almeno metà porzioni cereali integrali come preferenza. | ASSENTE | ASSENTE | ASSENTE | 3 preferenza | brief A-B parte3 | Nuovo criterio obiettivo,non vincolo rigido. |
| health_score: JS gradini7→6,5→6;Python non filtra ancora il punteggio. | genera.js:102 | ASSENTE | ASSENTE nel filtro ammesse | 3 senza allentamento minimo6;preferenza sopra6 | decisione4novembre2026 | Imporre ≥6 in tutti i percorsi; non citare CLAUDE come fonte sanitaria. |
| occasione: JS ammette quotidiano/lungo;Python non applica filtro. | genera.js:1181 | ASSENTE | ASSENTE | 3 senza allentamento | decisione4novembre2026 | Escludere occasionali dalla rotazione. |
| tempo: Cena dal profilo;pranzo40;colazione15;spuntino10;weekend clamp(cena+15,40,60). | genera.js:2495 | banco/criteri.js:11 | generatore-py/quadrio_gen/metadati.py:34 | 1 | scelta utente;decisioni2novembre2026 | Non derogare ai tempi dichiarati;JS ha ancora limiti differenti per pranzo/weekend. |
| tecnica_feriali: Tecnica semplice nei giorni1–5. | genera.js:1670 | ASSENTE | ASSENTE | 3 senza allentamento | decisione di progetto;genera.js | Ripristinare in banco e Python. |
| trasportabili: Pranzi fuori:trasportabile=true;JS calendario per giorno. | genera.js:1595 | banco/criteri.js:11 | generatore-py/quadrio_gen/metadati.py:41 | 1 | scelta utente | Conservare e rappresentare tutti i7giorni,non solo feriali globali. |
| giorni_cucina_avanzi: Giorni senza cucina solo pronti o avanzi entro2giorni precedenti stessa settimana. | genera.js:1667 | ASSENTE come criterio autonomo nel banco;documentato in README | generatore-py/quadrio_gen/regole.py:30 | 1 | decisione2novembre2026 | JS può risalire al secondo precedente senza limite2giorni; Python applica2;aggiungere ricontrollo indipendente nel banco. |
| ripetizioni_principali: Ogni principale preparato una volta,settimana;avanzi esclusi. | genera.js:13 | banco/soglie.json:184 | generatore-py/quadrio_gen/regole.py:69 | 3 senza allentamento | decisione3novembre2026 | Conservare. |
| ripetizioni_spuntini: Stesso spuntino massimo3volte/settimana. | genera.js:2301 | banco/soglie.json:184 | generatore-py/quadrio_gen/regole.py:70 | 3 senza allentamento | decisione di progetto | Conservare. |
| varieta_settimanale: Ogni piatto massimo2preparazioni;esenti5pani semplici. | PARZIALE:secondi/spuntini | banco/soglie.json:526 | generatore-py/quadrio_gen/regole.py:136 | 3 allentabile2 | decisione3novembre2026 | 2→3 solo con prova minima. |
| varieta_giornaliera: Ogni dish_id massimo1volta al giorno,esclusi5pani semplici. | PARZIALE:principale ingrediente | banco/soglie.json:568 | generatore-py/quadrio_gen/regole.py:137 | 3 senza allentamento | decisione3novembre2026 | Conservare. |
| spuntini: Fino a2/die nel Python;JS input0–3 o automatico. | richiesta-generazione.js:1 | banco/soglie.json:345 | generatore-py/quadrio_gen/regole.py:23 | 3 allentabile3 | decisione di progetto | 2→3 SOLO sopra2800kcal e dopo prova; input utente esplicito è livello1. |
| modelli: Completo,piatto_unico,secondo_contorno;ruolo proteico solo contorno non basta. | modelli-pasto.js:2 | banco/catalogo.js:31 | generatore-py/quadrio_gen/metadati.py:22 | 3 senza allentamento per struttura | decisioni2C e brief | Aggiungere freddo_veloce e colazione componibile senza perdere ruoli. |
| completi: Massimo2pasti completi/settimana. | modelli-pasto.js:44 | banco/soglie.json:357 | generatore-py/quadrio_gen/regole.py:22 | 3 allentabile6 | decisione2novembre2026 | 2→3 dopo quinto allentamento. |
| amido_unico: Una portata amidacea;accompagnamento cena solo pane/patate. | genera.js:1289 | banco/soglie.json:398 | generatore-py/quadrio_gen/regole.py:80 | 3 allentabile4 | decisione3novembre2026 | Ammettere pane accanto primo/unico;altra regola amidi cena resta come brief. |
| ingrediente_giornaliero: Massimo2portate/die con stesso food_id;esclusioni dichiarate. | migliora-ingredienti.js:5 | banco/soglie.json:432 | generatore-py/quadrio_gen/regole.py:85 | 3 allentabile7 | decisione3novembre2026 | 2→3 solo al settimo passo. |
| quote: Frequenze settimanali per6gruppi,esenzioni dieta e minimi azzerati da categorie scelte. | genera.js:400 | banco/criteri.js:208 | generatore-py/quadrio_gen/quote.py:14 | 2 se numero ufficiale,3 se derivazione interna | CREA2018pp130–132;decisione3novembre2026 | Separare frequenze consigliate e limiti interni;verificare tutte le colonne kcal. |
| stagionalita: Corpus presente solo nel riepilogo spesa;nessun uso nella scelta menu. | stagionalita.js:19 | ASSENTE | ASSENTE | 3 preferenza | corpus interno esistente;brief | Usare mese di inizio settimana,zona centro;non attribuire al corpus fonti assenti. |
| concessioni: JS gradini diversi;Python nessuna scala A-B. | genera.js:102 | banco/criteri.js:51 | generatore-py/quadrio_gen/formato.py:11 | 3 meccanismo | brief A-B | Sostituire con7passi ordinati,ogni passaggio preceduto da INFEASIBLE,non UNKNOWN. |
| impossibile_minimo: Nucleo ridotto con controprove,same model gruppi. | genera.js:61 | banco/criteri.js:51 | generatore-py/quadrio_gen/conflitti.py:6 | 3 requisito prodotto | brief blocco4 e A-B | Valido solo dopo tutti gli allentamenti;budget totale25s;non spacciare timeout per impossibilità. |
| seme: JS RNG dal seme;Python usa anche punto iniziale tecnico0. | genera.js:570 | metadati seme | generatore-py/quadrio_gen/modello.py:37 | 3 requisito prodotto | brief A-B | Eliminare punto iniziale fisso;test101/202/303≥50%principali diversi. |
| household_size: Letto in JS ma porzioni piano personali;spesa moltiplicata. | genera.js:1571 | banco/client-memoria.js:19 | ASSENTE | 1 dichiarazione;nessun moltiplicatore piano | app Onboarding:Sets the shopping list,not the plan | Documentare come variabile spesa,non moltiplicare fabbisogno individuale. |
| famiglie_sapori: Famiglia/profilo compatibili,pesi paese25,generico6,altro1. | genera.js:1604 | solo misurata | ASSENTE | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | L3 solo misurata;non introdurre blocchi stilistici. |
| salse_industriali: Massimo1piatto distinto con salsa industriale nella ricerca JS. | genera.js:2205 | ASSENTE | ASSENTE | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | L3 solo misurata. |
| sostituti_senza_glutine: Esclude sostituti SG non richiesti. | genera.js:1285 | ASSENTE | ASSENTE | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | L3 solo misurata;non esclusione sanitaria. |
| tofu_onnivori: Tofu/tempeh vietati a onnivori/pescetariani per precedente scelta. | genera.js:897 | ereditata da caricaVincoli | generatore-py/quadrio_gen/regole.py:37 | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | L3 solo misurata: non è scelta alimentare dichiarata dalla persona. |
| esiti_gusto: Due rifiuti per gusto negli ultimi300esiti escludono piatto. | genera.js:1514 | ASSENTE:storico vuoto | ASSENTE | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | L3 solo misurata;tempo/ingredienti/altro non valgono rifiuto gusto. |
| piatti_bloccati: Mantiene giorno/pasto/slot del piatto salvo nuovi divieti. | genera.js:1631 | ASSENTE:blocchi vuoti | ASSENTE | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | L3 solo misurata,non nominata dal brief;se input rappresentato,documentare. |
| swap_giri: Quattro giri:tempoExtra0/10/15/20,score7/7/6.5/6,paese/ripetizioni. | sostituisci.js:9 | ASSENTE | ASSENTE | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | Solo inventario;non modificare sostituisci in questo blocco. |
| swap_preservazione: Swap conserva ruoli,tempi,porzioni,quantità giorno e quote settimana. | sostituisci.js:138 | ASSENTE | ASSENTE | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | Solo inventario;nuovi criteri non sono ancora applicati allo swap. |
| cook_passi: IT/EN5–8passaggi,stesso numero,azione singola,tempo Xmin. | CLAUDE.md:36 | ASSENTE | ASSENTE | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | Audit catalogo;nessuna riscrittura ricette nella parte0. |
| cook_temperature: Temperature per specie e segnali di cottura della regola7. | CLAUDE.md:51 | ASSENTE | ASSENTE | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | Audit/DA-FARE;non cambiare automaticamente la sicurezza delle ricette. |
| ruoli: Ancora proteica su grammi proteina>=10o>=25%;altri ruoli grammi40o20%. | CLAUDE.md:72 | banco/catalogo.js:67 | generatore-py/quadrio_gen/metadati.py:5 | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | Mantenere separazione ruoli/categorie;problemi catalogo segnalati. |
| integrita_dati: Foto/hash,letture paginate con ordine unico,DB vietato nel generatore. | genera.js:82 | banco/README.md:27 | generatore-py/quadrio_gen/main.py:17 | 3 solo misurata | codice/progetto attuale;CLAUDE dove indicato | Conservare;tecnica di verifica,non soglia nutrizionale. |

## Tutti i criteri congelati presenti in soglie.json

| Criterio | Riferimento | Valore attuale | Tipo attuale | Fonte attuale |
| --- | --- | --- | --- | --- |
| scelte_utente | banco/soglie.json:5 | 0 | rigido | genera.js:417,885,897,1425; decisione di progetto, 2 novembre 2026 |
| calorie | banco/soglie.json:10 | {"giorno_tolleranza": 0.1, "media_tolleranza": 0.03} | rigido | genera.js:375 (giorno); decisione di progetto, 3 novembre 2026 (media ±3%) |
| proteine_minime | banco/soglie.json:18 | {"g_kg": 0.9, "bmi_correzione": 30, "bmi_riferimento": 25} | rigido | decisione di progetto, 2 novembre 2026 (0,9 g/kg adulti, indicato LARN nel prompt); fabbisogno.js:71 (peso) |
| porzioni | banco/soglie.json:27 | {"gruppi": {"pane": 60, "patate": 250, "verdura": 300, "carne_rossa": 100, "carne_bianca": 150, "pesce_fresco": 180, "pesce_conservato": 80, "uova": 100, "legumi": 200, "formaggio_leggero": 100, "formaggio_grasso": 50, "olio": 15, "frutta_secca": 30, "frutta_fresca": 225, "latte": 250, "yogurt": 188, "cereali_colazione": 45, "fette_biscottate": 30, "biscotti_secchi": 38, "tofu_tempeh": 200, "crostacei_molluschi": 180, "polenta": 582, "frutta_essiccata": 30, "farina_legumi": 50, "farine_cereali": 80, "olive": 30, "marmellata": 10, "cioccolato": 10, "miele": 5, "zucchero": 5}, "pasta_riso": {"primo_con_secondo": 100, "piatto_unico": 110}} | rigido | gruppi-porzioni.js:69-85; decisione di progetto, 2 novembre 2026 (nessun moltiplicatore; ogni ingrediente); PARTE 2D approvata, nuovi gruppi: fonti_gruppi_2d |
| olio | banco/soglie.json:41 | {"pasto_g": 15, "giorno_g": 37} | rigido | gruppi-porzioni.js:73; valida-porzioni.js:38; decisione di progetto, 2 novembre 2026 |
| pane | banco/soglie.json:30 | {"giorno_g": 150, "colazione_g": 0} | rigido | decisione di progetto, 2 novembre 2026 |
| sale | banco/soglie.json:151 | {"media_g": 5, "giorno_g": 6} | rigido | decisione di progetto, 2 novembre 2026 |
| saturi | banco/soglie.json:159 | {"media_frazione_energia": 0.1, "giorno_frazione_energia": 0.12} | rigido | decisione di progetto, 2 novembre 2026 |
| tempo | banco/soglie.json:167 | {"cena_feriale": "profilo.cena_min", "pranzo_feriale": 40, "weekend": {"da": "profilo.cena_min", "aggiunta": 15, "min": 40, "max": 60}, "colazione": 15, "spuntino": 10, "pronti_min": 0} | rigido | decisione di progetto, 2 novembre 2026 |
| ripetizioni | banco/soglie.json:184 | {"principali": 1, "spuntino": 3} | rigido | decisione di progetto, 2 novembre 2026 |
| solo_italia | banco/soglie.json:192 | {"paese": "italia", "profilo_generico": "neutro", "paesi_generici": ["mediterraneo_generico", "asia_generico", "latino_generico", "centro_nord_generico"]} | rigido | decisione di progetto, 2 novembre 2026 |
| quote | banco/soglie.json:206 | {"carne_rossa": {"min": 0, "max": 1}, "carne_bianca": {"min": 1, "max": 3}, "pesce": {"min": 2, "max": 4}, "legumi": {"min": 2, "max": null}, "uova": {"min": 1, "max": 2}, "formaggi": {"min": 0, "max": 3}} | rigido | CREA 2018, pp. 130-132; decisione di progetto, 3 novembre 2026 |
| spuntini | banco/soglie.json:345 | 2 | rigido | decisione di progetto, 2 novembre 2026 |
| modelli | banco/soglie.json:350 | {"ammessi": ["completo", "piatto_unico", "secondo_contorno"], "completo_settimana_max": 2} | rigido | decisione di progetto, 2 novembre 2026 (definizione piatto_unico PARTE 2C); modelli-pasto.js:99-150 (altre strutture e massimo completo invariati) |
| fibra | banco/soglie.json:362 | {"min_g": 25, "g_kcal": 0.014} | registrato | genera.js:325 |
| obiettivo_proteico | banco/soglie.json:370 | "protein_g_min" | registrato | fabbisogno.js:92-95 |
| non_graditi | banco/soglie.json:375 | "presenze" | registrato | vincoli-verificabili.js:2; decisione di progetto, 2 novembre 2026 |
| diagnostica | banco/soglie.json:380 | ["gradino", "concessioni", "tempo_ms", "seme"] | registrato | decisione di progetto, 2 novembre 2026 |
| attrezzi | banco/soglie.json:390 | {"attivo": false, "motivo": "Nessun dato strutturato sugli attrezzi necessari ai piatti"} | registrato | decisione di progetto, 2 novembre 2026 |
| amido_unico | banco/soglie.json:398 | {"massimo_portate": 1, "gruppi_pane": ["pane"], "gruppi_patate": ["patate"], "altri_gruppi_amidacei": ["pasta_riso", "polenta", "farine_cereali", "farina_legumi", "fette_biscottate", "cereali_colazione", "biscotti_secchi"]} | rigido | decisione di progetto, 3 novembre 2026 |
| olio_minimo | banco/soglie.json:421 | {"minimo_g": 5, "gruppi_olio": ["olio"]} | rigido | decisione di progetto, 3 novembre 2026 |
| ingrediente_giornaliero | banco/soglie.json:432 | {"massimo_portate": 2, "gruppi_esclusi": ["olio", "pane"], "food_id_esclusi": ["169230", "170075", "170917", "170923", "170929", "171315", "171321", "171323", "171328", "171329", "173468", "173471", "173475", "aneto_it", "anice_stellato_it", "basilico_it", "basilico_thai_it", "cannella_it", "cardamomo_it", "citronella_it", "coriandolo_it", "curcuma_it", "curry_it", "erba_cipollina_it", "estragone_it", "kummel_it", "limone_it", "maggiorana_it", "menta_it", "noce_moscata_it", "pepe_nero_it", "prezzemolo_it", "rosmarino_it", "salvia_it", "scorza_limone_it", "succo_limone_it", "timo_it", "vaniglia_it", "zenzero_it"]} | rigido | decisione di progetto, 3 novembre 2026 |
| varieta_settimanale | banco/soglie.json:526 | {"massimo": 2, "dish_id_esclusi": ["310c3710-c4ed-44eb-930d-e9de7413d218", "3831a467-9568-4f68-9a3d-0dd610a80ab3", "40cc7014-35fb-4703-8e72-dd0a67d7488e", "950107bb-00a2-4b6b-9983-b01e4f8c779e", "bbbbbbbb-0000-0000-0000-000000000001"]} | rigido | decisione di progetto, 3 novembre 2026 |
| varieta_giornaliera | banco/soglie.json:568 | {"massimo": 1, "dish_id_esclusi": ["310c3710-c4ed-44eb-930d-e9de7413d218", "3831a467-9568-4f68-9a3d-0dd610a80ab3", "40cc7014-35fb-4703-8e72-dd0a67d7488e", "950107bb-00a2-4b6b-9983-b01e4f8c779e", "bbbbbbbb-0000-0000-0000-000000000001"]} | rigido | decisione di progetto, 3 novembre 2026 |

## Regole non nominate dal brief: Livello 3, solo misurata

- famiglie_sapori: Famiglia/profilo compatibili,pesi paese25,generico6,altro1. Fonte: genera.js:1604. L3 solo misurata;non introdurre blocchi stilistici.
- salse_industriali: Massimo1piatto distinto con salsa industriale nella ricerca JS. Fonte: genera.js:2205. L3 solo misurata.
- sostituti_senza_glutine: Esclude sostituti SG non richiesti. Fonte: genera.js:1285. L3 solo misurata;non esclusione sanitaria.
- tofu_onnivori: Tofu/tempeh vietati a onnivori/pescetariani per precedente scelta. Fonte: genera.js:897. L3 solo misurata: non è scelta alimentare dichiarata dalla persona.
- esiti_gusto: Due rifiuti per gusto negli ultimi300esiti escludono piatto. Fonte: genera.js:1514. L3 solo misurata;tempo/ingredienti/altro non valgono rifiuto gusto.
- piatti_bloccati: Mantiene giorno/pasto/slot del piatto salvo nuovi divieti. Fonte: genera.js:1631. L3 solo misurata,non nominata dal brief;se input rappresentato,documentare.
- swap_giri: Quattro giri:tempoExtra0/10/15/20,score7/7/6.5/6,paese/ripetizioni. Fonte: sostituisci.js:9. Solo inventario;non modificare sostituisci in questo blocco.
- swap_preservazione: Swap conserva ruoli,tempi,porzioni,quantità giorno e quote settimana. Fonte: sostituisci.js:138. Solo inventario;nuovi criteri non sono ancora applicati allo swap.
- cook_passi: IT/EN5–8passaggi,stesso numero,azione singola,tempo Xmin. Fonte: CLAUDE.md:36. Audit catalogo;nessuna riscrittura ricette nella parte0.
- cook_temperature: Temperature per specie e segnali di cottura della regola7. Fonte: CLAUDE.md:51. Audit/DA-FARE;non cambiare automaticamente la sicurezza delle ricette.
- ruoli: Ancora proteica su grammi proteina>=10o>=25%;altri ruoli grammi40o20%. Fonte: CLAUDE.md:72. Mantenere separazione ruoli/categorie;problemi catalogo segnalati.
- integrita_dati: Foto/hash,letture paginate con ordine unico,DB vietato nel generatore. Fonte: genera.js:82. Conservare;tecnica di verifica,non soglia nutrizionale.

## Copertura dei moduli e dei brief

Il grafo in dipendenze.json segue ricorsivamente tutti i require locali di genera.js e sostituisci.js. fonti-codice.json conserva codice e hash di ciascuna fonte. indice-regole-codice.md elenca tutte le costanti,condizioni,filtri,vincoli e clausole dei brief rilevate nel corpus,per rendere rintracciabili anche le scelte tecniche e le condizioni minori non sintetizzate nella tabella. Le condizioni tecniche residue hanno livello3 solo misurata: non diventano automaticamente requisiti sanitari.

| Fonte | Righe | SHA256 | Dipendenze locali |
| --- | --- | --- | --- |
| CLAUDE.md | 163 | e7125ca4209b6fd09f3a92107ee8da9c05cb4c697151d9cf94c4a9a12db31a56 |  |
| banco/README.md | 101 | b7321cdebeaf391c93e39849451f959c2ea633eada83bf6a3a2c592b63552d77 |  |
| banco/catalogo.js | 70 | 83d4054049d06442b396afac8370fe09816a9c5036fa1b00db076dfce8df9366 |  |
| banco/client-memoria.js | 67 | 44bf7dc2b58c7db538dd7d8d7cfb2f7b076c19851f1e9a4cec1e682c713a6612 |  |
| banco/criteri.js | 244 | df33cbf9139551fb4b955253e059980b801a6dd6efaa06172856d51c24a1c97c |  |
| banco/soglie.json | 650 | b110f4e9f7ba70bf1f133853d1d95e999b2dd3931ecb3e6d5b6faf810a3ba85d |  |
| bilancia-grassi.js | 48 | 66fb4b6fd824493bac0db80369b8053422b06c3d1d0305dea8958308afea0964 |  |
| bilancia-proteine.js | 58 | f7c4c2d6341a80724a8c39435e981598fd6176ead0a831f3226fb18bd2ca0376 |  |
| contesto-catalogo.js | 22 | dbb12dc33a5b5dfbde50613362bc83321dae4ca42d8e8b673e0dffb673d49fc6 |  |
| fabbisogno.js | 213 | 8853813015590bbfbadbc1c602adb43808bacc2cf01828edc0cfc85c422a2055 |  |
| genera.js | 3263 | 30072ca3bd8e8d6399ccdaf9897fab1a06a0cbd8830a09ec3218923aa40af4ae | bilancia-grassi.js, bilancia-proteine.js, contesto-catalogo.js, gruppi-porzioni.js, ingredienti-piano.js, migliora-ingredienti.js, modelli-pasto.js, pranzo-flessibile.js, quantita-frutta-secca.js, recupero-proteico.js, richiesta-generazione.js, salvataggio-generazione.js, vincoli-verificabili.js |
| generatore-py/brief/blocco-1.md | 106 | c48b746c39fd847539a126ca6e17a08608f3b19ad4fbb5bfafd15e617eff120d |  |
| generatore-py/brief/blocco-2.md | 79 | a0f550cf55755d8fbb6c66814208ce79ba00fe90b204a7a6f3587578445b42e8 |  |
| generatore-py/brief/blocco-3-quote.md | 47 | 949945fc918328e29d9d2479bb711cbbbb7314085af2311a47fd6103f11a6cad |  |
| generatore-py/brief/blocco-3.md | 83 | 92f608a901834d7d41fbcbe59d8fcdb722c26c6b295cff28d57c8bd724dff075 |  |
| generatore-py/brief/blocco-3b.md | 74 | 20b1866daf2fa494f02fa0323bf423f3719bc76773e4d4a1ba9b8f3c7871a693 |  |
| generatore-py/brief/blocco-4.md | 74 | 041c660f914af5f96fe36231e06e1869c72a8c299780828de2975f6775eefa27 |  |
| generatore-py/brief/blocco-AB-correzioni.md | 24 | b2fd4bbfa322712a491e9de5a60bf26dd325ba61836093a55d99a389f4108ef9 |  |
| generatore-py/brief/blocco-AB.md | 232 | 555c6febd36e8624044f6f93c82625a9746ea330dcc74220dbcce872d7b19988 |  |
| generatore-py/quadrio_gen/__init__.py | 2 | a575ef7338fcc5fc800d3f2ecd5bba3836856d2d8518924807e8a54187560741 |  |
| generatore-py/quadrio_gen/bilancia_suggerimento.py | 55 | 8a36cd3f68095f48b6f87fe63c88d8ae3b5b6c3063e8713be75ceea4c11bfb4e |  |
| generatore-py/quadrio_gen/catalogo.py | 80 | ca2d14289d709383be7891899f482bdeb5a67efd165244fa438b8a63f2de3030 |  |
| generatore-py/quadrio_gen/certificato_energia.py | 169 | 55f9ed805fb8622ed8b5ba28ecd9b75b8ac2df2cf657e78943083e504295c5bc |  |
| generatore-py/quadrio_gen/conflitti.py | 183 | 0f2ec614250a77bcb1e38082cfd642b3f43af41b082b2cc17620fbe8f7dcff44 |  |
| generatore-py/quadrio_gen/energia_disponibile.py | 82 | 1f67550851f3cdd5a3fcee93964a4fe49da4d543296731889169e2b7a01a7bdb |  |
| generatore-py/quadrio_gen/formato.py | 72 | c5357d18f7abfa39b21c7b8619f76c5b03b4aa4da7623442d0a5fec1c0de6d17 |  |
| generatore-py/quadrio_gen/main.py | 64 | 073260f79d1b9b42584d50c3efb5f03b071ddf554b3dbe2435234ca5b83467d0 |  |
| generatore-py/quadrio_gen/metadati.py | 46 | 5ae22280af54680d5e432646d56718fb3c5ed300467b8b8c6a1d248201153190 |  |
| generatore-py/quadrio_gen/modello.py | 317 | eda807b8b72cd1b58dd5d64f425f35046b3109c07e9e9a1e5ac5febaf213e10c |  |
| generatore-py/quadrio_gen/modello_cp.py | 37 | 9d0725a71bf83d2f59ca119f35a08e3dedb33aede316699c9c0ca0ea67cc1a1c |  |
| generatore-py/quadrio_gen/nutrienti.py | 23 | 36d5e7a1b7936c2f41dafd579060c7b3723d74997be8aa4cc801dc6de3ac291f |  |
| generatore-py/quadrio_gen/obiettivo.py | 34 | 54ec0a0a8b62fef57830267f96b73ea413c2404722ce1ff2f3e10a9859ce73ba |  |
| generatore-py/quadrio_gen/quantita_suggerimento.py | 91 | b24a1b89cbe5b9afa7c35cb58936dbd0104fed632009b665eb1a51c1dc87bf08 |  |
| generatore-py/quadrio_gen/quote.py | 41 | a910b81bcec0a33153258d44f65368cff1589737ccc8d15edfd9ced928d4cf88 |  |
| generatore-py/quadrio_gen/regole.py | 149 | c0b33ab54a52f9aa1d0a6d4da1baa078c1f13dbdc2eafe77298b0adbdc7565ba |  |
| generatore-py/quadrio_gen/rilassamento_conflitti.py | 107 | 6ca92e3687ad7125716af15751840fea3126ffcf506c2d8abd92978f2ae155f0 |  |
| generatore-py/quadrio_gen/ripara_suggerimento.py | 188 | 3fc65e1c28dafc8140686231a28ba481a7aec921841fead74597cb3116e74320 |  |
| generatore-py/quadrio_gen/suggerimento.py | 376 | af9eb04592a98237d62435e784e507bf72b5682655f88834bba9e4cc70ccb41e |  |
| generatore-py/quadrio_gen/suggerimento_conflitti.py | 49 | 0684b17e4cd10ccabd33accd24b22d810996200f0cc9eedb9bb739014cfc0dff |  |
| generatore-py/quadrio_gen/suggerimento_sat.py | 40 | cadfb81ece2e335a6def1cd5d4c7dfb925ea752ef32fe5bf93e077bbb319596e |  |
| generatore-py/quadrio_gen/varieta.py | 28 | 1c07a64adf1b24c20fa565f54e9926a553b4dcf03a95e82d53bc877d75cb86d0 |  |
| generatore-py/quadrio_gen/verifica_settimana.py | 55 | 8636e3c16417f4bd46915a39287e33c37fea275ee95cf4fe0ef2a53017e9d534 |  |
| generatore-py/quadrio_gen/vincoli_settimana.py | 111 | d92847a8afc3104710321ad95d24deaf5f9a7a5f0a27d935e0f0c55a9fbe059d |  |
| gruppi-porzioni.js | 213 | f053052d16ae156f342228f1cea5541eddd26d8f8e78499a3ad745a85ddcd0b1 |  |
| ingredienti-piano.js | 45 | 8ed595766af6777cd8ce424818eafc4cef1ffcf47718946696e7c6dce8874a91 | bilancia-grassi.js, quantita-frutta-secca.js, ricette-salvate.js |
| migliora-ingredienti.js | 104 | 3851117cc87e4064e4334531aa14f0af75699998fe4fae39d67ca6e233d0024c |  |
| modelli-pasto.js | 162 | 8f866924ffc48af4fc3988f64ab507ce2901b8db3ed654c0af5cfb79713d8acf | bilancia-grassi.js |
| modifiche-piano.js | 99 | f30e4f748fd45691e224a9c27fdceda4350cc5a8666f40491f058cdad2419f8a | contesto-catalogo.js, modelli-pasto.js, quantita-modifiche.js, ricette-salvate.js, salvataggio-generazione.js, vincoli-swap.js |
| onboarding.js | 22 | ad3f62573840cc9c00fed70d06872a9d653dc7af3bf517feb2745ab25629a144 |  |
| piatti-piano.js | 24 | 3ad435b6f9a6390d1a6c5e0b94b439b268ddcebd228c4cc4749d8c5c12555ad7 | ricette-salvate.js |
| pranzo-flessibile.js | 31 | 57b979409bfcf09717f9753973bfc4a93282d612ea4ab92946f3d2c8fe67d712 |  |
| quantita-frutta-secca.js | 64 | 7459b1a8eee2c1e0812eeb61f000904b13ef17f03472e0fed9fec6b89a0b1a5f |  |
| quantita-modifiche.js | 37 | e2f0da9699a750a877dddb74425c975f57077a68887a77d42a20edacc5cd2b77 | bilancia-grassi.js, quantita-frutta-secca.js, ricette-salvate.js |
| recupero-proteico.js | 95 | 46ebcc16c7facbdb526a6731c675e89a738f71ab7fcf9f3f5c9ef2302138abed |  |
| ricette-salvate.js | 83 | 519ce6d15548fcddfbf03e5a1f6afddbf971e95e8ab189d2f20a4abd468d00b1 |  |
| richiesta-generazione.js | 7 | 88e06c55b1fb4b492c4395c1a3d58bbd8f2a27bc4da97fb57e2480745d3fc8f2 |  |
| salvataggio-generazione.js | 33 | 18f22d7ba9c8f433a2b2befcc728b99f2f1cb4f6242a95014ed0532a44912a19 | contesto-catalogo.js |
| server.js | 1544 | 3c8a1cebc6a5a27507353a83b40196cfae39ba539f53a2627bbf8242fc6ad3b4 |  |
| sostituisci.js | 321 | 40254321696e9955a92a20755c4ca5a59c4647d94c28bee3afb3f2abcec44b3e | genera.js, modelli-pasto.js, modifiche-piano.js, piatti-piano.js, vincoli-swap.js |
| stagionalita.js | 115 | ecae5e1675eb1b9c4ab5f89c3d3c72f4eb9c26bdb9faa64805d2dfdf286c2134 |  |
| validazione-fabbisogno.js | 48 | e1abf518ab3fcfc36cd3bb50a8d3a1e13f0d0f9d310f614363dc47d971e47ba1 |  |
| validazione-profilo.js | 52 | 1cfee6a99ab17cf11d0447ed1281085285ebdcf208d529ee26bd2800a6e6a339 |  |
| validazione-scelte.js | 17 | b6a6be6163c11e6157f1ef1b49e5dd551c86fe3e22bd247eed4bef0351a8480f |  |
| vincoli-swap.js | 59 | 8e4a5aad5f65025c5376924d07ecf5005a9714921c4d91bce5ae20980b11bf4a |  |
| vincoli-verificabili.js | 25 | 71d51269e74187262d171cf652fb31206ce7787b420e8d12b43b1ebc6bd9bdc9 |  |
