'use strict';
// Persone realistiche mai viste per l'esame E2: diete, allergie insieme, pasti scelti e budget mescolati.
// Uso: node banco/genera-persone.js <seme> <quante> <file.json>   Stesso seme, stesse persone.
const fs = require('node:fs');
const path = require('node:path');
const {calcolaBMR, applicaObiettivo, NEAT, MET} = require('../fabbisogno');
const {sogliaFascia} = require('./esegui-budget');

const mulberry32 = a => () => { a = a+0x6D2B79F5|0; let t = Math.imul(a^a>>>15, 1|a); t = t+Math.imul(t^t>>>7, 61|t)^t; return ((t^t>>>14)>>>0)/4294967296; };
const ALLERGIE = {glutine:'allergia', lattosio:'intolleranza', frutta_guscio:'allergia', uova:'allergia', pesce:'allergia', crostacei:'allergia', soia:'allergia'};

function genera(seme, quante) {
  const caso = mulberry32(seme), intero = (a, b) => a+Math.floor(caso()*(b-a+1));
  const pesato = o => { let x = caso()*Object.values(o).reduce((s, n) => s+n, 0); for (const [k, n] of Object.entries(o)) if ((x -= n) < 0) return k; };
  const scegli = (v, n) => { const r = [...v]; return Array.from({length:n}, () => r.splice(Math.floor(caso()*r.length), 1)[0]); };
  return Array.from({length:quante}, (_, i) => {
    const sesso = pesato({M:50, F:50}), eta = intero(18, 75), altezza_cm = sesso === 'M' ? intero(165, 195) : intero(152, 180);
    const bmi = 18.5+caso()*13.5, peso_kg = Math.round(bmi*(altezza_cm/100)**2);
    const lavoro = pesato({sedentario:45, in_piedi:30, fisico:18, molto_fisico:7}), obiettivo = bmi < 20 ? pesato({mantenimento:60, massa:40}) : pesato({mantenimento:50, dimagrimento:35, massa:15});
    const sport = pesato({niente:35, camminata:20, pesi:20, corsa:15, ciclismo:10}), minuti = sport === 'niente' ? 0 : 30*intero(2, 10);
    const bmr = calcolaBMR({peso:peso_kg, altezza:altezza_cm, eta, sesso}).valore;
    const tdee = bmr*NEAT[lavoro]+(minuti ? (MET[sport].moderata-1)*1.05*peso_kg*minuti/60/7 : 0);
    const kcal = Math.min(5000, applicaObiettivo(tdee, bmr, peso_kg, obiettivo).kcal);
    const dieta = pesato({onnivoro:60, vegetariano:17, pescetariano:13, vegano:10});
    const allergie = scegli(Object.keys(ALLERGIE), Number(pesato({0:40, 1:35, 2:18, 3:7})));
    const vincoli = allergie.map(c => ({categoria:c, tipo:ALLERGIE[c], severita:'assoluto'}));
    if (caso() < .2) { const c = pesato({pesce:50, legumi:50}); if (!allergie.includes(c)) vincoli.push({categoria:c, tipo:'non_gradito', severita:'preferibile'}); }
    const fuori = caso() < .3 ? scegli([1,2,3,4,5], intero(1, 5)).sort() : [];
    const p = {id:`N${seme}-${String(i+1).padStart(3, '0')}`, sesso, eta, altezza_cm, peso_kg, kcal, obiettivo, attivita_lavorativa:lavoro,
      forza_min_settimana:sport === 'pesi' ? minuti : 0, dieta, vincoli, cena_min:Number(pesato({20:20, 30:30, 40:35, 60:15})),
      pranzo_fuori:fuori.length > 0, pranzo_fuori_giorni:fuori, giorni_cucina:scegli([1,2,3,4,5,6,7], Number(pesato({5:15, 6:25, 7:60}))).sort(),
      attrezzi:['forno','microonde','frullatore'].filter(() => caso() < .6), numero_spuntini:{x:null, 0:0, 1:1, 2:2, 3:3}[pesato({x:35, 0:10, 1:20, 2:25, 3:10})],
      inizio_settimana:'2026-12-21', scelta:pesato({tutti:40, pranzo_e_cena:20, solo_colazione:13, solo_pranzo:13, solo_cena:14}), seme:intero(1, 100000)};
    const budget = pesato({nessuno:50, bassa:14, media:15, alta:13, euro:8});
    if (budget === 'euro' && p.scelta === 'tutti') p.budget_settimanale_eur = Math.ceil(sogliaFascia(p, 'media')*7*kcal/1000);
    else if (!['nessuno','euro'].includes(budget)) p.budget_fascia = budget;
    p.descrizione = [sesso, eta+' anni', altezza_cm+' cm', peso_kg+' kg', kcal+' kcal', dieta, ...vincoli.map(v => v.tipo === 'non_gradito' ? 'non gradisce '+v.categoria : 'senza '+v.categoria), p.scelta, budget].join(', ');
    return p;
  });
}

if (require.main === module) {
  const [seme, quante, file] = process.argv.slice(2);
  if (!/^\d+$/.test(seme) || !/^\d+$/.test(quante) || !file) throw new Error('Uso: node banco/genera-persone.js <seme> <quante> <file.json>');
  fs.writeFileSync(path.resolve(file), JSON.stringify(genera(Number(seme), Number(quante)), null, 1)+'\n');
}
module.exports = {genera};
