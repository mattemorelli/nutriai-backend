'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');
const {verificaScalaStandard} = require('../esegui-budget');

const piano = (id, ...regole) => ({gradino: {id}, concessioni: regole.map(regola => ({regola}))});

test('Il banco budget ammette le concessioni dei gradini ordinari', () => {
  verificaScalaStandard(piano('AB_0'), {kcal: 2000});
  verificaScalaStandard(piano('AB_2', 'calorie_media', 'varieta_settimanale', 'quota_minima', 'non_gradito'), {kcal: 2000});
  verificaScalaStandard(piano('AB_7', 'calorie_media', 'varieta_settimanale', 'olio_minimo',
    'modelli', 'ingrediente_giornaliero', 'spuntini', 'amido_unico'), {kcal: 3300});
});

test('Il banco budget rifiuta gradini e concessioni fuori scala', () => {
  const profilo = {kcal: 2000};
  for (const id of ['AB_8', 'AB_7', 'AB_02']) {
    assert.throws(() => verificaScalaStandard(piano(id), profilo), /Gradino fuori scala/);
  }
  for (const candidato of [
    piano('AB_0', 'non_gradito'), piano('AB_2', 'olio_minimo'),
    piano('AB_6', 'spuntini'), piano('AB_6', 'saturi'), piano('AB_1', 'quota_minima'),
  ]) {
    assert.throws(() => verificaScalaStandard(candidato, profilo), /Concessioni fuori scala/);
  }
  assert.throws(() => verificaScalaStandard(piano('AB_2', 'calorie_media'), profilo), /non dichiarate/);
});
