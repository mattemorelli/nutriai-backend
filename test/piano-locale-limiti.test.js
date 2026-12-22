'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { avvia, pianoEsempio } = require('./fixtures/piano-locale.cjs');

test('piano gratis: un solo giorno, niente storico e niente rigenerazione', async t => {
  const { chiedi, nuovoPiano } = await avvia(t, { pro: false, risposte: [pianoEsempio()] });
  const id = nuovoPiano();
  const piano = await chiedi('/piano/' + id);
  assert.equal(piano.stato, 200);
  assert.deepEqual(piano.json.giorni.map(g => g.giorno), [2]);
  assert.equal(piano.json.giorni_bloccati, 1);
  assert.equal(piano.json.anteprima_bloccati[0].day, 3);
  const nuovo = await chiedi('/genera-piano', {});
  assert.equal(nuovo.stato, 403);
  assert.equal(nuovo.json.errore, 'serve_pro');
  nuovoPiano();
  assert.equal((await chiedi('/piano/' + id)).json.dettaglio, 'storico');
});

test('piano Pro: tutta la settimana e anche i piani precedenti', async t => {
  const { chiedi, nuovoPiano } = await avvia(t, { pro: true });
  const id = nuovoPiano();
  nuovoPiano();
  const piano = await chiedi('/piano/' + id);
  assert.equal(piano.json.giorni.length, 2);
  assert.ok(piano.json.giorni[0].pasti[0].plan_item_id);
});
