'use strict';
// Esegue il validatore Cook originale su tabelle in memoria. Non carica pg/dotenv.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),crypto=require('node:crypto');
async function valida({fotografia,blocco,root}){
 const source=fs.readFileSync(path.join(root,'valida-ricette-cook.js'),'utf8'),tab=fotografia.tabelle;
 const dishes=new Map(tab.dishes.righe.map(d=>[d.id,d])),foods=new Map(tab.foods.righe.map(f=>[f.id,f]));
 const rows=tab.dish_ingredients.righe.map(i=>({...i,...foods.get(i.food_id),food_id:i.food_id,dish_id:i.dish_id}));
 const writes=new Map(),logs=[];let reads=0;
 class OfflineClient{
  async connect(){} async end(){}
  async query(sql,args){
   reads++;const q=sql.replace(/\s+/g,' ').trim().toLowerCase();
   if(q==='select id, name, prep_min from dishes where id = any($1::uuid[])')return {rows:args[0].map(id=>dishes.get(id)).filter(Boolean).map(({id,name,prep_min})=>({id,name,prep_min}))};
   if(q.startsWith('select di.dish_id, di.food_id, di.grams, f.name, f.name_it, f.name_en, f.sinonimi, f.aliases, f.stato from dish_ingredients di join foods f on f.id = di.food_id where di.dish_id = any($1::uuid[])'))return {rows:rows.filter(i=>args[0].includes(i.dish_id))};
   if(q==='select food_id, categoria from categorie_alimenti')return {rows:tab.categorie_alimenti.righe};
   throw Error('Query non prevista:esecuzione offline interrotta');
  }
 }
 const fakeFs={readFileSync(p){if(p!=='lotto.json')throw Error('Lettura file non consentita');return JSON.stringify(blocco);},writeFileSync(p,s){if(p!=='lotto-validazione.json')throw Error('Scrittura non consentita');writes.set(p,s);}};
 const fakeRequire=id=>{if(id==='pg')return {Client:OfflineClient};if(id==='dotenv')return {config(){}};if(id==='fs')return fakeFs;throw Error('Modulo non consentito:'+id);};
 // Il sorgente non viene modificato:main è richiamata e attesa in un contesto separato.
 const footer="main().catch(e => { console.error('ERRORE:', e.message); process.exitCode = 1; });";
 if(!source.trimEnd().endsWith(footer))throw Error('Validatore Cook cambiato:adattatore da rivedere');
 const body=source.trimEnd().slice(0,-footer.length)+'globalThis.__esecuzione=main();';
 const context=vm.createContext({require:fakeRequire,console:{log:(...x)=>logs.push(x.join(' ')),error:(...x)=>logs.push(x.join(' '))},process:{argv:['node','offline','lotto.json'],env:{},exit(){throw Error('Uscita inattesa');}}});
 new vm.Script(body,{filename:'valida-ricette-cook.js'}).runInContext(context,{timeout:5000});await context.__esecuzione;
 if(reads!==3||!writes.has('lotto-validazione.json'))throw Error('Validazione offline incompleta');
 const risultati=JSON.parse(writes.get('lotto-validazione.json'));
 return {ok:risultati.length===blocco.length&&risultati.every(r=>!r.errori.length),risultati,query_in_memoria:reads,connessioni_database:0,sha256_validatore:crypto.createHash('sha256').update(source).digest('hex'),log:logs};
}
module.exports={valida};
if(require.main===module)(async()=>{const [snapshot,batch,out]=process.argv.slice(2);if(!snapshot||!batch)throw Error('Uso:node valida-ricette-cook-offline.cjs fotografia.json lotto.json [esito.json]');const r=await valida({fotografia:JSON.parse(fs.readFileSync(snapshot)),blocco:JSON.parse(fs.readFileSync(batch)),root:path.resolve(__dirname,'../..')});const text=JSON.stringify(r,null,2)+'\n';if(out)fs.writeFileSync(out,text);else console.log(text);if(!r.ok)process.exitCode=1;})().catch(e=>{console.error(e.message);process.exitCode=1;});
