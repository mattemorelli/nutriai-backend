// Prova la bozza migrazioni/2026-12-20-piani-python.sql su un PostgreSQL LOCALE
// che ha gia' lo schema completo del progetto. Non legge DATABASE_URL.
//   PG_TEST_PORT=54355 PG_TEST_DB=quadrio node scripts/verifica-piani-python-sql.js
const { Client } = require('pg'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const config = { host: '127.0.0.1', port: Number(process.env.PG_TEST_PORT || 54355), user: process.env.PG_TEST_USER || 'postgres', connectionTimeoutMillis: 3000 };
const base = process.env.PG_TEST_DB || 'quadrio', nome = 'piani_python_' + process.pid;
const bozza = fs.readFileSync(path.join(__dirname, '../migrazioni/2026-12-20-piani-python.sql'), 'utf8');
const ok = m => console.log('OK ' + m);

(async () => {
  const controllo = new Client({ ...config, database: 'postgres' }); await controllo.connect(); let db;
  try {
    await controllo.query(`CREATE DATABASE ${nome} TEMPLATE ${base}`);
    db = new Client({ ...config, database: nome }); await db.connect();
    await db.query(bozza); ok('la bozza si applica sullo schema completo');
    await db.query('INSERT INTO quadrio_internal.catalogo_versione(id) VALUES(1) ON CONFLICT DO NOTHING');
    const cat = (await db.query('SELECT catalogo_id::text id, versione::text v FROM quadrio_internal.catalogo_versione')).rows[0];
    const utente = crypto.randomUUID(), altro = crypto.randomUUID();
    for (const u of [utente, altro]) {
      await db.query('INSERT INTO auth.users(id) VALUES($1)', [u]);
      await db.query('INSERT INTO public.users(id) VALUES($1)', [u]);
    }
    const versioneUtente = async u => (await db.query('SELECT versione::text v FROM quadrio_internal.generazione_versioni WHERE user_id=$1', [u])).rows[0]?.v ?? '0';
    const contesto = async () => ({ catalogo_id: cat.id, catalogo_versione: cat.v, versione: await versioneUtente(utente) });
    const piano = JSON.stringify({ esito: 'piano', giorni: [] });
    const comeServer = async (sql, parametri) => {
      await db.query('BEGIN'); await db.query('SET LOCAL ROLE service_role');
      try { const r = await db.query(sql, parametri); await db.query('COMMIT'); return r.rows; }
      catch (e) { await db.query('ROLLBACK'); throw e; }
    };
    const salva = async c => comeServer('SELECT public.quadrio_salva_piano_python_v1($1,$2,$3,$4,$5) r', [utente, JSON.stringify(c), 'a'.repeat(64), piano, '{"kcal":2000}']);
    const id = (await salva(await contesto()))[0].r.id; ok('salvataggio con il ruolo del server');
    await assert.rejects(salva({ ...(await contesto()), versione: '999' }), e => e.code === 'PT409'); ok('scelte cambiate: rifiutato');
    await assert.rejects(salva({ ...(await contesto()), catalogo_versione: '999' }), e => e.code === 'PT410'); ok('catalogo cambiato: rifiutato');
    const modifica = (u, versione) => comeServer('SELECT public.quadrio_modifica_piano_python_v1($1,$2,$3,$4) r', [u, id, versione, piano]);
    assert.equal((await modifica(utente, 1))[0].r.versione, 2); ok('modifica: la versione cresce');
    await assert.rejects(modifica(utente, 1), e => e.code === 'PT409'); ok('modifica su versione vecchia: rifiutata');
    await assert.rejects(modifica(altro, 2), e => e.code === '42501'); ok('piano di un altro: rifiutato');
    const prima = await versioneUtente(utente);
    await comeServer("INSERT INTO public.quadrio_esiti_python(user_id,portata,piano_id,dish_id,status,skip_reason) VALUES($1,$2,$3,'uova','saltato','gusto')", [utente, crypto.randomUUID(), id]);
    assert.notEqual(await versioneUtente(utente), prima); ok('un esito cambia il contesto di generazione');
    for (const ruolo of ['anon', 'authenticated']) {
      for (const sql of ['SELECT * FROM public.quadrio_piani_python', 'SELECT * FROM public.quadrio_esiti_python',
        'SELECT * FROM public.quadrio_proposte_python', `SELECT public.quadrio_modifica_piano_python_v1('${utente}','${id}',2,'${piano}')`]) {
        await db.query('BEGIN'); await db.query('SET LOCAL ROLE ' + ruolo);
        await assert.rejects(db.query(sql), e => e.code === '42501'); await db.query('ROLLBACK');
      }
      ok(ruolo + ': nessun accesso diretto a piani, esiti, proposte e funzioni');
    }
    await db.query('DELETE FROM public.users WHERE id=$1', [utente]);
    assert.equal((await db.query('SELECT count(*)::int n FROM public.quadrio_piani_python')).rows[0].n, 0); ok('cancellando la persona spariscono i suoi piani');
  } finally {
    await db?.end(); await controllo.query(`DROP DATABASE IF EXISTS ${nome}`); await controllo.end();
  }
})().catch(e => { console.error(e.code || '', e.message); process.exit(1); });
