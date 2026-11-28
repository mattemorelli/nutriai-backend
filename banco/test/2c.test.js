'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {modello,gruppoIngrediente,ASSEGNAZIONI_2C,FONTE_DECISIONI_2C}=require('../catalogo');
const {budgetTempo}=require('../criteri');
const soglie=require('../soglie.json');
const {leggiArchivio,confrontaCriterio}=require('./supporto/archivio.cjs');
const prima=leggiArchivio('2026-11-02-1929/risultati.json.gz').soglie;
const P='proteina_principale',A='base_amidacea',V='verdura';
const d=(slot,...ruoli_coperti)=>({slot,ruoli_coperti});
test('2C: piatto unico a pranzo/cena con verdura dentro o in contorno facoltativo',()=>{
 for(const slot of ['primo','secondo']){
  assert.equal(modello([d(slot,P,A,V)]),'piatto_unico');
  assert.equal(modello([d(slot,P,A),d('contorno',V)]),'piatto_unico');
  assert.equal(modello([d(slot,P,A,V),d('contorno',V)]),'piatto_unico');
 }
});
test('2C: restano bocciate strutture senza proteina o senza verdura',()=>{
 assert.equal(modello([d('primo',A,V),d('contorno',V)]),null);
 assert.equal(modello([d('secondo',P),d('contorno',A)]),null);
 assert.equal(modello([d('primo',P,A)]),null);
 assert.equal(modello([d('primo',A,V),d('contorno',P)]),null);
 assert.equal(modello([d('contorno',P,A,V)]),null);
 assert.equal(modello([d('secondo',P),d('contorno',V)]),'secondo_contorno');
 assert.equal(modello([d('primo',A),d('secondo',P),d('contorno',V)]),'completo');
});
test('2C: otto assegnazioni approvate, tetti e categorie originali non riscritti',()=>{
 assert.equal(Object.keys(ASSEGNAZIONI_2C).length,8);
 assert.equal(FONTE_DECISIONI_2C,'decisione di progetto, 2 novembre 2026');
 for(const [id,gruppo]of Object.entries(ASSEGNAZIONI_2C))assert.equal(gruppoIngrediente({id,name_it:'test'},new Set(['pane'])),gruppo);
 assert.equal(soglie.criteri.porzioni.valore.gruppi.fette_biscottate,30);
 assert.equal(gruppoIngrediente({id:'gallette_riso_it',name_it:'Gallette di riso'},new Set(['pane'])),'fette_biscottate');
});
test('2D: condimenti e cacao restano senza gruppo',()=>{
 const foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-02.json'))),foods=new Map(foto.tabelle.foods.righe.map(f=>[f.id,f])),cat={};
 for(const c of foto.tabelle.categorie_alimenti.righe)(cat[c.food_id]??=new Set()).add(c.categoria);
 for(const id of ['limone_it','succo_limone_it','scorza_limone_it','173468','senape_it','aceto_vino_it','169230','cacao_it'])assert.equal(gruppoIngrediente(foods.get(id),cat[id]),null,id);
});
test('2C: tempi esatti, compresi i tre esempi approvati del weekend',()=>{
 for(const [cena,weekend]of [[15,40],[40,55],[60,60]]){
  const p={cena_min:cena};
  assert.equal(budgetTempo('pranzo',1,p),40);assert.equal(budgetTempo('cena',1,p),cena);
  for(const t of ['pranzo','cena'])for(const g of [6,7])assert.equal(budgetTempo(t,g,p),weekend);
  assert.equal(budgetTempo('colazione',7,p),15);assert.equal(budgetTempo('spuntino',7,p),10);
 }
});
test('2C: tutte le soglie non approvate per modifica restano identiche alla 2B',()=>{
 for(const k of Object.keys(prima.criteri))if(!['tempo','modelli','porzioni','quote','calorie'].includes(k))confrontaCriterio(k,soglie.criteri[k],prima.criteri[k]);
 for(const [k,v]of Object.entries(prima.criteri.porzioni.valore.gruppi))assert.equal(soglie.criteri.porzioni.valore.gruppi[k],v,k);
 assert.deepEqual(soglie.criteri.porzioni.valore.pasta_riso,prima.criteri.porzioni.valore.pasta_riso);
 confrontaCriterio('modelli',soglie.criteri.modelli,prima.criteri.modelli);
 assert.deepEqual(soglie.semi,prima.semi);
});

// Quote aggiornate con autorizzazione 3b: congelamento completo in quote-3b.test.js.
