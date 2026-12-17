'use strict';
// Attrezzi di cucina nel confronto in ombra: users.attrezzi letto cosi' com'e' nel database
// (NULL = non ha risposto, [] = solo fornelli e pentole, codici dell'app), mai scritto qui.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { attrezziPerPython, PREDEFINITI, CODICI_APP } = require('../attrezzi');
const { profiloPerPython, raccogliDatiUtente, creaOmbra } = require('../ombra-python');
const { datiUtenteDaProfiloBanco } = require('../strumenti/ombra-banco');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const ADESSO = new Date('2026-12-14T10:00:00Z');
const profili = (() => { const p = require('../banco/profili.json'); return Array.isArray(p) ? p : p.profili; })();
const P = id => profili.find(p => p.id === id);
const conAttrezzi = (id, attrezzi) => { const d = datiUtenteDaProfiloBanco(P(id), ADESSO); return { ...d, utente: { ...d.utente, attrezzi }, adesso: ADESSO }; };

test('attrezzi mancanti (NULL o campo assente): stesso comportamento di prima, piano cottura e forno', () => {
  for (const x of [null, undefined]) assert.deepEqual(attrezziPerPython(x), { attrezzi: PREDEFINITI });
  assert.deepEqual(PREDEFINITI, ['piano cottura', 'forno']);
  const { profilo, motivi } = profiloPerPython(conAttrezzi('P01', null));
  assert.deepEqual(motivi, []);
  assert.deepEqual(profilo.attrezzi, ['piano cottura', 'forno']);
});

test('attrezzi letti correttamente: il piano cottura lo aggiunge il confronto, i codici dell\'app passano tutti, in ordine fisso', () => {
  assert.deepEqual(attrezziPerPython([]).attrezzi, ['piano cottura']);
  assert.deepEqual(attrezziPerPython(['microonde', 'forno']).attrezzi, ['piano cottura', 'forno', 'microonde']);
  const tutti = attrezziPerPython([...CODICI_APP].reverse()).attrezzi; // nessun attrezzo si perde
  assert.deepEqual(tutti, ['piano cottura', ...CODICI_APP]);
  assert.deepEqual(profiloPerPython(conAttrezzi('P01', ['frullatore', 'piastra'])).profilo.attrezzi, ['piano cottura', 'frullatore', 'piastra']);
});

test('attrezzo non riconosciuto: nessuna ipotesi, il confronto si salta con il motivo e il motivo finisce nel file', async () => {
  assert.equal(attrezziPerPython(['forno', 'banana']).motivo, 'attrezzo non riconosciuto: banana');
  assert.equal(attrezziPerPython('forno').motivo, 'attrezzi non leggibili');
  assert.equal(attrezziPerPython([1]).motivo, 'attrezzi non leggibili');
  assert.equal(attrezziPerPython(['Forno']).motivo, 'attrezzo non riconosciuto: Forno'); // niente maiuscole indovinate
  assert.equal(attrezziPerPython(['piano cottura']).motivo, 'attrezzo non riconosciuto: piano cottura'); // nel database non c'e' mai: lo aggiunge il confronto
  const r = profiloPerPython(conAttrezzi('P01', ['forno', 'banana']));
  assert.equal(r.profilo, undefined);
  assert.ok(r.motivi.includes('attrezzo non riconosciuto: banana'));
  const cartella = fs.mkdtempSync(path.join(os.tmpdir(), 'ombra-attr-'));
  let chiamate = 0;
  const ombra = creaOmbra({ servizio: () => ({ richiedi: async () => { chiamate++; return {}; } }), leggiDati: async () => conAttrezzi('P01', ['banana']),
    fotografia: '/x/f.json', fotografia_sha256: 'abc', cartella, adesso: () => ADESSO });
  await ombra.pianifica({ userId: 'u', vecchio: { plan_id: 'p', seed: 101, gradino: '0', concessioni: [], dish_ids: ['a'] }, seme: 101, sorgente: 'prova' });
  const riga = JSON.parse(fs.readFileSync(path.join(cartella, 'confronti.jsonl'), 'utf8').trim());
  assert.equal(chiamate, 0);
  assert.deepEqual(riga.saltato, ['attrezzo non riconosciuto: banana']);
});

test('profilo senza forno (P24): a Python arriva solo il piano cottura; P01 resta con il forno; il file registra cosa e\' stato passato', async () => {
  assert.deepEqual(profiloPerPython(conAttrezzi('P24', [])).profilo.attrezzi, ['piano cottura']);
  assert.deepEqual(profiloPerPython({ ...datiUtenteDaProfiloBanco(P('P24'), ADESSO), adesso: ADESSO }).profilo.attrezzi, ['piano cottura']); // il banco: P24 -> database -> Python
  assert.deepEqual(profiloPerPython({ ...datiUtenteDaProfiloBanco(P('P01'), ADESSO), adesso: ADESSO }).profilo.attrezzi, ['piano cottura', 'forno']);
  const cartella = fs.mkdtempSync(path.join(os.tmpdir(), 'ombra-attr-'));
  const richieste = [];
  const ombra = creaOmbra({ servizio: () => ({ richiedi: async r => { richieste.push(r); return { esito: 'piano', giorni: [] }; } }),
    leggiDati: async () => datiUtenteDaProfiloBanco(P('P24'), ADESSO), fotografia: '/x/f.json', fotografia_sha256: 'abc', cartella, adesso: () => ADESSO });
  await ombra.pianifica({ userId: 'u', vecchio: { plan_id: 'p', seed: 101, gradino: '0', concessioni: [], dish_ids: ['a'] }, seme: 101, sorgente: 'prova' });
  assert.ok(!richieste[0].profilo.attrezzi.includes('forno'));
  assert.deepEqual(JSON.parse(fs.readFileSync(path.join(cartella, 'confronti.jsonl'), 'utf8').trim()).attrezzi, ['piano cottura']);
});

test('lettura: il campo attrezzi si chiede nella stessa lettura di users, solo select, nessuna scrittura', async () => {
  const chiamate = [];
  const tabelle = {
    users: { sex: 'M', birth_year: 1993, height_cm: 179, cook_days: [1, 2, 3, 4, 5, 6, 7], lunch_away: false, pasti_casa: null, evening_minutes: 15, household_size: 1, diet: 'onnivoro', attrezzi: ['forno'] },
    body_measurements: { weight_kg: 76 }, training_sessions: [], user_constraints: [], energy_targets: { kcal: 2400 },
  };
  const client = { from: t => { chiamate.push(['from', t]); return { select: cols => { chiamate.push(['select', t, cols]);
    const q = { eq: () => q, order: () => q, limit: () => q, range: () => q, maybeSingle: async () => ({ data: tabelle[t], error: null }),
      then: (ok, ko) => Promise.resolve({ data: tabelle[t], error: null }).then(ok, ko) };
    return q; }, insert: () => { throw new Error('scrittura'); }, update: () => { throw new Error('scrittura'); }, upsert: () => { throw new Error('scrittura'); }, delete: () => { throw new Error('scrittura'); } }; } };
  const dati = await raccogliDatiUtente(client, 'u');
  assert.deepEqual(dati.utente.attrezzi, ['forno']);
  const selectUsers = chiamate.find(c => c[0] === 'select' && c[1] === 'users')[2];
  assert.match(selectUsers, /\battrezzi\b/);
  assert.deepEqual(profiloPerPython({ ...dati, adesso: ADESSO }).profilo.attrezzi, ['piano cottura', 'forno']);
});
