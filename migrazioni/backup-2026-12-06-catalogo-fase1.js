// Backup prima della fase 1 "Catalogo Italia completo" (2026-12-06) -> backup/catalogo-fase1-2026-12-06.json
// Salva TUTTE le righe di dishes, dish_ingredients e ricetta_passi dei piatti della lista dei 536
// (migrazioni/2026-12-06-catalogo-italia-fase1-ids.json), un superset di quelli che la migrazione cambia.
// Lettura via SQL diretto (nessun limite PostgREST). Si ferma se il file esiste gia',
// a meno di --sovrascrivi (un backup si fa una sola volta, prima della modifica).
require('dotenv').config({ quiet: true });
const fs = require('fs');
const path = require('path');
const { Client } = require('pg');
(async () => {
  const dest = path.join(__dirname, '..', 'backup', 'catalogo-fase1-2026-12-06.json');
  if (fs.existsSync(dest) && !process.argv.includes('--sovrascrivi')) {
    console.error(`ERRORE: ${dest} esiste gia'. Non lo sovrascrivo (il backup deve restare quello preso prima delle correzioni). Usa --sovrascrivi solo se sei sicuro.`);
    process.exit(2);
  }
  const ids = JSON.parse(fs.readFileSync(path.join(__dirname, '2026-12-06-catalogo-italia-fase1-ids.json'), 'utf8')).map(x => x.id);
  const c = new Client({ connectionString: process.env.DATABASE_URL });
  await c.connect();
  try {
    const dishes = (await c.query('select * from dishes where id = any($1::uuid[]) order by id', [ids])).rows;
    const ingredienti = (await c.query('select * from dish_ingredients where dish_id = any($1::uuid[]) order by dish_id, food_id', [ids])).rows;
    const passi = (await c.query('select * from ricetta_passi where dish_id = any($1::uuid[]) order by dish_id, ordine', [ids])).rows;
    fs.writeFileSync(dest, JSON.stringify({ salvato_il: new Date().toISOString(), richiesti: ids.length, dishes, dish_ingredients: ingredienti, ricetta_passi: passi }, null, 1));
    console.log(`Salvato ${dest}: ${dishes.length} piatti (su ${ids.length} id; gli altri sono solo nella copia offline), ${ingredienti.length} righe dish_ingredients, ${passi.length} righe ricetta_passi`);
  } finally { await c.end(); }
})().catch(e => { console.error('ERRORE:', e.message); process.exit(1); });
