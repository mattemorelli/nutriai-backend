'use strict';
// Decisione di Matteo, 25/12/2026, 23:27: quanti pasti hanno pesce con patate insieme ai cereali, e quanti carne, uova o legumi con patate.
// Uso: node banco/risultati/notte-f8-collaudo/pesce-patate.js <fotografia> <cartella> [cartella ...]
const path = require('node:path');
const {leggi} = require('../../esame'), {carica} = require('../../util'), {gruppoIngrediente} = require('../../catalogo'), {valuta} = require('../../regole-pasti');
const [file, ...cartelle] = process.argv.slice(2), foto = carica(file);
const alimenti = new Map(foto.tabelle.foods.righe.map(f => [f.id, f])), categorie = {};
for (const r of foto.tabelle.categorie_alimenti.righe) (categorie[r.food_id] ??= new Set()).add(r.categoria);
const gruppi = d => new Set(d.ingredienti.filter(i => i.grammi > 0 && alimenti.has(i.food_id)).map(i => gruppoIngrediente(alimenti.get(i.food_id), categorie[i.food_id] || new Set())));
let pasti = 0, pesce = 0;
const altri = {}, esempi = {};
for (const d of cartelle) for (const c of leggi(path.resolve('banco/risultati', d)).corse) {
  if (!c.piano?.giorni?.length) continue;
  pesce += valuta(c.profilo, c.piano, foto).filter(b => b.criterio === 'pesce_con_patate_e_cereali').length;
  for (const g of c.piano.giorni) for (const m of g.pasti) {
    if (!['pranzo', 'cena'].includes(m.tipo)) continue;
    pasti++;
    const G = m.piatti.map(gruppi);
    for (const t of ['carne_rossa', 'carne_bianca', 'uova', 'legumi'])
      if (G.some((x, k) => x.has('patate') && x.has(t) && G.some((y, q) => q !== k && (y.has('pasta_riso') || y.has('farine_cereali'))))) {
        altri[t] = (altri[t] || 0)+1;
        (esempi[t] ??= new Set()).add(m.piatti.map(x => x.nome).join(' + '));
      }
  }
}
console.log(JSON.stringify({pasti, pesce_con_patate_e_cereali:pesce, altri, esempi:Object.fromEntries(Object.entries(esempi).map(([k, v]) => [k, [...v].slice(0, 3)]))}, null, 1));
