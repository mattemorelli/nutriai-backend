'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { avvia, pianoEsempio } = require('./fixtures/piano-locale.cjs');

const prepara = r => ({ esito: 'piano_preparato', piano: structuredClone(r.piano), sessione_sostituzioni: 's' });
const lattuga = json => json.reparti.flatMap(r => r.voci).find(v => v.food_id === 'lattuga')?.grammi;

test('/salta: il piatto esce dalla spesa e rientra annullando', async t => {
  const { chiedi, nuovoPiano, item } = await avvia(t, { risposte: [prepara] });
  nuovoPiano(pianoEsempio());
  const contorno = item('mar-contorno');
  const prima = lattuga((await chiedi('/spesa')).json);
  assert.deepEqual((await chiedi('/salta', { item_id: contorno })).json, { ok: true, item_id: contorno, stato: 'saltato' });
  assert.equal(lattuga((await chiedi('/spesa')).json), Math.round(prima / 2));
  assert.equal((await chiedi('/sostituisci', { item_id: contorno })).json.errore, 'piatto_saltato');
  assert.equal((await chiedi('/salta', { item_id: contorno, annulla: true })).json.stato, 'previsto');
  assert.equal(lattuga((await chiedi('/spesa')).json), prima);
});

test('/salta: avanzi collegati e piatto tenuto non si saltano', async t => {
  const { chiedi, nuovoPiano, item } = await avvia(t);
  const piano = pianoEsempio();
  piano.giorni[1].pasti[0].piatti[0].avanzo = true;
  piano.giorni[0].pasti[1].piatti[0].bloccato = true;
  nuovoPiano(piano);
  assert.equal((await chiedi('/salta', { item_id: item('mar-primo') })).json.errore, 'avanzi_collegati');
  assert.equal((await chiedi('/salta', { item_id: item('mar-cena') })).json.errore, 'piatto_bloccato');
});
