'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {assettoQuote,gruppoQuota,valuta}=require('../criteri'),soglie=require('../soglie.json'),{indici,ricostruisci}=require('../catalogo');
const profili=require('../profili.json'),foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-03-2F.json')));
const {leggiArchivio,confrontaCriterio}=require('./supporto/archivio.cjs');
test('3b: limiti interamente congelati e fonte CREA, senza dipendere da QUOTE JS',()=>{
 assert.deepEqual(soglie.criteri.quote.valore,{carne_rossa:{min:0,max:1},carne_bianca:{min:1,max:3},pesce:{min:2,max:4},legumi:{min:2,max:null},uova:{min:1,max:2},formaggi:{min:0,max:3}});
 assert.equal(soglie.criteri.quote.fonte,'CREA 2018, pp. 130-132; decisione di progetto, 3 novembre 2026');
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
function piatto(id,gr){const n={kcal:500,proteine_g:50,saturi_g:1,sale_g:0,fibra_g:10};return{dish_id:id,nome:id,slot:'secondo',porzione_g:100,minuti:1,avanzo:false,paese:'italia',profilo:'neutro',ruoli_coperti:['proteina_principale','verdura'],gruppo_proteico:gr,ingredienti:[{food_id:'test-'+id,nome:'sintetico',grammi:100,gruppo:null,categorie:[],nutrienti_100g:n}],totali:n};}
function piano(gr){return{versione_formato:1,esito:'piano',ricerca_esaurita:false,tempo_ms:0,seme:101,gradino:{id:'0'},concessioni:[],giorni:Array.from({length:7},(_,i)=>({giorno:i+1,pasti:['colazione','pranzo','cena'].map(tipo=>({id:tipo,tipo,modello:tipo==='colazione'?tipo:'secondo_contorno',piatti:[piatto(tipo+i,gr)]})),totali:{kcal:1500,proteine_g:150,saturi_g:3,sale_g:0,fibra_g:30}}))};}
test('3b: 14 pasti di legumi non violano un massimo; sotto due pasti viola',async()=>{
 const x=piano('legumi'),a=await valuta(x,profili[0],foto);assert.equal(a.registrati.frequenze_proteiche.legumi,14);assert.ok(!a.violazioni.some(v=>v.criterio==='quote'&&v.gruppo==='legumi'));
 for(const g of x.giorni)for(const m of g.pasti)m.piatti[0].gruppo_proteico=null;
 const b=await valuta(x,profili[0],foto);assert.ok(b.violazioni.some(v=>v.criterio==='quote'&&v.gruppo==='legumi'&&v.valore===0&&v.limite===2));
});
test('3b: minimo non gradito verificato anche nella valutazione del piano',async()=>{
 const x=piano(null),a=await valuta(x,profili.find(p=>p.id==='P31'),foto);
 assert.ok(!a.violazioni.some(v=>v.criterio==='quote'&&v.gruppo==='legumi'));
 const b=await valuta(x,profili[0],foto);assert.ok(b.violazioni.some(v=>v.criterio==='quote'&&v.gruppo==='legumi'));
});
test('3b: gli altri sedici criteri restano integralmente congelati dopo la parte 1',()=>{
 const prima=leggiArchivio('2026-11-03-1516-rivalutazione3/python-blocco2-rivalutato.json').soglie;
 let n=0;for(const [k,v]of Object.entries(prima.criteri))if(!['quote','calorie'].includes(k)){confrontaCriterio(k,soglie.criteri[k],v);if(v.tipo==='rigido')n++;}assert.equal(n,15);
});
test('3b: quarto pasto di formaggi viola 3; tre passano; dieta esclusa viola sopra zero',async()=>{
 const idx=indici(foto),base=[...idx.piatti.values()].find(d=>['primo','secondo'].includes(d.meal_slot)&&d.ruoli_coperti?.includes('proteina_principale')&&gruppoQuota({dish_id:d.id,gruppo_proteico:null},idx)==='formaggi');assert.ok(base);
 const peso=idx.ingredienti.get(base.id).reduce((s,i)=>s+i.grams,0),d=ricostruisci({dish_id:base.id,portion_g:peso,slot:base.meal_slot},idx);
 function ricalcola(x){for(const g of x.giorni)for(const k of Object.keys(g.totali))g.totali[k]=g.pasti.flatMap(m=>m.piatti).reduce((s,d)=>s+d.totali[k],0);return x;}
 const x=piano(null);for(let i=0;i<3;i++)x.giorni[i].pasti[1].piatti=[structuredClone(d)];
 assert.ok(!(await valuta(ricalcola(x),profili[0],foto)).violazioni.some(v=>v.criterio==='quote'&&v.gruppo==='formaggi'));
 x.giorni[3].pasti[1].piatti=[structuredClone(d)];assert.ok((await valuta(ricalcola(x),profili[0],foto)).violazioni.some(v=>v.criterio==='quote'&&v.gruppo==='formaggi'&&v.valore===4&&v.limite===3));
 const y=piano('pesce');assert.ok((await valuta(y,profili.find(p=>p.id==='P08'),foto)).violazioni.some(v=>v.criterio==='quote'&&v.gruppo==='pesce'&&v.limite===0));
});
