'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { creaArchivioLocale } = require('../archivio-generatore-locale');

const piano = { esito: 'piano', giorni: [{ giorno: 1, pasti: [{ id: 'pranzo', piatti: [{ dish_id: 'a', plan_item_id: 'p1' }] }] }] };

test('il piano ha una versione: la seconda scrittura sulla stessa versione non passa', () => {
  const db = creaArchivioLocale(':memory:');
  const id = db.salvaPiano('u', piano, { kcal: 2000 });
  assert.deepEqual(db.statoPiano('u', id), { piano, contesto: { kcal: 2000 }, versione: 1 });
  assert.equal(db.statoPiano('altro', id), null);
  assert.equal(db.pianoDellaPortata('u', 'p1'), id);
  assert.equal(db.pianoDellaPortata('altro', 'p1'), null);
  assert.equal(db.aggiornaPiano('u', id, 1, { ...piano, nota: 1 }), true);
  assert.equal(db.aggiornaPiano('u', id, 1, { ...piano, nota: 2 }), false);
  assert.equal(db.statoPiano('u', id).piano.nota, 1);
  assert.equal(db.statoPiano('u', id).versione, 2);
});
