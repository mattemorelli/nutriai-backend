'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {gruppoIngrediente,ricostruisci,indici}=require('../catalogo');
const {valuta,verificaFonti}=require('../criteri');
const soglie=require('../soglie.json'),profili=require('../profili.json');
const {leggiArchivio,confrontaCriterio}=require('./supporto/archivio.cjs');
const fonte=leggiArchivio('2026-11-02-2022/risultati.json.gz');
const foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-02-2C.json'))),idx=indici(foto);
const caps={frutta_essiccata:30,farina_legumi:50,farine_cereali:80,olive:30,marmellata:10,cioccolato:10,miele:5,zucchero:5};
const ids={frutta_essiccata:'datteri_it',farina_legumi:'farina_ceci_it',farine_cereali:'farina_00_it',olive:'169094',marmellata:'marmellata_it',cioccolato:'cioccolato_fondente_it',miele:'miele_it',zucchero:'zucchero_it'};
function prova(gruppo,grammi,foodId=ids[gruppo]){
 const p=structuredClone(fonte.generazioni.find(g=>g.piano.esito==='piano').piano),food=idx.alimenti.get(foodId);
 const ricetta=foto.tabelle.dish_ingredients.righe.find(i=>i.food_id===foodId);
 const originale=ricostruisci({dish_id:ricetta.dish_id,slot:'colazione',portion_g:100},idx).ingredienti.find(i=>i.food_id===foodId);
 const d=p.giorni[0].pasti.find(m=>m.tipo==='colazione').piatti[0];
 d.ingredienti=[{...originale,grammi,gruppo:gruppoIngrediente(food,idx.categorie[foodId])}];d.porzione_g=grammi;
 for(const k of Object.keys(d.totali))d.totali[k]=grammi*d.ingredienti[0].nutrienti_100g[k]/100;
 for(const k of Object.keys(p.giorni[0].totali))p.giorni[0].totali[k]=p.giorni[0].pasti.flatMap(m=>m.piatti).reduce((s,x)=>s+x.totali[k],0);
 return p;
}
test('2D: varianti realmente presenti nel catalogo raggiungono il gruppo atteso',()=>{
 const attesi={'168191':'frutta_essiccata',farina_mais_bianca_it:'farine_cereali',farina_riso_glutinoso_it:'farine_cereali',olive_verdi_it:'olive',zucchero_canna_it:'zucchero','169655':'zucchero','169656':'zucchero','167557':'fette_biscottate'};
 for(const [id,gr]of Object.entries(attesi)){
  const f=idx.alimenti.get(id);assert.ok(f,id);assert.equal(gruppoIngrediente(f,idx.categorie[id]),gr,id);
 }
 assert.equal(gruppoIngrediente(idx.alimenti.get('cacao_it'),idx.categorie.cacao_it),null);
});
test('2D: due portate al tetto individuale non sommano il nuovo gruppo nel pasto',async()=>{
 const p=prova('frutta_essiccata',30),m=p.giorni[0].pasti.find(m=>m.tipo==='colazione');
 const copia=structuredClone(m.piatti[0]);copia.dish_id='seconda-portata';m.piatti.push(copia);
 for(const k of Object.keys(p.giorni[0].totali))p.giorni[0].totali[k]+=copia.totali[k];
 const r=await valuta(p,profili[0],foto);
 assert.ok(!r.violazioni.some(v=>v.criterio==='porzioni'&&v.giorno===1&&v.pasto==='colazione'&&v.food_id==='datteri_it'));
});
test('2D: limiti rigidi per ogni nuovo gruppo, uguale passa e superiore fallisce senza moltiplicatori',async()=>{
 for(const [gr,lim]of Object.entries(caps)){
  assert.equal(soglie.criteri.porzioni.valore.gruppi[gr],lim);
  const sotto=await valuta(prova(gr,lim),profili[0],foto),sopra=await valuta(prova(gr,lim+0.01),profili[0],foto);
  const propria=v=>v.criterio==='porzioni'&&v.giorno===1&&v.pasto==='colazione'&&v.food_id===ids[gr];
  assert.ok(!sotto.violazioni.some(propria),gr);assert.ok(sopra.violazioni.some(v=>propria(v)&&v.limite===lim),gr);
 }
});
test('2D: gallette al sesamo ammesse a colazione e comunque soggette a 30g',async()=>{
 for(const grammi of [30,30.01]){
  const r=await valuta(prova('fette_biscottate',grammi,'167557'),profili[0],foto);
  assert.ok(!r.violazioni.some(v=>v.criterio==='pane'&&v.food_id==='167557'));
  assert.equal(r.violazioni.some(v=>v.criterio==='porzioni'&&v.food_id==='167557'&&v.giorno===1&&v.pasto==='colazione'),grammi>30);
 }
});
test('2D: cacao registrato senza tetto e fonte esatta per tutti i nuovi tetti',async()=>{
 const r=await valuta(prova(null,100,'cacao_it'),profili[0],foto);
 assert.ok(r.registrati.ingredienti_non_classificati.some(i=>i.food_id==='cacao_it'&&i.grammi===100));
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
