'use strict';
// Dati sintetici riproducibili. Solo codice locale e client in memoria, nessuna rete.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const ROOT=path.resolve(__dirname,'../..');
function random(seed){let a=seed>>>0;return()=>{a+=0x6D2B79F5;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296;};}
function fontiFabbisogno(root){
 const loaded=new Map(),hashes={},now='2026-11-05T00:00:00.000Z';
 class FixedDate extends Date{constructor(...a){super(...(a.length?a:[now]));}static now(){return Date.parse(now);}}
 function load(file){
  file=path.resolve(root,file);if(loaded.has(file))return loaded.get(file).exports;
  if(!['fabbisogno.js','validazione-fabbisogno.js','validazione-profilo.js'].some(n=>file===path.join(root,n)))throw Error('Modulo non consentito');
  const source=fs.readFileSync(file,'utf8');hashes[path.relative(root,file)]=crypto.createHash('sha256').update(source).digest('hex');
  const module={exports:{}};loaded.set(file,module);const requireLocal=name=>{if(!name.startsWith('./'))throw Error('Dipendenza non consentita:'+name);return load(name+'.js');};
  const fn=new vm.Script('(function(module,exports,require){'+source+'\n})',{filename:file}).runInNewContext({Date:FixedDate},{timeout:1000});fn(module,module.exports,requireLocal);return module.exports;
 }
 return {calcolo:load('fabbisogno.js'),hashes};
}
function clientMemoria(tables){return {from(name){if(!Object.hasOwn(tables,name))throw Error('Tabella non consentita:'+name);let single=false;const q={select(){return q;},eq(){return q;},order(){return q;},limit(){return q;},single(){single=true;return q;},maybeSingle(){single=true;return q;},then(ok,fail){return Promise.resolve({data:single?tables[name][0]||null:tables[name],error:null}).then(ok,fail);}};return q;}};}
async function crea({seed=20261105,n=1000,root=ROOT}={}){
 const rng=random(seed),choose=a=>a[Math.floor(rng()*a.length)],integer=(a,b)=>a+Math.floor(rng()*(b-a+1)),subset=(a,p)=>a.filter(()=>rng()<p);
 const {calcolo,hashes}=fontiFabbisogno(root),profiles=[],raw=[];
 const diets=['onnivoro','pescetariano','vegetariano','vegano'],allergies=['glutine','lattosio','frutta_guscio','crostacei','uova','soia'],tools=['forno','frullatore','mixer','piastra','microonde','friggitrice','vaporiera','pressione'];
 let fuoriPerimetro=0;
 for(let i=1;i<=n;i++){
  const id='R'+String(i).padStart(4,'0'),eta=integer(18,100),weight=integer(400,2200)/10,height=integer(140,210),sex=choose(['M','F']);
  const bmi=weight/(height/100)**2,goal=choose(bmi<18.5?['mantenimento','massa']:['dimagrimento','mantenimento','massa']);
  const occupation=choose(['sedentario','in_piedi','fisico','molto_fisico']);
  const sessions=subset(['camminata','corsa','ciclismo','pesi','nuoto','squadra','hiit','yoga'],0.25).map(activity=>({activity,minutes_per_week:choose([60,120,180,240,360]),intensity:choose(['leggera','moderata','intensa'])}));
  const bodyfat=rng()<0.25?integer(5,45):null;
  const users=[{sex,birth_year:2026-eta,height_cm:height,goal,occupation_level:occupation}],measure=[{id:'misura-'+id,measured_on:'2026-11-04',weight_kg:weight,body_fat_pct:bodyfat}];
  const target=await calcolo.preparaTarget(clientMemoria({users,body_measurements:measure,training_sessions:sessions}),id);
  const kcal=Math.min(5000,target.kcal);if(target.kcal>5000)fuoriPerimetro++;
  let cooking=subset([1,2,3,4,5,6,7],0.7);if(!cooking.length)cooking=[integer(1,7)];
  const away=subset([1,2,3,4,5,6,7],0.3),selected=subset(allergies,0.15),constraints=selected.map(categoria=>({categoria,tipo:'allergia',severita:'assoluto'}));
  for(const categoria of ['lattosio','glutine'])if(!selected.includes(categoria)&&rng()<0.1)constraints.push({categoria,tipo:'intolleranza',severita:'assoluto'});
  for(const categoria of subset(['pesce','legumi','latticini','carne_bianca'],0.1))constraints.push({categoria,tipo:'non_gradito',severita:'preferibile'});
  const dinner=rng()<0.7?choose([20,35,60]):integer(10,180),equipment=subset(tools,0.5),diet=choose(diets),snacks=choose([null,0,1,2,3]);
  const household=rng()<0.8?choose([1,2,3,4]):integer(1,12);
  const profile={id,descrizione:'Profilo sintetico '+id+';seme '+seed,sesso:sex,eta,altezza_cm:height,peso_kg:weight,kcal,forza_min_settimana:sessions.filter(x=>x.activity==='pesi').reduce((a,s)=>a+s.minutes_per_week,0),dieta:diet,vincoli:constraints,cena_min:dinner,pranzo_fuori:away.length>0,pranzo_fuori_giorni:away,giorni_cucina:cooking,attrezzi:equipment,numero_spuntini:snacks,inizio_settimana:'2026-11-02'};
  profiles.push(profile);raw.push({id,goal,occupation_level:occupation,training_sessions:sessions,body_fat_pct:bodyfat,household_size:household,kcal_calcolate_originali:target.kcal,kcal_banco:kcal,limite_5000_applicato:target.kcal>5000,proteine_target:target.protein_g_min,modello_target:target.notes});
 }
 const metadata={versione:1,seme:seed,algoritmo:'Mulberry32',anno_riferimento:2026,data_fissa:'2026-11-05T00:00:00Z',profili:n,hash_fonti:hashes,fuori_perimetro_energetico_ricondotti_a_5000:fuoriPerimetro,distribuzioni:{sesso:'uniforme',eta:'interi18–100uniformi',peso:'40–220con passo0.1uniforme',altezza:'interi140–210uniformi',dieta:'uniforme',allergie:'sei selezioni indipendenti,p=0.15',intolleranze:'lattosio/glutine,p=0.1se non già allergia',attrezzi:'otto selezioni indipendenti,p=0.5',giorni_cucina:'sette selezioni,p=0.7;almeno un giorno',pranzi_fuori:'sette selezioni,p=0.3',cena:'70%valoriUI20/35/60;30%interiAPI10–180',spuntini:'uniforme:null,0,1,2,3',sport:'otto sport distinti,p=0.25;minuti e intensitàUI'},limiti:['Campione casuale,non copertura esaustiva delle coppie.','Energia calcolata con le funzioni originali su client in memoria;oltre5000ricondotta al perimetro A-B autorizzato,senza modificare il calcolo originale.','Testo libero API,cucine/paesi esteri,storico e blocchi non campionati qui:richiedono prove separate.','Nessun profilo è un consiglio alimentare reale.'],origine_app:raw};
 return {profiles,metadata};
}
module.exports={crea};
if(require.main===module)(async()=>{const dir=process.argv[2]||path.join(ROOT,'banco');const {profiles,metadata}=await crea();fs.mkdirSync(dir,{recursive:true});for(const[name,value]of [['profili-casuali-1000.json',profiles],['profili-casuali-1000-metadata.json',metadata]])fs.writeFileSync(path.join(dir,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({profili:profiles.length,seme:metadata.seme,oltre5000:metadata.fuori_perimetro_energetico_ricondotti_a_5000}));})().catch(e=>{console.error(e.stack);process.exitCode=1;});
