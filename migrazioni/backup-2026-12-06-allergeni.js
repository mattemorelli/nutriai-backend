// Backup prima delle correzioni allergeni del 2026-12-06 -> backup/allergeni-2026-12-06.json
// Salva: righe di categorie_alimenti dei 6 alimenti toccati (con nome) e, per OGNI
// piatto, i tre flag allergeni. Lettura via SQL diretto (nessun limite PostgREST).
// Si ferma se il file esiste gia', a meno di --sovrascrivi (un backup si fa una sola volta, prima della modifica).
require('dotenv').config({ quiet: true });
const fs = require('fs');
const path = require('path');
const { Client } = require('pg');
(async () => {
  const dest = path.join(__dirname, '..', 'backup', 'allergeni-2026-12-06.json');
  if (fs.existsSync(dest) && !process.argv.includes('--sovrascrivi')) {
    console.error(`ERRORE: ${dest} esiste gia'. Non lo sovrascrivo (il backup deve restare quello preso prima delle correzioni). Usa --sovrascrivi solo se sei sicuro.`);
    process.exit(2);
  }
  const c = new Client({ connectionString: process.env.DATABASE_URL });
  await c.connect();
  try {
    const cat = (await c.query(`select c.food_id, f.name_it, c.categoria from categorie_alimenti c left join foods f on f.id = c.food_id
      where c.food_id in ('175036','carta_riso_it','spaghetti_riso_it','cioccolato_fondente_it','miso_it','curry_it') order by 1,3`)).rows;
    const piatti = (await c.query(`select id, name, paese, contiene_glutine, contiene_lattosio, contiene_frutta_secca from dishes order by id`)).rows;
    const n = Number((await c.query('select count(*) from dishes')).rows[0].count);
    if (piatti.length !== n) throw new Error(`piatti ${piatti.length} != count ${n}`);
    const out = path.join(__dirname, '..', 'backup', 'allergeni-2026-12-06.json');
    fs.writeFileSync(out, JSON.stringify({ categorie_alimenti: cat, dishes: piatti }, null, 1));
    console.log(`Salvato ${out}: ${cat.length} righe categorie, ${piatti.length} piatti (count=${n})`);
  } finally { await c.end(); }
})().catch(e => { console.error('ERRORE:', e.message); process.exit(1); });
