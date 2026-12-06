// Migrazione 2026-12-06, ri-eseguibile (idempotente):
//  - salsa_pesce_it: aggiunto 'glutine' (prudenziale: alcune salsa di pesce contengono
//    sciroppo/farina di frumento o salsa di soia; resta 'pesce')
// Dopo: node ricalcola-flag-allergeni.js --applica
// Backup: backup/allergeni-2026-12-06-salsa-pesce.json
require('dotenv').config({ quiet: true });
const { Client } = require('pg');
const AGGIUNGI = [['salsa_pesce_it', 'glutine']];
const IDS = ['salsa_pesce_it'];
async function stato(c) {
  const r = await c.query('select food_id, categoria from categorie_alimenti where food_id = any($1) order by 1,2', [IDS]);
  return r.rows.map(x => `${x.food_id}:${x.categoria}`);
}
(async () => {
  const c = new Client({ connectionString: process.env.DATABASE_URL });
  await c.connect();
  try {
    console.log('PRIMA:', (await stato(c)).join(' '));
    await c.query('begin');
    let aggiunte = 0;
    for (const [f, cat] of AGGIUNGI) aggiunte += (await c.query(
      'insert into categorie_alimenti (food_id, categoria) select $1::text, $2::text where not exists (select 1 from categorie_alimenti where food_id=$1 and categoria=$2)', [f, cat])).rowCount;
    await c.query('commit');
    console.log(`Righe aggiunte: ${aggiunte}`);
    console.log('DOPO:', (await stato(c)).join(' '));
  } catch (e) { await c.query('rollback').catch(() => {}); throw e; } finally { await c.end(); }
})().catch(e => { console.error('ERRORE:', e.message); process.exit(1); });
