// Controlla che i flag di comodo sui piatti (contiene_glutine, contiene_lattosio,
// contiene_frutta_secca) coincidano con quello che risulta davvero dagli
// ingredienti via categorie_alimenti - la STESSA fonte che il generatore usa
// per escludere i piatti da chi ha quel vincolo (vedi caricaVincoli in
// genera.js). I due sistemi sono indipendenti: un flag sbagliato non fa
// sbagliare il generatore (che legge categorie_alimenti), ma fa mostrare
// nell'app un'etichetta sbagliata - per un celiaco o un allergico e' un
// problema di fiducia, anche se non di sicurezza nel piano.
//
// Trovato e corretto una prima volta il 2026-10-09 (vedi nutriai/audit/
// lotto-01.md): 243 piatti su contiene_glutine, 160 su contiene_lattosio,
// 84 su contiene_frutta_secca. Questo script e' il controllo permanente
// perche' non succeda piu' in silenzio: SOLA LETTURA, non corregge nulla,
// elenca le discrepanze e fallisce (exit code 1) se ne trova anche una sola.
//
// Dopo ogni modifica a dish_ingredients o categorie_alimenti lancia
// `node ricalcola-flag-allergeni.js --applica` (corregge i flag); questo controllo
// resta quello che fallisce sulle discrepanze (anche nel pre-push).
// Mappa e regola stanno in flag-allergeni-comune.js (condiviso col ricalcolo).
//
// Uso: node verifica-flag-allergeni.js
const { calcolaDiscrepanze } = require('./flag-allergeni-comune');

(async () => {
  const { dishes, nIngredienti, discrepanze } = await calcolaDiscrepanze();

  console.log(`Piatti controllati: ${dishes.length} | ingredienti controllati: ${nIngredienti}`);
  console.log(`Discrepanze trovate: ${discrepanze.length}`);

  if (discrepanze.length) {
    const perFlag = {};
    for (const d of discrepanze) (perFlag[d.flag] ||= []).push(d);
    for (const [flag, lista] of Object.entries(perFlag)) {
      const inIT = lista.filter(x => x.mercatoIT).length;
      console.log(`\n--- ${flag}: ${lista.length} piatti (${inIT} nel mercato IT) ---`);
      for (const d of lista) {
        console.log(`  ${d.mercatoIT ? '[IT] ' : '     '}${d.nome} (${d.dish_id.slice(0, 8)}): salvato=${d.attuale}, corretto=${d.corretto}`);
      }
    }
    console.log(`\n${discrepanze.length} DISCREPANZE: i flag non coincidono con gli ingredienti reali.`);
    process.exitCode = 1;
  } else {
    console.log('\nNessuna discrepanza. Tutti i flag coincidono con gli ingredienti reali.');
  }
})().catch(e => { console.error('ERRORE:', e.message); process.exitCode = 1; });
