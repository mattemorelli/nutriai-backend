'use strict';
const {execFileSync} = require('node:child_process');
const path = require('node:path');

const radicePython = path.resolve(__dirname, '..');

function caricaClassificazione(fotografia, sha256) {
 const codice = [
  'import json, sys',
  'from quadrio_gen.catalogo import carica',
  'json.dump(carica(sys.argv[1], sys.argv[2]).documento_classificazione, sys.stdout)',
 ].join('\n');
 const documento = execFileSync(path.join(radicePython, '.venv/bin/python'),
  ['-B', '-c', codice, path.resolve(fotografia), sha256],
  {cwd: radicePython, encoding: 'utf8'});
 return JSON.parse(documento);
}

module.exports = {caricaClassificazione};
