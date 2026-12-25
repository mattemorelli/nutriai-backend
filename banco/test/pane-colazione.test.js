'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path');
const {carica, ROOT} = require('../util');
const {fotografiaCorrente} = require('../catalogo-corrente');
const {piatti} = require('../../generatore-py/dati/pane-colazione.json');
const {piatti: perChi} = require('../../generatore-py/dati/piatti-per-chi.json');

const tabelle = carica(fotografiaCorrente()).tabelle;
const nomi = new Map(tabelle.dishes.righe.map(d => [d.id, d]));
const ingredienti = id => tabelle.dish_ingredients.righe.filter(r => r.dish_id === id).map(r => r.food_id);
const PANE = ['pane_comune_crea', 'pane_senza_glutine_it'];

test('generatore e giudice leggono lo stesso elenco del pane a colazione', () => {
  for (const file of ['banco/criteri-ab.js', 'generatore-py/quadrio_gen/metadati.py']) {
    assert.match(fs.readFileSync(path.join(ROOT, file), 'utf8'), /dati\/pane-colazione\.json/, file);
  }
});

test('ogni piatto approvato esiste, è una colazione col pane e ha il nome scritto nell’elenco', () => {
  for (const [id, nome] of Object.entries(piatti)) {
    assert.equal(nomi.get(id)?.name, nome);
    assert.equal(nomi.get(id).meal_slot, 'colazione');
    assert.ok(ingredienti(id).some(f => PANE.includes(f)), nome);
  }
});

test('pane senza glutine, ricotta, uova e latti speciali solo a chi possono andare', () => {
  for (const [id, nome] of Object.entries(piatti)) {
    const ing = ingredienti(id), per = perChi[id]?.per ?? 'tutti';
    const evita = v => Array.isArray(per) && per.includes(v);
    assert.equal(ing.includes('pane_senza_glutine_it'), evita('glutine'), nome);
    if (ing.some(f => ['2705391', '1999630', '2705412', 'latte_mandorla_it'].includes(f))) assert.ok(evita('latte'), nome);
    if (ing.includes('ricotta_it')) assert.ok(!evita('latte'), nome);
    if (/French toast/.test(nome)) assert.ok(ing.includes('uovo_grande_it'), nome);
  }
});
