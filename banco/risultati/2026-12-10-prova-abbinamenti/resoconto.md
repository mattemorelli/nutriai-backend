# Prove di velocità della regola degli abbinamenti

La regola originale vale per pranzo e cena, in tutti i gradini A-B. Per ogni famiglia principale con più candidati aggiunge un vincolo di cardinalità. Per ogni candidato con formaggio che può stare con un piatto di pesce distinto aggiunge una variabile booleana e tre vincoli. Per esempio, a P05/AB_0 aggiunge 120 variabili e 962 vincoli, a P26/AB_0 0 e 389, a P20/AB_0 56 e 658. I conteggi per gradino sono in `conteggi-modello-originale.txt`. Il risolutore usa quei vincoli aggregati; il controllo esplicito delle coppie avviene sul piano risultato.

Sono state provate due formulazioni in una copia temporanea, con fotografia del «dopo», Python 3.14.10, limite di 60 s e `caffeinate -dimsu`. L’adattatore della prova usa gli stessi input di generazione e il giudice originale. Le 12 coppie profilo-seme sono quelle con il maggior rallentamento misurato nel confronto precedente. Il ricontrollo finale degli abbinamenti è rimasto attivo.

- **Raggruppata.** Elimina i vincoli ridondanti quando tutti i candidati appartengono alla stessa portata, che ammette già una sola scelta. Condivide gli indicatori di presenza del pesce e applica il limite di porzione senza una nuova variabile per ogni piatto con formaggio.
- **Coppie precompilate.** Parte dalla stessa compressione. Tra scelte di portate diverse conserva i conflitti che possono rientrare nel budget di cottura. Usa clausole binarie per le famiglie con pochi conflitti e un vincolo nativo di cardinalità per quelle dense. In diagnostica conserva i conflitti anche quando il budget può essere disattivato. Nessuna combinazione consentita è stata esclusa.

Su un modello sintetico, ciascuna formulazione ha riprodotto esattamente le 282 combinazioni ordinarie e le 476 diagnostiche della formulazione di partenza, comprese le soglie di porzione.

| Stesse 12 corse | Media | Massimo | Promossi dal giudice originale | Violazioni abbinamenti |
|---|---:|---:|---:|---:|
| Dopo originale | 56,25 s | 57,46 s | 12 | 0 |
| Raggruppata | 56,14 s | 57,47 s | 12 | 0 |
| Coppie precompilate | 45,19 s | 57,48 s | 9 | 0 |

Nel precedente controllo con la regola spenta le stesse corse avevano una media di 27,41 s. Nella variante a coppie sono scaduti P20/202, P36/303 e P15/101. La variante raggruppata ha avuto tempi sostanzialmente invariati. Nessuna variante ha raggiunto il requisito per lanciare le 108 corse. Il generatore conserva la formulazione originale. I checkpoint dei campioni sono archiviati accanto al confronto per corsa.
