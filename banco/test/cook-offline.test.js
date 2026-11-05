'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const {valida}=require('../../generatore-py/strumenti/valida-ricette-cook-offline.cjs');
const ROOT=path.resolve(__dirname,'../..');
const foto=JSON.parse(fs.readFileSync(path.join(ROOT,'banco/catalogo/2026-11-05-2G.json')));
function fixture(){
 const original=foto.tabelle.dishes.righe.find(d=>d.paese==='italia');
 const d={...original,steps:['Sciacqua le lenticchie sotto acqua corrente per 1 min, perché il liquido di conservazione non copra gli aromi.','Taglia i pomodori a cubetti per 2 min, perché pezzi regolari distribuiscano il condimento in modo uniforme.','Affetta la cipolla per 1 min, perché fettine sottili rendano il sapore più delicato e facile da distribuire.','Emulsiona olio e limone per 1 min, perché il condimento si distribuisca senza accumularsi sul fondo della ciotola.','Condisci le lenticchie con le verdure per 1 min, perché ogni boccone contenga una parte equilibrata del condimento.'],steps_en:['Rinse the cooked lentils under running water for 1 min, because the preserving liquid would otherwise overpower the fresh ingredients.','Dice the tomatoes for 2 min, because evenly sized pieces help distribute the dressing throughout the finished salad.','Thinly slice the onion for 1 min, because thin pieces give a gentler taste and spread more evenly through the lentils.','Whisk the oil with the lemon juice for 1 min, because an even dressing coats the salad without pooling underneath it.','Dress the lentils and vegetables for 1 min, because a light, even coating gives each bite a balanced flavour.'],prep_min:6};
 const snapshot=structuredClone(foto);snapshot.tabelle.dishes.righe=snapshot.tabelle.dishes.righe.filter(x=>x.id!==d.id).concat(d);
 snapshot.tabelle.dish_ingredients.righe=snapshot.tabelle.dish_ingredients.righe.filter(x=>x.dish_id!==d.id).concat([{dish_id:d.id,food_id:'lenticchie_cotte_it',grams:200}]);
 return {d,snapshot};
}
test('Cook originale eseguito con tre letture in memoria e zero connessioni',async()=>{
 const{d,snapshot}=fixture();const r=await valida({fotografia:snapshot,blocco:[d],root:ROOT});assert.equal(r.connessioni_database,0);assert.equal(r.query_in_memoria,3);assert.equal(r.ok,true,JSON.stringify(r.risultati));assert.equal(r.risultati[0].sommaMin,6);
});
test('Cook offline conserva la bocciatura dei passi corti e diversi fra lingue',async()=>{
 const{d,snapshot}=fixture();d.steps=['Sciacqua.'];const r=await valida({fotografia:snapshot,blocco:[d],root:ROOT});assert.equal(r.ok,false);assert.ok(r.risultati[0].errori.some(e=>e.includes('passaggi')));assert.equal(r.connessioni_database,0);
});
