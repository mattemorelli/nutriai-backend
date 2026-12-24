'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {base: valuta, regole} = require('../buon-senso');
const {fotografiaCorrente} = require('../catalogo-corrente');
const {carica} = require('../util');
const foto = carica(fotografiaCorrente());
const persona = {peso_kg:70, altezza_cm:175, kcal:2200};
const giorno = (tipo, ingredienti) => ({giorni:[{giorno:1, pasti:[{tipo, piatti:[{ingredienti:
  Object.entries(ingredienti).map(([food_id, grammi]) => ({food_id, grammi}))}]}]}]});
const criteri = p => valuta(persona, p, foto).map(b => b.criterio);

test('ogni alimento della fotografia corrente ha una riga nella tabella', () => {
  assert.deepEqual(foto.tabelle.foods.righe.filter(f => !regole.alimenti[f.id]).map(f => f.id), []);
});
test('una colazione normale passa', () => {
  assert.deepEqual(criteri(giorno('colazione', {latte_ps_it:250, fette_biscottate_it:30, mela_it:150})), []);
});
test('boccia la polvere proteica e l’aceto a colazione', () => {
  assert.ok(criteri(giorno('colazione', {'173177':60, avena_it:40, mela_it:150})).includes('alimento_non_da_questo_pasto'));
  assert.ok(criteri(giorno('colazione', {latte_ps_it:250, avena_it:60, '173469':150})).includes('alimento_non_da_questo_pasto'));
});
test('somma lo stesso alimento in due portate del pasto', () => {
  const p = giorno('cena', {'170393':200, uovo_grande_it:100, '171413':15, pane_comune_crea:60});
  assert.deepEqual(criteri(p), []);
  p.giorni[0].pasti[0].piatti.push({ingredienti:[{food_id:'170393', grammi:200}]});
  assert.deepEqual(criteri(p), ['porzione_non_credibile']);
});
test('boccia pasti minuscoli, proteine eccessive e alimenti sconosciuti', () => {
  assert.deepEqual(criteri(giorno('colazione', {mela_it:100})), ['pasto_minuscolo']);
  assert.ok(criteri(giorno('spuntino', {inventato:10})).includes('alimento_sconosciuto'));
  const p = giorno('pranzo', {'171077':185, '169736':100});
  for (let i=0; i<4; i++) p.giorni[0].pasti.push(structuredClone(p.giorni[0].pasti[0]));
  assert.deepEqual(criteri(p), ['troppe_proteine']);
});
