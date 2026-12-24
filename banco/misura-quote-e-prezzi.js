'use strict';
// Dai piani «tutti» grezzi misura quote per pasto e costo ogni 1.000 kcal, per fascia di calorie e per dieta.
// Uso: node banco/misura-quote-e-prezzi.js <cartella di esegui.js> [...]
const path = require('node:path');
const {carica, ROOT} = require('./util');
const {listino, costo} = require('./esegui-budget');
const {leggi} = require('./esame');

const PASTI = ['colazione','pranzo','cena','spuntino'];
const fascia = kcal => kcal < 1750 ? '<1750' : kcal <= 2250 ? '1750-2250' : kcal < 2800 ? '2251-2799' : '>=2800';
const f = (x, n = 1) => x.toFixed(n);
const quantile = (v, q) => { const i = (v.length-1)*q, a = Math.floor(i); return v[a]+(v[Math.ceil(i)]-v[a])*(i-a); };
const gruppi = new Map();
const metti = (k, sub, x) => {
  if (!gruppi.has(k)) gruppi.set(k, new Map());
  const g = gruppi.get(k); if (!g.has(sub)) g.set(sub, []);
  g.get(sub).push(x);
};
const prezzi = listino();
const senza = [], costi = [];
for (const dir of process.argv.slice(2)) {
  const r = leggi(path.resolve(dir)), foto = carica(path.resolve(ROOT, r.catalogo));
  const kcal100 = new Map(foto.tabelle.foods.righe.map(x => [x.id, x.kcal_100g]));
  for (const c of r.corse) {
    if (c.piano?.esito !== 'piano') { senza.push(c.nome); continue; }
    const p = c.profilo, settimana = Object.fromEntries(PASTI.map(t => [t, 0]));
    for (const g of c.piano.giorni) {
      const e = Object.fromEntries(PASTI.map(t => [t, 0]));
      for (const m of g.pasti) for (const d of m.piatti) for (const i of d.ingredienti) e[m.tipo] += i.grammi*kcal100.get(i.food_id)/100;
      const tot = PASTI.reduce((s,t) => s+e[t], 0);
      for (const t of PASTI) { settimana[t] += e[t]; metti(fascia(p.kcal), 'giorno '+t, 100*e[t]/tot); }
    }
    const tot = PASTI.reduce((s,t) => s+settimana[t], 0);
    for (const t of PASTI) metti(fascia(p.kcal), 'settimana '+t, 100*settimana[t]/tot);
    const {euro, mancanti} = costo(c.piano, prezzi);
    const x = {nome:c.nome, dieta:p.dieta+((p.vincoli||[]).some(v => v.categoria==='glutine') ? '+glutine' : ''), kcal:p.kcal, eur:euro*1000/(7*p.kcal)};
    if (!mancanti.length) costi.push(x); else senza.push(c.nome+' prezzo '+mancanti);
  }
}
console.log('Quote % delle kcal: media [minimo, 5°, 95°, massimo], settimane e giorni');
for (const [k,g] of [...gruppi].sort()) for (const [s,v] of g) { v.sort((a,b) => a-b);
  console.log(k.padEnd(10), s.padEnd(20), f(v.reduce((a,b) => a+b)/v.length), '['+[0,.05,.95,1].map(q => f(quantile(v,q))).join(', ')+']', 'n='+v.length); }
const riga = (nome, v) => { v = v.map(x => x.eur).sort((a,b) => a-b); if (v.length) console.log(nome.padEnd(24), [0,.1,.5,.9,1].map(q => f(quantile(v,q),2)).join(' / '), 'n='+v.length); };
console.log('€ ogni 1.000 kcal: minimo / 10° / 50° / 90° / massimo');
riga('tutti', costi);
for (const d of [...new Set(costi.map(x => x.dieta))].sort()) riga(d, costi.filter(x => x.dieta === d));
console.log('Esclusi:', senza.join('; ') || 'nessuno');
