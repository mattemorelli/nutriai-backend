# Fotografia del banco e CSV della fase 3

Il CSV del commit `950cab7` usa `ricette-fonti/script/punteggio.py`: prende dal database i piatti con `paese=italia` e mercato `it`, poi aggiunge i lotti locali italiani. La fotografia del banco precede la migrazione della fase 1. Il suo filtro Italia include anche i generici neutri.

| Insieme | Piatti |
|---|---:|
| Fotografia al filtro Italia | 515 |
| CSV | 506 |
| In comune | 501 |
| Solo fotografia | 14 |
| Solo CSV | 5 |
| Unione | 520 |

## Piatti presenti in un solo insieme

| Insieme | ID | Nome | Causa |
|---|---|---|---|
| Fotografia | `c5000001-0000-0000-0000-000000000013` | Cocco fresco | Il CSV esclude `mediterraneo_generico`. La migrazione del commit `9342015` elenca il piatto fra le eccezioni al cambio di paese |
| Fotografia | `5c26e1c4-ebd3-4777-841a-21c6d4dd66f2` | Couscous integrale | Punto 5, amido scondito escluso dal mercato IT nel commit `9342015` |
| Fotografia | `c3000001-0000-0000-0000-000000000002` | Crescione in insalata | Il CSV esclude `mediterraneo_generico`. La migrazione del commit `9342015` elenca il piatto fra le eccezioni al cambio di paese |
| Fotografia | `2d0adf98-0670-486e-985d-ddc3b11bc6b9` | Farro perlato | Punto 5, amido scondito escluso dal mercato IT nel commit `9342015` |
| Fotografia | `f7126097-76f3-4155-a0f1-cc2faf3119b5` | Orzo perlato | Punto 5, amido scondito escluso dal mercato IT nel commit `9342015` |
| Fotografia | `b4a00001-0000-0000-0000-000000000002` | Pane con albicocche | Punto 3, pane a colazione escluso dal mercato IT nel commit `9342015` |
| Fotografia | `c0000001-0000-0000-0000-000000000008` | Pane con mela e cannella | Punto 3, pane a colazione escluso dal mercato IT nel commit `9342015` |
| Fotografia | `3831a467-9568-4f68-9a3d-0dd610a80ab3` | Pane integrale | Punto 6, duplicato di pane o patate escluso dal mercato IT nel commit `9342015` |
| Fotografia | `f4000001-0000-0000-0000-000000000008` | Pane tostato con mandorle e banana | Punto 3, pane a colazione escluso dal mercato IT nel commit `9342015` |
| Fotografia | `b4a00001-0000-0000-0000-000000000012` | Pane tostato con prugne e mandorle | Punto 3, pane a colazione escluso dal mercato IT nel commit `9342015` |
| Fotografia | `09624782-535f-445a-836c-a34338a2b427` | Pasta integrale | Punto 5, amido scondito escluso dal mercato IT nel commit `9342015` |
| Fotografia | `43cb8d0c-4fbd-4874-ac50-9e9b371a1f1f` | Patate lesse | Punto 6, duplicato di pane o patate escluso dal mercato IT nel commit `9342015` |
| Fotografia | `65e3b8ed-d956-4944-bdc7-f5d98051d2a2` | Riso integrale | Punto 5, amido scondito escluso dal mercato IT nel commit `9342015` |
| Fotografia | `c4000001-0000-0000-0000-000000000015` | Succo darancia con pane | Punto 3, pane a colazione escluso dal mercato IT nel commit `9342015` |
| CSV | `c6000001-0000-0000-0000-000000000009` | Budino al miele e cannella | Punto 1, paese portato a Italia e mercato IT aggiunto nel commit `9342015` |
| CSV | `b6a00001-0000-0000-0000-000000000008` | Budino di pesche | Punto 1, paese portato a Italia e mercato IT aggiunto nel commit `9342015` |
| CSV | `b6a00001-0000-0000-0000-000000000003` | Savoiardi con albicocche | Punto 1, paese portato a Italia e mercato IT aggiunto nel commit `9342015`; punto 7, dolce facile rinominato da «Crostatina di albicocche (base savoiardi)» |
| CSV | `d1000001-0000-0000-0000-000000000014` | Hummus con verdure | Punto 1, paese portato a Italia e mercato IT aggiunto nel commit `9342015` |
| CSV | `b6a00001-0000-0000-0000-000000000007` | Savoiardi con mele | Punto 1, paese portato a Italia e mercato IT aggiunto nel commit `9342015`; punto 7, dolce facile rinominato da «Torta di mele veloce (base savoiardi)» |

## Lotti locali

Tutti i 28 ID dei lotti 01 e 02 sono presenti in fotografia, nel CSV e nella sezione `solo_offline` della migrazione del 6 dicembre. Nel confronto riga per riga ho verificato nome e pasto nel CSV, i campi condivisi tra i JSON dei lotti e la fotografia, e gli ingredienti per ID alimento e grammi. I campi di valutazione del CSV sono derivati da `punteggio.py`.

| ID | Piatto | Campi cambiati |
|---|---|---|
| `03c98967-79eb-5c75-b686-dcf32772733d` | Lenticchie con finocchi e limone | Nessuno |
| `07d79ebf-e90c-556c-8ff6-3e2839fff7dd` | Borlotti con sedano e carota | Nessuno |
| `0a3bec6f-5ce6-54ba-b8b9-3f640cf43342` | Borlotti con finocchi e arancia | Nessuno |
| `16fabb03-24c1-55fe-91fe-d548a24afacf` | Lenticchie con peperoni e carota | Nessuno |
| `1dbe9517-95de-562e-ae71-e535232e6609` | Ceci con peperoni e cipolla | Nessuno |
| `21ed6e16-02f4-5a4b-934d-89f2703f71ba` | Lenticchie con radicchio e cipollotto | Nessuno |
| `25090ed6-64bc-5835-b8ec-4bb6ac3a28f7` | Borlotti con bietole al limone | Nessuno |
| `2581df2c-ab43-5500-93e1-1a962458d058` | Lenticchie con rucola e pomodorini | Nessuno |
| `2676ab65-e230-5829-a926-6b5ab9cf5545` | Cannellini con spinaci al limone | Nessuno |
| `277cb04a-db25-54e4-aa65-14c177edb782` | Ceci con bietole al limone | Nessuno |
| `29f55974-6a71-5e6f-b98c-76a221f043d4` | Ceci con sedano e pomodorini | Nessuno |
| `2a4cfa17-e918-5a8b-82e0-f16c53971081` | Lenticchie con pomodori e cetrioli | Nessuno |
| `3a48e2a3-5fd5-565c-a356-efefd91adda1` | Lenticchie con bietole al limone | Nessuno |
| `3ce62e8f-078b-542b-8a43-9a5daae2ccab` | Cannellini con finocchi al limone | Nessuno |
| `53931b19-74ef-5559-b39f-02b6af4c7421` | Ceci con finocchi e pomodorini | Nessuno |
| `79120e7a-0493-50fa-b63b-a60ed9206467` | Gallette di riso con mela, uvetta e lino | Nessuno |
| `7ad22269-5009-54f1-8c67-fc390161da07` | Cannellini con passata e basilico | Nessuno |
| `7f1b5bda-3d18-52de-85f8-2956ac4084f9` | Borlotti con radicchio e cipolla | Nessuno |
| `85d7d656-873f-50e3-b55a-bec7127f66fb` | Gallette di riso con pera, uvetta e lino | Nessuno |
| `8c20c785-e710-5d92-b5bf-784b23a1f7ec` | Ceci con zucchine al limone | Nessuno |
| `9c337cb4-b869-5428-b6b0-0e37d50581ff` | Cannellini con radicchio e cipollotto | Nessuno |
| `b6fb688e-1bd0-5679-b7a3-f81518b2ea05` | Ceci con rucola e carota | Nessuno |
| `c3651460-72ee-514a-88b9-42231a834d98` | Cannellini con zucchine e pomodorini | Nessuno |
| `d2a82b52-0fc6-5677-a327-d975d476ec41` | Cannellini con sedano e carota | Nessuno |
| `d72178e0-a482-57ce-88b5-edf623c8ab57` | Borlotti con verza e pomodorini | Nessuno |
| `da0e0123-c172-594d-9817-429b1fc2c0bb` | Borlotti con zucchine al limone | Nessuno |
| `e0f92d55-1242-5f4a-a086-ddb085650e81` | Cannellini con pomodorini e cipolla | Nessuno |
| `e9706ae9-28b8-5dbe-9fa6-d6a3ac61830f` | Lenticchie con carote al rosmarino | Nessuno |

Esito: 28 righe locali confrontate, 0 con differenze nei campi condivisi. Il lavoro si ferma qui perché la richiesta indicava 28 righe differenti. Correzioni del 10 dicembre, banco «dopo» e studio di popolarità restano da eseguire.
