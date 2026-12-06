// Ricalcola i flag allergeni dei piatti (contiene_glutine, contiene_lattosio,
// contiene_frutta_secca) dagli ingredienti reali, con la STESSA mappa e la STESSA
// regola del controllo (flag-allergeni-comune.js).
//
// Dopo ogni modifica a dish_ingredients o categorie_alimenti lancia
// `node ricalcola-flag-allergeni.js --applica`.
//
// Uso: node ricalcola-flag-allergeni.js            (prova a secco: stampa i cambi)
//      node ricalcola-flag-allergeni.js --applica  (scrive, solo righe che cambiano, in una transazione)
require('dotenv').config({ quiet: true });
const { Client } = require('pg');
const { calcolaDiscrepanze, MAPPA_FLAG } = require('./flag-allergeni-comune');

(async () => {
  const applica = process.argv.includes('--applica');
  const { dishes, discrepanze } = await calcolaDiscrepanze();
  console.log(`Piatti: ${dishes.length} | flag da cambiare: ${discrepanze.length}`);
  for (const flag of Object.keys(MAPPA_FLAG)) {
    const l = discrepanze.filter(d => d.flag === flag);
    console.log(`\n--- ${flag}: ${l.length} (false->true: ${l.filter(d => d.corretto).length}, true->false: ${l.filter(d => !d.corretto).length}) ---`);
    for (const d of l) console.log(`  ${d.attuale} -> ${d.corretto}  ${d.nome} (${d.dish_id.slice(0, 8)})`);
  }
  if (!applica) { console.log('\nPROVA A SECCO: nessuna scrittura. Usa --applica per scrivere.'); return; }
  if (!discrepanze.length) { console.log('\nNiente da fare.'); return; }
  const c = new Client({ connectionString: process.env.DATABASE_URL });
  await c.connect();
  try {
    await c.query('begin');
    let n = 0;
    for (const d of discrepanze) {
      if (!(d.flag in MAPPA_FLAG)) throw new Error('flag non valido ' + d.flag); // nome colonna solo dalla mappa
      n += (await c.query(`update dishes set ${d.flag} = $1 where id = $2 and ${d.flag} is distinct from $1`, [d.corretto, d.dish_id])).rowCount;
    }
    await c.query('commit');
    console.log(`\nAPPLICATO: ${n} aggiornamenti.`);
  } catch (e) { await c.query('rollback').catch(() => {}); throw e; } finally { await c.end(); }
})().catch(e => { console.error('ERRORE:', e.message); process.exitCode = 1; });
