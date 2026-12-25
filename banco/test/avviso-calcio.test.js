'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {CODICE, giudicaCalcio} = require('../avviso-calcio');

const avviso = {codice: CODICE, frase: 'a', frase_en: 'b', calcio_previsto_mg: 4000, calcio_minimo_mg: 5000};

test('calcio sotto il minimo: accettato solo con un avviso che dice i numeri giusti', () => {
  assert.equal(giudicaCalcio({avvisi: [avviso]}, 4000, 5000).errore, null);
  assert.match(giudicaCalcio({avvisi: []}, 4000, 5000).errore, /senza avviso/);
  assert.match(giudicaCalcio({avvisi: [{...avviso, calcio_previsto_mg: 4900}]}, 4000, 5000).errore, /diverso/);
  assert.match(giudicaCalcio({avvisi: [{...avviso, frase_en: ''}]}, 4000, 5000).errore, /incompleto/);
});

test('minimo raggiunto: nessun avviso', () => {
  assert.deepEqual(giudicaCalcio({}, 5000, 5000), {avviso: false, errore: null});
  assert.match(giudicaCalcio({avvisi: [avviso]}, 5100, 5000).errore, /minimo raggiunto/);
});
