# Blocco A-B — PARTE1 offline conclusa

Decisioni notturne5novembre2026 applicate. Database non contattato né modificato. Fotografia banco/catalogo/2026-11-05-2G.json costruita offline con backup locale e verifica indipendente riga per riga dei campi preesistenti.

| Nutriente | Copertura grammi | Alimenti con dati | Obbligatori mancanti | Trattamento |
| --- | --- | --- | --- | --- |
| calcium_mg_100g | 99.97773% | 214/215 | [] | obbligatorio |
| iron_mg_100g | 99.97773% | 214/215 | [] | obbligatorio |
| zinc_mg_100g | 99.97773% | 214/215 | [] | obbligatorio |
| folate_ug_dfe_100g | 99.52563% | 208/215 | ['cornflakes_it', 'fiocchi_mais_sg_it'] | solo_misurato_con_avviso |

Attrezzi e freddo stimati per tutti i piatti;57 componenti colazione;118 casi italiani di attrezzi da verificare. Alimenti nuovi:0. Piatti nuovi:0. Gli ingredienti delle ricette e i valori nutrizionali preesistenti restano invariati. Zuccheri dei prodotti composti da forno stimati al limite prudente;NULL se il dato totale non esiste. Stime vegetali non arricchite.

Prove: fase-A/verifica-indipendente-2G-notte.json, banco/backup/verifica-2G-offline.json, fase-A/copertura-micronutrienti-notte.json e micronutrienti-staging-notte.json. Fonti e motivazioni conservate per campo.

Da eseguire: PARTI2,3,4 e continuazione notturna. Il blocco completo non è ancora concluso.


## PARTE2 — banco a livelli e profili estremi

Versione4 delle soglie,giudice indipendente criteri-ab.js,52profili estremi senza cambiare i36 originali. Le9proveA-B dedicate passano;runner esteso a --file-profili. FontiOMS,CREA,EFSA eSINU controllate;le ipotesi e le decisioni interne sono distinte dalle fonti sanitarie. Proteine≥65anni:1,1g/kg secondoSINU aggiornato,registrato nelle decisioni.

Archivio2026-11-04-1744 rivalutato sulla2G SENZA rigenerare:108FALLISCE,0errori di esecuzione. Le nuove violazioni sono in fase-A/rivalutazione-archivio-AB.md eJSON,criterio per criterio. Sono soprattutto attrezzi,tecnica feriale e metadati nutrizionali assenti,oltre ai limiti nutrizionali nuovi. Non sono risultati del nuovo generatore,che non è ancora implementato.

Le59prove storiche passavano prima della revisione;ora34passano e25falliscono per fixture/soglie precedenti. Non sono state indebolite o riscritte per forzare il risultato. La loro migrazione resta nelDA-FARE. I criteriA-B sono congelati in banco/congelamento-AB.json prima dellaPARTE3. Il verificatore delle prove CP-SAT atteso dal giudice dovrà essere implementato nellaPARTE3:finché manca,nessuna concessione o impossibilità viene promossa.


## PARTE3 — implementazione e prima prova

ServizioPythonA-B separato dal percorso storico2F:vincoli giornalieri,attrezzi,tecnica,occasioni,micronutrienti,colazione componibile e freddo_veloce. Scala ordinata con impossibilità e nucleo minimo;replayPython per il banco. Nessuna chiamata al giudice da parte del generatore. Classificazione separata identificata conSHA256della2G;foto storica e percorso storico conservati.

Prima prova di sviluppoP04,seme101:PASSA nel giudiceA-B,0violazioni,19705,9ms. Questa è una sola prova,non la certificazioneK4/K5.8testPython(core+A-B)passano;9testbancoA-Bpassano. Leesecuzioni definitive36+52×3e la varietà non sono ancora concluse.

Banco rappresentativo2026-11-05-0105 su commit9ba174c:4profili×seme101. P04 eP08 PASSA,0violazioni;P20 eP07 FALLISCE perché UNKNOWN entro il budget,senza nucleo di impossibilità. Tempi:19633,6;17721,2;20190,1;20200,7ms rispettivamente. Nel riepilogo generale2PASSA risultano parziali perché mancano altri32profili e altri semi. Non èK4superato. Dati di classificazione necessari ora inclusi nel commit9204591. Le esecuzioni definitive devono riferirsi al nuovo commit completo.

La prova allargata sul commit2ebaf9f è stata interrotta per correggere il suggerimento:checkpoint0117,13/108generazioni,5PASSA,8FALLISCE,0errori;nessun risultato conclusivo perK4. Le ricerche fallite eranoUNKNOWN. Il primo tentativo0115era stato interrotto per incompatibilità del nome esito,poi corretta mantenendo il formato v1.

PARTE4 avviata:censimento riproducibile di65536combinazioni dieta/allergeni/attrezzi e tutti i minuti10–180(11206656casi equivalenti),2016famiglie.917504relazioni di monotonia verificate. Mancano fino a26principali entro10min e10freddi veloci nei filtri più stretti;questo non è ancora il numero minimo esatto di nuove ricette. piatti-mancanti.md documenta il perimetro e le verifiche mancanti.

## Banco completo 2G, commit0cc1ac1

Eseguite tutte le264generazioni:36profili e52estremi,semi101/202/303. Nessun errore di esecuzione. Nei36profili:29passano tutti i semi,7falliscono(99singole generazioniPASSA,9FALLISCE). Negli estremi:43passano,9falliscono(137PASSA,19FALLISCE). Tutti i28fallimenti sono ricerche non concluse o prove minime non concluse:nessuna impossibilità promossa senza prova. Risultati completi in banco/risultati/2026-11-05-0140 e2026-11-05-0203.

P95:20187,4ms nei36profili e20179,7ms negli estremi;il limite20s non è ancora superato. Varietà sotto50%in almeno una coppia di semi:P21,E10,E15,E24. Le misure dettagliate sono in resoconti/misure-banco-2G.json. K4eK5restanoFALSO.
