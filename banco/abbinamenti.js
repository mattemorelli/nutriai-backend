'use strict';

const fs = require('node:fs');
const path = require('node:path');
const SOFFRITTO = new Set(['cipolla', 'carota', 'sedano', 'porro']);
const LATTICINI = new Set(['ricotta', 'panna_mascarpone']);
let famiglie;

function leggiFamiglie() {
  const csv = fs.readFileSync(path.join(__dirname, '../ricette-fonti/dati/famiglie-ingredienti.csv'), 'utf8');
  return new Map(csv.trimEnd().split(/\r?\n/).slice(1).map(riga => {
    const [, id, famiglia, ruolo] = riga.match(/^([^,]+),.*,([^,]+),(principale|escluso),[^,]*$/);
    return [id, {famiglia, ruolo}];
  }));
}

function profilo(base, serviti) {
  famiglie ??= leggiFamiglie();
  const principali = new Map();
  const soglia = Math.min(15, base.reduce((tot, i) => tot + Number(i.grams), 0) / 10);
  let formaggio = 0;
  for (const {food_id, grams} of base) {
    const {famiglia, ruolo} = famiglie.get(food_id) ?? {famiglia: food_id, ruolo: 'principale'};
    if (famiglia.startsWith('formaggio_') || LATTICINI.has(famiglia)) {
      formaggio += serviti.get(food_id)?.grammi ?? 0;
    }
    if (ruolo === 'principale' && !SOFFRITTO.has(famiglia) && Number(grams) + 1e-9 >= soglia) {
      principali.set(famiglia, (principali.get(famiglia) ?? 0) + Number(grams));
    }
  }
  const totale = [...principali.values()].reduce((a, b) => a + b, 0);
  return {
    portanti: [...principali].filter(([, g]) => 4 * g + 1e-9 >= totale).map(([nome]) => nome),
    formaggio,
  };
}

function violazioni(portate, ingredienti) {
  const profili = portate.map(d => ({
    ...profilo(ingredienti.get(d.dish_id) ?? [], new Map(d.ingredienti.map(i => [i.food_id, i]))),
    pesce: d.gruppo_proteico === 'pesce',
    id: d.dish_id,
  }));
  const risultati = [];
  for (const [i, a] of profili.entries()) {
    for (const b of profili.slice(i + 1)) {
      const coppia = [a.id, b.id];
      const ripetute = a.portanti.filter(f => b.portanti.includes(f));
      if (ripetute.length) risultati.push({coppia, motivo: 'Famiglia principale ripetuta nel pasto', valore: ripetute});
      if ((a.pesce && b.formaggio >= 20 - 1e-9) || (b.pesce && a.formaggio >= 20 - 1e-9)) {
        risultati.push({coppia, motivo: 'Pesce con almeno 20 g di formaggio, ricotta o panna in un’altra portata', valore: Math.max(a.pesce ? b.formaggio : 0, b.pesce ? a.formaggio : 0)});
      }
    }
  }
  return risultati;
}

module.exports = {violazioni};
