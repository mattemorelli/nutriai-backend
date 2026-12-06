#!/usr/bin/env node
// Ricalcola la percentuale di avanzamento del generatore dalla tabella della nota
// nel vault e riscrive SOLO le due righe in cima. Nessuna dipendenza.
// Uso: node strumenti/avanzamento-generatore.js [--da "Claude Code"|Codex] [--controlla]
'use strict';
const fs = require('node:fs');

const NOTA = '/Users/matte/Desktop/claude/02 Aree/Generatore — avanzamento.md';
const PESI = new Set([1, 3, 8]);
const VALORE = { 'fatto': 1, 'in corso': 0.5, 'da fare': 0 };

function errore(msg) { console.error('Errore: ' + msg); process.exit(1); }

const args = process.argv.slice(2);
const controlla = args.includes('--controlla');
let da = 'Claude Code';
const i = args.indexOf('--da');
if (i !== -1) {
  if (!args[i + 1]) errore('--da richiede un valore ("Claude Code" o Codex).');
  da = args[i + 1];
}
if (!['Claude Code', 'Codex'].includes(da)) errore('--da deve essere "Claude Code" o Codex, ricevuto: ' + da);

let testo;
try { testo = fs.readFileSync(NOTA, 'utf8'); } catch (e) { errore('impossibile leggere la nota ' + NOTA + ' (' + e.message + ')'); }
const righe = testo.split('\n');

// Tabella: trova l'intestazione "Voce | Peso | Stato | Prova".
const celle = r => r.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(c => c.trim());
const idx = righe.findIndex(r => {
  const c = celle(r);
  return r.trim().startsWith('|') && c.length >= 4 && c[0] === 'Voce' && c[1] === 'Peso' && c[2] === 'Stato' && c[3] === 'Prova';
});
if (idx === -1) errore('tabella con intestazione "Voce | Peso | Stato | Prova" non trovata.');

let somma = 0, pesi = 0, n = 0;
for (let k = idx + 2; k < righe.length && righe[k].trim().startsWith('|'); k++) {
  const c = celle(righe[k]);
  const voce = c[0];
  if (c.length < 4) errore('riga ' + (k + 1) + ' ("' + voce + '"): servono 4 colonne.');
  if (!/^\d+$/.test(c[1]) || !PESI.has(Number(c[1]))) errore('riga ' + (k + 1) + ' ("' + voce + '"): peso "' + c[1] + '" non valido, ammessi 1, 3, 8.');
  if (!(c[2] in VALORE)) errore('riga ' + (k + 1) + ' ("' + voce + '"): stato "' + c[2] + '" non valido, ammessi fatto, in corso, da fare.');
  pesi += Number(c[1]);
  somma += Number(c[1]) * VALORE[c[2]];
  n++;
}
if (n === 0 || pesi === 0) errore('nessuna voce nella tabella.');
const perc = Math.round(somma / pesi * 100);

if (controlla) {
  console.log(perc + '% (' + somma + ' / ' + pesi + ', ' + n + ' voci)');
  process.exit(0);
}

const oggi = new Date();
const data = oggi.getFullYear() + '-' + String(oggi.getMonth() + 1).padStart(2, '0') + '-' + String(oggi.getDate()).padStart(2, '0');
const iT = righe.findIndex(r => /^# Avanzamento: .*$/.test(r));
const iA = righe.findIndex(r => /^Aggiornato: /.test(r));
if (iT === -1) errore('riga "# Avanzamento: XX%" non trovata.');
if (iA === -1) errore('riga "Aggiornato: ..." non trovata.');
righe[iT] = '# Avanzamento: ' + perc + '%';
righe[iA] = 'Aggiornato: ' + data + ' — da ' + da;
const nuovo = righe.join('\n');
if (nuovo !== testo) fs.writeFileSync(NOTA, nuovo);
console.log(perc + '% (' + somma + ' / ' + pesi + ', ' + n + ' voci), aggiornato ' + data + ' da ' + da);
