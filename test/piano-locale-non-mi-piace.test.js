'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { creaGeneratoreApp, creaArchivioLocale } = require('../generatore-app');

function app({ saltati = {}, esiti = [] } = {}) {
  const archivio = creaArchivioLocale(':memory:'), chiamate = [];
  esiti.forEach(([status, motivo], i) => archivio.segnaEsito('u', 'p' + i, 'x', 'uova', status, motivo, null, '2026-12-22'));
  const generatore = creaGeneratoreApp({
    env: { QUADRIO_GENERATORE_PYTHON: '1', QUADRIO_GENERATORE_SALVA_LOCALE: '1' }, archivio,
    fotografia: { fotografia: 'f', fotografia_sha256: 'x' }, adesso: () => new Date('2026-12-22T10:00:00'),
    leggiSaltati: async () => saltati,
    leggiDati: async () => ({ utente: { sex: 'F', birth_year: 1990, height_cm: 170, diet: 'onnivoro', goal: 'mantenimento' },
      peso_kg: 70, target: { id: 't', kcal: 2000 }, vincoli: [] }),
    servizio: { richiedi: async r => { chiamate.push(r); return { esito: 'nessun_piano', motivo: {} }; } },
  });
  return { generatore, chiamate };
}
const no = { dish_id: 'uova', esito: 'non_piaciuto' };

test('i «non mi piace» arrivano alla generazione, gli altri motivi no', async () => {
  const { generatore, chiamate } = app({ esiti: [['saltato', 'gusto'], ['saltato', 'gusto'],
    ['saltato', 'fuori_casa'], ['saltato', 'tempo'], ['modificato', null]] });
  await generatore.genera('u', {});
  assert.deepEqual(chiamate[0].storico_esiti, [no, no]);
});

test('contano anche i «non mi piace» del generatore vecchio, e valgono per mangio fuori', async () => {
  const { generatore, chiamate } = app({ saltati: { uova: 1 }, esiti: [['saltato', 'gusto']] });
  await generatore.genera('u', { operazione: 'cambia_pasto', piano_corrente: { giorni: [] }, oggi: 1, giorno: 4, pasto: 'cena' });
  assert.deepEqual(chiamate[0].storico_esiti, [no, no]);
  assert.deepEqual(await generatore.storico('u'), [no, no]);
});
