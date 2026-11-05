'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),path=require('node:path');
const {crea}=require('../../generatore-py/strumenti/crea-profili-casuali-AB.cjs');
const {datiProfilo}=require('../client-memoria');
const ROOT=path.resolve(__dirname,'../..');
test('Profili sintetici riproducibili con data fissa e seme effettivo',async()=>{
 const a=await crea({n:25,root:ROOT}),b=await crea({n:25,root:ROOT}),c=await crea({n:25,root:ROOT,seed:20261106});assert.deepEqual(a,b);assert.notDeepEqual(a.profiles,c.profiles);assert.equal(Object.keys(a.metadata.hash_fonti).length,3);
});
test('Campione1000 rappresentabile,calorie nel perimetro e sport senza duplicati',async()=>{
 const {profiles,metadata}=await crea({n:1000,root:ROOT});assert.equal(profiles.length,1000);assert.equal(new Set(profiles.map(p=>p.id)).size,1000);
 for(let i=0;i<profiles.length;i++){
  const p=profiles[i],raw=metadata.origine_app[i],d=datiProfilo(p);assert.ok(p.kcal>=1200&&p.kcal<=5000);assert.equal(p.kcal,Math.min(5000,raw.kcal_calcolate_originali));assert.equal(d.energy_targets[0].protein_g_min,raw.proteine_target);assert.ok(p.giorni_cucina.length>0);assert.equal(new Set(raw.training_sessions.map(s=>s.activity)).size,raw.training_sessions.length);assert.ok(p.eta>=18&&p.eta<=100);
 }
 assert.equal(profiles.filter((p,i)=>metadata.origine_app[i].limite_5000_applicato).length,metadata.fuori_perimetro_energetico_ricondotti_a_5000);
});
