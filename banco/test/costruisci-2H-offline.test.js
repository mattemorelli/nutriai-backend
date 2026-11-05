const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto');
const{assembla,overlay,copertura,backup,atomico}=require('../../generatore-py/strumenti/costruisci-2H-offline.cjs');
const{fixture}=require('./supporto/lotto-offline.cjs');
const ROOT=path.resolve(__dirname,'../..'),raw=fs.readFileSync(path.join(ROOT,'banco/catalogo/2026-11-05-2G.json')),foto=JSON.parse(raw),cl=JSON.parse(fs.readFileSync(path.join(ROOT,'generatore-py/dati/classificazione-7ba148722646a918a3bd7423fbab417394f02eda1aa2ab8fd72fa3bd7ee34e69.json'))).alimenti;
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
