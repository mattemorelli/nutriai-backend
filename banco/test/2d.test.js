'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {gruppoIngrediente,indici}=require('../catalogo');
const {valuta,valutaStorico,verificaFonti}=require('../criteri');
const soglie=require('../soglie.json'),profili=require('../profili.json');
const {leggiArchivio,confrontaCriterio}=require('./supporto/archivio.cjs');
const {menuDaCatalogo,piattoDaCatalogo,ricalcolaGiorno}=require('./supporto/menu-catalogo.cjs');
const fonte=leggiArchivio('2026-11-02-2022/risultati.json.gz');
const foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-02-2C.json'))),idx=indici(foto);
const caps={frutta_essiccata:30,farina_legumi:50,farine_cereali:80,olive:30,marmellata:10,cioccolato:10,miele:5,zucchero:5};
const ids={frutta_essiccata:'datteri_it',farina_legumi:'farina_ceci_it',farine_cereali:'farina_00_it',olive:'169094',marmellata:'marmellata_it',cioccolato:'cioccolato_fondente_it',miele:'miele_it',zucchero:'zucchero_it'};
function prova(foodId, grammi, baseGrammi, numero=1){
 const riferimento={...foto,tabelle:{...foto.tabelle}};
 for(const tabella of ['dishes','dish_ingredients']){
  riferimento.tabelle[tabella]={...foto.tabelle[tabella],righe:[...foto.tabelle[tabella].righe]};
 }
 const colazione=[...idx.piatti.values()].find(d=>d.meal_slot==='colazione');
 const ricette=Array.from({length:numero},(_,i)=>{
  const id='test-2d-'+foodId+'-'+i;
  const alimento=idx.alimenti.get(foodId);
  const ricetta={...colazione,id,name:alimento.name_it,name_en:alimento.name,steps:[],steps_en:[],
   alt_dish_id:null,meal_slot:'colazione',paese:'italia',
   profilo:'neutro',mercati:['it'],attrezzi:[],prep_min:0,health_score:8,
   ruoli_coperti:[],freddo:true,trasportabile:true,tecnica:'semplice',occasione:'quotidiano'};
  riferimento.tabelle.dishes.righe.push(ricetta);
  riferimento.tabelle.dish_ingredients.righe.push({dish_id:id,food_id:foodId,grams:baseGrammi});
  return ricetta;
 });
 const unici=[...idx.piatti.values()].filter(d=>['primo','secondo'].includes(d.meal_slot)&&d.paese==='italia'&&
  ['proteina_principale','base_amidacea','verdura'].every(ruolo=>d.ruoli_coperti?.includes(ruolo)));
 assert.ok(unici.length>=14);
 const piano=menuDaCatalogo(idx,i=>unici.slice(2*i,2*i+2));
 const indiceProva=indici(riferimento);
 piano.giorni[0].pasti[0].piatti=ricette.map(d=>piattoDaCatalogo(indiceProva,d,grammi/baseGrammi));
 ricalcolaGiorno(piano.giorni[0]);
 return {piano,riferimento};
}
test('2D: varianti realmente presenti nel catalogo raggiungono il gruppo atteso',()=>{
 const attesi={'168191':'frutta_essiccata',farina_mais_bianca_it:'farine_cereali',farina_riso_glutinoso_it:'farine_cereali',olive_verdi_it:'olive',zucchero_canna_it:'zucchero','169655':'zucchero','169656':'zucchero','167557':'fette_biscottate'};
 for(const [id,gr]of Object.entries(attesi)){
  const f=idx.alimenti.get(id);assert.ok(f,id);assert.equal(gruppoIngrediente(f,idx.categorie[id]),gr,id);
 }
 assert.equal(gruppoIngrediente(idx.alimenti.get('cacao_it'),idx.categorie.cacao_it),null);
});
test('2D: due portate al tetto individuale non sommano il nuovo gruppo nel pasto',async()=>{
 const {piano,riferimento}=prova(ids.frutta_essiccata,30,30,2);
 const r=await valuta(piano,profili[0],riferimento);
 assert.ok(!r.violazioni.some(v=>v.criterio==='porzioni'&&v.giorno===1&&v.pasto==='colazione'&&v.food_id==='datteri_it'));
});
test('2D: limiti rigidi per ogni nuovo gruppo, uguale passa e superiore fallisce senza moltiplicatori',async()=>{
 for(const [gr,lim]of Object.entries(caps)){
  assert.equal(soglie.criteri.porzioni.valore.gruppi[gr],lim);
  const pari=prova(ids[gr],lim,lim),oltre=prova(ids[gr],lim+0.01,lim);
  const sotto=await valuta(pari.piano,profili[0],pari.riferimento),sopra=await valuta(oltre.piano,profili[0],oltre.riferimento);
  const propria=v=>v.criterio==='porzioni'&&v.giorno===1&&v.pasto==='colazione'&&v.food_id===ids[gr];
  assert.ok(!sotto.violazioni.some(propria),gr);assert.ok(sopra.violazioni.some(v=>propria(v)&&v.limite===lim),gr);
 }
});
test('2D: gallette al sesamo ammesse a colazione e comunque soggette a 30g',async()=>{
 for(const grammi of [30,30.01]){
  const {piano,riferimento}=prova('167557',grammi,30);
  const r=await valuta(piano,profili[0],riferimento);
  assert.ok(!r.violazioni.some(v=>v.criterio==='pane_colazione'&&v.giorno===1&&v.pasto==='colazione'));
  assert.equal(r.violazioni.some(v=>v.criterio==='porzioni'&&v.food_id==='167557'&&v.giorno===1&&v.pasto==='colazione'),grammi>30);
 }
});
test('2D: cacao registrato senza tetto e fonte esatta per tutti i nuovi tetti',async()=>{
 const {piano,riferimento}=prova('cacao_it',100,100);
 const r=await valuta(piano,profili[0],riferimento);
 const storico=await valutaStorico(piano,profili[0],riferimento);
 assert.ok(storico.registrati.ingredienti_non_classificati.some(i=>i.food_id==='cacao_it'&&i.grammi===100));
 assert.ok(!r.violazioni.some(v=>v.criterio==='porzioni'&&v.food_id==='cacao_it'));
 assert.equal(soglie.interpretazioni.cacao_2d.motivo,'decisione di progetto: usato come aroma in pochi grammi');
 for(const gr of Object.keys(caps)){const f=soglie.criteri.porzioni.fonti_gruppi_2d[gr];assert.ok(f.riferimento.includes('banco/proposte-tetti.md'));assert.match(f.punto_esatto,/p\.|schede/);assert.ok(f.url.startsWith('https://'));}
 verificaFonti();
});
test('2D: tutte le altre soglie, tempi, modelli e profili restano quelli della 2C',()=>{
 for(const [k,v]of Object.entries(fonte.soglie.criteri))if(!['porzioni','quote','calorie'].includes(k))confrontaCriterio(k,soglie.criteri[k],v);
 const attuali={...soglie.criteri.porzioni.valore.gruppi};for(const k of Object.keys(caps))delete attuali[k];
 assert.deepEqual(attuali,fonte.soglie.criteri.porzioni.valore.gruppi);
 assert.deepEqual(soglie.criteri.porzioni.valore.pasta_riso,fonte.soglie.criteri.porzioni.valore.pasta_riso);
 assert.deepEqual(profili,fonte.profili.map(({esito,...p})=>p));
});

// Quote aggiornate con autorizzazione 3b: congelamento completo in quote-3b.test.js.
