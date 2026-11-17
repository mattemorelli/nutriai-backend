'use strict';
const fs = require('node:fs');
console.log = (...args) => console.error(...args);
const { valuta } = require('../banco/criteri');
const { carica } = require('../banco/util');
const richiesta = JSON.parse(fs.readFileSync(0, 'utf8'));
const piano = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
valuta(piano, richiesta.profilo, carica(richiesta.fotografia))
  .then(verdetto => process.stdout.write(JSON.stringify(verdetto)))
  .catch(e => { console.error(e); process.exitCode = 1; });
