'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {assettoQuote,gruppoQuota,valuta}=require('../criteri'),soglie=require('../soglie.json'),{indici}=require('../catalogo');
const profili=require('../profili.json'),foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-03-2F.json')));
const {leggiArchivio,confrontaCriterio}=require('./supporto/archivio.cjs');
const {menuDaCatalogo,piattoDaCatalogo}=require('./supporto/menu-catalogo.cjs');
test('3b: limiti interamente congelati e fonte CREA, senza dipendere da QUOTE JS',()=>{
 assert.deepEqual(soglie.criteri.quote.valore,{carne_rossa:{min:0,max:1},carne_bianca:{min:1,max:3},pesce:{min:2,max:4},legumi:{min:2,max:null},uova:{min:1,max:2},formaggi:{min:0,max:3}});
 assert.ok(soglie.criteri.quote.fonte.includes('CREA 2018'));
 assert.ok(soglie.criteri.quote.fonte.includes('tabella 9.1'));
 assert.deepEqual(soglie.criteri.quote.crea_porzione_settimana,{carne_rossa:[1,1,1],carne_bianca:[1,2,3],pesce_fresco:[2,2,3],pesce_conservato:[0,1,1],uova_singole:[2,3,4],legumi:[3,3,3],formaggi:[3,3,3]});
});
test('3b: consigliate ai confini calorici e sostituzione vegetariana/pescetariana',()=>{
 const p={...profili[0]};
 for(const [kcal,bianca,pesce,uova] of [[1749,1,2,1],[1750,2,3,1.5],[2250,2,3,1.5],[2251,3,4,2]]){
  const x=assettoQuote({...p,kcal}).consigliate;assert.deepEqual([x.carne_bianca,x.pesce,x.uova],[bianca,pesce,uova]);
 }
 assert.equal(assettoQuote({...p,kcal:2000,dieta:'vegetariano'}).consigliate.legumi,9);
 assert.equal(assettoQuote({...p,kcal:2000,dieta:'pescetariano'}).consigliate.legumi,6);
});
test('3b: gruppo non gradito azzera solo il minimo; singolo alimento non basta',()=>{
 const a=assettoQuote(profili.find(p=>p.id==='P30'));assert.deepEqual(a.limiti.pesce,{min:0,max:4});
 const b=assettoQuote(profili.find(p=>p.id==='P31'));assert.deepEqual(b.limiti.legumi,{min:0,max:null});
 const c=assettoQuote({...profili[0],vincoli:[{tipo:'non_gradito',severita:'preferibile',alimento:'170393'}]});assert.deepEqual(c.limiti.legumi,{min:2,max:null});
});
test('3b: dieta esclusa a zero anche se il massimo ordinario è nullo',()=>{
 const a=assettoQuote({...profili[0],dieta:'vegano'});
 for(const gr of ['carne_rossa','carne_bianca','pesce','uova','formaggi'])assert.deepEqual(a.limiti[gr],{min:0,max:0});
 assert.deepEqual(a.limiti.legumi,{min:2,max:null});
});
test('3b: formaggi richiede ancora di formaggio, latte/yogurt esclusi; quantità di proteina non peso',()=>{
 const f=structuredClone(foto);const foods=f.tabelle.foods.righe;
 function food(id,name,protein,fat){foods.push({id,name,name_it:name,protein_100g:protein,fat_100g:fat,categoria_impatto:'latticini'});}
 food('f-cheese','Parmigiano Reggiano',35,29);food('f-milk','Latte intero',3.5,3.6);food('f-yogurt','Yogurt bianco',4,3);food('f-veg','Zucchine',1,0.5);
 for(const food_id of ['f-cheese','f-milk','f-yogurt'])f.tabelle.categorie_alimenti.righe.push({food_id,categoria:'latticini'});
 const rows=f.tabelle.dish_ingredients.righe;
 for(const [dish,ing] of [['cheese',[['f-cheese',60],['f-veg',300]]],['milk',[['f-milk',300]]],['yogurt',[['f-yogurt',200]]]])for(const [food_id,grams] of ing)rows.push({dish_id:dish,food_id,grams});
 const idx=indici(f);
 assert.equal(gruppoQuota({dish_id:'cheese',gruppo_proteico:'formaggio'},idx),'formaggi');
 for(const dish_id of ['milk','yogurt'])assert.equal(gruppoQuota({dish_id,gruppo_proteico:'formaggio'},idx),null);
});
function pianoQuote(gruppo, frequenza){
 const idx=indici(foto);
 const principali=[...idx.piatti.values()].filter(d=>['primo','secondo'].includes(d.meal_slot)&&
  d.mercati?.includes('it')&&d.ruoli_coperti?.includes('proteina_principale'));
 const classificati=principali.map(d=>[d,gruppoQuota(piattoDaCatalogo(idx,d),idx)]);
 const richiesti=classificati.filter(([,g])=>g===gruppo).map(([d])=>d);
 const neutri=classificati.filter(([,g])=>g==='carne_bianca').map(([d])=>d);
 assert.ok((frequenza===0||richiesti.length>0)&&neutri.length>=14-frequenza);
 // Distribuisce prima sui pranzi, anche quando il catalogo ha un solo piatto del gruppo.
 const posti=[0,2,4,6,8,10,12,1,3,5,7,9,11,13];
 const scelti=Array(14);
 posti.forEach((posto,i)=>{
  scelti[posto]=i<frequenza?richiesti[i%richiesti.length]:neutri[i-frequenza];
 });
 return menuDaCatalogo(idx,i=>scelti.slice(2*i,2*i+2));
}
const violazioniQuota=(r,gruppo)=>r.violazioni.filter(v=>v.criterio==='quote'&&v.gruppo===gruppo);
test('3b: 14 pasti di legumi non violano un massimo; sotto due pasti viola',async()=>{
 for(const frequenza of [2,14])assert.deepEqual(violazioniQuota(await valuta(pianoQuote('legumi',frequenza),profili[0],foto),'legumi'),[]);
 for(const frequenza of [0,1]){
  const violazioni=violazioniQuota(await valuta(pianoQuote('legumi',frequenza),profili[0],foto),'legumi');
  assert.deepEqual(violazioni.map(v=>[v.valore,v.limite]),[[frequenza,2]]);
 }
});
test('3b: minimo non gradito verificato anche nella valutazione del piano',async()=>{
 const x=pianoQuote('legumi',0),a=await valuta(x,profili.find(p=>p.id==='P31'),foto);
 assert.deepEqual(violazioniQuota(a,'legumi'),[]);
 const b=await valuta(x,profili[0],foto);
 assert.deepEqual(violazioniQuota(b,'legumi').map(v=>[v.valore,v.limite]),[[0,2]]);
});
test('3b: gli altri sedici criteri restano integralmente congelati dopo la parte 1',()=>{
 const prima=leggiArchivio('2026-11-03-1516-rivalutazione3/python-blocco2-rivalutato.json').soglie;
 let n=0;for(const [k,v]of Object.entries(prima.criteri))if(!['quote','calorie'].includes(k)){confrontaCriterio(k,soglie.criteri[k],v);if(v.tipo==='rigido')n++;}assert.equal(n,15);
});
test('3b: quarto pasto di formaggi viola 3; tre passano; dieta esclusa viola sopra zero',async()=>{
 assert.deepEqual(violazioniQuota(await valuta(pianoQuote('formaggi',3),profili[0],foto),'formaggi'),[]);
 const a=await valuta(pianoQuote('formaggi',4),profili[0],foto);
 assert.deepEqual(violazioniQuota(a,'formaggi').map(v=>[v.valore,v.limite]),[[4,3]]);
 const b=await valuta(pianoQuote('pesce',1),profili.find(p=>p.id==='P08'),foto);
 assert.deepEqual(violazioniQuota(b,'pesce').map(v=>[v.valore,v.limite]),[[1,0]]);
});
