'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { once } = require('node:events');
const { avviaBackendLocale } = require('./fixtures/backend-locale.cjs');
const { creaArchivioLocale } = require('../archivio-generatore-locale');

test('i lettori esistenti aprono il piano Python locale anche con campi opzionali assenti', async t => {
  const archivio = creaArchivioLocale(':memory:');
  const esiti = [
    { esito: 'piano', piano: { esito: 'piano', inizio_settimana: '2026-12-21', giorni: [
      { giorno: 1, pasti: [{ id: 'colazione', piatti: [
        { dish_id: 'colazione_composta:esempio', nome: 'Colazione composta', ingredienti: [{ food_id: 'mela', grammi: 120 }] },
      ] }] },
      { giorno: 2 },
    ] } },
    { esito: 'nessun_piano', motivo: { codice: 'ricerca_non_conclusa' } },
    { esito: 'errore_input', motivo: { codice: 'INPUT_FUORI_LIMITE', frase: 'Correggi il peso', frase_en: 'Correct your weight' } },
  ];
  const { server, richiesteDb } = avviaBackendLocale({
    archivio, servizio: { richiedi: async () => esiti.shift() },
    leggi: (url, auth) => {
      if (url.pathname === '/auth/v1/user') return { id: auth.slice(7) };
      if (url.pathname === '/rest/v1/users') return [{ is_pro: true, sex: 'F', birth_year: 1990, height_cm: 170, diet: 'onnivoro', goal: 'mantenimento' }];
      if (url.pathname === '/rest/v1/body_measurements') return [{ weight_kg: 70 }];
      if (url.pathname === '/rest/v1/energy_targets') return [{ kcal: 2000 }];
      if (url.pathname === '/rest/v1/plans') return [{ id: 'legacy' }];
      return [];
    },
  });
  await once(server, 'listening');
  t.after(() => new Promise(resolve => server.close(resolve)));

  async function chiedi(percorso, metodo = 'GET', utente = 'proprietario') {
    const res = await fetch('http://127.0.0.1:' + server.address().port + percorso, {
      method: metodo, headers: { authorization: 'Bearer ' + utente, 'content-type': 'application/json' },
      body: metodo === 'POST' ? JSON.stringify({ operazione: 'cambia_pasto' }) : undefined,
    });
    return { stato: res.status, json: await res.json() };
  }

  assert.equal((await chiedi('/piano-corrente')).json.plan_id, 'legacy');
  const creato = await chiedi('/genera-piano', 'POST');
  assert.equal(creato.stato, 200);
  const corrente = await chiedi('/piano-corrente');
  assert.equal(corrente.stato, 200);
  assert.equal(corrente.json.plan_id, 'locale:' + creato.json.id_locale);
  const percorso = '/piano/' + corrente.json.plan_id;
  const piano = await chiedi(percorso);
  assert.equal(piano.stato, 200);
  assert.equal(piano.json.week_start, '2026-12-21');
  assert.deepEqual(piano.json.dati, piano.json.giorni);
  assert.deepEqual(piano.json.giorni[1], { giorno: 2, pasti: [] });
  assert.equal(piano.json.giorni[0].pasti[0].piatto, 'Colazione composta');
  assert.deepEqual(piano.json.giorni[0].pasti[0].ingredienti, [{ food_id: 'mela', grammi: 120 }]);
  assert.deepEqual(piano.json.giorni[0].pasti[0].passaggi, []);
  assert.equal((await chiedi(percorso, 'GET', 'altro')).stato, 404);
  assert.deepEqual((await chiedi('/piano-locale/' + creato.json.id_locale)).json, creato.json);

  const mancato = await chiedi('/genera-piano', 'POST');
  assert.equal(mancato.stato, 503);
  assert.equal(mancato.json.motivo.codice, 'ricerca_non_conclusa');
  assert.ok(mancato.json.motivo.frase && mancato.json.motivo.frase_en);
  const errore = await chiedi('/genera-piano', 'POST');
  assert.equal(errore.stato, 400);
  assert.equal(errore.json.motivo.codice, 'INPUT_FUORI_LIMITE');
  assert.equal(errore.json.motivo.frase, 'Correggi il peso');
  assert.equal(errore.json.motivo.frase_en, 'Correct your weight');
  assert.equal((await chiedi('/piano-corrente')).json.plan_id, corrente.json.plan_id);
  assert.equal(richiesteDb.filter(r => r.percorso === '/rest/v1/plans').length, 1);
});
