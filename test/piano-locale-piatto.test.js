'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { avvia, pianoEsempio } = require('./fixtures/piano-locale.cjs');

test('/piatto: ingredienti del piano locale, al grammo, solo al proprietario e nel giorno aperto', async t => {
  const { chiedi, nuovoPiano, item } = await avvia(t, { pro: false });
  nuovoPiano(pianoEsempio());
  const r = await chiedi('/piatto/' + item('mar-contorno'));
  assert.equal(r.stato, 200);
  assert.deepEqual(r.json.ingredienti, [
    { food_id: 'lattuga', nome: 'lattuga', grammi: 100, quantita: '100 g' },
    { food_id: 'olio', nome: 'Olive oil', grammi: 5, quantita: '5 g' },
  ]);
  const chiuso = await chiedi('/piatto/' + item('mer-primo'));
  assert.equal(chiuso.stato, 403);
  assert.equal(chiuso.json.dettaglio, 'giorno_bloccato');
  assert.notEqual((await chiedi('/piatto/' + item('mar-contorno'), null, 'altro')).stato, 200);
});
