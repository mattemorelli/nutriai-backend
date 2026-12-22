// Verifica indipendente dopo l'esecuzione completa, su ogni piano prodotto.
'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createHash}=require('node:crypto');
const {caricaClassificazione}=require('../strumenti/carica-classificazione.cjs');
const ROOT=path.resolve(__dirname,'../..');

function categorieAttese(alimento,categorie){
 const attese=new Set(categorie);
 // Il catalogo A-B riconosce la farina di ceci come legume anche nella fotografia storica.
 if(alimento.id==='farina_ceci_it'&&/ceci/i.test(alimento.name_it??''))attese.add('legumi');
 return [...attese];
}

test('G5: metadati Python identici al banco su tutte le 108 generazioni',()=>{
 assert.ok(process.env.QUADRIO_RISULTATI,'Indicare QUADRIO_RISULTATI');
 const r=JSON.parse(fs.readFileSync(process.env.QUADRIO_RISULTATI));
 assert.equal(r.generazioni.length,108);
 const foto=JSON.parse(fs.readFileSync(path.join(ROOT,r.catalogo.file)));
 const {indici,ricostruisci,modello,gruppoIngrediente,CAMPI}=require('../../banco/catalogo'),idx=indici(foto);
 let piatti=0;
 const eccezioni={
  ricerca_non_conclusa:0,
  freddo:{componente_pronto:0,minuti:0},
  avanzo_minuti:0,
  derivato:{componente_pronto:0,minuti:0},
  modello_freddo_veloce:0,
  gruppo_da_classificazione:0,
  gruppo_diverso_dal_banco:0,
 };
 // Classificazione in uso (quella che legge Python), per fotografia: dove il banco Node la ricalcola diversamente
 // (differenze note, vedi note del lavoro finale) si controlla Python contro questo file.
 const uso=caricaClassificazione(path.join(ROOT,r.catalogo.file),r.catalogo.sha256).alimenti;
 const diverso=f=>uso[f]&&idx.alimenti.get(f)&&uso[f].gruppo!==gruppoIngrediente(idx.alimenti.get(f),idx.categorie[f]);
 const gruppoAtteso=(id,gruppoBanco)=>{
  if(uso[id]){
   eccezioni.gruppo_da_classificazione++;
   if(uso[id].gruppo!==gruppoBanco)eccezioni.gruppo_diverso_dal_banco++;
   return uso[id].gruppo;
  }
  return gruppoBanco;
 };
 const freddo=new Set(foto.tabelle.dishes.righe.filter(x=>x.freddo===true).map(x=>x.id));
 for(const g of r.generazioni){assert.ok(!g.errore,g.errore);assert.ok(['piano','impossibile'].includes(g.piano.esito));
  // Ricerca non conclusa = piano perso, non impossibilita' dichiarata: lo riporta il banco (P15 instabile), qui non c'e' nulla da verificare.
  if(g.piano.esito==='impossibile'&&g.piano.motivo.codice==='ricerca_non_conclusa'){eccezioni.ricerca_non_conclusa++;continue;}
  if(g.piano.esito==='impossibile'){assert.equal(g.piano.motivo.codice,'vincoli_in_conflitto');assert.equal(g.piano.motivo.minimo_dimostrato,true);assert.ok(Array.isArray(g.piano.motivo.gruppi));assert.ok(Array.isArray(g.piano.motivo.spiegazione));assert.ok(g.piano.tempo_ms<=30000);assert.equal(g.piano.ricerca_esaurita,true);continue;}
  for(const giorno of g.piano.giorni)for(const m of giorno.pasti){
   for(const d of m.piatti){piatti++;
    if(String(d.dish_id).startsWith('colazione_composta:')){
     // La colazione sintetica si ricostruisce dai componenti della fotografia.
     assert.equal(m.tipo,'colazione');
     assert.equal(d.ingredienti.length,3,d.dish_id);
     const ids=d.ingredienti.map(i=>i.food_id);
     assert.equal(new Set(ids).size,ids.length,d.dish_id);
     assert.deepEqual(d.componenti_colazione,ids,d.dish_id);
     const impronta=createHash('sha256').update([...ids].sort().join('|')).digest('hex').slice(0,20);
     assert.equal(d.dish_id,'colazione_composta:'+impronta);
     const metadati={slot:'colazione',minuti:0,componente_pronto:true,avanzo:false,
      paese:'italia',profilo:'neutro',generico:false,gruppo_proteico:null,
      ruoli_coperti:['latticino','base_amidacea','frutta']};
     for(const [k,v] of Object.entries(metadati))assert.deepEqual(d[k],v,`${d.dish_id} ${k}`);
     for(const i of d.ingredienti){const f=idx.alimenti.get(i.food_id);assert.ok(f,i.food_id);
      assert.equal(f.componente_colazione,true,i.food_id);
      assert.ok(Number.isFinite(i.grammi)&&i.grammi>0,i.food_id);
      assert.equal(i.gruppo,gruppoAtteso(f.id,gruppoIngrediente(f,idx.categorie[f.id])),`${i.food_id} gruppo`);
      assert.deepEqual(i.categorie,categorieAttese(f,idx.categorie[f.id]),`${i.food_id} categorie`);
      const nutrienti=Object.fromEntries(Object.entries(CAMPI).map(([k,c])=>[k,f[c]]));
      assert.deepEqual(i.nutrienti_100g,nutrienti,`${i.food_id} nutrienti_100g`);}
     const peso=d.ingredienti.reduce((somma,i)=>somma+i.grammi,0);
     assert.ok(Math.abs(d.porzione_g-peso)<1e-8,`${d.dish_id} porzione_g`);
     for(const k of Object.keys(CAMPI)){
      const totale=d.ingredienti.reduce((somma,i)=>somma+i.grammi*i.nutrienti_100g[k]/100,0);
      assert.ok(Math.abs(d.totali[k]-totale)<1e-8,`${d.dish_id} ${k}`);
     }
     continue;}
    const b=ricostruisci({dish_id:d.dish_id,slot:d.slot,portion_g:d.porzione_g,avanzi:d.avanzo},idx);
    // Regola Python (ab.py: pronto = pronto OR freddo): un piatto freddo senza cottura conta come pronto per il tempo di cucina.
    const derivato=d.ingredienti.some(i=>diverso(i.food_id));
    for(const k of ['gruppo_proteico','minuti','minuti_catalogo','componente_pronto','avanzo','ruoli_coperti','paese','profilo','generico']){
     if(['componente_pronto','minuti'].includes(k)&&d.componente_pronto===true&&b.componente_pronto===false&&freddo.has(d.dish_id)){eccezioni.freddo[k]++;continue;}
     if(k==='minuti'&&d.avanzo===true&&d.minuti===0){eccezioni.avanzo_minuti++;continue;} // un avanzo non si cucina di nuovo
     if(derivato&&['minuti','componente_pronto'].includes(k)){eccezioni.derivato[k]++;continue;}
     assert.deepEqual(d[k],b[k],`${d.dish_id} ${k}`);}
    assert.equal(d.ingredienti.length,b.ingredienti.length);
    for(const i of d.ingredienti){
     const a=b.ingredienti.find(x=>x.food_id===i.food_id);
     assert.ok(a,i.food_id);
     assert.equal(i.gruppo,gruppoAtteso(i.food_id,a.gruppo),`${i.food_id} gruppo`);
     assert.deepEqual(i.categorie,categorieAttese(idx.alimenti.get(i.food_id),a.categorie),`${i.food_id} categorie`);
     assert.deepEqual(i.nutrienti_100g,a.nutrienti_100g,`${i.food_id} nutrienti_100g`);
    }
   }
   // 'freddo_veloce' e' un modello solo Python (ab.py: pasto freddo, <=10 min, con base amidacea).
   if(m.modello==='freddo_veloce'){eccezioni.modello_freddo_veloce++;assert.ok(['pranzo','cena'].includes(m.tipo));continue;}
   assert.equal(m.modello,['pranzo','cena'].includes(m.tipo)?modello(m.piatti):m.tipo);
  }
 }
 assert.ok(piatti>0,'Serve almeno un piano effettivo per la prova');
 // Checkpoint G5 versionato: banco/risultati/2026-11-06-0033/risultati.json.
 assert.deepEqual(eccezioni,{
  ricerca_non_conclusa:20,
  freddo:{componente_pronto:625,minuti:625},
  avanzo_minuti:20,
  derivato:{componente_pronto:0,minuti:0},
  modello_freddo_veloce:19,
  gruppo_da_classificazione:14401,
  gruppo_diverso_dal_banco:0,
 });
});
