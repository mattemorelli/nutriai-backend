'use strict';
// Tutti i test del progetto, uno dopo l'altro: molti misurano il tempo e insieme si disturbano.
// Uso: node banco/prove-complete.js [python|node]
const fs = require('node:fs');
const path = require('node:path');
const {spawnSync} = require('node:child_process');
const {ROOT} = require('./util');
const PY = path.join(ROOT, 'generatore-py');
const solo = process.argv[2];
const env = {...process.env, QUADRIO_GENERATORE_PYTHON:'0', QUADRIO_GENERATORE_SALVA_LOCALE:'0', QUADRIO_GENERATORE_OMBRA:'0'};
const elenca = (dir, re) => fs.readdirSync(path.join(ROOT, dir)).filter(f => re.test(f)).sort().map(f => path.join(dir, f));
let rossi = 0;
function lancia(nome, comando, args, cwd) {
  const t = Date.now(), r = spawnSync(comando, args, {cwd, env, encoding:'utf8', maxBuffer:1<<28});
  const testo = (r.stdout || '')+(r.stderr || '');
  if (r.status !== 0) { rossi++; console.log(testo.split('\n').slice(-80).join('\n')); }
  const esito = testo.split('\n').filter(x => /(\d+ (passed|failed|deselected|error))|^ℹ (pass|fail|skipped) /.test(x)).join(' ');
  console.log(`${r.status === 0 ? 'OK' : 'ROSSO'} ${nome} ${Math.round((Date.now()-t)/1000)}s ${esito}`);
}
if (solo !== 'node') for (const f of elenca('generatore-py/tests', /^test_.*\.py$/))
  lancia(path.basename(f), path.join(PY, '.venv/bin/python'), ['-B','-m','pytest','-q','-p','no:cacheprovider','tests/'+path.basename(f)], PY);
if (solo !== 'python') for (const f of [...elenca('test', /\.test\.js$/), ...elenca('banco/test', /\.test\.c?js$/),
  ...elenca('generatore-py/tests', /^(adattatore|quote|h4)\.test\.cjs$/)]) lancia(f, process.execPath, ['--test', f], ROOT);
console.log(rossi ? `ROSSO: ${rossi} file con problemi` : 'TUTTO VERDE');
process.exitCode = rossi ? 1 : 0;
