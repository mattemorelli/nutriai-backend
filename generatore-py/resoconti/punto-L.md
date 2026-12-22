# Punto L · Controllo esterno del 22 dicembre 2026

Riferimento di partenza `19ed257`. Controllo fatto da Claude in chat, su una copia del ramo in un ambiente Linux a 2 core. I tempi non sono confrontabili con il Mac: le prove a tempo vanno rifatte lì.

## Problemi trovati

1. **Falsi «impossibile» ancora presenti.** Con i pasti scelti, quando il calendario senza spuntini era dimostrato impossibile, la variante con spuntini non veniva provata. Per `solo_colazione` la risposta diventava «impossibilità dimostrata»; per le altre scelte, dopo H2, «ricerca non conclusa». Il controllo di capacità non poteva vederlo, perché verifica solo le richieste che hanno già un piano salvato.
2. **Risposte definitive presentate come da riprovare.** Nei file di H e H2, 61 esiti senza piano su 118 avevano `motivo.chiusura = impossibilita_dimostrata` ma il backend rispondeva 503 con «Non abbiamo potuto confermare un piano».
3. **Messaggi mai mostrati dall'app.** `lib/errori.js` tratta ogni 503 come server che si riavvia: ripete da sola la richiesta e mostra l'avviso del server.
4. **Casi aperti contati per difetto.** Unendo H (432) e il campione H2 (54), le richieste con pasti scelti ancora `UNKNOWN` sono 42. Con le 13 del budget fanno 55, non 35.
5. **Banchi interi non ripetuti sul codice finale.** H misura `d0314d9`. Dopo sono cambiati il coordinatore (`3df8f57`) e il limite di costo (`931f488`).
6. **Piani Python non utilizzabili nell'app.** Le portate hanno `plan_item_id: null` e con l'interruttore acceso ogni POST diversa da `/genera-piano`, `/onboarding`, `/calibra` risponde 405. Sostituisci, blocca, salta, sposta, esito e lista della spesa non funzionano su un piano Python.

## Correzioni

- Coordinatore: provato impossibile il gradino più largo del calendario ordinario, le altre ricerche si fermano e il tempo rimasto va agli spuntini. Se anche quelli sono esclusi, la risposta è `VINCOLI_INCOMPATIBILI` definitiva e arriva subito.
- Backend: 422 anche quando la prova è solo in `motivo.chiusura`.
- Bozza SQL `2026-12-20-piani-python.sql`: aggiunto l'indice su utente e data.

## Prove

| Caso (3 semi, 2 core) | Prima, archivio H | Dopo |
|---|---|---|
| P21 solo pranzo e solo cena | 6 «messaggi chiari» | 6 piani, 0 violazioni |
| P13, P20, P22 solo colazione | 9 «messaggi chiari» | 9 piani, 0 violazioni |
| P21 solo colazione | 3 «messaggi chiari» | 2 piani e 1 ricerca scaduta |
| P24 e P26 solo cena | «messaggi chiari» 503 | 6 risposte definitive |

- Confronto sullo stesso computer, seme 101: `19ed257` fallisce P21 solo pranzo e dichiara impossibile P13 solo colazione. Il codice nuovo trova entrambi i piani.
- P09 solo pranzo e solo cena, P22 e P35 pranzo e cena falliscono su 2 core sia prima sia dopo. Da ripetere sul Mac.
- Banco «tutti», seme 101: P01, P04, P08, P19 passano con 0 violazioni.
- 16 test nuovi in `test_spuntini_dopo_prova_ordinaria.py`: 9 falliti prima, 16 passati dopo. Test Node dell'app: 1 fallito prima, 14/14 dopo.
- Bozza SQL provata su PostgreSQL 17 isolato, con ruoli e tabelle minime ricostruiti a mano: salvataggio, versioni cambiate (PT409, PT410), utente inesistente, dati non validi, permessi negati a `anon` e `authenticated`, blocco concorrente e cancellazione a cascata. Tutto come previsto. Non applicata a Supabase.

## Chiusi senza modifiche

- Erba cipollina 0,82 €/g: la voce 170075 è quella disidratata, venduta a 900 €/kg. Nessun piatto del catalogo la usa.
- Doppione «Fette biscottate con marmellata»: nella fotografia di lancio c'è solo `878be54a`. `c4000001-…-0008` non ha mercati, quindi non viene proposto, e serve ai 22 piani salvati. Va lasciato dov'è.
