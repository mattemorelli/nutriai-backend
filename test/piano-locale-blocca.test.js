'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { avvia, pianoEsempio } = require('./fixtures/piano-locale.cjs');

const piatti = async (chiedi, id) => (await chiedi('/piano/' + id)).json.giorni.flatMap(g => g.pasti);

test('/blocca: un piatto o un giorno, e rigenerando restano dove sono', async t => {
  const risposte = [r => {
    const piano = pianoEsempio();
    for (const g of piano.giorni) for (const m of g.pasti) for (const d of m.piatti) delete d.plan_item_id;
    assert.deepEqual(r.bloccati.map(b => [b.giorno, b.pasto, b.posizione, b.piatto.dish_id]), [[2, 'pranzo', 0, 'pasta']]);
    assert.equal(r.bloccati[0].piatto.plan_item_id, undefined);
    return piano;
  }];
  const { chiedi, nuovoPiano, item } = await avvia(t, { risposte });
  const id = nuovoPiano(pianoEsempio());
  const primo = item('mar-primo');
  assert.deepEqual((await chiedi('/blocca', { plan_item_id: primo, bloccato: true })).json, { ok: true });
  assert.equal((await piatti(chiedi, id)).find(p => p.plan_item_id === primo).bloccato, true);
  assert.equal((await chiedi('/sostituisci', { item_id: primo })).json.errore, 'piatto_bloccato');
  const nuovo = await chiedi('/genera-piano', {});
  assert.equal(nuovo.stato, 200);
  const dopo = await piatti(chiedi, 'locale:' + nuovo.json.id_locale);
  assert.equal(dopo.find(p => p.plan_item_id === primo).bloccato, true);
  assert.equal(dopo.filter(p => p.bloccato).length, 1);
  assert.equal((await chiedi('/blocca', { day_of_week: 3, bloccato: true })).stato, 200);
  assert.equal((await piatti(chiedi, 'locale:' + nuovo.json.id_locale)).filter(p => p.bloccato).length, 4);
  assert.equal((await chiedi('/blocca', { day_of_week: 9, bloccato: true })).stato, 400);
});

test('/blocca: serve Pro', async t => {
  const { chiedi, nuovoPiano, item } = await avvia(t, { pro: false });
  nuovoPiano(pianoEsempio());
  const r = await chiedi('/blocca', { plan_item_id: item('mar-primo'), bloccato: true });
  assert.equal(r.stato, 403);
  assert.equal(r.json.dettaglio, 'piatto_tenuto');
});
