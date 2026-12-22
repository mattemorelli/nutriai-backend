# Istruzioni per la ricerca dei prezzi (Quadrio, dicembre 2026)

Obiettivo: per ogni alimento del tuo elenco, il **prezzo medio italiano al consumo nel 2026**, con fonti verificabili.

## Regola assoluta
**MAI inventare un prezzo.** Ogni numero deve venire da una pagina che hai davvero aperto o letto nei risultati di ricerca, con il suo link. Non usare la tua memoria o il "prezzo tipico". Se non trovi una fonte, l'alimento va nella lista `senza_prezzo` con il motivo. Un elenco "senza prezzo" lungo va benissimo, un prezzo inventato no.

Non usare MAI la colonna `prezzo_kg` del database o i prezzi del file `foods-prezzi-prompt.txt`: sono stime fatte da un'AI, non prezzi veri.

## Ordine delle fonti
1. **Fonti ufficiali**, se esistono per quel prodotto:
   - Osservatorio Prezzi e Tariffe del MIMIT (osservaprezzi.mimit.gov.it): prezzi medi al consumo dei prodotti alimentari nei capoluoghi;
   - ISMEA (ismeamercati.it): soprattutto prezzi all'origine o all'ingrosso. Se il dato non è al consumo, scrivilo nelle note e non usarlo come prezzo al consumo;
   - ISTAT.
2. **Listini pubblici di catene diverse**: spesa online o volantini di Esselunga, Carrefour, Conad, Coop, Lidl, Eurospin, Pam, Iper, Tigros, Despar e altre. Va bene anche un aggregatore di prezzi italiano, se mostra catena, prodotto e prezzo al kg. Prendi il **prodotto standard**: marca del distributore o marca comune, non bio, non premium, non in offerta speciale. Usa il **prezzo al kg o al litro** che la pagina mostra; se non lo mostra, calcolalo da prezzo e peso e scrivilo.
3. Se possibile, per ogni alimento raccogli **almeno 2-3 rilevazioni di catene diverse** e fai la media semplice. Se hai la fonte ufficiale, usala come prezzo e metti le catene come controllo nelle note (oppure fai la media e spiega come).

## Unità
- `kg` di norma; `litro` per i liquidi venduti a litro (latte, olio, aceto, succhi, bevande vegetali, vino); `pezzo` solo se il prodotto si vende davvero a pezzo (es. uova: prezzo per 1 uovo, con `peso_pezzo_g`).
- Il prezzo è per il prodotto **come si compra** (pesce intero o filetto: scrivi quale nelle note; legumi in scatola: prezzo al kg del peso netto oppure sgocciolato, scrivi quale).
- Alimenti "cotti" del catalogo (es. "Riso integrale cotto", "Lenticchie cotte", "Polenta cotta"): se esiste in vendita il prodotto già pronto (lenticchie lessate in busta, polenta pronta), usa quello. Altrimenti trova il prezzo del prodotto secco e scrivi nelle note "derivato dal secco: prezzo secco X €/kg, resa Y (fonte della resa)". Metti `prezzo_stimato` a true e lascia il campo prezzo **vuoto**: il calcolo lo fa l'orchestratore.
- Un alimento con due nomi quasi uguali (es. "Pesche" e "Pesche gialle", "Parmigiano" e "Parmigiano Reggiano"): cerca ciascuno; se è lo stesso prodotto, puoi usare le stesse rilevazioni e dirlo nelle note.

## Stagionalità (frutta e verdura)
Se il prezzo cambia molto con la stagione (per esempio fragole, ciliegie, asparagi, carciofi, pomodori), scrivilo nelle note (`stagionale: si`, mesi cari o economici se la fonte lo dice). Non serve un prezzo per ogni mese. Indica in che mese hai rilevato il prezzo.

## `prezzo_stimato`
- `false`: prezzo letto direttamente da fonti (anche una media di più rilevazioni).
- `true`: prezzo ottenuto con un calcolo o un'analogia (resa da secco a cotto, un solo formato molto diverso dal nostro, prezzo di un prodotto simile). Spiega sempre il motivo nelle note.

## Formato della consegna
Scrivi **un file JSON** nel percorso indicato nel tuo compito, con questa forma esatta:

```json
{
  "gruppo": "frutta",
  "data_consegna": "2026-12-10",
  "prezzi": [
    {
      "food_id": "mela_it",
      "name_it": "Mela",
      "prezzo_eur": 2.15,
      "unita": "kg",
      "peso_pezzo_g": null,
      "rilevazioni": [
        {"fonte": "Esselunga spesa online", "link": "https://...", "prodotto": "Mele Golden sfuse", "prezzo_eur": 2.29, "unita": "kg", "data": "2026-12-10"},
        {"fonte": "Carrefour", "link": "https://...", "prodotto": "...", "prezzo_eur": 1.99, "unita": "kg", "data": "2026-12-10"}
      ],
      "metodo": "media semplice di 2 rilevazioni",
      "data_rilevazione": "2026-12-10",
      "prezzo_stimato": false,
      "stagionale": false,
      "note": "..."
    }
  ],
  "senza_prezzo": [
    {"food_id": "...", "name_it": "...", "motivo": "nessuna fonte trovata dopo ricerca su X, Y, Z"}
  ],
  "fonti_usate": ["elenco dei siti usati, con una riga su cosa contengono"]
}
```

`prezzo_eur` deve essere **la media delle rilevazioni elencate**, arrotondata al centesimo: un revisore rifarà i conti. Il campo `data` di ogni rilevazione è il giorno in cui hai letto la pagina, oppure la data indicata dalla fonte se è un dato pubblicato (es. "ottobre 2026"). Ogni alimento del tuo elenco deve comparire **o** in `prezzi` **o** in `senza_prezzo`, mai in nessuno dei due e mai in entrambi.

Non modificare altri file e non toccare il database. Lavora solo con la ricerca web e scrivi solo il tuo file JSON.
