'use strict';
// Overlay deterministico su file. Non importa alcun modulo di connessione.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {valida}=require('./valida-lotto-offline.cjs');
const ROOT=path.resolve(__dirname,'../..'),FIELDS=['calcium_mg_100g','iron_mg_100g','zinc_mg_100g','folate_ug_dfe_100g'];
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const bytes=x=>Buffer.from(JSON.stringify(x,null,2)+'\n');
function copertura(foto,classes){
 const t=foto.tabelle,foods=new Map(t.foods.righe.map(f=>[f.id,f])),it=new Set(t.dishes.righe.filter(d=>(d.mercati||[]).includes('it')).map(d=>d.id)),grams=new Map();
 for(const i of t.dish_ingredients.righe)if(it.has(i.dish_id))grams.set(i.food_id,(grams.get(i.food_id)||0)+i.grams);
 const total=[...grams.values()].reduce((a,b)=>a+b,0),critical=new Set(['carne_rossa','carne_bianca','pesce_fresco','pesce_conservato','crostacei_molluschi','legumi','farina_legumi','tofu_tempeh','formaggio_leggero','formaggio_grasso','latte','yogurt','pasta_riso','pane','farine_cereali','polenta','cereali_colazione','fette_biscottate','biscotti_secchi']);
 const mandatory=[...grams.keys()].filter(id=>grams.get(id)>=total*.01||critical.has(classes[id]?.gruppo)||/spinac|biet|cicori|scarol|indivi|valerian|rucol|cavol|kale|crescione/i.test(foods.get(id).name_it||''));
 return Object.fromEntries(FIELDS.map(field=>{const known=[...grams.keys()].filter(id=>Number.isFinite(foods.get(id)[field])),knownSet=new Set(known),missing=mandatory.filter(id=>!knownSet.has(id)).sort(),mass=known.reduce((a,id)=>a+grams.get(id),0),pct=100*mass/total;return[field,{grammi_totali:total,grammi_noti:mass,percentuale_grammi:pct,alimenti_noti:known.length,alimenti_totali:grams.size,alimenti_obbligatori:mandatory.length,obbligatori_mancanti:missing,stato:pct>=95&&!missing.length?'obbligatorio':'solo_misurato_con_avviso',grammi_mancanti_per_alimento:Object.fromEntries([...grams].filter(([id])=>!knownSet.has(id)).sort(([a],[b])=>a.localeCompare(b)))}];}));
}
function overlay(foto,lotto,correzioni){
 const out=structuredClone(foto),t=out.tabelle,ids=new Set(lotto.map(d=>d.id)),old=new Set(t.dishes.righe.map(d=>d.id));
 if(ids.size!==lotto.length)throw Error('ID duplicati nel lotto');
 for(const d of lotto)if(correzioni?!old.has(d.id):old.has(d.id))throw Error('Tipo di overlay non coerente per:'+d.id);
 const dishes=lotto.map(d=>Object.fromEntries(Object.entries(d).filter(([k])=>!['ingredienti','controlli_autore'].includes(k))));
 t.dishes.righe=t.dishes.righe.filter(d=>!ids.has(d.id)).concat(dishes);
 t.dish_ingredients.righe=t.dish_ingredients.righe.filter(i=>!ids.has(i.dish_id)).concat(lotto.flatMap(d=>d.ingredienti.map(i=>({dish_id:d.id,food_id:i.food_id,grams:i.grams}))));
 for(const name of ['dishes','dish_ingredients']){
  const table=t[name],key=r=>JSON.stringify(table.ordine.map(k=>r[k]));table.righe.sort((a,b)=>{for(const k of table.ordine){if(a[k]<b[k])return-1;if(a[k]>b[k])return 1;}return 0;});
  table.conteggio=table.righe.length;table.chiavi_distinte=new Set(table.righe.map(key)).size;
  if(table.chiavi_distinte!==table.conteggio)throw Error('Chiave duplicata:'+name);
  table.colonne=[...new Set([...table.colonne,...table.righe.flatMap(r=>Object.keys(r))])].sort();
 }
 return out;
}
async function assembla({base,baseBytes,lotti,classes,root=ROOT,baseNome='banco/catalogo/2026-11-05-2G.json'}){
 let foto=structuredClone(base);const sources=[],validations=[];let nuovi=0,corretti=0;
 for(const input of lotti){
  const{nome,contenuto,correzioni}=input;if(!Array.isArray(contenuto)||!contenuto.length)throw Error('Lotto vuoto:'+nome);
  const validation=await valida({fotografia:foto,lotto:contenuto,root,correzioni});validations.push({file:nome,...validation});
  if(!validation.ok)throw Error('Lotto rifiutato:'+nome+';'+JSON.stringify(validation.risultati.filter(r=>r.errori.length)));
  foto=overlay(foto,contenuto,correzioni);if(correzioni)corretti+=contenuto.length;else nuovi+=contenuto.length;
  sources.push({file:nome,sha256:input.sha256||sha(bytes(contenuto)),piatti:contenuto.length,correzioni:!!correzioni});
 }
 // Controlli di preservazione:ogni tabella estranea all'overlay resta identica.
 for(const name of Object.keys(base.tabelle))if(!['dishes','dish_ingredients'].includes(name)&&JSON.stringify(foto.tabelle[name])!==JSON.stringify(base.tabelle[name]))throw Error('Tabella estranea modificata:'+name);
 const affected=new Set(lotti.flatMap(x=>x.contenuto.map(d=>d.id)));
 const untouched=x=>x.tabelle.dishes.righe.filter(d=>!affected.has(d.id)).sort((a,b)=>a.id.localeCompare(b.id));
 if(JSON.stringify(untouched(base))!==JSON.stringify(untouched(foto)))throw Error('Ricette estranee modificate');
 const coverage=copertura(foto,classes);
 for(const field of FIELDS)if(base.origine_offline.copertura_micronutrienti[field].stato==='obbligatorio'&&coverage[field].stato!=='obbligatorio')throw Error('Copertura obbligatoria degradata:'+field);
 foto.etichetta='2H';foto.origine_offline={...foto.origine_offline,base:baseNome,sha256:sha(baseBytes||bytes(base)),database_modificato:false,decisione:'Continuazione notturna:solo file,overlay2G+lotti+correzioni;nessuna connessione al database.',lotti:sources,copertura_micronutrienti:coverage};
 return{fotografia:foto,verifica:{ok:true,connessioni_database:0,piatti_nuovi:nuovi,piatti_corretti:corretti,piatti_scartati:0,tabelle_estranee_identiche:true,ricette_estranee_identiche:true,copertura:coverage,validazioni:validations}};
}
function atomico(file,data){fs.mkdirSync(path.dirname(file),{recursive:true});const tmp=file+'.tmp-'+process.pid;fs.writeFileSync(tmp,data,{flag:'wx'});try{fs.renameSync(tmp,file);}finally{if(fs.existsSync(tmp))fs.unlinkSync(tmp);}}
function backup(file,dir){if(!fs.existsSync(file))return null;const data=fs.readFileSync(file),dest=path.join(dir,'2H-offline-'+sha(data)+'.json');fs.mkdirSync(dir,{recursive:true});if(fs.existsSync(dest)){if(sha(fs.readFileSync(dest))!==sha(data))throw Error('Backup esistente corrotto');}else fs.writeFileSync(dest,data,{flag:'wx'});return dest;}
async function main(){
 const dir=path.join(ROOT,'generatore-py/catalogo-nuovo'),baseFile=path.join(ROOT,fs.existsSync(path.join(ROOT,'banco/catalogo/2026-11-05-2G-revisione-sale.json'))?'banco/catalogo/2026-11-05-2G-revisione-sale.json':'banco/catalogo/2026-11-05-2G.json'),dest=path.join(ROOT,'banco/catalogo/2026-11-06-2H.json'),raw=fs.readFileSync(baseFile),base=JSON.parse(raw);
 const names=fs.readdirSync(dir).filter(n=>/^(lotto|correzioni)-\d{2}\.json$/.test(n)).sort((a,b)=>{const n=x=>Number(x.match(/\d+/)[0]);return n(a)-n(b)||a.localeCompare(b);});
 if(!names.length)throw Error('Nessun lotto accettato:non creo una2Hidentica alla2G');
 const classFile=path.join(ROOT,'generatore-py/dati/classificazione-'+sha(raw)+'.json'),cl=JSON.parse(fs.readFileSync(classFile));if(cl.fotografia_sha256!==sha(raw))throw Error('Classificazione non corrispondente alla2G');
 const lotti=names.map(nome=>{const raw=fs.readFileSync(path.join(dir,nome));return{nome:'generatore-py/catalogo-nuovo/'+nome,contenuto:JSON.parse(raw),sha256:sha(raw),correzioni:nome.startsWith('correzioni-')};});
 const result=await assembla({base,baseBytes:raw,lotti,classes:cl.alimenti,baseNome:path.relative(ROOT,baseFile)});
 if(sha(fs.readFileSync(baseFile))!==sha(raw))throw Error('La2Gè cambiata durante la costruzione');
 const data=bytes(result.fotografia),hash=sha(data),classification={...cl,fotografia_sha256:hash,origine_classificazione:'Alimenti identici alla2G;nessun alimento nuovo.'};
 const previous=backup(dest,path.join(ROOT,'banco/backup'));atomico(path.join(ROOT,'generatore-py/dati/classificazione-'+hash+'.json'),bytes(classification));atomico(dest,data);
 const report={...result.verifica,fotografia:'banco/catalogo/2026-11-06-2H.json',fotografia_sha256:hash,base_sha256:sha(raw),backup_precedente:previous?path.relative(ROOT,previous):null};
 atomico(path.join(dir,'verifica-2H.json'),bytes(report));console.log(JSON.stringify({ok:true,sha256:hash,nuovi:report.piatti_nuovi,corretti:report.piatti_corretti}));
}
module.exports={assembla,overlay,copertura,atomico,backup};if(require.main===module)main().catch(e=>{console.error(e.stack);process.exitCode=1;});
