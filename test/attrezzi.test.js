'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { attrezziDaOnboarding, attrezziPerPython, salvaAttrezzi, leggiAttrezzi, PREDEFINITI } = require('../attrezzi');
const { profiloPerPython, raccogliDatiUtente } = require('../ombra-python');
const { datiUtenteDaProfiloBanco } = require('../strumenti/ombra-banco');

const ADESSO = new Date('2026-12-14T10:00:00Z');
const profili = (() => { const p = require('../banco/profili.json'); return Array.isArray(p) ? p : p.profili; })();
const P = id => profili.find(p => p.id === id);

test('onboarding: campo assente -> non si scrive nulla; lista valida -> piano cottura + scelti in ordine fisso', () => {
  assert.deepEqual(attrezziDaOnboarding(undefined), { assente: true });
  assert.deepEqual(attrezziDaOnboarding(['microonde', 'forno']).valore, ['piano cottura', 'forno', 'microonde']);
  assert.deepEqual(attrezziDaOnboarding([]).valore, ['piano cottura']);
  assert.deepEqual(attrezziDaOnboarding(['forno', 'forno']).valore, ['piano cottura', 'forno']);
});

test('onboarding: codici sconosciuti scartati, forma sbagliata respinta', () => {
  assert.deepEqual(attrezziDaOnboarding(['forno', 'teletrasporto']).valore, ['piano cottura', 'forno']);
  for (const x of ['forno', null, {}, [1], ['forno', null], new Array(31).fill('forno')]) {
    assert.equal(attrezziDaOnboarding(x).errore, 'attrezzi_non_validi', JSON.stringify(x));
  }
});

test('python: senza valore (colonna assente, nulla, storta) il default di oggi', () => {
  for (const x of [undefined, null, 'forno', [1]]) assert.deepEqual(attrezziPerPython(x), PREDEFINITI);
  assert.deepEqual(attrezziPerPython(['piano cottura']), ['piano cottura']);
  assert.deepEqual(attrezziPerPython(['piano cottura', 'forno', 'piastra']), ['piano cottura', 'forno', 'piastra']);
});

test('scrittura: ok, errore del database e eccezione non lanciano mai', async () => {
  const chiamate = [];
  const client = esito => ({ from: t => ({ update: v => ({ eq: async (c, id) => { chiamate.push([t, v, c, id]); if (esito instanceof Error) throw esito; return esito; } }) }) });
  assert.deepEqual(await salvaAttrezzi(client({ error: null }), 'u1', ['piano cottura']), { salvato: true });
  assert.deepEqual(chiamate[0], ['users', { attrezzi: ['piano cottura'] }, 'id', 'u1']);
  const colonnaAssente = await salvaAttrezzi(client({ error: { message: 'column "attrezzi" does not exist' } }), 'u1', []);
  assert.equal(colonnaAssente.salvato, false);
  assert.equal((await salvaAttrezzi(client(new Error('rete')), 'u1', [])).salvato, false);
});

test('lettura: colonna assente o errore -> undefined, senza lanciare', async () => {
  const client = r => ({ from: () => ({ select: () => ({ eq: () => ({ maybeSingle: async () => { if (r instanceof Error) throw r; return r; } }) }) }) });
  assert.equal(await leggiAttrezzi(client({ data: null, error: { message: 'column users.attrezzi does not exist' } }), 'u'), undefined);
  assert.equal(await leggiAttrezzi(client(new Error('x')), 'u'), undefined);
  assert.deepEqual(await leggiAttrezzi(client({ data: { attrezzi: ['piano cottura'] }, error: null }), 'u'), ['piano cottura']);
});

test('raccogliDatiUtente: se la colonna attrezzi non esiste, il resto si legge e il profilo ha il default', async () => {
  const tabelle = {
    users: { sex: 'M', birth_year: 1993, height_cm: 179, cook_days: [1, 2, 3, 4, 5, 6, 7], lunch_away: false, pasti_casa: null, evening_minutes: 15, household_size: 1, diet: 'onnivoro' },
    body_measurements: { weight_kg: 76 }, training_sessions: [], user_constraints: [], energy_targets: { kcal: 2400 },
  };
  const client = { from: t => ({ select: cols => {
    const q = { eq: () => q, order: () => q, limit: () => q,
      maybeSingle: async () => (t === 'users' && cols === 'attrezzi' ? { data: null, error: { message: 'column does not exist' } } : { data: tabelle[t], error: null }),
      then: (ok, ko) => Promise.resolve({ data: tabelle[t], error: null }).then(ok, ko) };
    return q;
  } }) };
  const dati = await raccogliDatiUtente(client, 'u');
  assert.equal(dati.attrezzi, undefined);
  const { profilo, motivi } = profiloPerPython({ ...dati, adesso: ADESSO });
  assert.deepEqual(motivi, []);
  assert.deepEqual(profilo.attrezzi, ['piano cottura', 'forno']);
});

test('P24 «senza forno»: gli attrezzi del database arrivano a Python senza il forno; P01 resta con il forno', () => {
  const p24 = profiloPerPython({ ...datiUtenteDaProfiloBanco(P('P24'), ADESSO), adesso: ADESSO });
  assert.deepEqual(p24.motivi, []);
  assert.deepEqual(p24.profilo.attrezzi, ['piano cottura']);
  const p01 = profiloPerPython({ ...datiUtenteDaProfiloBanco(P('P01'), ADESSO), adesso: ADESSO });
  assert.deepEqual(p01.profilo.attrezzi, ['piano cottura', 'forno']);
});

test('server.js: /onboarding valida gli attrezzi prima di scrivere e li salva dopo il salvataggio atomico', () => {
  const s = fs.readFileSync(path.join(__dirname, '..', 'server.js'), 'utf8');
  const i = s.indexOf("app.post('/onboarding'");
  const corpo = s.slice(i, s.indexOf("app.", i + 10));
  const valida = corpo.indexOf('attrezziDaOnboarding(b.attrezzi)');
  const rpc = corpo.indexOf('salvaDatiOnboarding(');
  const scrive = corpo.indexOf('salvaAttrezzi(supabase');
  assert.ok(valida > 0 && valida < rpc && rpc < scrive, 'ordine: validazione, salvataggio atomico, attrezzi');
});

test('migrazione: colonna con default piano cottura+forno, vincolo sui codici, non applicata da nessun codice', () => {
  const sql = fs.readFileSync(path.join(__dirname, '..', 'supabase', 'migrations', '20261214120000_utenti_attrezzi.sql'), 'utf8');
  assert.match(sql, /ADD COLUMN IF NOT EXISTS attrezzi text\[\] NOT NULL DEFAULT ARRAY\['piano cottura','forno'\]/);
  assert.match(sql, /<@ ARRAY\[/);
});
