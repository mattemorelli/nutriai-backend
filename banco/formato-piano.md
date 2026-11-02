# Formato comune del banco, versione 1

Ogni adattatore esporta `async genera({profilo, seme, fotografia})` e restituisce
un oggetto JSON. Non accede a database, rete o credenziali. Gli errori di
esecuzione/contratto vengono sollevati e il banco li conta come FALLISCE;
non si trasformano in impossibilità alimentari.

Campi obbligatori:

- `versione_formato: 1`.
- `esito: "piano" | "impossibile"`.
- `ricerca_esaurita: boolean`: vero solo dopo esaurimento reale dello spazio
  ammesso. Non significa "budget finito". Per un piano presente è falso.
- `motivo: null | {codice, dettaglio, ...}`: obbligatorio per impossibile.
- `gradino: null | {id, originale, soglia_salute}`: identificativo non ambiguo;
  il vecchio adattatore usa `5-soglia-6.5` e `5-soglia-6`. Un nuovo servizio
  può dichiarare `nessun_allentamento` e `soglia_salute: null`.
- `concessioni: array`: `{vincolo, giorno, pasto/slot, prima, dopo, tipo, ...}`.
  Le concessioni sono registrazioni: non rendono conformi violazioni rigide.
- `tempo_ms`: numero non negativo, sola chiamata del generatore (letture in
  memoria incluse), esclusi avvio processo e valutazione del banco.
- `seme`: intero a 32 bit senza segno.
- `protein_g_min`: obiettivo calcolato con la funzione pura di fabbisogno.js.
- `giorni`: sette oggetti, `giorno` intero 1–7 (lunedì–domenica), oppure `[]`
  in caso di impossibilità. Ogni giorno contiene `pasti` e `totali`.

Ogni pasto: `{id, tipo, modello, piatti}`. `id` distingue le occasioni dello
stesso tipo (es. spuntino_1 e spuntino_2); `tipo` è colazione, pranzo, cena o
spuntino. Per pranzo/cena `modello` è completo, piatto_unico,
secondo_contorno, oppure null se la struttura non corrisponde a un modello
ammesso. Negli altri pasti coincide col tipo. Non basta un'etichetta:
la valutazione ricontrolla ruoli e portate.

Ogni piatto contiene:

- `dish_id`, `nome`, `slot`, `porzione_g`, `minuti`, `avanzo` booleano;
- `minuti_catalogo`, `componente_pronto`: traccia del calcolo dei tempi;
- `paese`, `profilo`, `generico`, `ruoli_coperti`, `gruppo_proteico`;
- `ingredienti`: `{food_id, nome, stato, grammi, gruppo, categorie,
  nutrienti_100g}`. Un gruppo non classificabile è null e viene elencato;
- `totali`: somma dai grammi effettivi degli ingredienti.

`nutrienti_100g`, `totali` del piatto e `totali` del giorno usano le stesse
chiavi: `kcal`, `proteine_g`, `saturi_g`, `sale_g`, `fibra_g`.
I valori non vengono arrotondati prima dei confronti. Per ogni ingrediente:
grammi serviti = grammi ricetta × portion_g / somma grammi ricetta.
Nutriente servito = grammi serviti × nutriente per 100g / 100.
Per il vecchio generatore si ricostruisce così anche l'olio: non si applicano
retroattivamente le nuove porzioni indipendenti. Quantità mancanti o
nutrienti sconosciuti sono errori espliciti, mai zeri impliciti.

I nutrienti del banco provengono da questa ricostruzione; quelli già
arrotondati dal generatore restano in `diagnostica.risposta_originale.righe`.
Il futuro adattatore Python deve consegnare lo stesso contratto usando il
medesimo catalogo congelato. I campi `diagnostica` sono facoltativi e
specifici dell'adattatore; non determinano i criteri nutrizionali.

I tempi sono la somma delle ricette del pasto, senza parallelismo inventato.
La lista di gruppi/alimenti pronti e l'esclusione di passi con cottura sono
esplicite in soglie.json. Un avanzo mantiene prep_min: non esiste un tempo
di riscaldamento affidabile nel catalogo, quindi non viene inventato uno zero.
Il modello completo si conta per pasto, su entrambi pranzo e cena.

PASSA richiede un piano e tutti i criteri rigidi; FALLISCE include un piano
non conforme, errori e impossibilità non dimostrate per budget esaurito.
IMPOSSIBILE DICHIARATO richiede assenza del piano e ricerca_esaurita=true.
Un profilo passa solo con i tre semi fissi; prove con un sottoinsieme dei
semi sono PARZIALI. Se almeno un seme è impossibile dichiarato e nessuno
fallisce, il profilo si conta tra gli impossibili dichiarati.

Aggiornamento PARTE 2C, decisione di progetto, 2 novembre 2026: piatto_unico
richiede una portata principale con proteina_principale e base_amidacea;
la verdura può stare nella portata o in un contorno facoltativo. I ruoli
proteici dei contorni restano visibili per la diagnosi ma non convalidano
il modello. Le altre strutture restano invariate. La classificazione dei
gruppi è quella del banco, con gli otto food_id approvati in catalogo.js;
le categorie degli allergeni e tutti i grammi/nutrienti restano intatti.

Aggiornamento PARTE 2D: il campo gruppo include anche frutta_essiccata,
farina_legumi, farine_cereali, olive, marmellata, cioccolato, miele e zucchero.
I massimi sono applicati ai grammi di ogni ingrediente di ogni portata;
nessuna somma fra portate e nessun moltiplicatore. Le farine sono pesate a
secco come registrate nella ricetta del catalogo; la farina per polenta
resta distinta dal gruppo polenta cotta. Cacao in polvere resta gruppo null,
registrato senza tetto per decisione esplicita. I restanti nutrienti,
modelli e tempi mantengono le regole approvate in 2C.
