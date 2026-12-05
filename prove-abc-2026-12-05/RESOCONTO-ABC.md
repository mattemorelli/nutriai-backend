# Confronto stagionalità Quadrio 2I

Le prove usano gli stessi 36 profili e il seme 101, con `python-due-fasi` e `--senza-telemetria`. Le settimane iniziano il 13 aprile e il 13 luglio. Le corse sono sequenziali per ridurre la contesa tra generazioni. Python 3.14.10, OR-Tools 9.15.6755 e Node v24.20.0.

- A usa `9ecf26e`, con ricette e calendario precedenti.
- B1 usa le ricette di `d612e70` e il calendario di A, con filtro spento.
- B2 usa `d612e70` con il calendario nuovo nella preferenza stagionale e filtro spento.
- C usa B2 con le copie dei cataloghi filtrate per mese, che escludono 606 piatti in aprile e 345 in luglio.

## Diff di B1 rispetto ad A prima delle corse

```text
 banco/catalogo/2026-12-03-2I.json                  |   89 +-
 ...d3b74c37d351c900ed5a7216a2f58d35b4456cd686.json | 2332 ++++++++++++++++++++
 2 files changed, 2377 insertions(+), 44 deletions(-)
```

Il secondo file è la classificazione associata alla fotografia del catalogo. Il diff del commit B1 rispetto a `d612e70` riguarda soltanto `stagionalita-AB.json` e `stagionalita-approvata.json`. Il codice Python, il giudice e il banco sono identici fra le versioni.

## Configurazione CP-SAT

Il coordinatore assegna 4, 3 e 3 worker ai gradini ordinari. Da 3.300 kcal usa quattro gradini con 3, 2, 3 e 2 worker nominali. Il sottoprocesso supervisionato imposta il valore effettivo `num_workers=2` per ogni solve. Il primo tentativo usa `random_seed=101`. Il tentativo successivo di indice k deriva il seme da `(101 × 2654435761 + k × 40503) mod 2³²` e il solve lo riduce modulo 2³¹. La ricerca principale usa `interleave_search=True` con condivisione delle clausole binarie disattivata.

Il budget nominale è 60 s a parete, con 2,5 s di margine del coordinatore. Ogni solve supervisionato ha un tetto di 30 s o il residuo della sua finestra, se inferiore. Le finestre della fase 1 alternano 6 e 1,5 s e quella della fase 2 vale 5 s nel percorso ordinario. La configurazione può produrre esiti diversi anche con seme fisso: il tempo di preparazione, la pianificazione dei processi e gli arresti a parete cambiano quali candidati arrivano entro le scadenze.

## Corse

I dati grezzi e i log sono nella cartella locale di questa prova, in una sottocartella per ogni corsa.

| Corsa | Mese | Piani trovati | Promossi dal giudice | Durata media a parete |
|---|---|---:|---:|---:|
| A | Aprile | 36/36 | 19/36 | 21,21 s |
| A replica 2 | Aprile | 36/36 | 20/36 | 21,69 s |
| A replica 3 | Aprile | 36/36 | 18/36 | 20,66 s |
| A | Luglio | 36/36 | 16/36 | 20,80 s |
| B1 | Aprile | 36/36 | 18/36 | 20,74 s |
| B1 | Luglio | 36/36 | 15/36 | 20,76 s |
| B2 | Aprile | 36/36 | 17/36 | 20,96 s |
| B2 | Luglio | 36/36 | 19/36 | 20,90 s |
| C | Aprile | 34/36 | 12/36 | 24,61 s |
| C | Luglio | 34/36 | 12/36 | 26,77 s |

## Oscillazione ed effetti

Le tre corse A di aprile danno 19, 20, 18 promossi. Minimo **18**, massimo **20**, tolleranza **2 promossi**. Ad aprile il valore centrale per A è la mediana delle tre corse. Sono riportati anche gli estremi per A → B1. Un calo è oltre tolleranza solo se è strettamente maggiore di 2.

| Mese | Passaggio | Promossi persi | Supera la tolleranza? |
|---|---|---:|---|
| Aprile | A → B1 | 1 (estremi 0…2) | No |
| Aprile | B1 → B2 | 1 | No |
| Aprile | B2 → C | 5 | Sì |
| Luglio | A → B1 | 1 | No |
| Luglio | B1 → B2 | -4 | No, aumento oltre soglia |
| Luglio | B2 → C | 7 | Sì |

I valori negativi indicano promossi guadagnati.

## P34 e P20 in C

Nei rilanci il budget nominale del coordinatore passa da 60 a 120 s nel solo processo di misura. Restano le finestre dei tentativi e il tetto per singolo solve.

| Profilo | Limite standard, piano | 120 s, piano | Durata totale del rilancio | Prima del primo solve | Gradini avviati e stato |
|---|---|---|---:|---:|---|
| P34, aprile | Sì | Sì | 54,32 s | 2,80 s | AB_0 (PIANO), AB_2 (INTERROTTO), AB_6 (INTERROTTO), AB_7 (INTERROTTO) |
| P20, luglio | No (UNKNOWN) | Sì | 100,88 s | 3,25 s | AB_0 (PIANO), AB_2 (INTERROTTO), AB_6 (PIANO) |

I conteggi sono i piatti proteici distinti candidabili dopo i vincoli del profilo nel modello senza concessioni. Un piatto può essere candidabile in entrambi i tipi di pasto.

| Profilo | Gruppo | A totali (pranzo / cena) | C totali (pranzo / cena) | Minimo settimanale A / C |
|---|---|---:|---:|---:|
| P34 | carne rossa | 0 (0 / 0) | 0 (0 / 0) | 0 / 0 |
| P34 | carne bianca | 0 (0 / 0) | 0 (0 / 0) | 0 / 0 |
| P34 | pesce | 79 (79 / 79) | 53 (53 / 53) | 2 / 2 |
| P34 | uova | 17 (17 / 17) | 12 (12 / 12) | 1 / 1 |
| P34 | legumi | 55 (55 / 55) | 34 (34 / 34) | 2 / 2 |
| P34 | formaggi | 0 (0 / 0) | 0 (0 / 0) | 0 / 0 |
| P20 | carne rossa | 0 (0 / 0) | 0 (0 / 0) | 0 / 0 |
| P20 | carne bianca | 0 (0 / 0) | 0 (0 / 0) | 0 / 0 |
| P20 | pesce | 69 (69 / 69) | 46 (46 / 46) | 2 / 2 |
| P20 | uova | 17 (17 / 17) | 13 (13 / 13) | 1 / 1 |
| P20 | legumi | 52 (52 / 52) | 43 (43 / 43) | 2 / 2 |
| P20 | formaggi | 0 (0 / 0) | 0 (0 / 0) | 0 / 0 |

## In tre righe

- Aprile. Calo oltre tolleranza per filtro (5 persi). Saldo dei promossi persi per passaggio: ricette +1, calendario +1, filtro +5.
- Luglio. Calo oltre tolleranza per filtro (7 persi). Saldo dei promossi persi per passaggio: ricette +1, calendario -4, filtro +7.
- P34 trova un piano sia al limite standard sia con quello esteso. P20 trova un piano con il limite esteso. Conviene lasciare il filtro obbligatorio spento dove il calo supera la tolleranza.
