'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {ROOT,carica,sha} = require('../util');
const catalogo = require('../catalogo-corrente');
const adattatore = require('../adattatori/python-due-fasi');
const criteri = require('../criteri-calendario');

test('il lanciatore del calendario verifica il codice della fotografia', async t => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),'banco-calendario-'));
  const fotografia = path.join(dir,'fotografia.json');
  const checkpoint = path.join(dir,'checkpoint.json');
  const variabile = 'QUADRIO_CALENDARIO_SCELTA';
  const sceltaPrima = process.env[variabile];
  t.after(() => {
    if (sceltaPrima===undefined) delete process.env[variabile];
    else process.env[variabile] = sceltaPrima;
    fs.rmSync(dir,{recursive:true,force:true});
  });
  t.mock.method(catalogo,'fotografiaCorrente',() => fotografia);
  const genera = t.mock.method(adattatore,'genera',async () => ({tempo_ms:0}));
  t.mock.method(criteri,'valuta',() => ({esito:'PASSA',violazioni:[]}));
  const {esegui} = require('../esegui-calendario');
  const file = 'banco/util.js';
  const hash = sha(fs.readFileSync(path.join(ROOT,file)));
  const riprendi = ['--riprendi',dir];

  function prepara(hashFotografia) {
    const contenuto = JSON.stringify({codice:{[file]:hashFotografia}});
    fs.writeFileSync(fotografia,contenuto);
    const r = {adattatore:'python-due-fasi',variabile,catalogo:path.relative(ROOT,fotografia),
      sha256:sha(contenuto),commit:execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT,encoding:'utf8'}).trim(),
      config:{profili:['P01'],scelte:['tutti'],semi:[101]},corse:[]};
    fs.writeFileSync(checkpoint,JSON.stringify(r));
    return r;
  }

  await t.test('con hash coincidente, la corsa parte', async () => {
    prepara(hash);
    await esegui(riprendi);
    assert.equal(genera.mock.callCount(),1);
    assert.equal(carica(checkpoint).corse[0].esito,'PASSA');
  });

  await t.test('con hash alterato, nessuna corsa parte, anche in ripresa', async () => {
    const alterato = (hash[0]==='0' ? '1' : '0')+hash.slice(1);
    const r = prepara(alterato);
    genera.mock.resetCalls();
    const errore = {name:'Error',message:'Codice diverso dalla fotografia: '+file};
    await assert.rejects(esegui(riprendi),errore);
    await assert.rejects(esegui([]),errore);
    assert.equal(genera.mock.callCount(),0);
    assert.deepEqual(carica(checkpoint),r);
  });
});
