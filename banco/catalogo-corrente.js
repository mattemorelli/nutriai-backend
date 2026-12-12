'use strict';
// Fotografia corrente del catalogo: unico punto di verità (banco/catalogo-corrente.json).
// Se il file indicato non esiste, errore chiaro: mai un'altra fotografia scelta al suo posto.
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..');
const INDICE = path.join(__dirname, 'catalogo-corrente.json');

function fotografiaCorrente() {
  let indice;
  try {
    indice = JSON.parse(fs.readFileSync(INDICE, 'utf8'));
  } catch (e) {
    throw new Error(`Fotografia corrente illeggibile (${path.relative(ROOT, INDICE)}): ${e.message}`);
  }
  if (typeof indice.file !== 'string' || !indice.file) {
    throw new Error(`Fotografia corrente non indicata in ${path.relative(ROOT, INDICE)}`);
  }
  const percorso = path.resolve(ROOT, indice.file);
  if (!fs.existsSync(percorso)) {
    throw new Error(`Fotografia corrente assente: ${indice.file}. Il banco e il server non ne scelgono un'altra.`);
  }
  return percorso;
}

module.exports = { fotografiaCorrente, INDICE };
