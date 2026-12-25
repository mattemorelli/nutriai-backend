'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), path = require('node:path');
const {conta} = require('../esame');
const {ROOT, carica} = require('../util');

const piano = () => carica(path.join(__dirname, 'dati-esame-P01.json')).piano;
const profilo = require('../profili.json').find(p => p.id === 'P01');
const risultato = (p, violazioni = []) => ({banco:'tutti', commit:'prova', attese:1, catalogo:'banco/catalogo/2026-12-24-piatti-nuovi.json',
  corse:[{nome:'P01/101', profilo, piano:p, ms:5000, violazioni}]});

test('i criteri si ricalcolano dal piano grezzo, anche se il file dice zero violazioni', async () => {
  const buono = await conta(risultato(piano()));
  assert.equal(buono.violazioni, 0, buono.casi.join('\n'));
  const guasto = piano();
  guasto.giorni[0].pasti[0].piatti[0].ingredienti[0].grammi *= 3;
  assert.equal((await conta(risultato(guasto))).violazioni, 1);
});

test('una violazione salvata dal banco non sparisce', async () => {
  assert.equal((await conta(risultato(piano(), [{criterio:'budget'}]))).violazioni, 1);
});
