// Prova avanti.sql e indietro.sql (vedi strumenti/allineamento-supabase.js) su un
// PostgreSQL LOCALE con lo schema del progetto, caricando le righe di copia.json.
//   PG_TEST_PORT=54355 PG_TEST_DB=quadrio node scripts/verifica-allineamento-sql.js <cartella>
const { Client } = require('pg'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), { execFileSync } = require('node:child_process');
const config = { host: '127.0.0.1', port: Number(process.env.PG_TEST_PORT || 54355), user: process.env.PG_TEST_USER || 'postgres' };
const base = process.env.PG_TEST_DB || 'quadrio', nome = 'allineamento_' + process.pid, dir = path.resolve(process.argv[2]);
const leggi = f => fs.readFileSync(path.join(dir, f), 'utf8');
const ORDINE = ['categorie', 'alias_categoria', 'foods', 'dishes', 'dish_ingredients', 'categorie_alimenti', 'tag_nutrizionali'];
const stato = async db => {
  await db.query("SET TIME ZONE 'UTC'");
  const out = {};
  for (const t of ORDINE) {
    out[t] = (await db.query(`select to_jsonb(x) - 'updated_at' r from public.${t} x`)).rows.map(x => JSON.stringify(x.r)).sort();
  }
  return out;
};

(async () => {
  const controllo = new Client({ ...config, database: 'postgres' }); await controllo.connect(); let db;
  try {
    await controllo.query(`CREATE DATABASE ${nome} TEMPLATE ${base}`);
    db = new Client({ ...config, database: nome }); await db.connect();
    const copia = JSON.parse(leggi('copia.json'));
    await db.query('SET session_replication_role = replica');
    for (const t of ORDINE) await db.query(`INSERT INTO public.${t} SELECT * FROM jsonb_populate_recordset(NULL::public.${t}, $1)`, [JSON.stringify(copia[t])]);
    await db.query('INSERT INTO quadrio_internal.catalogo_versione(id) VALUES(1) ON CONFLICT DO NOTHING');
    await db.query('SET session_replication_role = origin');
    const prima = await stato(db);
    await db.query(leggi('avanti.sql'));
    console.log('OK avanti.sql applicato in una transazione');
    const url = `postgres://${config.user}@${config.host}:${config.port}/${nome}`;
    const fuori = dir + '-ricontrollo';
    execFileSync('node', [path.join(__dirname, '../strumenti/allineamento-supabase.js'), fuori], { env: { ...process.env, DATABASE_URL: url } });
    const resta = fs.readFileSync(path.join(fuori, 'avanti.sql'), 'utf8').trim();
    assert.equal(resta, 'BEGIN;\nCOMMIT;', 'dopo l\'allineamento restano differenze:\n' + resta.slice(0, 600));
    console.log('OK dopo avanti.sql il confronto non trova piu\' differenze');
    await db.query(leggi('indietro.sql'));
    assert.deepEqual(await stato(db), prima);
    console.log('OK indietro.sql riporta ogni riga e colonna come prima');
  } finally {
    await db?.end(); await controllo.query(`DROP DATABASE IF EXISTS ${nome}`); await controllo.end();
  }
})().catch(e => { console.error(e.code || '', e.message.slice(0, 900)); process.exit(1); });
