'use strict';
// Una tantum, decisioni 2E. db.js esegue sia le letture sia l'unica transazione.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {ROOT,sha,scriviJson}=require('./util');
const piano=require('./operazioni-catalogo-2e.json');
const DIR=path.join(__dirname,'backup'),BACKUP=path.join(DIR,'catalogo-pre-2E.json'),VERIFICA=path.join(DIR,'verifica-catalogo-2E.json');
const ids=piano.piatti_da_leggere,patchIds=Object.keys(piano.patch_dishes);
const ordine=(a,b)=>a.id.localeCompare(b.id),ordIng=(a,b)=>a.dish_id.localeCompare(b.dish_id)||a.food_id.localeCompare(b.food_id);
function lista(xs){assert.ok(xs.every(id=>/^[a-f0-9-]{36}$/.test(id)));return xs.map(id=>"'"+id+"'::uuid").join(',');}
function literal(x){const s=JSON.stringify(x);let tag='$json_2e$';while(s.includes(tag))tag=tag.slice(0,-1)+'x$';return tag+s+tag+'::jsonb';}
function sqlDb(sql,solaLettura=true,file=null){
 let args;
 if(file){
  // Legge il SQL già salvato, evitando il limite del sistema sugli argomenti.
  // db.js resta intatto e riceve l'intera transazione come process.argv[2].
  args=['-e',"process.argv[2]=require('node:fs').readFileSync(process.argv[1],'utf8');require("+JSON.stringify(path.join(ROOT,'db.js'))+");",file];
 }else args=[...(solaLettura?['--require',path.join(__dirname,'sola-lettura.cjs')]:[]),path.join(ROOT,'db.js'),sql];
 return execFileSync(process.execPath,args,{cwd:ROOT,encoding:'utf8',maxBuffer:60*1024*1024});
}
function query(){
 const hash=(tab,ord,filtro='')=>`(SELECT md5(COALESCE(string_agg(to_jsonb(t)::text,'' ORDER BY ${ord}),'')) FROM ${tab} t ${filtro})`;
 const esclusi=piano.ingredienti_da_rimuovere.map(i=>`(dish_id='${i.dish_id}'::uuid AND food_id='${i.food_id}')`).join(' OR ');
 return `SELECT jsonb_build_object('acquisita_il',statement_timestamp(),
 'dishes',(SELECT jsonb_agg(to_jsonb(d) ORDER BY id) FROM public.dishes d WHERE id IN (${lista(ids)})),
 'dish_ingredients',(SELECT jsonb_agg(to_jsonb(i) ORDER BY dish_id,food_id) FROM public.dish_ingredients i WHERE dish_id IN (${lista(ids)})),
 'foods',(SELECT jsonb_agg(to_jsonb(f) ORDER BY id) FROM public.foods f),
 'casserole',(SELECT to_jsonb(d) FROM public.dishes d WHERE id='${piano.protetto_casserole}'::uuid),
 'catalogo_versione',(SELECT jsonb_agg(to_jsonb(v) ORDER BY id) FROM quadrio_internal.catalogo_versione v),
 'hash',jsonb_build_object('altre_dishes',${hash('public.dishes','id',`WHERE id NOT IN (${lista(ids)})`)},
 'altri_ingredienti',${hash('public.dish_ingredients','dish_id,food_id',`WHERE NOT (${esclusi})`)},
 'foods',${hash('public.foods','id')},'categorie',${hash('public.categorie','codice')},
 'categorie_alimenti',${hash('public.categorie_alimenti','food_id,categoria')},'tag_nutrizionali',${hash('public.tag_nutrizionali','food_id,tag')},'alias_categoria',${hash('public.alias_categoria','alias')})) AS dati`;
}
function leggi(){return JSON.parse(sqlDb(query()))[0].dati;}
const tolto=i=>piano.ingredienti_da_rimuovere.some(x=>x.dish_id===i.dish_id&&x.food_id===i.food_id);
function attese(prima){return prima.dishes.map(d=>({...d,...(piano.patch_dishes[d.id]||{})}));}
function controllaDecisioni(){
 assert.equal(sha(fs.readFileSync(path.join(__dirname,'revisione-italia.md'))),piano.revisione_sha256);
 assert.equal(sha(fs.readFileSync(path.join(ROOT,piano.fotografia_2d))),piano.fotografia_2d_sha256);
 const md=fs.readFileSync(path.join(__dirname,'revisione-italia-decisioni.md'),'utf8');
 const righe=[...md.matchAll(/^\| (\d{3}) \| ([a-f0-9-]{36}) \| (.*?) \| (.*?) \|$/gm)];
 assert.equal(righe.length,288);assert.equal(new Set(righe.map(x=>x[2])).size,288);
 for(let i=0;i<288;i++){const r=piano.righe_revisione[i];assert.equal(Number(righe[i][1]),r.riga);assert.equal(righe[i][2],r.dish_id);assert.equal(righe[i][3],r.nome);assert.ok(righe[i][4].startsWith(r.azione_finale));}
 assert.equal(ids.length,290);assert.equal(patchIds.length,166);assert.equal(piano.ingredienti_da_rimuovere.length,3);
 assert.deepEqual(piano.conteggi_destinazioni,{NEUTRO:158,ITALIA:110,'TOGLI IT':20});
 for(const p of Object.values(piano.patch_dishes))assert.ok(Object.keys(p).every(k=>['name','name_en','paese','profilo','mercati','ruolo_primario','ruoli_coperti'].includes(k)));
}
function nutrienti(prima,dopoDishes,dopoIngredienti){
 const {arricchisciPiattiDaCache}=require('../genera');
 const foto=JSON.parse(fs.readFileSync(path.join(ROOT,piano.fotografia_2d))),categorieDi={},tagDi={};
 for(const c of foto.tabelle.categorie_alimenti.righe)(categorieDi[c.food_id]??=new Set()).add(c.categoria);
 for(const c of foto.tabelle.tag_nutrizionali.righe)(tagDi[c.food_id]??=new Set()).add(c.tag);
 const foods=new Map(prima.foods.map(f=>[f.id,f]));
 function calcola(ds,ings){
  const ingredientiPerDish={};for(const i of ings)(ingredientiPerDish[i.dish_id]??=[]).push({...i,foods:foods.get(i.food_id)});
  return new Map(arricchisciPiattiDaCache(ds,{ingredientiPerDish,categorieDi,tagDi}).map(d=>[d.id,d]));
 }
 const a=calcola(prima.dishes,prima.dish_ingredients),z=calcola(dopoDishes,dopoIngredienti);
 const campi={kcal:'kcal_100g',protein:'protein_100g',fat:'fat_100g',satFat:'sat_fat_100g',fibre:'fibre_100g',salt:'salt_100g'};
 return piano.ingredienti_da_rimuovere.map(i=>{
  const p=a.get(i.dish_id),d=z.get(i.dish_id),f=foods.get(i.food_id),ante={},post={};
  for(const [k,foodCampo] of Object.entries(campi)){assert.ok(Number.isFinite(p[k])&&Number.isFinite(d[k]));assert.ok(Math.abs((p[k]-d[k])-i.grams*f[foodCampo]/100)<1e-8,k);ante[k]=p[k];post[k]=d[k];}
  assert.ok(Math.abs(p.grams-d.grams-i.grams)<1e-8);ante.grams=p.grams;post.grams=d.grams;
  return{dish_id:i.dish_id,nome:d.name,meccanismo:'genera.js:1013–1033, arricchisciPiattiDaCache; stesse funzioni usate da caricaPiatti e caricaPiattiPerId',prima:ante,dopo:post,olio_rimosso:i};
 });
}
function backup(){
 if(fs.existsSync(BACKUP))throw new Error('Backup già presente: non sovrascrivo');
 controllaDecisioni();const prima=leggi(),foto=JSON.parse(fs.readFileSync(path.join(ROOT,piano.fotografia_2d)));
 const expected=foto.tabelle.dishes.righe.filter(d=>ids.includes(d.id));assert.deepEqual(prima.dishes,expected,'Dishes cambiate rispetto alla fotografia 2D: fermarsi');
 const ins=foto.tabelle.dish_ingredients.righe.filter(i=>ids.includes(i.dish_id));assert.deepEqual(prima.dish_ingredients,ins,'Ingredienti cambiati rispetto alla fotografia 2D');
 assert.deepEqual(prima.foods,foto.tabelle.foods.righe,'Foods diverse dalla fotografia 2D');
 assert.deepEqual(prima.casserole,foto.tabelle.dishes.righe.find(d=>d.id===piano.protetto_casserole));assert.ok(!prima.casserole.mercati.includes('it'));
 const ds=attese(prima),ings=prima.dish_ingredients.filter(i=>!tolto(i));
 for(const r of prima.dishes)assert.ok(Array.isArray(r.mercati)&&r.mercati.every(m=>typeof m==='string'));
 for(const x of piano.ingredienti_da_rimuovere){const ii=prima.dish_ingredients.filter(i=>i.dish_id===x.dish_id&&i.food_id===x.food_id);assert.equal(ii.length,1);assert.deepEqual(ii[0],x);}
 assert.equal(prima.dish_ingredients.length-ings.length,3);
 const b={fonte:piano.fonte,decisioni_sha256:sha(fs.readFileSync(path.join(__dirname,'revisione-italia-decisioni.md'))),piano:structuredClone(piano),prima,dishes_attese:ds,ingredienti_attesi:ings,nutrienti_ricette:nutrienti(prima,ds,ings)};
 fs.mkdirSync(DIR,{recursive:true});scriviJson(BACKUP,b);
 console.log(JSON.stringify({backup:BACKUP,dishes_salvate:prima.dishes.length,ingredienti_salvati:prima.dish_ingredients.length,dishes_da_modificare:patchIds.length,ingredienti_da_rimuovere:3,nutrienti:b.nutrienti_ricette},null,2));
}
function transazione(b){
 assert.ok(!JSON.stringify(b).includes('$operazione_2e$'));
 const changed=b.dishes_attese.filter(d=>patchIds.includes(d.id));
 const expectedHash=literal(b.prima.hash),q=query();
 return `BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ WRITE;
 SET LOCAL statement_timeout='120s';
 SET LOCAL lock_timeout='10s';
 DO $operazione_2e$
 DECLARE dati jsonb; n integer;
 BEGIN
 PERFORM id FROM public.dishes WHERE id IN (${lista(ids)}) ORDER BY id FOR UPDATE;
 PERFORM dish_id FROM public.dish_ingredients WHERE dish_id IN (${lista(ids)}) ORDER BY dish_id,food_id FOR UPDATE;
 SELECT q.dati INTO dati FROM (${q}) q;
 IF dati->'dishes' IS DISTINCT FROM ${literal(b.prima.dishes)} OR dati->'dish_ingredients' IS DISTINCT FROM ${literal(b.prima.dish_ingredients)} THEN RAISE EXCEPTION 'Dati cambiati dopo il backup: rollback'; END IF;
 IF dati->'hash' IS DISTINCT FROM ${expectedHash} THEN RAISE EXCEPTION 'Catalogo cambiato dopo il backup: rollback'; END IF;
 UPDATE public.dishes d SET name=x.name,name_en=x.name_en,paese=x.paese,profilo=x.profilo,mercati=x.mercati,ruolo_primario=x.ruolo_primario,ruoli_coperti=x.ruoli_coperti
 FROM jsonb_to_recordset(${literal(changed)}) AS x(id uuid,name text,name_en text,paese text,profilo text,mercati text[],ruolo_primario text,ruoli_coperti text[])
 WHERE d.id=x.id;
 GET DIAGNOSTICS n=ROW_COUNT; IF n<>166 THEN RAISE EXCEPTION 'Attese 166 dishes, ricevute %',n; END IF;
 DELETE FROM public.dish_ingredients i USING jsonb_to_recordset(${literal(piano.ingredienti_da_rimuovere)}) AS x(dish_id uuid,food_id text,grams numeric)
 WHERE i.dish_id=x.dish_id AND i.food_id=x.food_id AND i.grams=x.grams;
 GET DIAGNOSTICS n=ROW_COUNT; IF n<>3 THEN RAISE EXCEPTION 'Attesi tre ingredienti olio, ricevuti %',n; END IF;
 SELECT q.dati INTO dati FROM (${q}) q;
 IF dati->'dishes' IS DISTINCT FROM ${literal(b.dishes_attese)} OR dati->'dish_ingredients' IS DISTINCT FROM ${literal(b.ingredienti_attesi)} THEN RAISE EXCEPTION 'Verifica post-operazione fallita: rollback'; END IF;
 IF dati->'hash' IS DISTINCT FROM ${expectedHash} OR dati->'casserole' IS DISTINCT FROM ${literal(b.prima.casserole)} THEN RAISE EXCEPTION 'Dati fuori perimetro modificati: rollback'; END IF;
 END $operazione_2e$;
 COMMIT;`;
}
function verifica(){
 const b=JSON.parse(fs.readFileSync(BACKUP)),dopo=leggi();assert.deepEqual(dopo.dishes,b.dishes_attese);assert.deepEqual(dopo.dish_ingredients,b.ingredienti_attesi);assert.deepEqual(dopo.hash,b.prima.hash);assert.deepEqual(dopo.foods,b.prima.foods);assert.deepEqual(dopo.casserole,b.prima.casserole);
 const righe=dopo.dishes.map(d=>{const p=b.prima.dishes.find(x=>x.id===d.id);return{id:d.id,name_prima:p.name,name_dopo:d.name,verificata:true,campi_modificati:Object.keys(d).filter(k=>JSON.stringify(p[k])!==JSON.stringify(d[k])).map(campo=>({campo,prima:p[campo],dopo:d[campo]}))};});
 assert.equal(righe.filter(d=>d.campi_modificati.length).length,166);
 const count=campo=>righe.filter(r=>r.campi_modificati.some(c=>c.campo===campo)).length;
 assert.deepEqual([count('paese'),count('mercati'),count('profilo'),count('name'),count('name_en'),count('ruolo_primario'),count('ruoli_coperti')],[110,20,30,9,9,4,2]);
 const nutrientiVerificati=nutrienti(b.prima,dopo.dishes,dopo.dish_ingredients);assert.deepEqual(nutrientiVerificati,b.nutrienti_ricette);
 const v={verificata_il:new Date().toISOString(),backup_sha256:sha(fs.readFileSync(BACKUP)),decisioni_sha256:b.decisioni_sha256,righe_dishes_verificate:290,righe_dishes_modificate:166,ingredienti_prima:b.prima.dish_ingredients.length,ingredienti_dopo:dopo.dish_ingredients.length,righe_olio_eliminate:3,paese_italia:110,mercati_senza_it:20,profili_neutri_aggiornati:30,neutri_gia_tali:128,ricette_corrette:12,nomi_italiani_aggiornati:9,nomi_inglesi_aggiornati:9,ruolo_primario_verdura:4,rimozioni_proteina_ruoli_coperti:2,altri_ingredienti_invariati:true,contorni_piselli_invariati:true,casserole_invariata:true,altre_tabelle_catalogo_invariate:true,catalogo_versione_prima:b.prima.catalogo_versione,catalogo_versione_dopo:dopo.catalogo_versione,nutrienti_ricette:nutrientiVerificati,righe};
 if(!fs.existsSync(VERIFICA))scriviJson(VERIFICA,v);
 console.log(JSON.stringify({...v,righe:undefined},null,2));return v;
}
function applica(){
 if(fs.existsSync(VERIFICA))throw new Error('Operazione già verificata: non ripeto');
 controllaDecisioni();const b=JSON.parse(fs.readFileSync(BACKUP));assert.equal(b.decisioni_sha256,sha(fs.readFileSync(path.join(__dirname,'revisione-italia-decisioni.md'))));assert.deepEqual(b.piano,piano);
 const sql=transazione(b),file=path.join(DIR,'applica-catalogo-2E.sql');fs.writeFileSync(file,sql+'\n',{flag:'wx'});
 console.log(sqlDb(sql,false,file).trim());verifica();
}
if(require.main===module){const op=process.argv[2];if(op==='--backup')backup();else if(op==='--applica')applica();else if(op==='--verifica')verifica();else throw new Error('Uso: node banco/catalogo-2e.js --backup | --applica | --verifica');}
module.exports={controllaDecisioni,transazione,nutrienti};
