'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..');
test('H4: P31 esclusione assoluta INFEASIBLE per tre semi, anche con minimo legumi mantenuto a zero',async()=>{
 const {genera}=require('../../banco/adattatori/python'),{assettoQuote}=require('../../banco/criteri');
 const originale=require('../../banco/profili.json').find(p=>p.id==='P31'),foto=path.join(ROOT,'banco/catalogo/2026-11-03-2F.json');
 const prove=[];
 for(const variante of ['assoluto','assoluto_minimo_zero'])for(const seme of [101,202,303]){
  const profilo=structuredClone(originale);for(const v of profilo.vincoli)if(v.tipo==='non_gradito'&&v.categoria==='legumi')v.severita='assoluto';
  // Verifica aggiuntiva più permissiva: l'esclusione assoluta resta, mentre
  // la voce preferibile duplicata mantiene il minimo a zero. Evita una prova
  // banale dovuta al solo ripristino del minimo ordinario di due pasti.
  if(variante==='assoluto_minimo_zero')profilo.vincoli.push(structuredClone(originale.vincoli.find(v=>v.categoria==='legumi')));
  const limiti=assettoQuote(profilo).limiti;
  assert.equal(limiti.legumi.min,variante==='assoluto_minimo_zero'?0:2);
  const piano=await genera({profilo,seme,fotografia:foto});
  assert.equal(piano.esito,'impossibile');assert.equal(piano.motivo.codice,'INFEASIBLE');assert.equal(piano.ricerca_esaurita,true);assert.ok(piano.tempo_ms<=10000);
  prove.push({profilo:'P31',variante,seme,input:profilo,limiti,piano});
 }
 if(process.env.QUADRIO_PROVE_H4){
  const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
  const dir=path.join(ROOT,'generatore-py/quadrio_gen');
  fs.writeFileSync(process.env.QUADRIO_PROVE_H4,JSON.stringify({fonte:'test H4; nessun profilo persistente modificato',fotografia_sha256:sha(foto),codice_sha256:Object.fromEntries(fs.readdirSync(dir).filter(f=>f.endsWith('.py')).map(f=>[f,sha(path.join(dir,f))])),prove},null,2)+'\n');
 }
});
