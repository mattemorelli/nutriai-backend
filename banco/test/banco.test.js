'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const {creaClient,datiProfilo,ID}=require('../client-memoria');
const {esaurita}=require('../adattatori/vecchio');
const {valuta,validaFormato,verificaFonti}=require('../criteri');
const {modello,ricostruisci,indici}=require('../catalogo');
const {esitoProfilo,opzioni}=require('../esegui');
const profili=require('../profili.json');
const soglie=require('../soglie.json');
const foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-02.json'),'utf8'));
const p=profili.find(p=>p.id==='P04');
test('36 profili, target BMI e traduzione senza alterare i dati',()=>{
  assert.equal(profili.length,36);assert.equal(new Set(profili.map(p=>p.id)).size,36);
  assert.equal(datiProfilo(p).energy_targets[0].protein_g_min,90);
  assert.equal(datiProfilo(profili[32]).energy_targets[0].protein_g_min,92);
  assert.deepEqual(profili[23].attrezzi,['piano cottura']);
  assert.equal(datiProfilo(profili[27]).users[0].pasti_casa[1].pranzo,false);
  assert.equal(datiProfilo(profili[27]).users[0].pasti_casa[6].pranzo,true);
});
test('client: colonne ignote anche su tabella vuota, operazioni e RPC vietate',async()=>{
  const c=creaClient(foto,p);
  assert.throws(()=>c.from('sconosciuta'),/Tabella sconosciuta/);
  assert.throws(()=>c.from('plans').select('colonna_inventata'),/Colonna sconosciuta/);
  assert.throws(()=>c.from('plans').select('id').order('colonna_inventata'),/Colonna sconosciuta/);
  assert.throws(()=>c.from('foods').insert({}),/scrittura proibita/);
  await assert.rejects(c.rpc('quadrio_salva_generazione_v3'),/scrittura proibita/);
  const r=await c.from('users').select('diet').eq('id',ID).maybeSingle();assert.equal(r.data.diet,'onnivoro');
});
test('client: paginazione reale, ordinamento, join e colonna annidata ignota',async()=>{
  const c=creaClient(foto,p);
  const a=await c.from('foods').select('id').order('id').range(0,9),b=await c.from('foods').select('id').order('id').range(10,19);
  assert.equal(a.data.length,10);assert.equal(b.data.length,10);assert.ok(a.data.at(-1).id<b.data[0].id);
  const j=await c.from('dish_ingredients').select('dish_id, food_id, foods (name_it, kcal_100g)').order('dish_id').order('food_id').range(0,1);
  assert.equal(j.data.length,2);assert.ok(j.data[0].foods.name_it);
  assert.throws(()=>c.from('dish_ingredients').select('foods (inventata)'),/Colonna sconosciuta/);
});
test('rete bloccata esplicitamente nel processo adattatore',()=>{
  const output=execFileSync(process.execPath,['-e',`require(${JSON.stringify(path.join(__dirname,'../adattatori/vecchio'))}).bloccaRete();try{require('net').connect(443,'example.com');process.exit(2)}catch(e){if(!e.message.includes('rete proibito'))throw e;process.stdout.write('bloccata')}`],{encoding:'utf8'});
  assert.equal(output,'bloccata');
});
test('esaurimento: limiti e diagnosi mancanti non diventano impossibilità',()=>{
  const log='[scala] ultimo gradino 5, tentativo 1/3 (soglia 6, senza tetto di tempo): esaurito per tutti i profili - mediterraneo: esaurimento reale';
  assert.equal(esaurita({},[log,log,log]),true);
  assert.equal(esaurita({},[log,log,log.replace('esaurimento reale','tetto passi raggiunto')]),false);
  assert.equal(esaurita({},[]),false);
  assert.equal(esaurita({},[log,log,log+' | altro: motivo sconosciuto']),false);
});
function piatto(id,kcal=1200){
  const nutrienti_100g={kcal,proteine_g:50,saturi_g:8,sale_g:2,fibra_g:20};
  return {dish_id:id,nome:id,slot:'primo',porzione_g:100,minuti:1,avanzo:false,paese:'italia',profilo:'mediterraneo',generico:false,ruoli_coperti:['proteina_principale','base_amidacea','verdura'],gruppo_proteico:'legumi',ingredienti:[{food_id:'sintetico',nome:'ingrediente test non classificato',stato:'crudo',grammi:100,gruppo:null,categorie:[],nutrienti_100g}],totali:{...nutrienti_100g}};
}
function piano(){return {versione_formato:1,esito:'piano',ricerca_esaurita:false,motivo:null,gradino:{id:'0'},concessioni:[],tempo_ms:0,seme:101,giorni:Array.from({length:7},(_,i)=>({giorno:i+1,pasti:[{id:'colazione',tipo:'colazione',modello:'colazione',piatti:[piatto('colazione',0)]},{id:'pranzo',tipo:'pranzo',modello:'piatto_unico',piatti:[piatto('pranzo'+i)]},{id:'cena',tipo:'cena',modello:'piatto_unico',piatti:[piatto('cena'+i)]}],totali:{kcal:2400,proteine_g:150,saturi_g:24,sale_g:6,fibra_g:60}}))};}
function ricalcola(x){for(const g of x.giorni){for(const d of g.pasti.flatMap(m=>m.piatti))for(const k of Object.keys(d.totali))d.totali[k]=d.ingredienti.reduce((s,i)=>s+i.grammi*i.nutrienti_100g[k]/100,0);for(const k of Object.keys(g.totali))g.totali[k]=g.pasti.flatMap(m=>m.piatti).reduce((s,d)=>s+d.totali[k],0);}return x;}
test('criteri: media settimanale distinta dal limite giornaliero; ignoti elencati',async()=>{
  const r=await valuta(piano(),p,foto);
  assert.ok(r.violazioni.some(v=>v.criterio==='sale'&&v.giorno===null&&v.valore===6));
  assert.equal(r.violazioni.filter(v=>v.criterio==='sale'&&v.giorno!==null).length,0);
  assert.equal(r.registrati.ingredienti_non_classificati.length,21);
});
test('criteri: olio sommato per pasto, pane a colazione e tetti senza moltiplicatori',async()=>{
  const x=piano();const d=x.giorni[0].pasti[0].piatti[0];
  d.ingredienti=[{...d.ingredienti[0],grammi:40,gruppo:'olio'},{...d.ingredienti[0],grammi:60,gruppo:'pane'}];
  ricalcola(x);const r=await valuta(x,p,foto);
  assert.ok(r.violazioni.some(v=>v.criterio==='olio'&&v.pasto==='colazione'&&v.valore===40));
  assert.ok(r.violazioni.some(v=>v.criterio==='olio'&&v.pasto===null&&v.valore===40));
  assert.ok(r.violazioni.some(v=>v.criterio==='pane'&&v.pasto==='colazione'));
  assert.ok(r.violazioni.some(v=>v.criterio==='porzioni'&&v.gruppo==='olio'));
});
test('criteri: somma tempi, spuntini e ripetizione portate contro etichette',async()=>{
  const x=piano();const m=x.giorni[0].pasti[2];m.piatti[0].minuti=25;
  const d=piatto('aggiunta',0);d.minuti=20;d.slot='contorno';d.ruoli_coperti=[];m.piatti.push(d);
  x.giorni[1].pasti[1].piatti[0].dish_id='pranzo0';
  for(let i=0;i<3;i++)x.giorni[0].pasti.push({id:'spuntino'+i,tipo:'spuntino',modello:'spuntino',piatti:[{...piatto('snack'+i,0),slot:'spuntino'}]});
  ricalcola(x);const r=await valuta(x,p,foto);
  assert.ok(r.violazioni.some(v=>v.criterio==='tempo'&&v.pasto==='cena'&&v.valore===45));
  assert.ok(r.violazioni.some(v=>v.criterio==='spuntini'&&v.valore===3));
  assert.ok(r.violazioni.some(v=>v.criterio==='ripetizioni'));
  assert.ok(!r.violazioni.some(v=>v.criterio==='modelli'&&v.pasto==='cena')); // 2C: contorno facoltativo con il piatto unico
});
test('criteri: proteina dal peso reale/corretto distinta dal target e fibra registrata',async()=>{
  const x=piano();for(const g of x.giorni)for(const d of g.pasti.flatMap(m=>m.piatti)){d.ingredienti[0].nutrienti_100g.proteine_g=20;d.ingredienti[0].nutrienti_100g.fibra_g=0;}
  ricalcola(x);const r=await valuta(x,p,foto);
  assert.ok(r.violazioni.some(v=>v.criterio==='proteine_minime'&&v.limite===67.5));
  assert.ok(!r.violazioni.some(v=>v.criterio==='fibra'));assert.equal(r.registrati.proteine_obiettivo[0].obiettivo,90);
});
test('formato: nutrienti mancanti e giorni duplicati danno errore esplicito',()=>{
  const x=piano();delete x.giorni[0].pasti[0].piatti[0].ingredienti[0].nutrienti_100g.sale_g;assert.throws(()=>validaFormato(x),/Nutriente assente/);
  const y=piano();y.giorni[1].giorno=1;assert.throws(()=>validaFormato(y),/sette giorni/);
});
test('scelte: allergia assoluta blocca; preferenza resta registrata',async()=>{
  const glutine=foto.tabelle.categorie_alimenti.righe.find(c=>c.categoria==='glutine').food_id;
  const x=piano();x.giorni[0].pasti[0].piatti[0].ingredienti[0].food_id=glutine;
  const a=await valuta(x,profili[18],foto);assert.ok(a.violazioni.some(v=>v.criterio==='scelte_utente'&&v.food_id===glutine));
  assert.deepEqual(a.registrati.gruppi_esenti_per_dieta,['carne_rossa','carne_bianca']);
  const pesce=foto.tabelle.categorie_alimenti.righe.find(c=>c.categoria==='pesce').food_id;
  const y=piano();y.giorni[0].pasti[0].piatti[0].ingredienti[0].food_id=pesce;
  const b=await valuta(y,profili[29],foto);assert.ok(b.registrati.non_graditi.some(v=>v.food_id===pesce));assert.ok(!b.violazioni.some(v=>v.criterio==='scelte_utente'&&v.food_id===pesce));
});
test('saturi: tetto giornaliero distinto da percentuale energetica settimanale',async()=>{
  const x=piano();for(const g of x.giorni)for(const d of g.pasti.flatMap(m=>m.piatti))d.ingredienti[0].nutrienti_100g.saturi_g=9.5;
  ricalcola(x);const a=await valuta(x,p,foto);assert.ok(a.violazioni.some(v=>v.criterio==='saturi'&&v.giorno===null));assert.ok(!a.violazioni.some(v=>v.criterio==='saturi'&&v.giorno!==null));
  x.giorni[0].pasti[0].piatti[0].ingredienti[0].nutrienti_100g.saturi_g=20;ricalcola(x);const b=await valuta(x,p,foto);assert.ok(b.violazioni.some(v=>v.criterio==='saturi'&&v.giorno===1));
});
test('Italia: generico neutro ammesso, paese estero non ammesso neanche con flag generico',async()=>{
  const x=piano(),d=x.giorni[0].pasti[0].piatti[0];d.paese='mediterraneo_generico';d.profilo='neutro';d.generico=true;
  assert.ok(!(await valuta(x,p,foto)).violazioni.some(v=>v.criterio==='solo_italia'));
  d.paese='francia';assert.ok((await valuta(x,p,foto)).violazioni.some(v=>v.criterio==='solo_italia'));
});
test('pasta/riso: massimo del contesto, senza esenzioni da condimento',async()=>{
  const x=piano(),d=x.giorni[0].pasti[1].piatti[0];d.porzione_g=111;d.ingredienti[0].grammi=111;d.ingredienti[0].gruppo='pasta_riso';ricalcola(x);
  assert.ok((await valuta(x,p,foto)).violazioni.some(v=>v.criterio==='porzioni'&&v.limite===110));
  d.porzione_g=110;d.ingredienti[0].grammi=110;ricalcola(x);assert.ok(!(await valuta(x,p,foto)).violazioni.some(v=>v.criterio==='porzioni'));
});
test('esiti: un seme non promuove il profilo; impossibilità non esaurita fallisce',async()=>{
  assert.equal(esitoProfilo([{valutazione:{esito:'PASSA'}}],[101]),'PARZIALE');
  const x={versione_formato:1,esito:'impossibile',ricerca_esaurita:false,motivo:{codice:'tetto'},gradino:null,concessioni:[],tempo_ms:1,seme:101,giorni:[]};
  assert.equal((await valuta(x,p,foto)).esito,'FALLISCE');x.ricerca_esaurita=true;assert.equal((await valuta(x,p,foto)).esito,'IMPOSSIBILE DICHIARATO');
});
test('fonti congelate e opzioni: nessun cambio silenzioso di soglia/profilo',()=>{
  verificaFonti();assert.equal(soglie.criteri.pane.fonte,'decisione di progetto, 2 novembre 2026');
  assert.throws(()=>opzioni(['--profili','P99']),/Profili sconosciuti/);
  assert.deepEqual(opzioni(['--profili','P04,P19,P24']).semi,[101,202,303]);
  assert.equal(modello([piatto('unico')]),'piatto_unico');
});
test('gruppo proteico: ancora dai nutrienti reali, non solo ripiego sui nomi',()=>{
  const x=structuredClone(foto),food=x.tabelle.foods.righe[0];
  Object.assign(food,{name:'nome senza indizi',name_it:'nome senza indizi',protein_100g:20,kcal_100g:100,fat_100g:1,sat_fat_100g:0,fibre_100g:5,salt_100g:0});
  const d=x.tabelle.dishes.righe[0];d.prep_min=10;
  x.tabelle.dish_ingredients.righe=[{dish_id:d.id,food_id:food.id,grams:100}];
  x.tabelle.categorie_alimenti.righe=[{food_id:food.id,categoria:'legumi'}];
  assert.equal(ricostruisci({dish_id:d.id,portion_g:100,slot:'secondo',avanzi:false},indici(x)).gruppo_proteico,'legumi');
});
test('calorie: giornate entro 10% non bastano se la media supera 5%',async()=>{
  const x=piano();for(const g of x.giorni)for(const d of g.pasti.flatMap(m=>m.piatti))d.ingredienti[0].nutrienti_100g.kcal*=1.06;
  ricalcola(x);const r=await valuta(x,p,foto);
  assert.equal(r.violazioni.filter(v=>v.criterio==='calorie').length,1);
  assert.equal(r.violazioni.find(v=>v.criterio==='calorie').giorno,null);
});
test('modello completo massimo due e spuntino massimo tre usi per ricetta',async()=>{
  const x=piano();
  for(let j=0;j<3;j++){
    const m=x.giorni[j].pasti[1];m.piatti[0].ruoli_coperti=['base_amidacea','verdura'];
    m.piatti.push({...piatto('secondo'+j,0),slot:'secondo',ruoli_coperti:['proteina_principale']});m.modello='completo';
  }
  for(let j=0;j<4;j++)x.giorni[j].pasti.push({id:'spuntino_1',tipo:'spuntino',modello:'spuntino',piatti:[{...piatto('spuntino-ripetuto',0),slot:'spuntino'}]});
  ricalcola(x);const r=await valuta(x,p,foto);
  assert.ok(r.violazioni.some(v=>v.criterio==='modelli'&&v.giorno===null&&v.valore===3&&v.limite===2));
  assert.ok(r.violazioni.some(v=>v.criterio==='ripetizioni'&&v.giorno===4&&v.limite===3));
});
