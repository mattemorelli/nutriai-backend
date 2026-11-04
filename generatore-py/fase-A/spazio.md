# Parte 0.2 — spazio effettivo delle variabili

Fonti lette nel checkout reale di nutriai-app e nel backend,non inferite dai profili del banco. Distinzione esplicita fra valori UI,API e prototipo.

| Variabile | Valori possibili | File:riga | Uso genera.js | Uso Python attuale | Note |
| --- | --- | --- | --- | --- | --- |
| diet | onnivoro,pescetariano,vegetariano,vegano | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:44; validazione-scelte.js:1 | CATEGORIE_DIETA e caricaVincoli | Catalogo.vietati | Vegano presente realmente in app e backend. |
| allergie_onboarding | Qualunque sottoinsieme di glutine,lattosio,frutta_guscio,crostacei,uova,soia | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:51; /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:892 | vincoli assoluti | profilo.vincoli | Shellfish si espande in crostacei+molluschi;anche lattosio viene inviato kind=allergia dalla UI. |
| vincoli_profilo_API | kind=allergia,intolleranza,non_gradito,preferenza;subject libero risolto;severità assoluto/preferibile;onboarding≤40righe,subject≤80caratteri | server.js:115; server.js:691; /Users/matte/Progetti/nutriai-app/screens/Profilo.js:796 | caricaVincoli valida risoluzione | tipo allergia/intolleranza/non_gradito;kind preferenza non rappresentato dal client banco | Tutte le categorie effettive sono nell’elenco sotto;testo libero non è un dominio finito enumerabile. |
| non_graditi_preset | coriandolo,funghi,olive,frattaglie,formaggi_erborinati,piccante,seafood +testo separato da virgole | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:77; /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:901 | gradito e gradini4b+ | obiettivo preferenze | seafood→pesce+molluschi+crostacei. |
| sex | M,F | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:740; validazione-fabbisogno.js:34 | solo a monte nel fabbisogno;non letto dal generatore | ASSENTE | Serve nel nuovo profilo per i micronutrienti. |
| birth_year_eta | 18–100anni;anno1926–2008 al2026 | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:687; validazione-profilo.js:9 | a monte BMR | ASSENTE | Anni interi;per i micronutrienti serve età esplicita o anno di nascita. |
| weight_kg | 40–220kg | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:1064; validazione-profilo.js:11 | a monte BMR e proteineTarget | profilo.peso_kg | SopraBMI30 usa pesoBMI25 per proteine. |
| height_cm | 140–210cm | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:1056; validazione-profilo.js:13 | a monte BMR e peso riferimento | profilo.altezza_cm |  |
| goal | dimagrimento,mantenimento,massa | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:26; fabbisogno.js:52 | target kcal a monte | riceve kcal già calcolate | Dimagrimento vietato seBMI<18,5;ritmi-0,6%/0/+0,25%peso/settimana. |
| occupation_level | sedentario,in_piedi,fisico,molto_fisico | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:148; fabbisogno.js:17 | a monte NEAT1,35/1,50/1,65/1,80 | riceve kcal | Non è un filtro piatti. |
| training_sessions.activity | Qualunque sottoinsieme di8sport:camminata,corsa,ciclismo,pesi,nuoto,squadra,hiit,yoga;nessun allenamento=[] | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:180; validazione-fabbisogno.js:3 | a monte energia e proteine | solo forza_min_settimana sintetizzato | UI una sessione per sport;API non vieta duplicati e non limita numero righe. |
| training_sessions.minutes_per_week | UI60,120,180,240,360 per ciascuno sport;API interi0–1200 | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:459; validazione-fabbisogno.js:27 | kcalAllenamento +forza | forza_min_settimana per obiettivo proteico |  |
| training_sessions.intensity | leggera,moderata,intensa per sport | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:460; validazione-fabbisogno.js:4 | MET a monte | riceve kcal |  |
| body_fat_pct | facoltativa:null;UI interi5–45%;API numero>3 e<60 | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:1177; validazione-fabbisogno.js:13 | Katch-McArdle a monte al posto Mifflin | riceve kcal | Estremi API aperti;non inventare un massimo su un intervallo aperto. |
| pasti_casa.pranzo[g] | 7booleani indipendenti per lunedì–domenica;128configurazioni | /Users/matte/Progetti/nutriai-app/components/GrigliaPasti.js:4; server.js:173 | pranzoFuoriIl(g) quando false | solo profilo.pranzo_fuori_giorni facoltativo;client banco riduce a booleano feriale | Pranzo fuori non equivale a saltare il pranzo:serve trasportabile. |
| pasti_casa.cena[g] | 7booleani;almeno1cena true nell’app;127configurazioni | /Users/matte/Progetti/nutriai-app/components/GrigliaPasti.js:23; server.js:186 | deriva cook_days;giorni senza cucina avanzi | profilo.giorni_cucina | Calendari app:128×127=16256;backend derivaPastiCasa accetta anche0cene quando griglia esplicita. |
| preset_pranzo_cena | ogni_giorno,feriali,weekend,raramente;poi ogni giorno modificabile | /Users/matte/Progetti/nutriai-app/components/SceltaPasti.js:19 | non riceve il nome preset,solo7booleani | non riceve nome preset | Default onboarding pranzoferiali,cena7giorni. |
| cook_days_legacy | sottoinsiemi non vuoti di1–7;derivati da cene quando pasti_casa esiste | server.js:644; genera.js:1586 | cucinaOggi(g) | giorni_cucina | Nuovo campo calendario può produrre[]nel backend:bug di validazione da registrare. |
| lunch_away_legacy | true,false;derivato da almeno1pranzo fuori nel calendario | validazione-scelte.js:12; server.js:187 | globale solo se manca calendario | pranzo_fuori:true vale solo feriali se non specificati giorni | Il riassunto booleano perde informazioni:preservare calendario. |
| evening_minutes | UI20,35,60;API interi10–180 | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:1202; validazione-scelte.js:10 | tetto cena feriale;weekend JS diverso | cena_min;weekendclamp+15a40–60 | Non esistono domande separate per tempi di colazione,pranzo,spuntini. |
| tempi_non_domandati | colazione15,spuntino10,pranzoferiale40 nel banco;weekend40–60 | banco/criteri.js:11; generatore-py/quadrio_gen/metadati.py:34 | pranzo almeno25 eweekend almeno75 | costanti interne | Non presentare come risposte dell’utente;freddo_veloce10min è nuovo modello. |
| household_size | UI1,2,3,4(etichetta4+);Profilo testo numerico;API interi1–12 | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:1215; validazione-scelte.js:11 | letto ma porzioni individuali;spesa moltiplicata | ASSENTE | L’app scrive esplicitamenteSets the shopping list,not the plan. |
| attrezzi | Ogni sottoinsieme degli8codici:forno,frullatore,mixer,piastra,microonde,friggitrice,vaporiera,pressione | /Users/matte/Progetti/nutriai-app/mockup/cosa-hai-in-cucina.html:170; /Users/matte/Progetti/nutriai-app/mockup/cosa-hai-in-cucina.html:121 | ASSENTE:nessuna colonna letta | ASSENTE | Solo prototipo,non onboarding reale.API non lo raccoglie.Fornelli e pentole obbligatori impliciti:solo microonde/nessun fornello NON supportati dalla schermata. |
| cuisines | Onboarding:europea,usa,sud_americana,australiana;Profilo/APIancheasiatica;insiemi non vuoti,rank1–5 | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:108; server.js:552 | pesi famiglie,profilo gusto | ASSENTE | Solo misurata come stile,perimetroItalia prevale. |
| paesi | Onboarding11paesi;Profilo18:Italia,Francia,Spagna,Grecia,Germania,RegnoUnito,Portogallo,Giappone,Cina,Thailandia,Corea,Vietnam,Messico,Argentina,Brasile,Ande,StatiUniti,Australia | /Users/matte/Progetti/nutriai-app/screens/Onboarding.js:115; /Users/matte/Progetti/nutriai-app/screens/Profilo.js:54 | pesi25/6/1;mercatoit resta cancello | ASSENTE | Backend valida solo stringhe non vuote,non enum dei paesi. |
| city_region_zone | city testo facoltativo;region_zone facoltativa,nessuna UI che la domanda | server.js:731; stagionalita.js:7 | non usate nella generazione;stagione in spesa | ASSENTE | Per stagione nuovo generatore:centroItalia predefinito;corpusignora zona. |
| numero_spuntini | Scelta rigenerazione0,1,2,3 o automatico/null | richiesta-generazione.js:1; server.js:1055 | numero esplicito conservato anche su blocchi | ASSENTE:sempre0–2 disponibili | Input utente prevale su preferenza tecnica del numero. |
| mantieni_bloccati | booleano;defaulttrue nella rigenerazione | server.js:1054; genera.js:1623 | mantiene piatti in giorno/pasto/slot | ASSENTE | Regola non nominata:solo misurata nella parte0. |
| esiti_pasti | cucinato,modificato,saltato;skip_reason tempo,gusto,ingredienti,fuori_casa,altro;liked numerico | server.js:1072; genera.js:1514 | rifiuti gusto≥2su300esiti;tempo statistica | ASSENTE | Non sono domande onboarding;influiscono in JS attuale. |
| altri_dati_non_alimentari | consenso(versione,lingua it/en),email/login,display_name,avatar,tema,reminders,calendario_regola,impronta_dispositivo | server.js:117; /Users/matte/Progetti/nutriai-app/screens/Profilo.js:95; server.js:597 | consenso autorizza registrazione vincoli;altri per account,UI,notifiche,calendario,accesso | ASSENTE | Non sono criteri nutrizionali;DA-FARE documenta esclusione motivata dal generatore. |

## Categorie risolvibili del catalogo,oltre ai sei bollini UI

| Codice | Riga catalogo |
| --- | --- |
| arachidi | {"tipo": "allergene", "codice": "arachidi", "nome_en": "Peanuts", "nome_it": "Arachidi", "sinonimi": ["peanut", "peanuts"]} |
| carne_bianca | {"tipo": "gruppo", "codice": "carne_bianca", "nome_en": "White meat", "nome_it": "Carne bianca", "sinonimi": ["poultry", "pollo", "tacchino", "chicken", "turkey"]} |
| carne_processata | {"tipo": "gruppo", "codice": "carne_processata", "nome_en": "Processed meat", "nome_it": "Carne processata", "sinonimi": ["salumi", "insaccati", "affettati", "carne conservata", "processed meat", "cured meat", "deli meat"]} |
| carne_rossa | {"tipo": "gruppo", "codice": "carne_rossa", "nome_en": "Red meat", "nome_it": "Carne rossa", "sinonimi": ["red meat", "manzo", "beef", "lamb", "agnello"]} |
| crostacei | {"tipo": "allergene", "codice": "crostacei", "nome_en": "Shellfish", "nome_it": "Crostacei", "sinonimi": ["shellfish", "gamberi", "shrimp", "prawn"]} |
| frutta_guscio | {"tipo": "allergene", "codice": "frutta_guscio", "nome_en": "Tree nuts", "nome_it": "Frutta a guscio", "sinonimi": ["nuts", "noci", "mandorle", "nocciole", "almond", "walnut", "hazelnut"]} |
| glutine | {"tipo": "allergene", "codice": "glutine", "nome_en": "Gluten", "nome_it": "Glutine", "sinonimi": ["gluten", "celiachia", "celiac", "frumento", "wheat"]} |
| latticini | {"tipo": "gruppo", "codice": "latticini", "nome_en": "Dairy", "nome_it": "Latticini", "sinonimi": ["dairy", "formaggio", "cheese", "yogurt", "ricotta", "mozzarella"]} |
| lattosio | {"tipo": "allergene", "codice": "lattosio", "nome_en": "Lactose", "nome_it": "Lattosio", "sinonimi": ["lactose", "milk"]} |
| legumi | {"tipo": "gruppo", "codice": "legumi", "nome_en": "Legumes", "nome_it": "Legumi", "sinonimi": ["legumes", "fagioli", "lenticchie", "ceci", "beans", "lentils", "chickpeas"]} |
| maiale | {"tipo": "gruppo", "codice": "maiale", "nome_en": "Pork", "nome_it": "Maiale", "sinonimi": ["pork", "prosciutto", "bacon", "pancetta", "salame"]} |
| molluschi | {"tipo": "allergene", "codice": "molluschi", "nome_en": "Molluscs", "nome_it": "Molluschi", "sinonimi": ["molluscs", "cozze", "vongole", "calamari", "mussels", "clams", "squid", "octopus", "polpo"]} |
| pane | {"tipo": "gruppo", "codice": "pane", "nome_en": "Bread", "nome_it": "Pane", "sinonimi": ["bread", "grissini", "piadina", "cracker", "pita"]} |
| patate | {"tipo": "gruppo", "codice": "patate", "nome_en": "Potatoes", "nome_it": "Patate", "sinonimi": ["potato", "potatoes", "patata"]} |
| pesce | {"tipo": "allergene", "codice": "pesce", "nome_en": "Fish", "nome_it": "Pesce", "sinonimi": ["fish", "salmone", "tonno", "merluzzo", "salmon", "tuna", "cod"]} |
| soia | {"tipo": "allergene", "codice": "soia", "nome_en": "Soy", "nome_it": "Soia", "sinonimi": ["soy", "soia", "tofu", "edamame"]} |
| uova | {"tipo": "allergene", "codice": "uova", "nome_en": "Eggs", "nome_it": "Uova", "sinonimi": ["egg", "eggs", "uovo"]} |

Le95righe alias_categoria sono riportate in alias-categorie.json. L’input libero è un dominio testuale aperto:copertura combinatoria significa classi risolte(food_id/categorie),non ogni stringa Unicode possibile.

## Attrezzi esatti del prototipo

| Codice | Etichetta |
| --- | --- |
| forno | Oven |
| frullatore | Stick blender |
| mixer | Food processor |
| piastra | Grill pan |
| microonde | Microwave |
| friggitrice | Air fryer |
| vaporiera | Steamer |
| pressione | Pressure cooker |

Fornelli e pentole sono impliciti e non disattivabili(mockup:riga121). Non aggiungere codici inesistenti come piano_cottura,padella,griglia:grill pan=piastra.I nove utensili in Cook.js sono una lista diversa di visualizzazione dei passi,non le scelte di possesso. Le casistiche solo microonde e nessun fornello non sono consentite da questa schermata;nessun attrezzo opzionale significa comunque fornelli/pentole disponibili.

## Estremi calcolati con fabbisogno.js

Eseguita preparaTarget reale su1056combinazioni ammissibili degli estremi.Gli estremi bastano:Katch è monotona in peso e decrescente nella massa grassa;Mifflin cresce con peso/altezza e decresce con età;MET eNEAT sono non negativi;le reti minimo/deficit e l’obiettivo preservano la monotonia. Confrontati anche assenza massa grassa e tutti i livelli NEAT e obiettivi.

- Minimo app: **1200kcal/giorno**,raggiunto da più input.
- Massimo app: **22804kcal/giorno**,220kg,massa grassa5%,lavoromolto_fisico,massa,tutti gli8sport intensi360min/settimana ciascuno;Katch non dipende da sesso/età/altezza,a parità di peso/massa grassa.
- Prova completa degli input e note del motore in fabbisogno-estremi.json.
- Dominio API: **nessun massimo finito**:durata per singola sessione≤1200min,ma numero di sessioni e duplicati illimitati;il PALlegacy ha solo limite>0.Anche la massa grassaAPIha intervallo aperto(3,60).Non inventare un massimo numerico del backend.
- I1200/4000/5000del brief sono casi aggiuntivi,non il massimo dell’app.
