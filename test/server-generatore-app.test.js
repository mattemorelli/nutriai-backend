'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { runInNewContext } = require('node:vm');
const { createRequire } = require('node:module');

const file = require.resolve('../server');
const requireServer = createRequire(file);

function server(attivo, ambiente = {}) {
  const traccia = [];
  const rotte = new Map();
  const middleware = [];
  const piano = { esito: 'piano', avvisi: [{ codice: 'A' }], concessioni: [{ regola: 'B' }] };
  const supabase = { from(tabella) {
    traccia.push(tabella);
    return { select: () => ({ eq: () => ({ maybeSingle: async () => ({ data: { is_pro: true } }) }) }) };
  } };
  const app = {
    get: (path, ...f) => rotte.set('GET ' + path, f.at(-1)),
    post: (path, ...f) => rotte.set('POST ' + path, f.at(-1)),
    delete: () => {}, use: f => middleware.push(f),
    listen: (...args) => traccia.push(['listen', ...args.filter(a => typeof a !== 'function')]),
  };
  const express = Object.assign(() => app, { json: () => {} });
  const generatore = require('../generatore-app');
  const moduli = {
    express, cors: () => {}, './auth-middleware': require('../auth-middleware'), dotenv: { config: () => {} },
    '@supabase/supabase-js': { createClient: (...args) => { traccia.push(['client', args[2]]); return supabase; } },
    './generatore-app': { ...generatore, acceso: () => attivo, creaGeneratoreApp: () => attivo ? {
      genera: async (id, body, dati) => {
        traccia.push(dati ? ['onboarding', id, body, dati] : ['python', id, body]);
        return piano;
      },
      calibra: async () => ({ esito: 'calibrazione' }),
      verificaProfilo: async () => ({ esito: 'profilo_valido' }),
    } : null },
    './rotte-piano-locale': { montaRotteLocali: () => {}, soloGiornoGratis: v => v },
    './ombra-python': { SPENTA: { pianifica: () => {} }, creaOmbraDaAmbiente: () => ({ pianifica: () => {} }) },
    './generazione-coda': { generaESalvaSeparato: async () => { traccia.push('legacy'); return { plan_id: 'p' }; } },
    './validazione-scelte': { validaScelte: () => ({}) },
    './validazione-profilo': require('../validazione-profilo'),
    './validazione-fabbisogno': require('../validazione-fabbisogno'),
    './fabbisogno': { preparaTarget: async () => ({ kcal: 2200, tdee_predetto: 2200 }) },
  };
  runInNewContext(readFileSync(file, 'utf8'), {
    require: nome => moduli[nome] ?? (nome.startsWith('node:') || nome === 'crypto' ? requireServer(nome) : {}),
    __filename: file, console: { log() {}, warn() {}, error() {} },
    process: { env: { SUPABASE_KEY: 'finta', QUADRIO_GENERATORE_PYTHON: attivo ? '1' : '0', ...ambiente } },
  });
  return { traccia, rotte, piano, middleware };
}

async function richiesta(handler, body) {
  let status = 200;
  let json;
  const res = {
    status(s) { status = s; return this; },
    json(valore) { json = valore; },
  };
  await handler({ utente: { id: 'u' }, body }, res);
  return { status, json };
}

test('interruttore acceso collega la rotta effettiva, blocca le scritture e ascolta su loopback', async () => {
  const { traccia, rotte, piano, middleware } = server(true);
  assert.equal(traccia[1][2], '127.0.0.1');
  assert.equal(typeof traccia[0][1].global.fetch, 'function');
  const body = { sostenibili: true };
  const r = await richiesta(rotte.get('POST /genera-piano'), body);
  assert.equal(r.status, 200);
  assert.deepEqual(r.json, piano);
  assert.deepEqual(traccia.find(x => x[0] === 'python'), ['python', 'u', body]);
  assert.equal((await richiesta(rotte.get('POST /calibra'), {})).json.esito, 'calibrazione');
  assert.ok(!traccia.includes('legacy'));
  const blocco = await richiesta((req, res) => middleware[1](
    { ...req, method: 'POST', path: '/vincoli/interpreta' }, res,
    () => assert.fail('L’anteprima legacy scrive su Supabase'),
  ));
  assert.equal(blocco.status, 405);
});

test('la rete locale si apre solo con la richiesta esplicita, per provare sul telefono', () => {
  const indirizzo = (attivo, valore) => server(attivo, { QUADRIO_GENERATORE_RETE_LOCALE: valore })
    .traccia.find(x => x[0] === 'listen')[2];
  assert.equal(indirizzo(true, '1'), '0.0.0.0');
  for (const valore of [undefined, '', '0', 'true']) assert.equal(indirizzo(true, valore), '127.0.0.1');
  assert.equal(indirizzo(false, '1'), undefined);
});

test('interruttore spento mantiene risposta e chiamata legacy', async () => {
  const { traccia, rotte } = server(false);
  assert.equal(traccia[0][1], undefined);
  const r = await richiesta(rotte.get('POST /genera-piano'), {});
  assert.equal(r.status, 200);
  assert.equal(r.json.ok, true);
  assert.equal(r.json.plan_id, 'p');
  assert.ok(traccia.includes('legacy'));
});

test('onboarding locale usa le risposte appena ricevute e salta le scritture', async () => {
  const { traccia, rotte } = server(true);
  const dati = {
    sex: 'F', birth_year: 1990, height_cm: 170, weight_kg: 70, goal: 'mantenimento',
    occupation_level: 'sedentario', cuisines: ['europea'], pasti_scelti: 'solo_pranzo',
    testo_other: 'no funghi', attivita_ore_giorno: 0.5,
  };
  const r = await richiesta(rotte.get('POST /onboarding'), dati);
  assert.equal(r.status, 200);
  assert.equal(r.json.esito, 'piano');
  assert.equal(traccia[2][0], 'onboarding');
  assert.equal(traccia[2][2].testo_other, 'no funghi');
  assert.equal(traccia[2][2].attivita_ore_giorno, 0.5);
  assert.equal(traccia[2][3].peso_kg, 70);
  assert.equal(traccia[2][3].target.kcal, 2200);
  assert.equal(traccia.length, 3);
});
