'use strict';
// Giudica con tutti i criteri i piani scritti da prova-casi.py. Uso: node banco/giudica-prove.js [caso ...]
const fs = require('node:fs');
const path = require('node:path');
const {ROOT, sha, carica} = require('./util');
const {fotografiaCorrente} = require('./catalogo-corrente');
const {valuta: buonSenso} = require('./buon-senso');
const tutti = require('./criteri');
const calendario = require('./criteri-calendario');
const {violazioniBudget} = require('./esegui-persone');
const {listino} = require('./esegui-budget');

(async () => {
  const dir = path.join(ROOT, 'banco/risultati/prova-casi'), file = fotografiaCorrente(), foto = carica(file);
  const contesto = {percorso_fotografia:file, fotografia_sha256:sha(fs.readFileSync(file)), prezzi:listino()};
  const nomi = process.argv.slice(2).map(x => x.replaceAll('/', '_')+'.json');
  for (const n of nomi.length ? nomi : fs.readdirSync(dir).sort()) {
    const {profilo, scelta, piano} = carica(path.join(dir, n));
    if (piano.esito !== 'piano') { console.log(n, 'SENZA PIANO', piano.motivo?.status); process.exitCode = 1; continue; }
    const v = scelta === 'tutti' ? await tutti.valuta(piano, profilo, foto, contesto) : calendario.valuta(profilo, scelta, piano, foto, piano.tempo_ms);
    const conta = {};
    for (const x of [...v.violazioni, ...violazioniBudget(profilo, piano, contesto.prezzi), ...buonSenso(profilo, piano, foto)]) {
      const k = [x.criterio, x.alimento ?? x.messaggio].filter(Boolean).join(' ');
      conta[k] = (conta[k] || 0)+1;
    }
    if (Object.keys(conta).length) process.exitCode = 1;
    console.log(n, piano.gradino.id, (piano.tempo_ms/1000).toFixed(1)+'s', Object.keys(conta).length ? JSON.stringify(conta) : 'OK');
  }
})();
