// Esportazione offline dalla fotografia congelata; nessun database.
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'../..'),file=path.join(root,'banco/catalogo/2026-11-03-2F.json');
const {indici,gruppoIngrediente}=require('../../banco/catalogo');
const {gruppoDaRegex}=require('../../genera');
const bytes=fs.readFileSync(file),idx=indici(JSON.parse(bytes));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const out={fotografia_sha256:sha(bytes),fonti:Object.fromEntries(['banco/catalogo.js','gruppi-porzioni.js','genera.js'].map(p=>[p,sha(fs.readFileSync(path.join(root,p)))])),alimenti:{}};
for(const [id,f]of idx.alimenti)out.alimenti[id]={gruppo:gruppoIngrediente(f,idx.categorie[id]),gruppo_regex:gruppoDaRegex([{nome:f.name||'',grams:40}])};
const dst=path.join(__dirname,'../dati',`classificazione-${out.fotografia_sha256}.json`);fs.mkdirSync(path.dirname(dst),{recursive:true});fs.writeFileSync(dst,JSON.stringify(out,null,2)+'\n');
console.log('Classificazione esportata: '+idx.alimenti.size+' alimenti, SHA fotografia '+out.fotografia_sha256);
