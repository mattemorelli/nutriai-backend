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

test('sola colazione con pochi nutrienti: avviso a parte solo nei tre casi decisi il 26/12', async () => {
  const evita = (...x) => x.map(categoria => ({categoria, tipo:'allergia', severita:'assoluto'}));
  const caso = (campi, motivo) => ({banco:'scelte', commit:'prova', attese:1, corse:[{nome:'x', scelta:'solo_colazione', ms:1000, violazioni:[],
    profilo:{...profilo, dieta:'onnivoro', ...campi}, piano:{esito:'impossibile', stato_ricerca:'impossibilita_dimostrata',
      motivo:{codice:'COLAZIONE_POCHI_NUTRIENTI', mancano:[{nutriente:'proteine', massimo:5, minimo:8}], ...motivo}}}]});
  const esito = async (...x) => { const r = await conta(caso(...x)); return [r.con_avviso, r.senza_piano]; };
  const tre = evita('glutine', 'lattosio', 'soia');
  for (const campi of [{kcal:2800, vincoli:tre}, {kcal:2800, vincoli:[...tre, ...evita('uova')]},
    {kcal:3000, dieta:'vegano', vincoli:evita('glutine', 'soia')}, {kcal:1450, dieta:'vegano', vincoli:evita('glutine')},
    {kcal:4300, dieta:'vegano', vincoli:evita('glutine', 'frutta_guscio')}, {kcal:1278, vincoli:evita('glutine', 'frutta_guscio')}])
    assert.deepEqual(await esito(campi), [1, 0], JSON.stringify(campi));
  for (const campi of [{kcal:2800, vincoli:evita('glutine', 'lattosio')}, {kcal:1278, dieta:'vegano', vincoli:evita('glutine')},
    {kcal:2000, vincoli:evita('glutine', 'frutta_guscio')}, {kcal:1278, dieta:'vegetariano', vincoli:evita('glutine', 'frutta_guscio')}])
    assert.deepEqual(await esito(campi), [0, 1], JSON.stringify(campi));
  assert.deepEqual(await esito({kcal:2800, vincoli:tre}, {mancano:[{nutriente:'proteine', massimo:9, minimo:8}]}), [0, 1]);
  assert.deepEqual(await esito({kcal:2800, vincoli:tre}, {codice:'VINCOLI_INCOMPATIBILI'}), [0, 1]);
});
test('sola colazione da 5.000 kcal: avviso contato a parte solo per il caso deciso', async () => {
  const vincoli = ['glutine', 'lattosio', 'uova'].map(categoria => ({categoria, tipo:'allergia', severita:'assoluto'}));
  const caso = campi => ({banco:'scelte', commit:'prova', attese:1, corse:[{nome:'x', scelta:'solo_colazione', ms:1000, violazioni:[],
    profilo:{...profilo, kcal:5000, vincoli, ...campi}, piano:{esito:'impossibile', stato_ricerca:'impossibilita_dimostrata',
      motivo:{codice:'COLAZIONE_NON_BASTA', kcal_massime_colazione:741, kcal_minime_colazione:750}}}]});
  const deciso = await conta(caso());
  assert.deepEqual([deciso.con_avviso, deciso.senza_piano], [1, 0]);
  for (const altro of [{kcal:4900}, {vincoli:vincoli.slice(0, 2)}, {dieta:'vegetariano'},
    {vincoli:[...vincoli, {categoria:'pesce', tipo:'allergia', severita:'assoluto'}]}]) {
    const r = await conta(caso(altro));
    assert.deepEqual([r.con_avviso, r.senza_piano], [0, 1]);
  }
});
