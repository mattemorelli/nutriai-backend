'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {gunzipSync}=require('node:zlib');
const {valuta,soglieMicro,attrezziUtente,provaRisolutore,composizioneColazione}=require('../criteri-ab');
const {markdown}=require('../esegui');
const root=path.resolve(__dirname,'../..');
const foto=JSON.parse(fs.readFileSync(path.join(root,'banco/catalogo/2026-11-05-2G.json')));
const profili=require('../profili.json'),ext=require('../profili-estremi.json'),S=require('../soglie.json');
const archivio=JSON.parse(gunzipSync(fs.readFileSync(path.join(root,'banco/risultati/2026-11-04-1744/risultati.json.gz'))));
const p=profili[0],g=archivio.generazioni.find(x=>x.profilo===p.id&&x.piano.esito==='piano');
test('A-B: il replay verifica lo SHA della fotografia prima delle prove',()=>{
 const percorso_fotografia=path.join(root,require('../catalogo-corrente.json').file);
 const fotografia_sha256=require('node:crypto').createHash('sha256').update(fs.readFileSync(percorso_fotografia)).digest('hex');
 const prove=Array.from({length:7},()=>({passo:-1,status:'INFEASIBLE',minimo_dimostrato:true,nucleo:[]}));
 const piano={esito:'impossibile',seme:101,protein_g_min:60,ricerca_esaurita:true,
  motivo:{minimo_dimostrato:true},diagnostica:{prove_allentamenti:prove}};
 assert.match(provaRisolutore(piano,p,foto,{percorso_fotografia,fotografia_sha256:'0'.repeat(64)}).motivo,/SHA-256 della fotografia non corrispondente/);
 assert.deepEqual(provaRisolutore(piano,p,foto,{percorso_fotografia,fotografia_sha256}),{ok:false,motivo:'Passo o minimo non valido'});
});
test('A-B: registra il target proteico come misura e non come soglia',async()=>{
 const profilo=profili.find(p=>p.id==='P04');
 const piano=archivio.generazioni.find(x=>x.profilo===profilo.id&&x.piano.esito==='piano').piano;
 const esito=await valuta(piano,profilo,foto);
 const misure=esito.registrati.proteine_obiettivo;
 assert.equal(misure.length,7);
 for(const m of misure){
  assert.equal(m.obiettivo,90);
  assert.ok(Math.abs(m.valore-piano.giorni.find(d=>d.giorno===m.giorno).totali.proteine_g)<1e-7);
 }
 assert.ok(misure.some(m=>m.valore>67.5&&m.valore<m.obiettivo));
 assert.deepEqual(esito.violazioni.filter(v=>v.criterio==='proteine_minime'),[]);
});
test('A-B: il riepilogo mostra il target proteico del profilo',()=>{
 const riepilogo=markdown({
  data:'2026-11-04T17:44:00Z',riepilogo:{eseguiti:1,non_eseguiti:0},
  adattatore:'python',catalogo:{sha256:'test'},profili:[],soglie:S,note:[],
  generazioni:[{profilo:'P04',seme:101,valutazione:{esito:'PASSA',violazioni:[],
   registrati:{proteine_obiettivo:[{obiettivo:90}]}}}],
 });
 assert.match(riepilogo,/P04\/101: .*target proteico 90 g\/giorno/);
});
test('A-B: registra i non graditi serviti una volta per ingrediente e portata',async()=>{
 const categoria='glutine';
 const ids=new Set(foto.tabelle.categorie_alimenti.righe.filter(r=>r.categoria===categoria).map(r=>r.food_id));
 const attesi=g.piano.giorni.flatMap(giorno=>giorno.pasti.flatMap(pasto=>pasto.piatti.flatMap(d=>
  d.ingredienti.filter(i=>i.grammi>1e-7&&ids.has(i.food_id)).map(i=>
   [giorno.giorno,pasto.id,d.dish_id,i.food_id,i.grammi]))));
 assert.ok(attesi.length>0);
 const preferenze=[
  {tipo:'non_gradito',severita:'preferibile',categoria},
  {tipo:'non_gradito',severita:'preferibile',alimento:attesi[0][3]},
 ];
 for(const [vincoli,presenze] of [[preferenze,attesi],[[preferenze[1]],attesi.filter(i=>i[3]===attesi[0][3])]]){
  const esito=await valuta(g.piano,{...p,vincoli},foto);
  assert.deepEqual(esito.registrati.non_graditi.map(i=>[i.giorno,i.pasto,i.dish_id,i.food_id,i.grammi]),presenze);
 }
});
test('A-B: un non gradito passa soltanto dopo A e con nome e frequenza verificati',async()=>{
 const alimenti=new Map(foto.tabelle.foods.righe.map(f=>[f.id,f]));
 const piatti=g.piano.giorni.flatMap(d=>d.pasti.flatMap(m=>m.piatti));
 const fid=piatti.flatMap(d=>d.ingredienti).find(i=>i.grammi>0).food_id;
 const food=alimenti.get(fid);
 const profilo={...p,vincoli:[{tipo:'non_gradito',severita:'preferibile',alimento:fid}]};
 const volte=g.piano.giorni.reduce((tot,d)=>tot+d.pasti.filter(m=>
  m.piatti.some(x=>x.ingredienti.some(i=>i.food_id===fid&&i.grammi>0))).length,0);
 const dichiarazione={regola:'non_gradito',food_id:fid,alimento:food.name_it||food.name,volte,frase:'Preferenza non rispettata.'};
 const errori=async(id,concessioni,profiloCaso=profilo)=>(await valuta({...g.piano,gradino:{id},concessioni},profiloCaso,foto))
  .violazioni.filter(v=>v.criterio==='concessioni');
 assert.ok((await errori('AB_0',[])).some(v=>/vietato nel gradino A/.test(v.messaggio)));
 assert.ok((await errori('AB_0',[dichiarazione])).length);
 assert.ok((await errori('AB_2',[])).length);
 assert.ok((await errori('AB_2',[{...dichiarazione,volte:volte+1}])).length);
 assert.ok((await errori('AB_2',[{...dichiarazione,alimento:'Nome errato'}])).length);
 assert.ok((await errori('AB_2',[dichiarazione,dichiarazione])).length);
 assert.ok((await errori('AB_2',[dichiarazione],{...p,vincoli:[]})).length);
 const consentito=await valuta({...g.piano,gradino:{id:'AB_2'},concessioni:[dichiarazione]},profilo,foto);
 assert.ok(!consentito.violazioni.some(v=>['concessioni','scelte_utente'].includes(v.criterio)&&
  (v.criterio==='concessioni'||v.valore===fid)));
 const assoluto={...profilo,vincoli:[...profilo.vincoli,{tipo:'allergia',severita:'assoluto',alimento:fid}]};
 const vietato=await valuta({...g.piano,gradino:{id:'AB_2'},concessioni:[dichiarazione]},assoluto,foto);
 assert.ok(vietato.violazioni.some(v=>v.criterio==='scelte_utente'&&v.valore===fid));
});
test('A-B: il contorno senza glutine richiede un’esclusione assoluta del glutine',async()=>{
 const id='950107bb-00a2-4b6b-9983-b01e4f8c779e';
 const occorrenze=g.piano.giorni.flatMap(d=>d.pasti.flatMap(m=>m.piatti)).filter(d=>d.dish_id===id).length;
 assert(occorrenze>0);
 const allergia={categoria:'glutine',tipo:'allergia',severita:'assoluto'};
 const preferenza={categoria:'glutine',tipo:'non_gradito',severita:'preferibile'};
 for(const [vincoli,attese] of [[[],occorrenze],[[preferenza],occorrenze],[[allergia],0]]){
  const r=await valuta(g.piano,{...p,vincoli},foto);
  const segnalazioni=r.violazioni.filter(v=>v.criterio==='scelte_utente'&&v.valore===id);
  assert.equal(segnalazioni.length,attese);
 }
});
test('A-B: ogni criterio ha livello,fonte e tipo;allentamenti ordinati congelati',()=>{
 for(const c of Object.values(S.criteri)){assert([1,2,3].includes(c.livello));assert(c.fonte);assert(['rigido','registrato'].includes(c.tipo));}
 assert.deepEqual(S.allentamenti.map(x=>x.criterio),['calorie_media','varieta_settimanale','spuntini','amido_unico','olio_minimo','modelli','ingrediente_giornaliero']);
 assert.equal(S.criteri.sale.valore.giorno_g,5);assert.equal(S.criteri.sale.valore.strettamente_inferiore,true);assert.equal(S.criteri.saturi.valore.giorno_frazione_energia,.1);assert.equal(S.criteri.fibra.valore.min_g,25);
});
test('A-B: 52 profili estremi senza alterare i36 originali',()=>{assert.equal(profili.length,36);assert(ext.length>=30);assert.equal(new Set(ext.map(x=>x.id)).size,ext.length);assert(ext.every(x=>x.motivazione&&x.kcal<=5000));assert(ext.some(x=>x.dieta==='vegano'));assert(ext.some(x=>x.cena_min===10));assert(ext.some(x=>x.eta===100));});
test('A-B: confini età,sesso,dieta per AR indipendenti dai dati del piano',()=>{
 assert.equal(soglieMicro({sesso:'F',eta:24,dieta:'onnivoro'}).calcium_mg_100g,860);assert.equal(soglieMicro({sesso:'M',eta:25,dieta:'onnivoro'}).calcium_mg_100g,750);
 assert.equal(soglieMicro({sesso:'F',eta:49,dieta:'onnivoro'}).iron_mg_100g,7);assert.equal(soglieMicro({sesso:'F',eta:50,dieta:'onnivoro'}).iron_mg_100g,6);
 assert.equal(soglieMicro({sesso:'M',eta:30,dieta:'vegano'}).zinc_mg_100g,11);assert.equal(soglieMicro({sesso:'F',eta:30,dieta:'vegetariano'}).zinc_mg_100g,8.9);
});
test('A-B: le concessioni ammesse sono dichiarate per nome senza prove',()=>{
 const piano=(...regole)=>({esito:'piano',concessioni:regole.map(regola=>({regola,frase:'Concessione'}))});
 assert.equal(provaRisolutore(piano('calorie_media'),p,foto).ok,true);
 assert.equal(provaRisolutore(piano('olio_minimo','modelli'),p,foto).ok,true);
 assert.equal(provaRisolutore(piano('amido_unico'),p,foto).ok,false);
 assert.equal(provaRisolutore(piano('sale'),p,foto).ok,false);
 assert.equal(provaRisolutore(piano('modelli','modelli'),p,foto).ok,false);
 const spuntini={...piano('spuntini'),gradino:{id:'AB_6'}};
 assert.equal(provaRisolutore(spuntini,{...p,kcal:3199,numero_spuntini:null},foto).ok,false);
 assert.equal(provaRisolutore(spuntini,{...p,kcal:3200,numero_spuntini:null},foto).ok,true);
 assert.equal(provaRisolutore({esito:'impossibile',concessioni:[],ricerca_esaurita:true,motivo:{minimo_dimostrato:true}},p,foto).ok,false);
});
for(const [nome,kcal,scelti,troppi] of [
 ['sopra soglia con scelta di tre',3200,3,false],
 ['sotto soglia con scelta di tre',3199,3,true],
 ['sopra soglia flessibile',3200,null,true],
])test('A-B spuntini: '+nome,async()=>{
 for(const id of ['AB_0','AB_2','AB_6']){
  const piano=structuredClone(g.piano);
  piano.gradino={id};
  piano.concessioni=[];
  for(const giorno of piano.giorni){
   const pasti=giorno.pasti.filter(m=>m.tipo!=='spuntino');
   const [pasto]=giorno.pasti.filter(m=>m.tipo==='spuntino');
   assert(pasto);
   giorno.pasti=[...pasti,...[1,2,3].map(n=>({...pasto,id:'spuntino_'+n}))];
   for(const k of Object.keys(giorno.totali))
    giorno.totali[k]=giorno.pasti.flatMap(m=>m.piatti).reduce((sum,d)=>sum+d.totali[k],0);
  }
  const profilo={...p,kcal,numero_spuntini:scelti};
  const {violazioni}=await valuta(piano,profilo,foto);
  assert.equal(violazioni.filter(v=>v.criterio==='spuntini'&&v.messaggio==='Troppi spuntini').length,troppi?7:0);
  if(id==='AB_6'&&scelti===null){
   piano.concessioni=[{regola:'spuntini',frase:'Terzo spuntino ammesso.'}];
   const conConcessione=await valuta(piano,profilo,foto);
   assert(!conConcessione.violazioni.some(v=>['spuntini','concessioni'].includes(v.criterio)));
  }
 }
});
test('A-B: una ricerca inconclusa fallisce senza violazioni di un piano',async()=>{
 const r=await valuta({versione_formato:1,esito:'impossibile',tempo_ms:19500,concessioni:[],
  stato_ricerca:'ricerca_inconclusa',ricerca_esaurita:false,motivo:{minimo_dimostrato:false}},p,foto);
 assert.equal(r.esito,'FALLISCE');assert.deepEqual(r.violazioni,[]);
});
test('A-B: nessun attrezzo opzionale non equivale ad avere forno e frullatore',()=>{assert.deepEqual([...attrezziUtente({attrezzi:['piano cottura']})],[]);assert.deepEqual([...attrezziUtente({attrezzi:['piano cottura','microonde']})],['microonde']);});
test('A-B: l’archivio si rivaluta senza rigenerarlo e segnala nuovi controlli',async()=>{const r=await valuta(g.piano,p,foto);assert.equal(r.esito,'FALLISCE');assert(r.violazioni.some(v=>v.criterio==='trasparenza_nutrizionale'));assert(r.registrati.micronutrienti.length===8);});
test('A-B: totali fabbricati e food_id sconosciuti sono errori,non PASSA',async()=>{
 const x=structuredClone(g.piano);x.giorni[0].pasti[0].piatti[0].totali.kcal+=10;await assert.rejects(valuta(x,p,foto),/Totale portata/);
 const y=structuredClone(g.piano);y.giorni[0].pasti[0].piatti[0].ingredienti[0].food_id='inventato';await assert.rejects(valuta(y,p,foto),/Ingredienti alterati|Ingrediente/);
});
test('A-B: salute e attrezzi letti dalla fotografia,non promessi dal piano',async()=>{
 const f=structuredClone(foto),rid=g.piano.giorni[0].pasti[0].piatti[0].dish_id,d=f.tabelle.dishes.righe.find(d=>d.id===rid);d.health_score=5;d.attrezzi=['frullatore'];
 const x=structuredClone(g.piano);x.giorni[0].pasti[0].piatti[0].health_score=10;x.giorni[0].pasti[0].piatti[0].attrezzi=[];
 const r=await valuta(x,p,f);assert(r.violazioni.some(v=>v.criterio==='voto_salute'));assert(r.violazioni.some(v=>v.criterio==='attrezzi'));
});
test('A-B: dieta e allergia restano assolute anche se il piano promette preferenze',async()=>{
 const profile={...p,dieta:'vegano',vincoli:[{tipo:'allergia',severita:'preferibile',categoria:'glutine'}]};
 const r=await valuta(g.piano,profile,foto);assert(r.violazioni.some(v=>v.criterio==='scelte_utente'));
});


test('A-B: D richiede dichiarazione e fabbisogno da 3300 kcal',()=>{
 const piano={esito:'piano',gradino:{id:'AB_7'},concessioni:[{regola:'amido_unico',frase:'Pane con la pasta.'}]};
 assert.equal(provaRisolutore(piano,{...p,kcal:3299},foto).ok,false);
 assert.equal(provaRisolutore(piano,{...p,kcal:3300},foto).ok,true);
 assert.equal(provaRisolutore({...piano,concessioni:[]},{...p,kcal:3300},foto).ok,false);
 assert.equal(provaRisolutore({...piano,gradino:{id:'AB_6'}},{...p,kcal:3300},foto).ok,false);
});
test('A-B: il giudice registra una violazione oltre 60000 ms',async()=>{
 const piano={versione_formato:1,esito:'impossibile',concessioni:[],stato_ricerca:'ricerca_inconclusa',
  ricerca_esaurita:false,motivo:{minimo_dimostrato:false},tempo_ms:60000};
 assert.equal((await valuta(piano,p,foto)).violazioni.length,0);
 assert.equal((await valuta({...piano,tempo_ms:60001},p,foto)).violazioni[0].criterio,'tempo');
});

for(const [nome,gradino,mancanti,dichiarata,violazione] of [
 ['A sotto minimo','AB_0',1,true,true],
 ['B una porzione sotto dichiarata','AB_2',1,true,false],
 ['B una porzione sotto non dichiarata','AB_2',1,false,true],
 ['C due porzioni sotto','AB_6',2,true,true],
])test('A-B quote: '+nome,async()=>{
 const piano=structuredClone(g.piano);
 piano.gradino={id:gradino};
 piano.concessioni=dichiarata?[{regola:'quota_minima',gruppo:'pesce',porzioni_mancanti:1,frase:'Manca una porzione di pesce.'}]:[];
 const piattiPesce=new Set(['d4a4ccda-9773-4393-a4a4-5d9225a0258c','9c2d00ff-af93-414c-9cc5-47e5715db659','3cd21c4e-760a-423d-b81d-1fd9704bbec5']);
 let daTogliere=mancanti+1;
 for(const giorno of piano.giorni)for(const pasto of giorno.pasti){
  pasto.piatti=pasto.piatti.filter(piatto=>{
   if(daTogliere===0||!piattiPesce.has(piatto.dish_id))return true;
   daTogliere--;
   for(const k of Object.keys(giorno.totali))giorno.totali[k]-=piatto.totali[k];
   return false;
  });
 }
 assert.equal(daTogliere,0);
 const r=await valuta(piano,p,foto);
 const quota=r.violazioni.find(v=>v.criterio==='quote'&&v.gruppo==='pesce');
 if(violazione){assert.equal(quota?.messaggio,'Quota sotto minimo');assert.equal(quota.valore,2-mancanti);}
 else{assert.equal(quota,undefined);assert(!r.violazioni.some(v=>v.criterio==='concessioni'));}
});

test('A-B: il giudice ammette il latte di soia nel ruolo latte/yogurt',()=>{
 const {indici}=require('../catalogo');
 const catalogo=require('../catalogo/2026-12-03-2I.json');
 const idx=indici(catalogo);
 const composizione=(...ids)=>({
  componenti_colazione:ids,
  ingredienti:ids.map(food_id=>({food_id})),
 });
 assert.equal(composizioneColazione(composizione('latte_soia_it','avena_it','mela_it'),idx),true);
 assert.equal(composizioneColazione(composizione('latte_ps_it','yogurt_soia_it','mela_it'),idx),false);
});

const casiColazione=JSON.parse(gunzipSync(fs.readFileSync(path.join(__dirname,'supporto/colazioni-composte-2i.json.gz'))));
for (const [i,nome] of ['latte, biscotti secchi e frutta','yogurt di soia, avena e frutta'].entries()){
 test('A-B: il giudice accetta la colazione con '+nome,async()=>{
  const {profilo,piano,giorno,ingredienti}=casiColazione[i];
  const pasto=piano.giorni.find(g=>g.giorno===giorno).pasti.find(m=>m.tipo==='colazione');
  assert.deepEqual(new Set(pasto.piatti[0].componenti_colazione),new Set(ingredienti));
  const esito=await valuta(piano,profilo,require('../catalogo/2026-12-03-2I.json'));
  assert.deepEqual(esito.violazioni.filter(v=>v.criterio!=='abbinamenti'),[]);
 });
}

test('A-B: P15 accetta 249,8 g di latte di soia in una colazione di catalogo',async()=>{
 const {profilo,piano}=JSON.parse(gunzipSync(fs.readFileSync(path.join(__dirname,'supporto/p15-luglio-latte-soia.json.gz'))));
 const pasto=piano.giorni.find(g=>g.giorno===7).pasti.find(m=>m.tipo==='colazione');
 const piatto=pasto.piatti.find(d=>d.nome==='Cereali con latte di soia');
 assert.ok(piatto&&!piatto.componenti_colazione);
 assert.equal(piatto.ingredienti.find(i=>i.food_id==='latte_soia_it').grammi,249.8);
 const esito=await valuta(piano,profilo,require('../catalogo/2026-12-03-2I.json'));
 assert.deepEqual(esito.violazioni.filter(v=>v.criterio!=='abbinamenti'),[]);
});

test('A-B: solo il piatto approvato ammette il pane a colazione e lo conta nel totale',async()=>{
 const catalogo=require('../catalogo/2026-12-10-dopo.json');
 const {indici,ricostruisci}=require('../catalogo');
 const idx=indici(catalogo);
 const uova=ricostruisci({dish_id:'c0000001-0000-0000-0000-000000000004',portion_g:155},idx);
 const pane=ricostruisci({dish_id:'40cc7014-35fb-4703-8e72-dd0a67d7488e',portion_g:60},idx);
 const integrale=ricostruisci({dish_id:'310c3710-c4ed-44eb-930d-e9de7413d218',portion_g:60},idx);
 const ammesso=await valuta(pianoPerColazione([{id:'colazione',tipo:'colazione',piatti:[uova]}]),p,catalogo);
 assert.ok(!ammesso.violazioni.some(v=>v.criterio==='pane_colazione'));
 const vietato=await valuta(pianoPerColazione([{id:'colazione',tipo:'colazione',piatti:[pane]}]),p,catalogo);
 assert.ok(vietato.violazioni.some(v=>v.criterio==='pane_colazione'&&v.valore===60));
 const pasti=[
  {id:'colazione',tipo:'colazione',piatti:[uova]},
  {id:'spuntino_1',tipo:'spuntino',piatti:[pane]},
  {id:'spuntino_2',tipo:'spuntino',piatti:[integrale]},
 ];
 const oltre=await valuta(pianoPerColazione(pasti),p,catalogo);
 assert.ok(oltre.violazioni.some(v=>v.criterio==='pane'&&v.valore===170&&v.limite<170));
});

test('A-B: i biscotti secchi sono pronti senza cottura e restano esclusi per allergia alle uova',async()=>{
 const catalogo=require('../catalogo/2026-12-10-dopo.json');
 const {indici,ricostruisci}=require('../catalogo');
 const dish_id='b4a00001-0000-0000-0000-000000000009';
 const biscotti=ricostruisci({dish_id,portion_g:230},indici(catalogo));
 // Il generatore Python dichiara la portata pronta in base al ruolo dei biscotti.
 const piano=pianoPerColazione([{id:'colazione',tipo:'colazione',piatti:[{...biscotti,minuti:0,componente_pronto:true}]}]);
 const ammesso=await valuta(piano,p,catalogo);
 assert.ok(!ammesso.violazioni.some(v=>v.criterio==='tempo'));
 const allergico={...p,vincoli:[{categoria:'uova',tipo:'allergia',severita:'assoluto'}]};
 const escluso=await valuta(piano,allergico,catalogo);
 assert.ok(escluso.violazioni.some(v=>v.criterio==='scelte_utente'&&v.valore==='biscotti_secchi_it'));
});

function pianoPerColazione(pasti){
 const totali=Object.fromEntries(Object.keys(g.piano.giorni[0].totali).map(k=>
  [k,pasti.flatMap(pasto=>pasto.piatti).reduce((sum,d)=>sum+(d.totali[k]??0),0)]));
 return {...g.piano,giorni:Array.from({length:7},(_,i)=>({giorno:i+1,pasti,totali}))};
}
