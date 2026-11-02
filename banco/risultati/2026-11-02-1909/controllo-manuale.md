# Controllo manuale indipendente — P04, seme 101, giorno 3

Ricalcolo dalle ricette della fotografia e dalle porzioni originali restituite dal generatore. Non uso i grammi ricostruiti né le funzioni di somma/classificazione del banco.

Per ciascuna ricetta: grammi serviti = grammi base ingrediente × porzione / peso base della ricetta. Calorie e sale = grammi serviti × valore per 100 g / 100. Olio identificato dal nome italiano «Olio…»; il pane presente è «Pane» (pane_comune_crea), verificato direttamente nella fotografia. Nessun ingrediente è escluso dalla somma.

## Porzioni e fattori

| Pasto | Piatto | Peso base g | Porzione g | Rapporto |
|---|---|---:|---:|---:|
| colazione | Pane con crema e albicocche | 145.000 | 136 | 0.937931034483 |
| spuntino | More fresche | 150.000 | 281 | 1.873333333333 |
| spuntino | Pesche e cioccolato fondente | 160.000 | 281 | 1.756250000000 |
| pranzo | Pasta integrale con pollo e pomodoro | 330.000 | 507 | 1.536363636364 |
| cena | Riso con lupini e verdure | 275.000 | 490 | 1.781818181818 |

## Tutti gli ingredienti del giorno

| Pasto | Alimento (food_id) | g serviti | kcal/100g | kcal | sale g/100g | sale g |
|---|---|---:|---:|---:|---:|---:|
| colazione | Albicocche (albicocche_it) | 75.034482759 | 48 | 36.016551724 | 0.001 | 0.000750345 |
| colazione | Marmellata (marmellata_it) | 14.068965517 | 250 | 35.172413793 | 0.02 | 0.002813793 |
| colazione | Pane (pane_comune_crea) | 46.896551724 | 265 | 124.275862069 | 1.5 | 0.703448276 |
| spuntino | More (more_it) | 281.000000000 | 43 | 120.830000000 | 0.001 | 0.002810000 |
| spuntino | Cioccolato fondente (cioccolato_fondente_it) | 17.562500000 | 598 | 105.023750000 | 0.02 | 0.003512500 |
| spuntino | Pesche (pesche_it) | 263.437500000 | 39 | 102.740625000 | 0 | 0.000000000 |
| pranzo | Pomodoro (170457) | 153.636363636 | 18 | 27.654545455 | 0.013 | 0.019972727 |
| pranzo | Petto di pollo (171077) | 184.363636364 | 120 | 221.236363636 | 0.112 | 0.206487273 |
| pranzo | Olio di oliva (171413) | 15.363636364 | 884 | 135.814545455 | 0.005 | 0.000768182 |
| pranzo | Pasta integrale (pasta_integrale_it) | 153.636363636 | 348 | 534.654545455 | 0.006 | 0.009218182 |
| cena | Riso bianco (168877) | 142.545454545 | 365 | 520.290909091 | 0.013 | 0.018530909 |
| cena | Zucchina (169291) | 178.181818182 | 17 | 30.290909091 | 0.02 | 0.035636364 |
| cena | Olio di oliva (171413) | 26.727272727 | 884 | 236.269090909 | 0.005 | 0.001336364 |
| cena | Lupini pronti in salamoia, sgocciolati (lupini_pronti_it) | 142.545454545 | 119 | 169.629090909 | 0.004 | 0.005701818 |

## Somme per pasto

| Pasto | kcal | Olio g | Pane g | Sale g |
|---|---:|---:|---:|---:|
| colazione | 195.464827586 | 0.000000000 | 46.896551724 | 0.707012414 |
| spuntino | 328.594375000 | 0.000000000 | 0.000000000 | 0.006322500 |
| pranzo | 919.360000000 | 15.363636364 | 0.000000000 | 0.236446364 |
| cena | 956.480000000 | 26.727272727 | 0.000000000 | 0.061205455 |

## Confronto col banco

| Grandezza | Ricalcolo indipendente | Banco | Scarto assoluto |
|---|---:|---:|---:|
| kcal | 2399.899202586207 | 2399.899202586207 | 1.966E-13 |
| olio | 42.090909090909 | 42.090909090909 | 9.091E-16 |
| pane | 46.896551724138 | 46.896551724138 | 1.034E-15 |
| sale | 1.010986731975 | 1.010986731975 | 1.301E-16 |

Le differenze residue sono solo rappresentazione numerica: sotto 10⁻⁸ nelle quattro somme. Questo margine verifica il ricalcolo e non cambia alcuna soglia nutrizionale.

## Corrispondenza con i criteri

- Calorie: 2399.899203 kcal, dentro 2160–2640 kcal (2400 ±10%).
- Olio: 42.090909 g, sopra 37 g/giorno. Pranzo 15.363636 g e cena 26.727273 g superano entrambi 15 g/pasto.
- Pane: 46.896552 g, sotto 150 g/giorno; è però tutto a colazione e viola il divieto (massimo 0 g).
- Sale: 1.010987 g, sotto 6 g/giorno. La media settimanale è una verifica separata.

Le violazioni registrate dal banco coincidono: pane a colazione, olio a pranzo, olio a cena e olio giornaliero. Nessuna violazione calorica o del sale nel giorno 3.

Fotografia SHA-256: 482ba68eea06cd49612662540bb3fc4efa15adafb1a774d3f76c7595a1ba0a13.
Risultati: 2026-11-02-1909/risultati.json.
