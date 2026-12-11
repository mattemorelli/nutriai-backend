# Velocità della ricerca: P25 (gen/apr/lug/ott) e P20 (lug) — LAVORO INCOMPLETO

Stato: **Parte 1 (misura) fatta. Parte 2 solo avviata: nessuna correzione è ancora tenuta. Il banco da 144 casi NON è stato eseguito.** Nessun codice del generatore è stato modificato in modo definitivo.

## Passo 0 (fatto)
Le cartelle di Codex esistevano. Il repo temporaneo aveva solo `RESOCONTO-P25-P20.md` modificato (documentazione, nessun codice non salvato). Il ramo `quadrio/stagione-piatti` (e082638) è anche su GitHub. Tracce, profili, log, risultati e il diff sono copiati in `banco/tracce-velocita/` del repo principale (non tracciato, 228 MB). Lavoro in un worktree stabile: `/Users/matte/Progetti/nutriai-backend-velocita`.

## Causa trovata (Parte 1)
Misurata a caldo, 5 casi lenti + 5 controlli, doppia corsa (`misure/base-60s`, `base2-60s`):
1. **Il modello non è il collo di bottiglia**: costruzione 2,5-3,5 s, primo solve a ~4-5 s su tutti i casi.
2. **Il tempo di un gradino nei casi lenti (57 s)**: fase 1 ≈ 23 s, **riparazione del punto ≈ 13 s (sempre fallita, `punto=False`)**, fase 2 (l'unica che trova i piani) ≈ 17 s. Nei tentativi pari la fase 2 riceve solo ~1,1 s.
3. **L'ipotesi di Codex è vera solo per la durata, non per le bocciature.** `_attendi_gradini` esce subito solo se AB_0 ha un piano: se arriva da AB_2/AB_6 aspetta fino alla scadenza (attesa 10-28 s nei casi che passano; spiega i molti casi "a 57 s"). Per regola non si può restituire prima senza rischiare di dare un gradino più alto del dovuto. Ma i 5 casi falliscono perché **nessun gradino trova un piano**, non perché il piano arriva e viene scartato.
4. **Il successo dipende molto dal seme del tentativo**: sullo stesso caso, semi di base diversi danno piano o non piano. Per questo una sola corsa non distingue una correzione dal rumore (P25-07 e P20-07 passano o falliscono da una corsa all'altra).
5. **Vincolo che rende difficili AB_0/AB_2**: capacità e limiti calorici non c'entrano (limite 4.586 kcal contro minimo 3.104). P06-01 ha le stesse 3.200 kcal di P25 e passa AB_0 in 28 s, quindi per P25 pesa la **cena da 20 min** insieme ai limiti di media calorica, ripetizioni e spuntini. P20-01 (gennaio) passa AB_0 in 27 s, P20-07 no: pesa la **stagionalità di luglio** insieme a pescetariano e senza glutine. Non ho fatto prove di rilassamento vincolo per vincolo: è la parte non dimostrata.
6. Nel sottoprocesso `THREAD_CP_SAT = 2` sovrascrive i 4/3/3 worker nominali: si usano ~6 core su 10.

## Correzioni provate
Misura Monte Carlo del solo AB_6: 5 casi × 4 semi di base (101-104), budget 57,5 s, 3 corse in parallelo (`strumenti/velocita/mc.py`). Piani trovati su 20:

| Variante | Piani | Mediana tempo piano | Tentativi medi |
|---|---:|---:|---:|
| V0 attuale | 6/20 | 29 s | 5,1 |
| V1 riparazione ≤ 1 s | 8/20 | 14 s | 4,5 |
| V2 tentativi corti (fase 1 a 1,5 s, fase 2 a 3 s, riparazione ≤ 1 s) | 3/20 | 9 s | 9,2 |
| **V3 3 thread per solve invece di 2** | **12/20** | 29 s | 4,1 |

- **V2 scartata**: più semi ma meno successi; fase 1 e fase 2 corte peggiorano.
- **V1**: miglioramento dentro il rumore (screening sui 10 casi: 1/5 contro 1-2/5 della baseline). Non tenuta senza altre prove.
- **V3 è la candidata più promettente** (12/20 contro 6/20), usa core oggi inattivi e non cambia regole, banco, catalogo o giudice. **Non è ancora validata** sull'intero banco: va controllato che nessun caso oggi promosso peggiori, che la media non peggiori oltre il 10% e che il massimo resti sotto 60 s (con 9 thread attivi la macchina da 10 core è quasi satura).

## Prove di screening sui 10 casi (5 lenti + 5 controlli), seconda sessione
| Prova | Lenti che passano | Controlli |
|---|---:|---|
| Baseline (3 corse) | 1-2/5 | tutti a AB_0 (tranne P19/P20-01 ecc. invariati) |
| A: riparazione ≤ 1 s | 1/5 | invariati |
| **V3: 3 thread su tutti i gradini** | **4/5** | **P06-01 peggiora: AB_0 → AB_2** (vietato dal criterio b) |
| 3 thread solo su AB_6 | 1/5 | identici alla baseline |
| 3 thread su AB_2 e AB_6, AB_0 invariato | 2/5 | identici alla baseline |

Lettura: il guadagno di V3 viene da AB_0/AB_2 con 3 thread, ma cambiare la ricerca di AB_0 sposta anche casi oggi vinti da AB_0 (P06-01). Senza toccare AB_0 il guadagno rientra nel rumore. **Nessuna correzione è tenuta.** Un solo campione per caso non basta a decidere: serve più ripetizioni o semi diversi sui controlli (mi aspetto che il banco intero mostri altri casi che cambiano gradino con V3).

## Push
Il commit `6d896a5` non è pubblicato: il pre-push (`npm run verifica`) fallisce per 38 discrepanze fra flag allergeni e ingredienti nei dati del database (identiche sul repo principale, non causate da questo lavoro). Sistemarle significa toccare il catalogo; non ho usato `--no-verify`.

## Cosa resta da fare
1. Fissare `THREAD_CP_SAT = 3` (o provare 4 per AB_6/AB_2), eventualmente con V1; ripetere Monte Carlo sui controlli per escludere regressioni.
2. Eseguire il banco intero (144 casi) una volta sulla combinazione finale, scrivendo i risultati su file; verificare le tre condizioni (promossi ≥ 139, nessun peggioramento, media +10% al massimo, massimo < 60 s).
3. Tabella finale dei 144 casi e commit per ogni correzione tenuta.

## Stato del codice (non committato)
Nel worktree restano modifiche locali non committate: eventi di traccia per tentativo (solo log) e un file temporaneo `quadrio_gen/sperimento.py` con manopole di prova. **Non vanno committati così.** Gli strumenti (`strumenti/velocita/`: corri.sh, schermo.sh, mc.py, riassumi.py, fasi.py, valida.cjs) sono committati con questo resoconto.

## Riassunto in 5 righe
- Le cartelle di Codex esistevano e il lavoro è al sicuro; non c'era codice non salvato.
- I 5 casi non falliscono per il tempo perso in attesa, ma perché nessun gradino trova un piano in 60 s.
- Nei tentativi pari oltre un terzo del tempo va in una riparazione che fallisce sempre.
- Usare 3 thread per solve invece di 2 ha raddoppiato i piani trovati nelle prove (12 su 20 contro 6).
- Manca la verifica sull'intero banco da 144 casi: finché non è fatta, nessuna correzione è da considerare tenuta.

## Misura sulle dieci scadenze di 64b5ffc

- Rilancio sequenziale con caffeinate e la fotografia del 10 dicembre, con le sole tracce del risolutore abilitate in una copia isolata.
- Preparazione del modello, mediana 2,49 s ad AB_0, 2,39 s ad AB_2 e 2,52 s ad AB_6. Ad AB_7 2,69 s nell'unico caso.
- Durata mediana dei gradini, dal lancio alla risposta o all'arresto, 56,78 s ad AB_0, 56,80 s ad AB_2 e 56,81 s ad AB_6. AB_7 impiega 46,86 s, con partenza ritardata. I gradini girano in parallelo.
- Preparazione e riparazione del suggerimento, mediane 13,01 s ad AB_0, 13,13 s ad AB_2 e 13,05 s ad AB_6. AB_7 impiega 8,95 s.
- Su 104 richieste di riparazione registrate, 101 scadono senza soluzione, due si fermano prima di cercare e una trova un punto valido. Il punto valido arriva dal tentativo a piatti fissi. La riparazione a piatti liberi, che segue, non trova punti nel campione.
- Lo stesso codice restituisce un piano in 5 rilanci su 10. Gli esiti delle corse vicino alla scadenza variano anche con lo stesso seme.
- Tracce locali in `banco/risultati/2026-12-11-velocita-64b5ffc/base/`. Le misure includono solo le fasi registrate prima della chiusura del gradino.

## Prova delle coppie con riparazione breve

La prova precompila le coppie per gruppo di piatti e budget di cottura. Usa clausole per le coppie sparse, un limite di una scelta per i gruppi densi e un indicatore condiviso per le coppie di pesce e formaggio. L'enumerazione ha dato gli stessi 989 casi nel modello ordinario e 3.397 in diagnostica. Il tentativo di riparazione a piatti fissi mantiene il proprio tempo. Solo la riparazione a piatti liberi con suggerimento già disponibile ha un limite di 1 s. Le mediane del tempo di preparazione e riparazione del suggerimento scendono rispettivamente da 13,01 a 6,10 s ad AB_0, da 13,13 a 4,27 s ad AB_2 e da 13,05 a 5,91 s ad AB_6. Numero di thread invariato.

Le coppie da sole e le coppie con il limite di riparazione promuovono entrambe 7/10 corse mirate, con insiemi diversi di promossi. Il rilancio dello stesso 64b5ffc ne promuove 5/10. Nei tre campioni il giudice originale rileva zero errori di abbinamento.

| Banco con caffeinate, 108 corse | 64b5ffc | Coppie e riparazione breve |
|---|---:|---:|
| Piani promossi | 98 | 96 |
| Profili con tre semi promossi | 28 | 29 |
| Media a parete | 36,56 s | 30,08 s |
| Massimo a parete | 57,42 s | 57,39 s |
| Corse sotto 45 s | 59 | 78 |
| Scadenze | 10 | 12 |
| Violazioni degli abbinamenti nel giudice originale | 0 | 0 |

Quattro gradini peggiorano. P06/101 passa da AB_0 ad AB_6, P11/202 e P13/202 da AB_0 ad AB_2, P35/101 da AB_2 ad AB_6. Altre 13 corse passano a un gradino precedente. Otto corse prima promosse scadono e sei prima scadute passano. Il file `confronto.txt` elenca tutti i cambi. Il limite di 57 s non è raggiunto. La variante è stata rimossa dal worktree dopo il banco. Il ramo conserva il generatore di 64b5ffc. Le prove e il diff sperimentale sono salvati in `banco/risultati/2026-12-11-velocita-64b5ffc/`.

### Rilancio a 120 s delle scadenze della variante

Otto corse restituiscono un piano e il giudice segnala solo il superamento del limite ordinario di 60 s. Quattro scadono anche nel rilancio. La scadenza senza un piano non prova l'impossibilità.

| Corsa | Gradino restituito | Primo piano da un gradino | Risposta |
|---|---|---:|---:|
| P06/202 | AB_6 | 6,40 s | 117,19 s |
| P07/202 | AB_6 | 55,88 s | 117,24 s |
| P09/101 | Scadenza | — | 116,92 s |
| P09/202 | Scadenza | — | 116,92 s |
| P09/303 | AB_6 | 102,24 s | 116,57 s |
| P15/101 | AB_2 | 48,53 s | 116,94 s |
| P15/202 | AB_2 | 66,71 s | 116,89 s |
| P15/303 | AB_2 | 66,96 s | 116,84 s |
| P20/101 | Scadenza | — | 116,89 s |
| P25/202 | AB_6 | 85,33 s | 117,04 s |
| P25/303 | AB_0 | 84,34 s | 84,51 s |
| P34/101 | Scadenza | — | 117,31 s |

Tre corse trovano un piano entro 60 s nel rilancio. Erano scadute nel banco a 60 s, quindi il tempo di ricerca varia tra esecuzioni. Il coordinatore aspetta ancora i gradini con meno concessioni quando arriva un piano da un gradino successivo. Questa attesa è visibile nella differenza fra primo piano e risposta.

Verifica finale sul codice mantenuto, identico a 64b5ffc: 123 test Node e 234 Python passati. L'unico fallimento Python è quello già aperto per P20 sulla fotografia del 6 novembre (seme 101, target proteico 102 g).
