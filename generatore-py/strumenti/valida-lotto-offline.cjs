'use strict';
// Nessuna credenziale e nessun client esterno:solo sorgenti puri e fotografia locale.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const {valida:validaCook}=require('./valida-ricette-cook-offline.cjs');
const ROOT=path.resolve(__dirname,'../..');
function puro(nome,root=ROOT){
 const module={exports:{}};const source=fs.readFileSync(path.join(root,nome),'utf8');
 function req(id){if(id==='dotenv')return {config(){}};if(id==='pg')return {Client:class{constructor(){throw Error('Database vietato');}}};throw Error('Import vietato:'+id);}
 req.main=null;new vm.Script(source,{filename:nome}).runInNewContext({module,exports:module.exports,require:req,console:{log(){},error(){}}},{timeout:1000});return module.exports;
}
function norm(s){return(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();}
function ruoli(d,foods,root=ROOT){
 const{mappaDaAlimenti,classificaPiatti}=puro('classifica-ruoli-piatti.js',root);
 const ii=d.ingredienti.map(i=>({...i,proteina:foods.get(i.food_id).protein_100g*i.grams/100}));
 return classificaPiatti([d],{[d.id]:ii},mappaDaAlimenti([...foods.values()]));
}
const VERBI_IT=/\b(scola|sciacqua|lava|taglia|affetta|asciuga|emulsiona|mescola|condisci|scalda|aggiungi|versa|cuoci|spegni|servi|copri|trita|unisci|disponi|grattugia|schiaccia|sbuccia|pela|rimuovi|tosta|salta|appassisci|rosola|distribuisci)\b/gi;
const VERBI_EN=/\b(drain|rinse|wash|cut|dice|slice|dry|whisk|mix|dress|heat|add|pour|cook|serve|cover|chop|combine|arrange|grate|mash|peel|remove|toast|saute|wilt|brown|scatter|spread)\b/gi;
async function valida({fotografia,lotto,root=ROOT,correzioni=false}){
 const errors=[],results=[],tab=fotografia.tabelle,foods=new Map(tab.foods.righe.map(f=>[f.id,f])),old=new Map(tab.dishes.righe.map(d=>[d.id,d]));
 if(!Array.isArray(lotto)||!lotto.length||lotto.length>20)throw Error('Lotto:richiesti da1a20piatti');
 const names=new Set(tab.dishes.righe.filter(d=>!correzioni||!lotto.some(x=>x.id===d.id)).map(d=>norm(d.paese)+':'+norm(d.name))),ids=new Set();
 const snapshot=structuredClone(fotografia),replacements=new Set(lotto.map(d=>d.id));
 snapshot.tabelle.dishes.righe=snapshot.tabelle.dishes.righe.filter(d=>!replacements.has(d.id)).concat(lotto);
 snapshot.tabelle.dish_ingredients.righe=snapshot.tabelle.dish_ingredients.righe.filter(i=>!replacements.has(i.dish_id));
 for(const d of lotto){
  const err=[];const add=x=>err.push(x);const key=norm(d.paese)+':'+norm(d.name);
  if(!/^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(d.id)||ids.has(d.id))add('ID invalido o duplicato');ids.add(d.id);
  if(correzioni?!old.has(d.id):old.has(d.id))add('ID non coerente con lotto nuovo/correzione');
  if(names.has(key))add('Nome duplicato nello stesso paese');names.add(key);
  for(const k of ['name','name_en','cucina','paese','profilo','famiglia','meal_slot','tecnica','occasione','ruolo_primario'])if(typeof d[k]!=='string'||!d[k].trim())add('Campo mancante:'+k);
  if(d.paese!=='italia'||!Array.isArray(d.mercati)||!d.mercati.includes('it'))add('Perimetro Italia non dichiarato');
  if(!['colazione','primo','secondo','contorno','spuntino'].includes(d.meal_slot))add('Slot invalido');
  if(!['neutro','mediterraneo','europeo-leggero','europeo-ricco','asiatico-orientale','asiatico-sudest','latino-messicano-ampio','latino-chimichurri','americano'].includes(d.profilo)||!['mediterranea','neutra','latina','asiatica','americana'].includes(d.famiglia))add('Profilo/famiglia non ammessi');
  for(const k of ['freddo','trasportabile','ha_amido','ha_proteina','base_amidacea','salsa_industriale'])if(typeof d[k]!=='boolean')add('Booleano mancante:'+k);
  if(!Array.isArray(d.attrezzi)||d.attrezzi.some(t=>!['forno','frullatore','mixer','piastra','microonde','friggitrice','vaporiera','pressione'].includes(t)))add('Attrezzi non validi');
  if(!Number.isInteger(d.prep_min)||d.prep_min<1||d.occasione==='quotidiano'&&d.prep_min>25||d.freddo&&d.prep_min>10)add('Tempo non coerente');
  if(!Number.isFinite(d.health_score)||d.health_score<6||d.health_score>10)add('Voto salute non valido');
  if(!Array.isArray(d.ingredienti)||!d.ingredienti.length){add('Ingredienti assenti');results.push({id:d.id,errori:err});continue;}
  const seen=new Set();let ingredientsOK=true;
  for(const[flag,category]of Object.entries({contiene_glutine:'glutine',contiene_lattosio:'lattosio',contiene_frutta_secca:'frutta_guscio'})){const actual=d.ingredienti.some(i=>tab.categorie_alimenti.righe.some(c=>c.food_id===i.food_id&&c.categoria===category));if(d[flag]!==actual)add('Flag allergene incoerente:'+flag);}
  for(const i of d.ingredienti){
   if(!foods.has(i.food_id)||seen.has(i.food_id)||!Number.isFinite(i.grams)||i.grams<=0){add('Ingrediente sconosciuto,duplicato o grammi non validi:'+i.food_id);ingredientsOK=false;continue;}seen.add(i.food_id);
   const f=foods.get(i.food_id);for(const k of ['kcal_100g','protein_100g','carb_100g','sugar_100g','fat_100g','sat_fat_100g','fibre_100g','salt_100g','calcium_mg_100g','iron_mg_100g','zinc_mg_100g','free_sugar_g_100g'])if(!Number.isFinite(f[k])||f[k]<0)add('Dato non verificabile:'+i.food_id+'/'+k);
   snapshot.tabelle.dish_ingredients.righe.push({dish_id:d.id,food_id:i.food_id,grams:i.grams});
  }
  // Dizionario esplicito e controllabile:ogni ingrediente nominato nel titolo
  // deve essere riconosciuto dal dizionario e presente con il suo food_id.
  for(const k of ['cucina_di_casa_italiana','tempi_verificati','passi_completi','ingredienti_passi_verificati','sicurezza_verificata'])if(d.controlli_autore?.revisione?.[k]!==true)add('Revisione esplicita dell’autore mancante:'+k);
  const title=d.controlli_autore?.titolo_ingredienti;
  if(!title||!Object.keys(title).length)add('Manca la mappa degli ingredienti del titolo');
  else{
   let residual=' '+norm(d.name)+' ';
   for(const[term,fids]of Object.entries(title)){
    if(!residual.includes(' '+norm(term)+' '))add('Termine dichiarato assente dal titolo:'+term);
    if(!Array.isArray(fids)||!fids.length||!fids.some(fid=>seen.has(fid)))add('Ingrediente del titolo assente:'+term);
    else{const tokens=norm(term).split(' ');const lexical=fids.some(fid=>{const f=foods.get(fid);if(!f)return false;const names=norm((f.name_it||'')+' '+(f.name||''));return tokens.every(t=>names.split(' ').some(w=>w===t||t.length>=5&&w.startsWith(t.slice(0,-1))));});if(!lexical)add('Termine del titolo non corrisponde al nome dell’alimento:'+term);}
    residual=residual.replace(' '+norm(term)+' ',' ');
   }
   const ignored=new Set('insalata tiepida calda fredda di e con al alla allo ai alle in padella veloce veloci crema zuppa minestra bowl per colazione'.split(' '));
   if(residual.trim().split(/\s+/).some(w=>w&&!ignored.has(w)))add('Parola del titolo non verificata:'+residual.trim());
  }
  for(const [lang,why,verbs]of [['steps',/perch[eé]/i,VERBI_IT],['steps_en',/because|so that/i,VERBI_EN]]){
   if(!Array.isArray(d[lang]))continue;
   d[lang].forEach((step,j)=>{
    if(!why.test(step))add(lang+'/'+(j+1)+':manca il perché');
    let action=step.split(why)[0];if(/^(mentre|while)\b/i.test(action)){if(!action.includes(','))add(lang+'/'+(j+1)+':parallelismo ambiguo');action=action.slice(action.indexOf(',')+1);}
    const matches=action.match(verbs)||[];if(matches.length!==1)add(lang+'/'+(j+1)+':richiesta una sola azione esplicita');
    if(!/\b\d+(?:-\d+)? min\b/.test(step))add(lang+'/'+(j+1)+':tempo esplicito mancante');
    if(/nel frattempo|meanwhile/i.test(step))add(lang+'/'+(j+1)+':parallelismo non conforme');
   });
  }
  if(ingredientsOK){
   const rr=ruoli(d,foods,root),r=rr.aggiornamenti[0];if(!r||rr.dubbi.length)add('Ruoli non verificati:'+JSON.stringify(rr.dubbi));
   else if(r.ruolo_primario!==d.ruolo_primario||[...r.ruoli_coperti].sort().join('|')!==[...(d.ruoli_coperti||[])].sort().join('|'))add('Ruoli diversi dalla regola9');
   const total={kcal:0,satFat:0,salt:0,fibre:0,grammiProcessata:0};
   for(const i of d.ingredienti){const f=foods.get(i.food_id);for(const[k,field]of Object.entries({kcal:'kcal_100g',satFat:'sat_fat_100g',salt:'salt_100g',fibre:'fibre_100g'}))total[k]+=f[field]*i.grams/100;if(tab.categorie_alimenti.righe.some(c=>c.food_id===i.food_id&&c.categoria==='carne_processata'))total.grammiProcessata+=i.grams;}
   const vote=puro('voto-piatti.js',root).votoCalcolato(total,d.salsa_industriale);
   if(!vote||Math.abs(vote.voto-d.health_score)>2)add('Voto divergente oltre2punti dal controllo originale');
   if(d.meal_slot==='secondo'&&d.ingredienti.some(i=>tab.categorie_alimenti.righe.some(c=>c.food_id===i.food_id&&c.categoria==='legumi'))&&(d.health_score<9||d.health_score>9.4))add('Voto legumi fuori scala CLAUDE');
   results.push({id:d.id,name:d.name,errori:err,voto_calcolato:vote,ruoli_calcolati:r});
  }else results.push({id:d.id,name:d.name,errori:err});
 }
 if(results.some(r=>r.errori.some(e=>e.startsWith('Ingrediente sconosciuto'))))return {ok:false,risultati:results,connessioni_database:0};
 const cook=await validaCook({fotografia:snapshot,blocco:lotto,root});
 for(const r of results)r.errori.push(...(cook.risultati.find(x=>x.id===r.id)?.errori||['Esito Cook assente']));
 return {ok:results.length===lotto.length&&results.every(r=>!r.errori.length)&&cook.ok,risultati:results,cook,connessioni_database:0,limite:'Controlli sintattici e numerici;realismo culinario,completezza delle istruzioni e plausibilità dei tempi richiedono anche la revisione esplicita dell’autore.'};
}
module.exports={valida,puro,ruoli};
if(require.main===module)(async()=>{const[photo,batch,out]=process.argv.slice(2);if(!photo||!batch||!out)throw Error('Uso:fotografia lotto esito');const r=await valida({fotografia:JSON.parse(fs.readFileSync(photo)),lotto:JSON.parse(fs.readFileSync(batch)),correzioni:process.argv.includes('--correzioni')});fs.writeFileSync(out,JSON.stringify(r,null,2)+'\n');console.log(JSON.stringify({ok:r.ok,piatti:r.risultati.length,errori:r.risultati.filter(x=>x.errori.length).map(x=>({nome:x.name,errori:x.errori}))}));if(!r.ok)process.exitCode=1;})().catch(e=>{console.error(e.stack);process.exitCode=1;});
