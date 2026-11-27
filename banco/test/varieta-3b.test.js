'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path');
const {valutaVarieta,valuta}=require('../criteri'),s=require('../soglie.json'),profili=require('../profili.json'),foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-03-2F.json')));
const {leggiArchivio,confrontaCriterio}=require('./supporto/archivio.cjs');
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
function piano(kcal){
 const giorni=Array.from({length:7},(_,n)=>{const pasti=['colazione','pranzo','cena'].map(tipo=>{const id=tipo+n,totali={kcal:kcal/3,proteine_g:30,saturi_g:1,sale_g:0,fibra_g:10};return{id:tipo,tipo,modello:tipo==='colazione'?tipo:'secondo_contorno',piatti:[{dish_id:id,nome:id,slot:tipo==='colazione'?tipo:'secondo',porzione_g:100,minuti:1,avanzo:false,paese:'italia',profilo:'neutro',ruoli_coperti:['proteina_principale','verdura'],gruppo_proteico:'legumi',ingredienti:[{food_id:'f-'+id,nome:id,grammi:100,gruppo:null,categorie:[],nutrienti_100g:totali}],totali}]};});return{giorno:n+1,pasti,totali:{kcal,proteine_g:90,saturi_g:3,sale_g:0,fibra_g:30}};});return{versione_formato:1,esito:'piano',ricerca_esaurita:false,tempo_ms:0,seme:101,gradino:{id:'0'},concessioni:[],giorni};
}
test('3b-varietà: media ±3% inclusa, ±4% viola solo la media e non il giorno',async()=>{
 for(const kcal of [1455,1500,1545])assert.ok(!(await valuta(piano(kcal),profili[0],foto)).violazioni.some(v=>v.criterio==='calorie'));
 for(const kcal of [1440,1560]){const vv=(await valuta(piano(kcal),profili[0],foto)).violazioni.filter(v=>v.criterio==='calorie');assert.equal(vv.length,1);assert.equal(vv[0].giorno,null);}
});
test('3b-varietà: i sedici criteri non autorizzati e il resto delle calorie rimangono congelati',()=>{
 const prima=leggiArchivio('2026-11-03-2204/risultati.json.gz').soglie;let n=0;
 for(const [k,v] of Object.entries(prima.criteri))if(k!=='calorie'){confrontaCriterio(k,s.criteri[k],v);if(v.tipo==='rigido')n++;}
 assert.equal(n,16);assert.equal(s.criteri.calorie.valore.giorno_tolleranza,prima.criteri.calorie.valore.giorno_tolleranza);assert.equal(s.criteri.calorie.valore.media_tolleranza,0.03);
 for(const k of ['varieta_settimanale','varieta_giornaliera'])assert.equal(s.criteri[k].fonte,'decisione di progetto, 3 novembre 2026');
});
