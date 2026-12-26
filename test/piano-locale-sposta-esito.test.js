'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { avvia, pianoEsempio } = require('./fixtures/piano-locale.cjs');

const prepara = r => ({ esito: 'piano_preparato', piano: structuredClone(r.piano), sessione_sostituzioni: 's' });
const rifiuta = { esito: 'piano_non_preparabile' };

function conDiverso() {
  const piano = pianoEsempio();
  Object.assign(piano.giorni[1].pasti[0].piatti[0], { dish_id: 'riso', nome: 'Riso' });
  piano.giorni[0].pasti[0].piatti[0].slot = 'primo';
  return piano;
}

test('/sposta: scambia i due giorni mantenendo gli identificativi', async t => {
  const { chiedi, nuovoPiano, item } = await avvia(t, { risposte: [prepara] });
  const id = nuovoPiano(conDiverso());
  const pasta = item('mar-primo'), riso = item('mer-primo');
  const r = await chiedi('/sposta', { item_id: pasta, giorno: 3 });
  assert.deepEqual(r.json, { ok: true, scambiato: true, con_item: riso, porzioni_cambiate: [] });
  const giorni = (await chiedi('/piano/' + id)).json.giorni;
  assert.equal(giorni[1].pasti.find(p => p.plan_item_id === pasta).stato, 'spostato');
  assert.equal(giorni[0].pasti.find(p => p.plan_item_id === riso).dish_id, 'riso');
});

test('/sposta: con un piatto saltato l’avviso sul calcio si ricalcola e non sparisce', async t => {
  const avviso = { codice: 'CALCIO_BASSO_DOPO_CAMBIO', frase: 'x', frase_en: 'y', calcio_previsto_mg: 1, calcio_minimo_mg: 2 };
  const calcio = () => ({ esito: 'calcio', avviso });
  const { chiedi, nuovoPiano, item } = await avvia(t, { risposte: [calcio, prepara, calcio] });
  nuovoPiano(conDiverso());
  assert.deepEqual((await chiedi('/salta', { item_id: item('mar-contorno') })).json.avviso, avviso);
  const r = await chiedi('/sposta', { item_id: item('mar-primo'), giorno: 3 });
  assert.equal(r.stato, 200);
  assert.deepEqual(r.json.avviso, avviso);
});

test('/sposta: senza conferma del generatore il piano non cambia', async t => {
  const { chiedi, nuovoPiano, item, archivio } = await avvia(t, { risposte: [rifiuta, rifiuta] });
  const id = nuovoPiano(conDiverso()).slice('locale:'.length);
  const r = await chiedi('/sposta', { item_id: item('mar-primo'), giorno: 3 });
  assert.equal(r.json.errore, 'spostamento_non_compatibile');
  assert.equal(archivio.statoPiano('proprietario', id).versione, 1);
  assert.equal((await chiedi('/sposta', { item_id: item('mar-primo'), giorno: 2 })).json.errore, 'stesso_giorno');
});

test('/sposta: se a grammi fermi non si può, cambia le porzioni dei due giorni e lo dice', async t => {
  const richieste = [];
  const { chiedi, nuovoPiano, item } = await avvia(t, { risposte: [
    r => { richieste.push(r.giorni_modificabili); return rifiuta; },
    r => {
      richieste.push(r.giorni_modificabili);
      const piano = structuredClone(r.piano);
      piano.giorni[0].pasti[0].piatti[0].ingredienti[0].grammi += 20;
      return { esito: 'piano_preparato', piano, porzioni_cambiate: [{ variazione_grammi: 20 }] };
    }] });
  const id = nuovoPiano(conDiverso());
  const riso = item('mer-primo');
  const r = await chiedi('/sposta', { item_id: item('mar-primo'), giorno: 3 });
  assert.equal(r.stato, 200);
  assert.deepEqual(richieste, [undefined, [2, 3]]);
  assert.equal(r.json.porzioni_cambiate.length, 1);
  const [p] = r.json.porzioni_cambiate;
  assert.equal(p.item_id, riso);
  assert.equal(p.ingredienti[0].grammi_dopo - p.ingredienti[0].grammi_prima, 20);
  assert.equal((await chiedi('/piano/' + id)).json.giorni[0].pasti.find(x => x.plan_item_id === riso).stato, 'spostato');
});

test('/esito e /esiti: rifiuti per gusto contati e passati alla generazione', async t => {
  const risposte = [r => {
    assert.deepEqual(r.storico_esiti, [{ dish_id: 'uova', esito: 'non_piaciuto' }, { dish_id: 'uova', esito: 'non_piaciuto' }]);
    return pianoEsempio();
  }];
  const { chiedi, nuovoPiano, item } = await avvia(t, { risposte });
  const id = nuovoPiano(pianoEsempio());
  const martedi = item('mar-cena'), mercoledi = item('mer-cena');
  assert.equal((await chiedi('/esito', { plan_item_id: martedi, status: 'saltato', skip_reason: 'gusto' })).json.rifiuti_gusto, 1);
  assert.equal((await chiedi('/esito', { plan_item_id: mercoledi, status: 'saltato', skip_reason: 'gusto' })).json.rifiuti_gusto, 2);
  const esiti = (await chiedi('/esiti?plan_id=' + id)).json.esiti;
  assert.deepEqual(esiti.map(e => [e.status, e.rifiuti_gusto]), [['saltato', 2], ['saltato', 2]]);
  assert.equal((await chiedi('/esito', { plan_item_id: martedi, status: 'boh' })).stato, 400);
  assert.equal((await chiedi('/genera-piano', {})).stato, 200);
});
