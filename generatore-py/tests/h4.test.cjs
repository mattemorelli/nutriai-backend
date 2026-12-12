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
  // la voce preferibile duplicata mantiene il minimo a zero. Nel blocco 4 il minimo è zero anche per l’esclusione assoluta;
  // entrambe le varianti storiche restano provate senza allentare il conflitto.
  if(variante==='assoluto_minimo_zero')profilo.vincoli.push(structuredClone(originale.vincoli.find(v=>v.categoria==='legumi')));
  const limiti=assettoQuote(profilo).limiti;
  assert.equal(limiti.legumi.min,0);
  const piano=await genera({profilo,seme,fotografia:foto});
  assert.equal(piano.esito,'impossibile');assert.equal(piano.motivo.codice,'vincoli_in_conflitto');assert.equal(piano.motivo.minimo_dimostrato,true);assert.equal(piano.ricerca_esaurita,true);assert.ok(piano.tempo_ms<=30000);
  prove.push({profilo:'P31',variante,seme,input:profilo,limiti,piano});
 }
 if(process.env.QUADRIO_PROVE_H4){
  const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
  const dir=path.join(ROOT,'generatore-py/quadrio_gen');
  fs.writeFileSync(process.env.QUADRIO_PROVE_H4,JSON.stringify({fonte:'test H4; nessun profilo persistente modificato',fotografia_sha256:sha(foto),codice_sha256:Object.fromEntries(fs.readdirSync(dir).filter(f=>f.endsWith('.py')).map(f=>[f,sha(path.join(dir,f))])),prove},null,2)+'\n');
 }
});
test('H4: P30 senza alcuna portata del gruppo pesce, crostacei e molluschi compresi, per tutti i semi',async()=>{
 const {genera}=require('../../banco/adattatori/python'),{valuta,gruppoQuota}=require('../../banco/criteri'),{indici}=require('../../banco/catalogo');
 const profilo=require('../../banco/profili.json').find(p=>p.id==='P30'),fotografia=require('../../banco/catalogo-corrente').fotografiaCorrente(),foto=JSON.parse(fs.readFileSync(fotografia)),idx=indici(foto),prove=[];
 for(const seme of [101,202,303]){
  const piano=await genera({profilo,seme,fotografia});assert.equal(piano.esito,'piano');assert.ok(piano.tempo_ms<=60000);
  const v=await valuta(piano,profilo,foto);assert.equal(v.esito,'PASSA');assert.equal(v.registrati.non_graditi.length,0);
  for(const g of piano.giorni)for(const m of g.pasti)for(const d of m.piatti){assert.notEqual(gruppoQuota(d,idx),'pesce',d.nome);for(const i of d.ingredienti)assert.ok(!i.categorie.some(c=>['pesce','crostacei','molluschi'].includes(c)),i.nome);}
  prove.push({profilo:'P30',seme,non_graditi_categoria:0,portate_gruppo_pesce:0,tempo_ms:piano.tempo_ms});
 }
 if(process.env.QUADRIO_PROVE_H4){const p=JSON.parse(fs.readFileSync(process.env.QUADRIO_PROVE_H4));p.P30_gruppo_intero=prove;fs.writeFileSync(process.env.QUADRIO_PROVE_H4,JSON.stringify(p,null,2)+'\n');}
});
