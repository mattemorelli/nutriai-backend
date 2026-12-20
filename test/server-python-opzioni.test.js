'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { Readable } = require('node:stream');
const path = require('node:path');
const { creaServerPythonLocale } = require('../server-python-locale');

const profilo = { kcal: 2000, peso_kg: 70, altezza_cm: 175, forza_min_settimana: 60 };
const fotografia = path.join(__dirname, '../banco/catalogo/2026-12-18-lancio-italia.json');

function chiedi(opzioni, risultato) {
  let richiesta;
  const servizio = {
    richiedi: async r => { richiesta = r; return risultato; },
    chiudi: async () => {},
  };
  const server = creaServerPythonLocale({ fotografia, servizio });
  const req = Readable.from([Buffer.from(JSON.stringify({ profilo, seme: 101, ...opzioni }))]);
  Object.assign(req, { method: 'POST', url: '/settimana', headers: { 'content-type': 'application/json' } });
  return new Promise(resolve => {
    let stato;
    server.emit('request', req, {
      writeHead: codice => { stato = codice; },
      end: corpo => resolve({ stato, corpo: JSON.parse(corpo), richiesta }),
    });
  });
}

test('la richiesta HTTP inoltra i due booleani al generatore', async () => {
  const { richiesta, stato } = await chiedi({ riuso_ingredienti: false, sostenibili: true }, { esito: 'piano' });
  assert.equal(stato, 200);
  assert.equal(richiesta.riuso_ingredienti, false);
  assert.equal(richiesta.sostenibili, true);
});

test('la richiesta HTTP rifiuta una scelta sostenibile di tipo errato', async () => {
  const { richiesta, stato } = await chiedi({ sostenibili: 'true' }, { esito: 'piano' });
  assert.equal(stato, 400);
  assert.equal(richiesta, undefined);
});

test('un conflitto con la scelta sostenibile restituisce 422 con il messaggio', async () => {
  const frase = 'Un piatto bloccato contiene un alimento escluso dalla scelta sostenibile.';
  const { stato, corpo } = await chiedi({ sostenibili: true }, {
    esito: 'impossibile', giorni: [],
    motivo: { codice_app: 'SOSTENIBILI_INCOMPATIBILI', frase, spiegazione: ['Piatto bloccato.'] },
  });
  assert.equal(stato, 422);
  assert.equal(corpo.messaggio, frase);
});
