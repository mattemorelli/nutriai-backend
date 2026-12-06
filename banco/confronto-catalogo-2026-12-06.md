# Confronto catalogo: 2I contro 2I + correzioni allergeni (6 dicembre 2026)

## Cosa si confronta e perché
- Copia in uso fino a oggi per il generatore locale: `2026-11-06-2H` (sha256 03a11ee4...). La nuova copia è `banco/catalogo/2026-12-06-allergeni.json` (sha256 b3c5e82c6a631b3b61fe23ddfc412b10e3c19c0c761b1b269f1f33a16b008df5), costruita partendo da `2026-12-03-2I` (sha256 a8883c9d...) con `generatore-py/strumenti/costruisci-2J-allergeni.cjs`.
- Per decisione di Matteo il confronto è **2I contro 2I + allergeni** (non 2H contro nuova), così isola l'effetto delle sole correzioni allergeni. 2H e 2I differiscono anche per stagionalità, ricette e ruoli, che qui non c'entrano.
- Le differenze fra le due copie sono esattamente: 3 righe di categorie_alimenti tolte (carta_riso_it e spaghetti_riso_it glutine, cioccolato_fondente_it lattosio), 3 aggiunte (miso_it, curry_it, salsa_pesce_it glutine), 30 piatti con flag contiene_* cambiati (verificato: nessun'altra colonna o tabella cambia).

## Metodo
- Banco: `node banco/esegui.js --adattatore python-due-fasi --semi 101 --catalogo <copia> --senza-telemetria`, tutti i 36 profili di `banco/profili.json`, un solo seme (101) per ogni copia (la serie completa a 3 semi fa 108 generazioni, circa 18 minuti a copia: usato il sottoinsieme da 1 seme, 36 generazioni, circa 10 minuti a copia). Per questo gli esiti per profilo sono "PARZIALE" (manca la copertura dei tre semi), non "PASSA".
- Profili celiaci: non è stato necessario aggiungerne. `profili.json` contiene 5 profili con allergia al glutine assoluta (P12, P13, P19, P20, P21: onnivori, pescetariani e vegetariano, 1800-3200 kcal), ognuno incluso nelle corse.
- Piatti disponibili per pasto: calcolati con `Catalogo.ammesse(profilo)` del generatore Python, con gli stessi filtri del solutore (health_score >= 6, niente piatti occasionali), per i 36 profili.
- Risultati completi delle corse (7 MB ciascuno, non committati) in `banco/risultati/2026-12-06-1152` (2I) e `2026-12-06-1204` (nuova), non tracciati. Sintesi per profilo in `banco/confronto-catalogo-2026-12-06.json` (committata).

## Risultati del banco (seme 101, 36 profili)
| | 2I | 2I + allergeni |
|---|---|---|
| profili eseguiti | 36 | 36 |
| FALLISCE | 1 (P25) | 1 (P25) |
| impossibili dichiarati | 0 | 0 |
| violazioni totali | 0 | 0 |
| gradino scelto, per profilo | invariato in 36/36 | invariato in 36/36 |
| kcal medie giornaliere (35 profili con piano) | 2345,3 | 2344,1 |
| piatti distinti a settimana (media, 35 profili) | 43,4 | 44,1 |

- P25 fallisce in entrambe le copie allo stesso modo ("ricerca terminata senza trovare un piano nel tempo disponibile", nessun piano da valutare): è il problema noto delle ricerche inconcluse, non dipende dagli allergeni.
- I piani non sono identici fra le due copie (28 profili su 36 uguali, 8 diversi), **ma non è un effetto del catalogo**: rieseguendo la copia 2I due volte con lo stesso seme, anche i profili P10, P12, P13 e P26 danno piani diversi fra le due corse. La ricerca è limitata nel tempo e non è deterministica a parità di input. Quindi le differenze di piano (e i tempi per profilo, da 7 a 20 s) vanno trattate come rumore. Le medie sopra differiscono di circa 1 kcal e 0,7 piatti: non significative.
- Nessun piano dei 5 profili celiaci, in nessuna delle due copie, contiene ingredienti con categoria glutine (controllato sugli ingredienti dei piani).

## Piatti disponibili per pasto: profili celiaci
Pool del generatore (mercato it, Italia più generici neutri).

| Profilo | colazione | primo | secondo | contorno | spuntino |
|---|---|---|---|---|---|
| P12 (onnivoro, 2000 kcal), 2I e nuova | 27 | 26 | 193 | 90 | 49 |
| P13 (onnivoro, 2900 kcal), 2I e nuova | 27 | 26 | 193 | 90 | 49 |
| P19 (pescetariano), 2I e nuova | 27 | 25 | 138 | 90 | 49 |
| P20 (pescetariano), 2I e nuova | 27 | 25 | 138 | 90 | 49 |
| P21 (vegetariano), 2I e nuova | 27 | 22 | 71 | 90 | 49 |

- **Nessuna differenza fra vecchia e nuova copia per i celiaci.** I piatti che cambiano flag glutine (miso, curry, salsa di pesce: più glutine; riso: meno glutine) sono in gran parte non italiani, quindi fuori dal pool del generatore italiano, oppure erano già esclusi. Le correzioni allergeni non allargano né restringono la scelta del celiaco nel pool attuale.
- Nessun profilo del banco, celiaco o no, ha meno di 22 piatti in un singolo pasto (soglia di allarme usata: meno di 8). Il più stretto è il vegetariano celiaco P21: 22 primi e 71 secondi.
- Gli unici profili con disponibilità diversa sono P14, P15 e P22 (che escludono il lattosio): +8 spuntini nella nuova copia (cioccolato fondente non è più lattosio), nessun piatto perso.

## Limiti
- Un seme su tre e 36 profili: non è una certificazione. Il confronto dice che le correzioni non peggiorano esiti e disponibilità; non misura variazioni piccole, coperte dal rumore del solutore.
- Il banco legge i piatti solo del catalogo congelato: i 28 piatti presenti solo nel catalogo (non nel DB) restano com'erano nella base 2I.
