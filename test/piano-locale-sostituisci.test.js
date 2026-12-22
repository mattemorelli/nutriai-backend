'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { avvia, pianoEsempio } = require('./fixtures/piano-locale.cjs');

// Il generatore finto conferma il piano ricevuto e propone un solo cambio.
const prepara = r => ({ esito: 'piano_preparato', piano: structuredClone(r.piano), sessione_sostituzioni: 's' });
const alternative = r => {
  const piano = structuredClone(r.piano);
  const pasto = piano.giorni.find(g => g.giorno === r.casella.giorno).pasti.find(m => m.id === r.casella.pasto);
  const vecchio = pasto.piatti[r.casella.posizione];
  const { plan_item_id, ...nuovo } = { ...vecchio, dish_id: 'riso', nome: 'Riso', porzione_g: 90,
    ingredienti: [{ food_id: 'riso', nome: 'riso', grammi: 90 }] };
  pasto.piatti[r.casella.posizione] = nuovo;
  for (const g of piano.giorni) for (const m of g.pasti) for (const d of m.piatti) delete d.plan_item_id;
  return { esito: 'alternative', proposte: [{ piatto: nuovo, piano }], completo: false };
};

test('/sostituisci e /applica: stessa portata, piatto nuovo, spesa aggiornata', async t => {
  const risposte = [prepara, alternative, prepara];
  const { chiedi, nuovoPiano, item, richieste } = await avvia(t, { risposte });
  const id = nuovoPiano(pianoEsempio());
  const primo = item('mar-primo');
  const proposte = await chiedi('/sostituisci', { item_id: primo });
  assert.equal(proposte.stato, 200);
  assert.deepEqual(proposte.json.proposte.map(p => [p.dish_id, p.portion_g]), [['riso', 90]]);
  assert.equal(proposte.json.poche, true);
  assert.deepEqual(richieste.map(r => r.operazione), ['prepara_sostituzioni', 'sostituisci']);
  const fatto = await chiedi('/sostituisci/applica', { item_id: primo, dish_id: 'riso', portion_g: 90 });
  assert.deepEqual(fatto.json, { ok: true, item_id: primo, nuovo_dish_id: 'riso' });
  const giorno = (await chiedi('/piano/' + id)).json.giorni[0];
  const piatto = giorno.pasti.find(p => p.plan_item_id === primo);
  assert.equal(piatto.dish_id, 'riso');
  assert.equal(piatto.stato, 'sostituito');
  // La proposta valeva per la versione precedente.
  const ancora = await chiedi('/sostituisci/applica', { item_id: primo, dish_id: 'riso', portion_g: 90 });
  assert.equal(ancora.stato, 409);
  assert.equal(ancora.json.errore, 'piano_modificato');
});

test('/sostituisci: se il generatore non conferma la settimana non si cambia niente', async t => {
  const { chiedi, nuovoPiano, item, archivio } = await avvia(t, { risposte: [{ esito: 'piano_non_preparabile' }] });
  const id = nuovoPiano(pianoEsempio()).slice('locale:'.length);
  const r = await chiedi('/sostituisci', { item_id: item('mar-primo') });
  assert.equal(r.stato, 422);
  assert.equal(r.json.errore, 'piano_non_verificabile');
  assert.equal(archivio.statoPiano('proprietario', id).versione, 1);
});

test('/sostituisci: giorno chiuso per il piano gratis e piani non locali intatti', async t => {
  const { chiedi, nuovoPiano, item, richiesteDb } = await avvia(t, { pro: false });
  nuovoPiano(pianoEsempio());
  assert.equal((await chiedi('/sostituisci', { item_id: item('mer-primo') })).json.dettaglio, 'giorno_bloccato');
  const altro = await chiedi('/sostituisci', { item_id: '00000000-0000-4000-8000-000000000009' });
  assert.equal(altro.stato, 405);
  assert.ok(richiesteDb.every(r => r.metodo === 'GET'));
});
