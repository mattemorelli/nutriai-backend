// Confronta la fotografia del lancio con Supabase (SOLA LETTURA) e scrive, senza
// eseguirli: avanti.sql (una sola transazione), indietro.sql, copia.json, resoconto.md.
//   node --env-file=<.env> strumenti/allineamento-supabase.js <cartella di uscita>
// Tocca solo gli alimenti e i piatti della fotografia. Non cancella mai una
// categoria per allergie presente nel database: la segnala soltanto.
const fs = require('node:fs'), path = require('node:path');
const { Client } = require('pg');

const fotoFile = path.join(__dirname, '../banco/catalogo/2026-12-18-lancio-italia.json');
const TABELLE = {
  foods: { chiave: ['id'], ambito: 'id' }, dishes: { chiave: ['id'], ambito: 'id' },
  dish_ingredients: { chiave: ['dish_id', 'food_id'], ambito: 'dish_id', togli: true },
  categorie_alimenti: { chiave: ['food_id', 'categoria'], ambito: 'food_id' },
  tag_nutrizionali: { chiave: ['food_id', 'tag'], ambito: 'food_id' },
  categorie: { chiave: ['codice'] }, alias_categoria: { chiave: ['alias'] },
};
const IGNORA = new Set(['updated_at', 'steps_en_backup']);
const lit = (v, tipo) => {
  if (v === null || v === undefined) return 'NULL';
  const testo = x => "'" + String(x).replace(/'/g, "''") + "'";
  if (tipo === 'jsonb' || tipo === 'json') return testo(JSON.stringify(v)) + '::' + tipo;
  if (Array.isArray(v)) return v.length ? 'ARRAY[' + v.map(x => testo(x)).join(',') + ']::' + (tipo || 'text[]') : "'{}'::" + (tipo || 'text[]');
  if (typeof v === 'number' || typeof v === 'boolean') return String(v);
  return testo(typeof v === 'object' ? JSON.stringify(v) : v);
};
const tipoNuovo = valori => {
  const v = valori.find(x => x !== null && x !== undefined);
  if (v === undefined) return 'text';
  if (typeof v === 'boolean') return 'boolean';
  if (typeof v === 'number') return 'numeric';
  if (Array.isArray(v)) return 'text[]';
  return typeof v === 'object' ? 'jsonb' : 'text';
};
const norm = v => {
  if (v === undefined || v === null) return 'null';
  if (typeof v === 'number' || (typeof v === 'string' && /^-?\d+(\.\d+)?$/.test(v))) return String(Number(v));
  if (v instanceof Date) return v.toISOString().slice(0, 10);
  // Lo stesso istante puo' arrivare con fusi diversi.
  if (typeof v === 'string' && /^\d{4}-\d\d-\d\dT/.test(v)) return new Date(v).toISOString();
  if (Array.isArray(v)) return JSON.stringify(v.map(norm));
  if (typeof v === 'object') return JSON.stringify(Object.keys(v).sort().map(k => [k, norm(v[k])]));
  return String(v);
};

(async () => {
  const uscita = process.argv[2];
  if (!uscita) throw new Error('Uso: node strumenti/allineamento-supabase.js <cartella>');
  const foto = JSON.parse(fs.readFileSync(fotoFile, 'utf8')).tabelle;
  const client = new Client({ connectionString: process.env.DATABASE_URL });
  await client.connect();
  await client.query('BEGIN READ ONLY');
  const avanti = [], indietro = [], copia = {}, righe = ['# Allineamento Supabase con la fotografia del lancio', '', 'Niente e\' stato scritto.', ''];
  const segnalate = [];
  const alimentiLancio = new Set(foto.foods.righe.map(r => r.id));
  for (const [tabella, regola] of Object.entries(TABELLE)) {
    // Righe della fotografia che parlano di alimenti fuori dal lancio: non si toccano.
    const tutte = foto[tabella].righe;
    const attese = regola.ambito === 'food_id' ? tutte.filter(r => alimentiLancio.has(r.food_id)) : tutte;
    const { rows: colonne } = await client.query(`select a.attname n, format_type(a.atttypid,a.atttypmod) t from pg_attribute a
      where a.attrelid=$1::regclass and a.attnum>0 and not a.attisdropped order by a.attnum`, ['public.' + tabella]);
    const tipi = Object.fromEntries(colonne.map(c => [c.n, c.t]));
    const nuove = foto[tabella].colonne.filter(c => !(c in tipi));
    for (const c of nuove) {
      tipi[c] = tipoNuovo(attese.map(r => r[c]));
      avanti.push(`ALTER TABLE public.${tabella} ADD COLUMN IF NOT EXISTS "${c}" ${tipi[c]};`);
      indietro.push(`ALTER TABLE public.${tabella} DROP COLUMN IF EXISTS "${c}";`);
    }
    const ambito = regola.ambito === 'id' ? attese.map(r => r.id) : regola.ambito === 'dish_id' ? foto.dishes.righe.map(r => r.id)
      : regola.ambito === 'food_id' ? foto.foods.righe.map(r => r.id) : null;
    const { rows: reali } = ambito
      ? await client.query(`select to_jsonb(t) r from public.${tabella} t where "${regola.ambito}"::text = any($1::text[])`, [ambito.map(String)])
      : await client.query(`select to_jsonb(t) r from public.${tabella} t`);
    copia[tabella] = reali.map(x => x.r);
    const chiave = r => regola.chiave.map(k => String(r[k])).join('|');
    const dove = r => regola.chiave.map(k => `"${k}" = ${lit(r[k], tipi[k])}`).join(' AND ');
    const qui = new Map(copia[tabella].map(r => [chiave(r), r]));
    let inserite = 0, cambiate = 0, tolte = 0;
    const perColonna = {};
    for (const r of attese) {
      const vecchia = qui.get(chiave(r));
      const campi = foto[tabella].colonne.filter(c => !IGNORA.has(c) && c in r);
      if (!vecchia) {
        const pieni = campi.filter(c => r[c] !== null);
        avanti.push(`INSERT INTO public.${tabella} (${pieni.map(c => `"${c}"`)}) VALUES (${pieni.map(c => lit(r[c], tipi[c]))});`);
        indietro.unshift(`DELETE FROM public.${tabella} WHERE ${dove(r)};`);
        inserite++;
        continue;
      }
      qui.delete(chiave(r));
      const diversi = campi.filter(c => norm(r[c]) !== norm(vecchia[c]));
      if (!diversi.length) continue;
      for (const c of diversi) perColonna[c] = (perColonna[c] || 0) + 1;
      avanti.push(`UPDATE public.${tabella} SET ${diversi.map(c => `"${c}" = ${lit(r[c], tipi[c])}`)} WHERE ${dove(r)};`);
      const daRipristinare = diversi.filter(c => !nuove.includes(c));
      if (daRipristinare.length) indietro.unshift(`UPDATE public.${tabella} SET ${daRipristinare.map(c => `"${c}" = ${lit(vecchia[c], tipi[c])}`)} WHERE ${dove(r)};`);
      cambiate++;
    }
    if (ambito) {
      for (const r of qui.values()) {
        if (!regola.togli) { segnalate.push(`${tabella}: ${chiave(r)}`); continue; }
        avanti.push(`DELETE FROM public.${tabella} WHERE ${dove(r)};`);
        const pieni = Object.keys(r).filter(c => r[c] !== null);
        indietro.unshift(`INSERT INTO public.${tabella} (${pieni.map(c => `"${c}"`)}) VALUES (${pieni.map(c => lit(r[c], tipi[c]))});`);
        tolte++;
      }
    }
    righe.push(`## ${tabella}`, `- righe nella fotografia: ${attese.length}${tutte.length > attese.length ? ` (${tutte.length - attese.length} di alimenti fuori lancio ignorate)` : ''}`, `- colonne nuove: ${nuove.length}${nuove.length ? ' (' + nuove.join(', ') + ')' : ''}`,
      `- da inserire: ${inserite}; da aggiornare: ${cambiate}; da togliere: ${tolte}`,
      ...(cambiate ? ['- colonne aggiornate: ' + Object.entries(perColonna).sort((a, b) => b[1] - a[1]).map(([c, n]) => `${c} ${n}`).join(', ')] : []), '');
  }
  await client.query('ROLLBACK');
  await client.end();
  righe.push('## Presenti solo nel database (lasciate dove sono, da guardare)', ...(segnalate.length ? segnalate.map(x => '- ' + x) : ['- nessuna']));
  fs.mkdirSync(uscita, { recursive: true });
  const script = corpo => ['BEGIN;', ...corpo, 'COMMIT;', ''].join('\n');
  fs.writeFileSync(path.join(uscita, 'avanti.sql'), script(avanti));
  fs.writeFileSync(path.join(uscita, 'indietro.sql'), script(indietro));
  fs.writeFileSync(path.join(uscita, 'copia.json'), JSON.stringify(copia));
  fs.writeFileSync(path.join(uscita, 'resoconto.md'), righe.join('\n') + '\n');
  console.log(righe.join('\n').slice(0, 6000));
  console.log('istruzioni avanti:', avanti.length, 'indietro:', indietro.length);
})().catch(e => { console.error(e.message); process.exit(1); });
