'use strict';
// Stesso banco e stessi criteri. Un limite di spazio interrompe la prova,
// conserva il checkpoint e non trasforma casi non eseguiti in risultati.
const fs = require('node:fs');
const path = require('node:path');
const ROOT = path.resolve(__dirname, '../..');
const RESULTS = path.join(ROOT, 'banco/risultati');
const MiB = 1024 * 1024;
const LIMITS = Object.freeze({file: 32 * MiB, directory: 96 * MiB, reserve: 512 * MiB});
function verificaQuota({bytes, existingBytes, directoryBytes, freeBytes}, limits = LIMITS) {
  if (bytes > limits.file) throw Error('SPAZIO_LIMITATO: file oltre32MiB');
  if (directoryBytes - existingBytes + bytes > limits.directory) throw Error('SPAZIO_LIMITATO: archivio oltre96MiB');
  if (freeBytes - bytes < limits.reserve) throw Error('SPAZIO_LIMITATO: riserva512MiB non garantita');
}
function installa() {
  const write = fs.writeFileSync.bind(fs), mkdir = fs.mkdirSync.bind(fs);
  const created = new Set();
  const directoryBytes = dir => fs.readdirSync(dir, {withFileTypes: true}).reduce((sum, f) => sum + (f.isFile() ? fs.statSync(path.join(dir, f.name)).size : 0), 0);
  fs.mkdirSync = function (name, ...args) {
    const target = path.resolve(String(name));
    if (path.dirname(target) !== RESULTS || fs.existsSync(target)) throw Error('SPAZIO_LIMITATO: solo una nuova cartella risultati');
    const result = mkdir(name, ...args); created.add(target); return result;
  };
  fs.writeFileSync = function (name, data, options) {
    if (typeof name !== 'string') throw Error('SPAZIO_LIMITATO: percorso richiesto');
    const target = path.resolve(name), dir = path.dirname(target);
    if (!created.has(dir)) throw Error('SPAZIO_LIMITATO: scrittura fuori dal nuovo archivio');
    const bytes = Buffer.isBuffer(data) ? data.length : Buffer.byteLength(data, typeof options === 'string' ? options : options?.encoding || 'utf8');
    const stat = fs.statfsSync(dir, {bigint: true});
    verificaQuota({bytes, existingBytes: fs.existsSync(target) ? fs.statSync(target).size : 0,
                   directoryBytes: directoryBytes(dir), freeBytes: Number(stat.bavail * stat.bsize)});
    return write(name, data, options);
  };
  return () => {fs.writeFileSync = write; fs.mkdirSync = mkdir;};
}
async function main(args) {
  const stat = fs.statfsSync(RESULTS, {bigint: true});
  if (Number(stat.bavail * stat.bsize) < LIMITS.reserve + LIMITS.directory) throw Error('SPAZIO_LIMITATO: spazio iniziale insufficiente');
  const restore = installa();
  try {await require('../../banco/esegui').main(args);} finally {restore();}
}
if (require.main === module) main(process.argv.slice(2)).catch(e => {console.error(e.stack || String(e)); process.exitCode = 1;});
module.exports = {verificaQuota, LIMITS};
