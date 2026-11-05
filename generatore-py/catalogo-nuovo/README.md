# Lotti offline — preparazione

Non ci sono ancora ricette nuove né correzioni accettate. Nessuna scrittura nel database. Il blocco A-B deve ancora superare K4/K5/K6.

Il validatore `strumenti/valida-lotto-offline.cjs` legge una fotografia e un array di1–20ricette con `ingredienti:[{food_id,grams}]`. Ogni ricetta comprende i normali campi del catalogo più `controlli_autore`:mappa esplicita `titolo_ingredienti` e revisione di cucina italiana,tempi,completezza dei passi,ingredienti nei passi e sicurezza. Non basta un esito automatico per dichiarare plausibile una ricetta.

Controlli automatici:ID esistenti/nuovi coerenti,nome unico per paese,campi,grammi positivi,alimenti esistenti con macro eCa/Fe/Zn,zuccheri liberi noti,ruoli dalla funzione originale,voto originale accanto al voto manuale,scala legumi,tempo quotidiano≤25min,freddo≤10min,titolo verificato sui nomi reali,perché e singola azione sintattica per passo,Cook originale completo. Le tre letture di Cook avvengono su tabelle in memoria;i client esterni sono bloccati.

Limiti dichiarati:il controllo di una sola azione è linguistico e parziale,la mappa del titolo non è un interprete culinario,il confronto tempi segue la tolleranza originale di Cook. La revisione esplicita deve verificare anche cotture reali e temperatureFSIS,trasporto e conservazione. Folati o altri micronutrientiNULL restanoNULL;non si inventano. Prima dei lotti serve il costruttore2Hcon controllo indipendente e aggiornamento della copertura.

Uso: `node generatore-py/strumenti/valida-lotto-offline.cjs fotografia.json lotto.json esito.json [--correzioni]`. I file ricette-cook preesistenti non vengono letti né modificati.
