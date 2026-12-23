'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { avvia, pianoEsempio } = require('./fixtures/piano-locale.cjs');

const grammi = json => Object.fromEntries(json.reparti.flatMap(r => r.voci).map(v => [v.food_id, v.grammi]));

test('/spesa: la lista del piano locale torna al grammo, per tutta la famiglia', async t => {
  const { chiedi, nuovoPiano } = await avvia(t, { pro: true, persone: 3 });
  const id = nuovoPiano(pianoEsempio());
  for (const percorso of ['/spesa', '/spesa?plan_id=' + id]) {
    const r = await chiedi(percorso);
    assert.equal(r.stato, 200);
    assert.equal(r.json.plan_id, id);
    assert.equal(r.json.week_start, '2026-12-21');
    // due giorni uguali, tre persone: somma esatta, arrotondata una volta sola.
    assert.deepEqual(grammi(r.json), {
      pasta_secca: 480, olio: Math.round((10.4 + 5.2) * 6), lattuga: Math.round(100.3 * 6), uovo: 660,
    });
    assert.equal(r.json.totale.scambio, null);
  }
});

test('/spesa: il piano gratis vede solo il giorno aperto e mai un piano vecchio', async t => {
  const { chiedi, nuovoPiano } = await avvia(t, { pro: false });
  const vecchio = nuovoPiano(pianoEsempio());
  nuovoPiano(pianoEsempio());
  const r = await chiedi('/spesa');
  assert.equal(grammi(r.json).pasta_secca, 80);
  assert.equal((await chiedi('/spesa?plan_id=' + vecchio)).json.dettaglio, 'storico');
});

test('/spesa: un alimento con un reparto che la lista non conosce si vede lo stesso', async t => {
  // Caso vero: il pane senza glutine ha reparto «Bakery» e spariva dalla spesa di chi e' celiaco.
  const { chiedi, nuovoPiano } = await avvia(t, { alimenti: [
    { id: 'pasta_secca', name: 'Gluten-free bread', name_en: 'Gluten-free bread', reparto: 'Bakery', unita: 'peso' },
  ] });
  nuovoPiano(pianoEsempio());
  const r = await chiedi('/spesa');
  assert.equal(grammi(r.json).pasta_secca, 160);
  assert.ok(r.json.reparti.find(x => x.reparto === 'Pantry').voci.some(v => v.food_id === 'pasta_secca'));
});
