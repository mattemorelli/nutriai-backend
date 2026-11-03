'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {assettoQuote}=require('../criteri'),p=require('../profili.json')[0];
function assetto(v){return assettoQuote({...p,kcal:2000,vincoli:[v]});}
for(const tipo of ['allergia','intolleranza','non_gradito'])for(const severita of ['assoluto','preferibile'])test(`4: ${tipo} ${severita} azzera solo minimo omonimo`,()=>{
 const a=assetto({categoria:'pesce',tipo,severita});assert.deepEqual(a.limiti.pesce,{min:0,max:4});
 assert.equal(a.consigliate.legumi,tipo==='non_gradito'?3:6);assert.equal(a.consigliate.pesce,tipo==='non_gradito'?3:0);
});
test('4: alimento singolo e soli crostacei/molluschi non azzerano pesce',()=>{
 for(const v of [{alimento:'170393',tipo:'allergia',severita:'assoluto'},...['crostacei','molluschi'].map(categoria=>({categoria,tipo:'allergia',severita:'assoluto'}))])assert.deepEqual(assetto(v).limiti.pesce,{min:2,max:4});
});
test('4: allergia uova P17, pesce P18 e dieta; nessuna sostituzione duplicata',()=>{
 const p=require('../profili.json');assert.equal(assettoQuote(p.find(x=>x.id==='P17')).limiti.uova.min,0);
 assert.equal(assettoQuote(p.find(x=>x.id==='P18')).limiti.pesce.min,0);
 const a=assettoQuote({...p[0],kcal:2000,dieta:'vegetariano',vincoli:[{tipo:'allergia',categoria:'pesce',severita:'assoluto'}]});assert.deepEqual(a.limiti.pesce,{min:0,max:0});assert.equal(a.consigliate.legumi,9);
});
