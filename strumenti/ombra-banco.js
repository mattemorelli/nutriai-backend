'use strict';
// Dal profilo del banco (formato Python) ai "dati utente" che il confronto in ombra legge dal database:
// serve a provare in locale, con profili di prova, tutta la strada utente -> profilo Python.
const { proteineTarget } = require('../fabbisogno');

function datiUtenteDaProfiloBanco(p, adesso = new Date()) {
  const pasti = Object.fromEntries([1, 2, 3, 4, 5, 6, 7].map(g => [g, { pranzo: !(p.pranzo_fuori && g <= 5), cena: true }]));
  return {
    utente: {
      sex: p.sesso, birth_year: adesso.getFullYear() - p.eta, height_cm: p.altezza_cm, cook_days: p.giorni_cucina,
      lunch_away: p.pranzo_fuori, pasti_casa: pasti, evening_minutes: p.cena_min, household_size: 1, diet: p.dieta,
      // come nel database: solo i codici dell'app, mai 'piano cottura' (lo aggiunge il confronto)
      attrezzi: p.attrezzi.filter(a => a !== 'piano cottura'),
    },
    peso_kg: p.peso_kg,
    minuti_forza: p.forza_min_settimana,
    vincoli: p.vincoli.map(v => ({ kind: v.tipo, severity: v.severita, food_id: v.alimento || null, categoria: v.categoria || null, subject: v.alimento || v.categoria })),
    target: { kcal: p.kcal, protein_g_min: proteineTarget({ peso: p.peso_kg, altezzaCm: p.altezza_cm, minutiForza: p.forza_min_settimana }) },
  };
}

module.exports = { datiUtenteDaProfiloBanco };
