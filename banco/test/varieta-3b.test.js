'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path');
const {valutaVarieta,valuta}=require('../criteri'),s=require('../soglie.json'),profili=require('../profili.json'),foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-03-2F.json')));
const {leggiArchivio,confrontaCriterio}=require('./supporto/archivio.cjs');
const {indici}=require('../catalogo');
const {menuDaCatalogo}=require('./supporto/menu-catalogo.cjs');
function x(id,avanzo=false){return {dish_id:id,nome:id,avanzo};}
function schema(giorni){return {seme:101,giorni:giorni.map((dd,i)=>({giorno:i+1,pasti:dd.map((piatti,j)=>({id:j?'cena':'pranzo',piatti}))}))};}
const v=(p,k)=>valutaVarieta(p,profili[0]).filter(x=>x.criterio===k);
test('3b-varietà: due preparazioni passano, tre violano; avanzi esclusi solo dalla settimana',()=>{
 assert.equal(v(schema([[[x('a')]],[[x('a')]]]),'varieta_settimanale').length,0);
 assert.equal(v(schema([[[x('a')]],[[x('a')]],[[x('a')]]]),'varieta_settimanale').length,1);
 assert.equal(v(schema([[[x('a')]],[[x('a',true)]],[[x('a',true)]]]),'varieta_settimanale').length,0);
});
test('3b-varietà: piatti diversi nel giorno passano, uguali violano anche con avanzo',()=>{
 assert.equal(v(schema([[[x('a')],[x('b')]]]),'varieta_giornaliera').length,0);
 for(const avanzo of [false,true])assert.equal(v(schema([[[x('a')],[x('a',avanzo)]]]),'varieta_giornaliera').length,1);
});
test('3b-varietà: solo cinque ID di pane semplice esenti, speciali non esenti',()=>{
 const a=s.criteri.varieta_settimanale.valore.dish_id_esclusi,b=s.criteri.varieta_giornaliera.valore.dish_id_esclusi;
 assert.equal(a.length,5);assert.deepEqual(a,b);
 for(const id of a){assert.equal(v(schema([[[x(id)],[x(id)]],[[x(id)]]]),'varieta_settimanale').length,0);assert.equal(v(schema([[[x(id)],[x(id)]]]),'varieta_giornaliera').length,0);}
 for(const id of ['64be79c2-797d-45be-b728-cc9896e46c73','1ea88888-90e2-4b78-9e89-6c7982e21a4e']){assert.ok(!a.includes(id));assert.equal(v(schema([[[x(id)],[x(id)]]]),'varieta_giornaliera').length,1);}
});
test('3b-varietà: media ±3% inclusa, ±4% viola solo la media e non il giorno',async()=>{
 const idx=indici(foto), profilo={...profili[0],kcal:1500};
 const unici=[...idx.piatti.values()].filter(d=>['primo','secondo'].includes(d.meal_slot)&&d.paese==='italia'&&
  ['proteina_principale','base_amidacea','verdura'].every(ruolo=>d.ruoli_coperti?.includes(ruolo)));
 assert.ok(unici.length>=14);
 for(const kcal of [1455,1500,1545,1440,1560]){
  const piano=menuDaCatalogo(idx,i=>unici.slice(2*i,2*i+2),kcal);
  const {violazioni}=await valuta(piano,profilo,foto);
  assert.ok(!violazioni.some(v=>v.criterio==='calorie'),kcal);
  const medie=violazioni.filter(v=>v.criterio==='calorie_media');
  if(kcal===1440||kcal===1560){
   assert.equal(medie.length,1);
   assert.equal(medie[0].limite,kcal===1440?1455:1545);
  }else assert.deepEqual(medie,[]);
 }
});
test('3b-varietà: i sedici criteri non autorizzati e il resto delle calorie rimangono congelati',()=>{
 const prima=leggiArchivio('2026-11-03-2204/risultati.json.gz').soglie;let n=0;
 for(const [k,v] of Object.entries(prima.criteri))if(k!=='calorie'){confrontaCriterio(k,s.criteri[k],v);if(v.tipo==='rigido')n++;}
 assert.equal(n,16);assert.equal(s.criteri.calorie.valore.giorno_tolleranza,prima.criteri.calorie.valore.giorno_tolleranza);assert.equal(s.criteri.calorie.valore.media_tolleranza,0.03);
 for(const k of ['varieta_settimanale','varieta_giornaliera'])assert.equal(s.criteri[k].fonte,'decisione di progetto, 3 novembre 2026');
});
