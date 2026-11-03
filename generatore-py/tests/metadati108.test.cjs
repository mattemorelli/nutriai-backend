// Verifica indipendente dopo l'esecuzione completa, su ogni piano prodotto.
'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const ROOT=path.resolve(__dirname,'../..');
test('G5: metadati Python identici al banco su tutte le 108 generazioni',()=>{
 assert.ok(process.env.QUADRIO_RISULTATI,'Indicare QUADRIO_RISULTATI');
 const r=JSON.parse(fs.readFileSync(process.env.QUADRIO_RISULTATI));
 assert.equal(r.generazioni.length,108);
 const foto=JSON.parse(fs.readFileSync(path.join(ROOT,r.catalogo.file)));
 const {indici,ricostruisci,modello}=require('../../banco/catalogo'),idx=indici(foto);
 let piatti=0;
 for(const g of r.generazioni){assert.ok(!g.errore,g.errore);assert.ok(['piano','impossibile'].includes(g.piano.esito));
  if(g.piano.esito==='impossibile'){assert.equal(g.piano.motivo.codice,'vincoli_in_conflitto');assert.equal(g.piano.motivo.minimo_dimostrato,true);assert.ok(Array.isArray(g.piano.motivo.gruppi));assert.ok(Array.isArray(g.piano.motivo.spiegazione));assert.ok(g.piano.tempo_ms<=30000);assert.equal(g.piano.ricerca_esaurita,true);continue;}
  for(const giorno of g.piano.giorni)for(const m of giorno.pasti){
   for(const d of m.piatti){piatti++;
    const b=ricostruisci({dish_id:d.dish_id,slot:d.slot,portion_g:d.porzione_g,avanzi:d.avanzo},idx);
    for(const k of ['gruppo_proteico','minuti','minuti_catalogo','componente_pronto','avanzo','ruoli_coperti','paese','profilo','generico'])assert.deepEqual(d[k],b[k],`${d.dish_id} ${k}`);
    assert.equal(d.ingredienti.length,b.ingredienti.length);
    for(const i of d.ingredienti){const a=b.ingredienti.find(x=>x.food_id===i.food_id);assert.ok(a);for(const k of ['gruppo','categorie','nutrienti_100g'])assert.deepEqual(i[k],a[k],`${i.food_id} ${k}`);}
   }
   assert.equal(m.modello,['pranzo','cena'].includes(m.tipo)?modello(m.piatti):m.tipo);
  }
 }
 assert.ok(piatti>0,'Serve almeno un piano effettivo per la prova');
});
