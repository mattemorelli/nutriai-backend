'use strict';
// Costruisce banco/catalogo/2026-12-06-allergeni.json = 2I + SOLE correzioni allergeni del 2026-12-06.
// Overlay offline sul modello di costruisci-2G-revisione-sale.py: base immutabile (sha256 verificato
// prima e dopo), file di destinazione mai sovrascritto, classificazione affiancata col nuovo sha.
// Unico accesso al DB: lettura dei flag contiene_* dei piatti (connessione di sola lettura).
//  - categorie_alimenti: -carta_riso_it:glutine -spaghetti_riso_it:glutine -cioccolato_fondente_it:lattosio
//                        +miso_it:glutine +curry_it:glutine +salsa_pesce_it:glutine
//  - dishes: i tre flag contiene_* presi dal DB, SOLO dove differiscono dalla base.
// Uso: node generatore-py/strumenti/costruisci-2J-allergeni.cjs
require('dotenv').config({ quiet: true });
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const { Client } = require('pg');
const { caricaClassificazione } = require('./carica-classificazione.cjs');
const root = path.resolve(__dirname, '../..');
const sha = b => crypto.createHash('sha256').update(b).digest('hex');
const BASE = 'banco/catalogo/2026-12-03-2I.json', SHA_BASE = 'a8883c9d3311fffe0df5df59110dd50b850a4602becbed63bfa9c98ac345427a';
const H2 = 'banco/catalogo/2026-11-06-2H.json', SHA_2H = '03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6';
const DEST = 'banco/catalogo/2026-12-06-allergeni.json';
const TOGLI = [['carta_riso_it', 'glutine'], ['spaghetti_riso_it', 'glutine'], ['cioccolato_fondente_it', 'lattosio']];
const AGGIUNGI = [['miso_it', 'glutine'], ['curry_it', 'glutine'], ['salsa_pesce_it', 'glutine']];
const FLAG = ['contiene_glutine', 'contiene_lattosio', 'contiene_frutta_secca'];
const leggi = p => fs.readFileSync(path.join(root, p));
(async () => {
  if (fs.existsSync(path.join(root, DEST))) throw new Error('Destinazione gia presente, non sovrascrivo: ' + DEST);
  const raw = leggi(BASE);
  if (sha(raw) !== SHA_BASE) throw new Error('sha256 della base 2I non corrisponde');
  if (sha(leggi(H2)) !== SHA_2H) throw new Error('sha256 di 2H non corrisponde');
  const out = JSON.parse(raw);
  const righe = out.tabelle.categorie_alimenti.righe;
  const modifiche = { categorie_tolte: [], categorie_aggiunte: [], flag_piatti: [] };
  for (const [f, c] of TOGLI) {
    const i = righe.findIndex(r => r.food_id === f && r.categoria === c);
    if (i < 0) throw new Error('Riga da togliere assente: ' + f + ':' + c);
    righe.splice(i, 1); modifiche.categorie_tolte.push(f + ':' + c);
  }
  for (const [f, c] of AGGIUNGI) {
    if (righe.some(r => r.food_id === f && r.categoria === c)) throw new Error('Riga gia presente: ' + f + ':' + c);
    let pos = -1;
    righe.forEach((r, i) => { if (r.food_id === f && r.categoria < c) pos = i; });
    if (pos < 0) pos = righe.findIndex(r => r.food_id === f) - 1;
    if (pos < -1 || !righe.some(r => r.food_id === f)) pos = righe.length - 1;
    righe.splice(pos + 1, 0, { food_id: f, categoria: c }); modifiche.categorie_aggiunte.push(f + ':' + c);
  }
  const t = out.tabelle.categorie_alimenti; t.conteggio = righe.length; t.chiavi_distinte = new Set(righe.map(r => r.food_id + '|' + r.categoria)).size;
  if (t.conteggio !== 583 || t.chiavi_distinte !== 583) throw new Error('Conteggio categorie inatteso');
  const c = new Client({ connectionString: process.env.DATABASE_URL, options: '-c default_transaction_read_only=on' });
  await c.connect();
  let db;
  try { db = (await c.query('select id, contiene_glutine, contiene_lattosio, contiene_frutta_secca from dishes order by id')).rows; } finally { await c.end(); }
  const mappa = new Map(db.map(r => [r.id, r]));
  for (const p of out.tabelle.dishes.righe) {
    const r = mappa.get(p.id); if (!r) continue; // i 28 piatti solo-catalogo restano com'erano
    const cambi = {};
    for (const k of FLAG) if (p[k] !== r[k]) { cambi[k] = { prima: p[k], dopo: r[k] }; p[k] = r[k]; }
    if (Object.keys(cambi).length) modifiche.flag_piatti.push({ id: p.id, nome: p.name, cambi });
  }
  out.etichetta = 'allergeni';
  out.origine_offline = { ...out.origine_offline, base: BASE, sha256: SHA_BASE, database_modificato: false,
    decisione: 'Overlay offline su 2I: SOLE correzioni allergeni del 2026-12-06 (6 righe di categorie_alimenti + flag contiene_* dei piatti dal DB).',
    correzioni_allergeni: modifiche };
  const dest = path.join(root, DEST);
  fs.writeFileSync(dest, JSON.stringify(out, null, 2) + '\n', { flag: 'wx' });
  const h = sha(fs.readFileSync(dest));
  const cl = caricaClassificazione(path.join(root, BASE), SHA_BASE);
  cl.fotografia_sha256 = h;
  const fcl = path.join(root, 'generatore-py/dati/classificazione-' + h + '.json');
  fs.writeFileSync(fcl, JSON.stringify(cl, null, 2) + '\n', { flag: 'wx' });
  if (sha(leggi(BASE)) !== SHA_BASE || sha(leggi(H2)) !== SHA_2H) throw new Error('Base o 2H modificate!');
  console.log(JSON.stringify({ fotografia: DEST, fotografia_sha256: h, classificazione: path.relative(root, fcl), tolte: modifiche.categorie_tolte.length, aggiunte: modifiche.categorie_aggiunte.length, piatti_con_flag_cambiati: modifiche.flag_piatti.length }));
})().catch(e => { console.error('ERRORE:', e.message); process.exit(1); });
