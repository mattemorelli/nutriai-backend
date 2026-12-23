'use strict';

// Backend locale vero (server.js + Express), con database finto in lettura,
// generatore Python finto e archivio SQLite in memoria.
const { once } = require('node:events');
const { avviaBackendLocale } = require('./backend-locale.cjs');
const { creaArchivioLocale } = require('../../archivio-generatore-locale');

const piatto = (item, dish, nome, slot, grammi) => ({
  plan_item_id: item, dish_id: dish, nome, slot, porzione_g: grammi.reduce((s, [, g]) => s + g, 0), minuti: 10,
  avanzo: false, gruppo_proteico: null, ingredienti: grammi.map(([food_id, g]) => ({ food_id, nome: food_id, grammi: g })),
  totali: { kcal: 300, proteine_g: 10, saturi_g: 1, fibra_g: 3, sale_g: 0.2 },
});

let contatore = 0;
function pianoEsempio() {
  const n = ++contatore;
  const giorno = (g, suffisso) => ({ giorno: g, pasti: [
    { id: 'pranzo', tipo: 'pranzo', piatti: [
      piatto(`p${n}-${suffisso}-primo`, 'pasta', 'Pasta', 'primo', [['pasta_secca', 80], ['olio', 10.4]]),
      piatto(`p${n}-${suffisso}-contorno`, 'insalata', 'Insalata', 'contorno', [['lattuga', 100.3], ['olio', 5.2]]),
    ] },
    { id: 'cena', tipo: 'cena', piatti: [
      piatto(`p${n}-${suffisso}-cena`, 'uova', 'Uova', 'secondo', [['uovo', 110]]),
    ] },
  ] });
  return { esito: 'piano', inizio_settimana: '2026-12-21', seme: 101, giorni: [giorno(2, 'mar'), giorno(3, 'mer')] };
}

async function avvia(t, { pro = true, risposte = [], persone = 1, alimenti = [] } = {}) {
  const archivio = creaArchivioLocale(':memory:');
  const richieste = [];
  const { server, richiesteDb } = avviaBackendLocale({
    archivio,
    adesso: () => new Date('2026-12-22T10:00:00'),
    servizio: { richiedi: async r => {
      richieste.push(r);
      const prossima = risposte.shift();
      return typeof prossima === 'function' ? prossima(r) : prossima;
    } },
    leggi: (url, auth) => {
      const tabella = url.pathname.split('/').pop();
      if (url.pathname === '/auth/v1/user') return { id: auth.slice(7) };
      if (tabella === 'users') return [{ is_pro: pro, sex: 'F', birth_year: 1990, height_cm: 170, diet: 'onnivoro', goal: 'mantenimento', household_size: persone }];
      if (tabella === 'body_measurements') return [{ weight_kg: 70 }];
      if (tabella === 'energy_targets') return [{ id: 'target', kcal: 2000 }];
      if (tabella === 'foods') return [{ id: 'olio', name: 'Olive oil', name_en: 'Olive oil', unita: 'peso' }, ...alimenti];
      return [];
    },
  });
  await once(server, 'listening');
  t.after(() => new Promise(resolve => server.close(resolve)));

  async function chiedi(percorso, corpo, utente = 'proprietario') {
    const res = await fetch('http://127.0.0.1:' + server.address().port + percorso, {
      method: corpo ? 'POST' : 'GET', headers: { authorization: 'Bearer ' + utente, 'content-type': 'application/json' },
      body: corpo ? JSON.stringify(corpo) : undefined,
    });
    return { stato: res.status, json: await res.json() };
  }
  let ultimo;
  const nuovoPiano = (piano = pianoEsempio(), contesto = {}) => {
    const id = archivio.salvaPiano('proprietario', piano, {
      corpo: {}, kcal: 2000, protein_g_min: 60, seme: 101, sostenibili: false, giorno_gratis: 2, dati_onboarding: null, ...contesto,
    });
    ultimo = piano;
    return 'locale:' + id;
  };
  const item = (nome, piano = ultimo) => piano.giorni.flatMap(g => g.pasti).flatMap(p => p.piatti)
    .find(d => d.plan_item_id.endsWith(nome)).plan_item_id;
  return { chiedi, nuovoPiano, item, archivio, richieste, richiesteDb };
}

module.exports = { avvia, pianoEsempio };
