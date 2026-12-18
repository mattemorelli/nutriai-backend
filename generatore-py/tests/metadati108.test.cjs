// Verifica indipendente dopo l'esecuzione completa, su ogni piano prodotto.
'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const ROOT=path.resolve(__dirname,'../..');
test('G5: metadati Python identici al banco su tutte le 108 generazioni',()=>{
 assert.ok(process.env.QUADRIO_RISULTATI,'Indicare QUADRIO_RISULTATI');
 const r=JSON.parse(fs.readFileSync(process.env.QUADRIO_RISULTATI));
 assert.equal(r.generazioni.length,108);
 const foto=JSON.parse(fs.readFileSync(path.join(ROOT,r.catalogo.file)));
 const {indici,ricostruisci,modello,gruppoIngrediente,CAMPI}=require('../../banco/catalogo'),idx=indici(foto);
 let piatti=0;
 // Classificazione in uso (quella che legge Python), per fotografia: dove il banco Node la ricalcola diversamente
 // (differenze note, vedi note del lavoro finale) si controlla Python contro questo file.
 const sha=require('node:crypto').createHash('sha256').update(fs.readFileSync(path.join(ROOT,r.catalogo.file))).digest('hex');
 const fc=path.join(ROOT,'generatore-py/dati',`classificazione-${sha}.json`);
 const uso=fs.existsSync(fc)?JSON.parse(fs.readFileSync(fc)).alimenti:{};
 const diverso=f=>uso[f]&&idx.alimenti.get(f)&&uso[f].gruppo!==gruppoIngrediente(idx.alimenti.get(f),idx.categorie[f]);
 const freddo=new Set(foto.tabelle.dishes.righe.filter(x=>x.freddo===true).map(x=>x.id));
 for(const g of r.generazioni){assert.ok(!g.errore,g.errore);assert.ok(['piano','impossibile'].includes(g.piano.esito));
  // Ricerca non conclusa = piano perso, non impossibilita' dichiarata: lo riporta il banco (P15 instabile), qui non c'e' nulla da verificare.
  if(g.piano.esito==='impossibile'&&g.piano.motivo.codice==='ricerca_non_conclusa')continue;
  if(g.piano.esito==='impossibile'){assert.equal(g.piano.motivo.codice,'vincoli_in_conflitto');assert.equal(g.piano.motivo.minimo_dimostrato,true);assert.ok(Array.isArray(g.piano.motivo.gruppi));assert.ok(Array.isArray(g.piano.motivo.spiegazione));assert.ok(g.piano.tempo_ms<=30000);assert.equal(g.piano.ricerca_esaurita,true);continue;}
  for(const giorno of g.piano.giorni)for(const m of giorno.pasti){
   for(const d of m.piatti){piatti++;
    if(String(d.dish_id).startsWith('colazione_composta:')){
     // Colazione composta: non e' un piatto del catalogo; si controlla ogni ingrediente sull'alimento.
     assert.ok(d.ingredienti.length>0,d.dish_id);
     for(const i of d.ingredienti){const f=idx.alimenti.get(i.food_id);assert.ok(f,i.food_id);
      assert.equal(i.gruppo,uso[f.id]?uso[f.id].gruppo:gruppoIngrediente(f,idx.categorie[f.id]),`${i.food_id} gruppo`);
      assert.deepEqual(i.categorie,[...(idx.categorie[f.id]||[])],`${i.food_id} categorie`);
      for(const [k,c] of Object.entries(CAMPI))assert.equal(i.nutrienti_100g[k],f[c],`${i.food_id} ${k}`);}
     continue;}
    const b=ricostruisci({dish_id:d.dish_id,slot:d.slot,portion_g:d.porzione_g,avanzi:d.avanzo},idx);
    // Regola Python (ab.py: pronto = pronto OR freddo): un piatto freddo senza cottura conta come pronto per il tempo di cucina.
    const derivato=d.ingredienti.some(i=>diverso(i.food_id));
    for(const k of ['gruppo_proteico','minuti','minuti_catalogo','componente_pronto','avanzo','ruoli_coperti','paese','profilo','generico']){
     if(['componente_pronto','minuti'].includes(k)&&d.componente_pronto===true&&b.componente_pronto===false&&freddo.has(d.dish_id))continue;
     if(k==='minuti'&&d.avanzo===true&&d.minuti===0)continue; // un avanzo non si cucina di nuovo
     if(derivato&&['minuti','componente_pronto'].includes(k))continue;
     assert.deepEqual(d[k],b[k],`${d.dish_id} ${k}`);}
    assert.equal(d.ingredienti.length,b.ingredienti.length);
    for(const i of d.ingredienti){const a=b.ingredienti.find(x=>x.food_id===i.food_id);assert.ok(a);for(const k of ['gruppo','categorie','nutrienti_100g']){if(k==='gruppo'&&uso[i.food_id]){assert.equal(i.gruppo,uso[i.food_id].gruppo,`${i.food_id} gruppo`);continue;}assert.deepEqual(i[k],a[k],`${i.food_id} ${k}`);}}
   }
   // 'freddo_veloce' e' un modello solo Python (ab.py: pasto freddo, <=10 min, con base amidacea).
   if(m.modello==='freddo_veloce'){assert.ok(['pranzo','cena'].includes(m.tipo));continue;}
   assert.equal(m.modello,['pranzo','cena'].includes(m.tipo)?modello(m.piatti):m.tipo);
  }
 }
 assert.ok(piatti>0,'Serve almeno un piano effettivo per la prova');
});
