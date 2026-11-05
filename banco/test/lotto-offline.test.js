'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const {valida,ruoli}=require('../../generatore-py/strumenti/valida-lotto-offline.cjs');
const ROOT=path.resolve(__dirname,'../..'),foto=JSON.parse(fs.readFileSync(path.join(ROOT,'banco/catalogo/2026-11-05-2G.json')));
const{fixture:creaFixture}=require('./supporto/lotto-offline.cjs');
const fixture=()=>creaFixture(foto,ROOT);

test('lotto passa Cook,ruoli e voto originali con zero connessioni',async()=>{const r=await valida({fotografia:foto,lotto:[fixture()],root:ROOT});assert.equal(r.ok,true,JSON.stringify(r.risultati));assert.equal(r.connessioni_database,0);assert.equal(r.cook.connessioni_database,0);});
test('food_id inventato e ingrediente del titolo assente vengono rifiutati',async()=>{const d=fixture();d.ingredienti[0].food_id='inventato';const r=await valida({fotografia:foto,lotto:[d],root:ROOT});assert.equal(r.ok,false);assert.ok(r.risultati[0].errori.some(x=>x.includes('sconosciuto')));});
test('nome duplicato nello stesso paese e più azioni sono rifiutati',async()=>{const d=fixture();d.steps[0]='Scola i cannellini e taglia i pomodorini per 1 min, perché servano pronti alla composizione del piatto.';const d2={...structuredClone(d),id:'b1908acf-a91f-5fd0-a677-8745ad0cde5d'};const r=await valida({fotografia:foto,lotto:[d,d2],root:ROOT});assert.equal(r.ok,false);assert.ok(r.risultati[0].errori.some(x=>x.includes('sola azione')));assert.ok(r.risultati[1].errori.some(x=>x.includes('duplicato')));});
test('ruoli falsati e ingrediente nel titolo assente sono rifiutati',async()=>{const d=fixture();d.ruoli_coperti=[];d.controlli_autore.titolo_ingredienti.cipolla=['aglio_it'];const r=await valida({fotografia:foto,lotto:[d],root:ROOT});assert.equal(r.ok,false);assert.ok(r.risultati[0].errori.some(x=>x.includes('regola9')));assert.ok(r.risultati[0].errori.some(x=>x.includes('titolo assente')));});

test('mappa del titolo non può associare cannellini a pomodori presenti',async()=>{const d=fixture();d.controlli_autore.titolo_ingredienti.cannellini=['pomodorini_it'];const before=JSON.stringify(foto);const r=await valida({fotografia:foto,lotto:[d],root:ROOT});assert.equal(r.ok,false);assert.ok(r.risultati[0].errori.some(x=>x.includes('non corrisponde')));assert.equal(JSON.stringify(foto),before);});

test('flag allergene incoerente è rifiutato anche con ingredienti noti',async()=>{const d=fixture();d.contiene_glutine=true;const r=await valida({fotografia:foto,lotto:[d],root:ROOT});assert.equal(r.ok,false);assert.ok(r.risultati[0].errori.includes('Flag allergene incoerente:contiene_glutine'));});
