'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const ROOT = path.resolve(__dirname, '..');
function dataIt(date = new Date()) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('sv-SE', {timeZone:'Europe/Rome',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(date).map(x=>[x.type,x.value]));
  return {giorno:`${p.year}-${p.month}-${p.day}`,ora:`${p.hour}${p.minute}`};
}
const sha = value => crypto.createHash('sha256').update(value).digest('hex');
function scriviJson(file, value) { fs.writeFileSync(file, JSON.stringify(value,null,2)+'\n', {flag:'wx'}); }
function carica(file) { return JSON.parse(fs.readFileSync(file,'utf8')); }
module.exports = {ROOT,dataIt,sha,scriviJson,carica};
