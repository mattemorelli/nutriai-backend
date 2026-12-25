const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto');
const{assembla,overlay,copertura,backup,atomico}=require('../../generatore-py/strumenti/costruisci-2H-offline.cjs');
const{fixture}=require('./supporto/lotto-offline.cjs');
const {caricaClassificazione}=require('../../generatore-py/strumenti/carica-classificazione.cjs');
const ROOT=path.resolve(__dirname,'../..'),baseFile=path.join(ROOT,'banco/catalogo/2026-11-05-2G.json');
const raw=fs.readFileSync(baseFile),foto=JSON.parse(raw),cl=caricaClassificazione(baseFile,crypto.createHash('sha256').update(raw).digest('hex')).alimenti;
test('copertura ricalcolata coincide con i dati verificati della2G',()=>{
 const r=copertura(foto,cl);for(const[field,v]of Object.entries(r)){const b=foto.origine_offline.copertura_micronutrienti[field];for(const k of ['grammi_totali','grammi_noti','percentuale_grammi'])assert.ok(Math.abs(v[k]-b[k])<1e-8);for(const k of ['stato','alimenti_noti','alimenti_totali','obbligatori_mancanti'])assert.deepEqual(v[k],b[k]);}
});
test('overlay completo preserva alimenti,ricette estranee e2G',async()=>{
 const d=fixture(foto,ROOT),before=JSON.stringify(foto),r=await assembla({base:foto,baseBytes:raw,lotti:[{nome:'lotto-01.json',contenuto:[d],correzioni:false}],classes:cl,root:ROOT});
 assert.equal(r.verifica.ok,true);assert.equal(r.verifica.piatti_nuovi,1);assert.equal(r.verifica.connessioni_database,0);assert.equal(JSON.stringify(foto),before);assert.deepEqual(r.fotografia.tabelle.foods,foto.tabelle.foods);assert.equal(r.fotografia.tabelle.dishes.conteggio,foto.tabelle.dishes.conteggio+1);assert.equal(r.fotografia.tabelle.dish_ingredients.conteggio,foto.tabelle.dish_ingredients.conteggio+d.ingredienti.length);
 assert.equal(r.fotografia.origine_offline.sha256,crypto.createHash('sha256').update(raw).digest('hex'));
});
test('un lotto non valido non produce una fotografia accettata',async()=>{
 const d=fixture(foto,ROOT);d.steps=['Scola.'];await assert.rejects(()=>assembla({base:foto,lotti:[{nome:'lotto-01.json',contenuto:[d],correzioni:false}],classes:cl,root:ROOT}),/Lotto rifiutato/);
 assert.throws(()=>overlay(foto,[{...d,id:foto.tabelle.dishes.righe[0].id}],false),/non coerente/);
});
test('backup verificato prima di sostituire un file e scrittura atomica',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'nutriai-2H-test-'));try{const dest=path.join(dir,'2H.json');fs.writeFileSync(dest,'vecchia');const b=backup(dest,path.join(dir,'backup'));atomico(dest,Buffer.from('nuova'));assert.equal(fs.readFileSync(b,'utf8'),'vecchia');assert.equal(fs.readFileSync(dest,'utf8'),'nuova');assert.equal(fs.readdirSync(dir).filter(x=>x.includes('.tmp')).length,0);}finally{fs.rmSync(dir,{recursive:true,force:true});}
});
test('verifica Python indipendente accetta la copia e boccia grammi alterati',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'nutriai-2H-indipendente-'));
 try{
  const d=fixture(foto,ROOT),batch=Buffer.from(JSON.stringify([d],null,2)+'\n'),name='generatore-py/catalogo-nuovo/lotto-01.json',hash=b=>crypto.createHash('sha256').update(b).digest('hex');
  const r=await assembla({base:foto,baseBytes:raw,lotti:[{nome:name,contenuto:[d],sha256:hash(batch),correzioni:false}],classes:cl,root:ROOT});
  const dest=path.join(dir,'2H.json'),base=path.join(dir,'2G.json'),out=path.join(dir,'esito.json');fs.writeFileSync(base,raw);fs.writeFileSync(path.join(dir,'lotto-01.json'),batch);
  // Replica il layout della coppia fotografia/classificazione in una directory di prova.
  const verificaScript=path.join(dir,'strumenti/verifica-2H-offline.py');
  fs.mkdirSync(path.dirname(verificaScript));fs.mkdirSync(path.join(dir,'dati'));
  fs.copyFileSync(path.join(ROOT,'generatore-py/strumenti/verifica-2H-offline.py'),verificaScript);
  for(const n of ['ruoli-colazione.json','piatti-per-chi.json'])fs.copyFileSync(path.join(ROOT,'generatore-py/dati',n),path.join(dir,'dati',n));
  fs.symlinkSync(path.join(ROOT,'generatore-py/quadrio_gen'),path.join(dir,'quadrio_gen'),'dir');
  function save(){const b=Buffer.from(JSON.stringify(r.fotografia,null,2)+'\n');fs.writeFileSync(dest,b);const digest=hash(b);fs.writeFileSync(path.join(dir,'dati','classificazione-'+digest+'.json'),JSON.stringify({fotografia_sha256:digest,alimenti:cl}));}
  function verify(){return require('node:child_process').spawnSync(path.join(ROOT,'generatore-py/.venv/bin/python'),['-B',verificaScript,'--base',base,'--fotografia',dest,'--lotti-dir',dir,'--output',out],{encoding:'utf8',env:{PATH:process.env.PATH,TZ:'Europe/Rome'}});}
  save();let v=verify();assert.equal(v.status,0,v.stdout+v.stderr);assert.equal(JSON.parse(fs.readFileSync(out)).ok,true);
  r.fotografia.tabelle.dish_ingredients.righe.find(i=>i.dish_id===d.id).grams+=1;save();v=verify();assert.equal(v.status,1,v.stdout+v.stderr);assert.ok(JSON.parse(fs.readFileSync(out)).errori.includes('Ingredienti diversi dagli overlay dichiarati'));
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
