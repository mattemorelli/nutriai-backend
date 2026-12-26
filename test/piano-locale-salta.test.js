'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { avvia, pianoEsempio } = require('./fixtures/piano-locale.cjs');

const prepara = r => ({ esito: 'piano_preparato', piano: structuredClone(r.piano), sessione_sostituzioni: 's' });
const lattuga = json => json.reparti.flatMap(r => r.voci).find(v => v.food_id === 'lattuga')?.grammi;

test('/salta: il piatto esce dalla spesa e rientra annullando', async t => {
  const { chiedi, nuovoPiano, item } = await avvia(t, { risposte: [() => ({ esito: 'calcio', avviso: null }), prepara] });
  nuovoPiano(pianoEsempio());
  const contorno = item('mar-contorno');
  const prima = lattuga((await chiedi('/spesa')).json);
  assert.deepEqual((await chiedi('/salta', { item_id: contorno })).json, { ok: true, item_id: contorno, stato: 'saltato' });
  assert.equal(lattuga((await chiedi('/spesa')).json), Math.round(100.3));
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

test('/salta: se il calcio scende sotto il minimo il salto si accetta con un avviso', async t => {
  const avviso = { codice: 'CALCIO_BASSO_DOPO_CAMBIO', frase: 'x', frase_en: 'y', calcio_previsto_mg: 1, calcio_minimo_mg: 2 };
  const richieste = [];
  const rispondi = r => { richieste.push(r); return { esito: 'calcio', avviso }; };
  const { chiedi, nuovoPiano, item } = await avvia(t, { risposte: [rispondi, r => {
    richieste.push(r);
    return { esito: 'piano_preparato', piano: structuredClone(r.piano), sessione_sostituzioni: 's' };
  }, r => { richieste.push(r); return { esito: 'calcio', avviso: null }; }] });
  const id = nuovoPiano(), contorno = item('mar-contorno');
  const r = await chiedi('/salta', { item_id: contorno });
  assert.equal(r.stato, 200);
  assert.deepEqual(r.json.avviso, avviso);
  assert.equal(richieste[0].operazione, 'controlla_calcio');
  assert.deepEqual((await chiedi('/piano/' + id)).stato, 200);
  const annullato = await chiedi('/salta', { item_id: contorno, annulla: true });
  assert.equal(annullato.stato, 200);
  assert.equal(annullato.json.avviso, undefined);
  assert.equal(richieste[1].calcio_avvisato, true);
  assert.equal(richieste[2].operazione, 'controlla_calcio');
});

const BASSO = { codice: 'CALCIO_BASSO_DOPO_CAMBIO', frase: 'x', frase_en: 'y', calcio_previsto_mg: 1, calcio_minimo_mg: 2 };

test('/salta e rimetti: l’avviso nato da «mangio fuori» resta finché il calcio è basso, anche se il controllo va in errore', async t => {
  for (const controllo of [() => ({ esito: 'calcio', avviso: BASSO }), () => { throw new Error('giù'); }]) {
    const { chiedi, nuovoPiano, item } = await avvia(t, { risposte: [controllo, prepara, controllo] });
    const piano = pianoEsempio();
    piano.avvisi = [BASSO];
    nuovoPiano(piano);
    const contorno = item('mar-contorno');
    assert.deepEqual((await chiedi('/salta', { item_id: contorno })).json.avviso, BASSO);
    assert.deepEqual((await chiedi('/salta', { item_id: contorno, annulla: true })).json.avviso, BASSO);
  }
});
