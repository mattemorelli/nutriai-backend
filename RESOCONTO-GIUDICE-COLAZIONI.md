# Giudice delle colazioni componibili

- Rivalutando gli stessi piani, la correzione recupera **84 promozioni**. Il banco rigenerato registra **+79 promossi** a parità di profili e seme.
- Il motivo più frequente nei piani rigenerati è «Porzione ingrediente sopra tetto».
- Il **giudice** applica il tetto dei legumi a una porzione di latte di soia che rientra nel tetto del latte.

## Banco

Il prima è la misura con la regola stagionale sui piatti al commit `efab6c3`. Il dopo applica la classificazione condivisa, il tetto da 250 g per il componente latte/yogurt e la decisione di Matteo sulla pasta e ceci calda e cremosa, ora invernale. Le altre etichette del catalogo sono identiche. Le quote settimanali sono calcolate sulle portate proteiche di pranzo e cena, quindi le colazioni componibili non contribuiscono alle frequenze di uova o legumi.

Le corse usano 36 profili, seme 101, `python-due-fasi` e telemetria disattivata. Il tempo è la media per profilo a parete. I rilanci misurano entrambe le modifiche e risentono della variabilità della ricerca.

| Mese | Promossi prima | Promossi dopo | Profili senza piano | Durata media prima / dopo |
|---|---:|---:|---|---:|
| Gennaio | 16/36 | 35/36 | P25 (UNKNOWN) | 21,75 s / 18,23 s |
| Aprile | 16/36 | 35/36 | P25 (INTERROTTO) | 21,95 s / 23,47 s |
| Luglio | 14/36 | 33/36 | P20 (UNKNOWN), P25 (UNKNOWN) | 24,90 s / 24,14 s |
| Ottobre | 13/36 | 35/36 | P25 (UNKNOWN) | 22,03 s / 24,29 s |

## Promozioni attribuibili al solo giudice

Per separare la correzione dalla stagionalità e dal rumore del risolutore, ho rivalutato gli stessi 144 piani salvati con il catalogo precedente all’aggiornamento della pasta e ceci.

| Mese | Recuperati |
|---|---:|
| Gennaio | 19 |
| Aprile | 20 |
| Luglio | 22 |
| Ottobre | 23 |

Nel rigiudizio dei piani archiviati resta fuori P19 di gennaio. Al giorno 5 il giudice applica il tetto dei legumi di 200 g a 250 g di latte di soia servito come piatto di catalogo «Latte di soia». Il caso è fuori dalla correzione delle colazioni componibili.

## Motivi delle bocciature nei piani rigenerati

Ogni motivo conta una sola volta per piano nella prima colonna numerica. Le segnalazioni comprendono tutte le occorrenze nei pasti. L’ordine segue il numero di piani coinvolti, a parità il numero di segnalazioni.

| Controllo | Motivo | Piani coinvolti | Segnalazioni |
|---|---|---:|---:|
| porzioni | Porzione ingrediente sopra tetto | 1 | 1 |

### Esempi e attribuzione

- **Porzione ingrediente sopra tetto**. Luglio, P15, seme 101, giorno 7, colazione. 249,8 g di latte di soia, tetto applicato 200 g. **giudice**. Il piatto di catalogo «Cereali con latte di soia» non è una colazione componibile. Il generatore classifica il latte di soia come latte e applica il tetto da 250 g, mentre il giudice lo classifica come legumi in questa ricetta e applica 200 g. La quantità rientra nel tetto del latte.

È emerso un solo motivo di bocciatura.

## Verifiche

I 27 test del giudice A-B sono passati, compresi due piani completi con latte, biscotti secchi e frutta oppure yogurt di soia, avena e frutta. Un primo avvio è stato scartato dopo aver individuato il vecchio tetto dello yogurt nel ricontrollo finale Python. Le quattro corse in tabella partono dalla versione con il ricontrollo allineato.
