'use strict';
// Giudice di buon senso, separato dagli altri: guarda solo se il cibo è vero e in quantità normali.
// Non usa il codice del generatore. Criteri e fonti in buon-senso.json.
// Le regole dei pasti di Matteo (percentuali, quantità sommate, stagione) stanno in regole-pasti.js.

const regole = require('./buon-senso.json');
const {valuta: regolePasti} = require('./regole-pasti');
const PASTI = Object.keys(regole.kcal_minime);
const EPS = 1e-6;

function proteineMassime(p) {
  const mq = (p.altezza_cm/100)**2, peso = p.peso_kg/mq > 30 ? 25*mq : p.peso_kg;
  const {g_per_kg, frazione_energia} = regole.proteine_giorno;
  return Math.max(g_per_kg*peso, frazione_energia*Math.min(p.kcal, 5000)/4);
}

/** Bocciature di un piano. `foto` è la fotografia del catalogo usata per generarlo. */
function base(profilo, piano, foto) {
  const bocciature = [];
  const alimenti = new Map(foto.tabelle.foods.righe.map(f => [f.id, f]));
  const no = (criterio, dati) => bocciature.push({criterio, ...dati});
  for (const g of piano?.giorni || []) {
    let proteine = 0;
    for (const m of g.pasti) {
      const grammi = new Map();
      for (const d of m.piatti) for (const i of d.ingredienti)
        if (i.grammi > 0) grammi.set(i.food_id, (grammi.get(i.food_id) || 0) + i.grammi);
      let kcal = 0;
      for (const [id, x] of grammi) {
        const f = alimenti.get(id), r = regole.alimenti[id];
        const dati = {giorno:g.giorno, pasto:m.tipo, alimento:f?.name_it || id, valore:x};
        if (!f || !r) { no('alimento_sconosciuto', dati); continue; }
        kcal += x*f.kcal_100g/100;
        proteine += x*f.protein_100g/100;
        if (!r.pasti.includes(m.tipo)) no('alimento_non_da_questo_pasto', dati);
        else if (x > r.max_g+EPS) no('porzione_non_credibile', {...dati, limite:r.max_g});
      }
      if (PASTI.includes(m.tipo) && kcal < regole.kcal_minime[m.tipo]-EPS)
        no('pasto_minuscolo', {giorno:g.giorno, pasto:m.tipo, valore:kcal, limite:regole.kcal_minime[m.tipo]});
    }
    const massimo = proteineMassime(profilo);
    if (proteine > massimo+EPS) no('troppe_proteine', {giorno:g.giorno, valore:proteine, limite:massimo});
  }
  return bocciature;
}

const valuta = (profilo, piano, foto) => [...base(profilo, piano, foto), ...regolePasti(profilo, piano, foto)];

module.exports = {valuta, base, proteineMassime, regole};
