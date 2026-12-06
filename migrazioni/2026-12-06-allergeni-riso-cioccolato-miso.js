// Migrazione 2026-12-06 (decisioni di Matteo), ri-eseguibile (idempotente):
//  - carta_riso_it, spaghetti_riso_it: via 'glutine' (riso puro)
//  - cioccolato_fondente_it: via 'lattosio' (restano 'latticini' e 'proteine_latte':
//    le tracce di latte contano per l'allergia al latte, non per l'intolleranza al lattosio)
//  - miso_it, curry_it: aggiunto 'glutine' (prudenziale: orzo nel miso, farina nelle miscele)
//  - 175036 (tortillas di mais): NON toccato, tiene 'glutine'.
// Dopo: node ricalcola-flag-allergeni.js --applica
// Backup: backup/allergeni-2026-12-06.json
require('dotenv').config({ quiet: true });
const { Client } = require('pg');
const TOGLI = [['carta_riso_it', 'glutine'], ['spaghetti_riso_it', 'glutine'], ['cioccolato_fondente_it', 'lattosio']];
const AGGIUNGI = [['miso_it', 'glutine'], ['curry_it', 'glutine']];
const IDS = ['175036', 'carta_riso_it', 'spaghetti_riso_it', 'cioccolato_fondente_it', 'miso_it', 'curry_it'];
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
    let tolte = 0, aggiunte = 0;
    for (const [f, cat] of TOGLI) tolte += (await c.query('delete from categorie_alimenti where food_id=$1 and categoria=$2', [f, cat])).rowCount;
    for (const [f, cat] of AGGIUNGI) aggiunte += (await c.query(
      'insert into categorie_alimenti (food_id, categoria) select $1::text, $2::text where not exists (select 1 from categorie_alimenti where food_id=$1 and categoria=$2)', [f, cat])).rowCount;
    await c.query('commit');
    console.log(`Righe tolte: ${tolte}, righe aggiunte: ${aggiunte}`);
    console.log('DOPO:', (await stato(c)).join(' '));
  } catch (e) { await c.query('rollback').catch(() => {}); throw e; } finally { await c.end(); }
})().catch(e => { console.error('ERRORE:', e.message); process.exit(1); });
