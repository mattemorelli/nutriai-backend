'use strict';
// Rimisura le fasce di spesa dai piani «tutti» grezzi: tutti i profili, tutti i semi, senza budget.
// Uso: node banco/misura-fasce.js <cartella di esegui.js> [--scrivi]
// Chi mangia poco spende di più ogni 1.000 kcal, chi esclude il glutine spende di più per forza. Quindi:
//   € ogni 1.000 kcal = moltiplicatore(fascia, dieta) × (base + per_1000_kcal × 1000/kcal)
// La curva è la retta dei minimi quadrati sulle diete senza esclusione del glutine; i moltiplicatori sono
// i percentili 10, 50 e 90 del rapporto fra costo vero e curva, per gruppo di dieta.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {ROOT, carica, dataIt, sha} = require('./util');
const {listino, costo, gruppoDieta} = require('./esegui-budget');
const {leggi} = require('./esame');

const PERCENTILI = {bassa: 10, media: 50, alta: 90};
const quantile = (v, p) => { const i = (v.length-1)*p/100, a = Math.floor(i); return v[a]+(v[Math.ceil(i)]-v[a])*(i-a); };
const media = v => v.reduce((s, x) => s+x, 0)/v.length;

function misura(cartella) {
  const r = leggi(cartella), prezzi = listino();
  assert.equal(r.corse.length, r.attese, 'Banco incompleto');
  const dati = r.corse.map(c => {
    assert.equal(c.piano?.esito, 'piano', c.nome+' senza piano');
    const {euro, mancanti} = costo(c.piano, prezzi);
    assert.deepEqual(mancanti, [], c.nome+' con ingredienti senza prezzo');
    return {x: 1000/c.profilo.kcal, y: euro*1000/(7*c.profilo.kcal), gruppo: gruppoDieta(c.profilo) ?? 'altre'};
  });
  const base = dati.filter(d => d.gruppo === 'altre'), mx = media(base.map(d => d.x)), my = media(base.map(d => d.y));
  const pendenza = media(base.map(d => (d.x-mx)*(d.y-my)))/media(base.map(d => (d.x-mx)**2));
  const curva = {base: +(my-pendenza*mx).toFixed(3), per_1000_kcal: +pendenza.toFixed(3)}, misure = {};
  for (const g of ['altre','senza_glutine']) {
    const v = dati.filter(d => d.gruppo === g).map(d => d.y/(curva.base+curva.per_1000_kcal*d.x)).sort((a, b) => a-b);
    misure[g] = {settimane: v.length, percentili: Object.fromEntries([0,10,50,90,100].map(p => [p, quantile(v, p)])),
      soglie: Object.fromEntries(Object.entries(PERCENTILI).map(([f, p]) => [f, Math.ceil(quantile(v, p)*1000)/1000]))};
  }
  return {r, curva, misure};
}

if (require.main === module) {
  const [cartella, scrivi] = process.argv.slice(2);
  const {r, curva, misure} = misura(path.resolve(cartella));
  console.log(JSON.stringify({curva, misure}, null, 1));
  if (scrivi === '--scrivi') fs.writeFileSync(path.join(ROOT, 'generatore-py/dati/budget/fasce.json'), JSON.stringify({
    stato: 'misurato', unita: 'EUR/1000_kcal', data: dataIt(), origine: path.relative(ROOT, path.resolve(cartella)), commit: r.commit,
    fotografia_sha256: sha(fs.readFileSync(path.resolve(ROOT, r.catalogo))), semi: [...new Set(r.corse.map(c => Number(c.nome.split('/')[1])))],
    profili: new Set(r.corse.map(c => c.profilo.id)).size, percentili_soglie: PERCENTILI,
    metodo: 'EUR ogni 1.000 kcal = moltiplicatore × (curva.base + curva.per_1000_kcal × 1000/kcal). Curva ai minimi quadrati sulle diete senza esclusione del glutine; moltiplicatori = percentili del rapporto costo/curva, arrotondati per eccesso al millesimo.',
    curva, soglie: misure.altre.soglie, soglie_diete: {senza_glutine: misure.senza_glutine.soglie}, misura: misure}, null, 2)+'\n');
}
module.exports = {misura};
