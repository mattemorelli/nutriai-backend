'use strict';
// Correzione una tantum PARTE 2D: tutte le query passano da db.js.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {ROOT,sha,scriviJson}=require('./util');
const NOMI=['Taccole saltate','Germogli di soia saltati'];
const DIR=path.join(__dirname,'backup'),FILE=path.join(DIR,'catalogo-pre-2D.json'),VERIFICA=path.join(DIR,'verifica-catalogo-2D.json');
const nomiSql=NOMI.map(n=>"'"+n+"'").join(',');
function sqlDb(sql,lettura=true){return execFileSync(process.execPath,[...(lettura?['--require',path.join(__dirname,'sola-lettura.cjs')]:[]),path.join(ROOT,'db.js'),sql],{cwd:ROOT,encoding:'utf8',maxBuffer:50*1024*1024});}
function query(){
 const h=(tab,ordine,filtro='')=>`(SELECT md5(COALESCE(string_agg(to_jsonb(t)::text,'' ORDER BY ${ordine}),'')) FROM ${tab} t ${filtro})`;
 return `SELECT jsonb_build_object('acquisita_il',statement_timestamp(),
 'campo',(SELECT jsonb_build_object('tipo',data_type,'udt',udt_name) FROM information_schema.columns WHERE table_schema='public' AND table_name='dishes' AND column_name='ruoli_coperti'),
 'dishes',(SELECT jsonb_agg(to_jsonb(d) ORDER BY id) FROM public.dishes d WHERE name IN (${nomiSql})),
 'dish_ingredients',(SELECT jsonb_agg(to_jsonb(i) ORDER BY dish_id,food_id) FROM public.dish_ingredients i WHERE dish_id IN (SELECT id FROM public.dishes WHERE name IN (${nomiSql}))),
 'catalogo_versione',(SELECT jsonb_agg(to_jsonb(v) ORDER BY id) FROM quadrio_internal.catalogo_versione v),
 'hash',jsonb_build_object('altre_dishes',${h('public.dishes','id',`WHERE name NOT IN (${nomiSql})`)},
 'dish_ingredients',${h('public.dish_ingredients','dish_id,food_id')},'foods',${h('public.foods','id')},
 'categorie',${h('public.categorie','codice')},'categorie_alimenti',${h('public.categorie_alimenti','food_id,categoria')},
 'tag_nutrizionali',${h('public.tag_nutrizionali','food_id,tag')},'alias_categoria',${h('public.alias_categoria','alias')})) AS dati`;
}
function leggi(){return JSON.parse(sqlDb(query()))[0].dati;}
function controlla(dati,prima=true){
 for(const name of NOMI){const rs=(dati.dishes||[]).filter(d=>d.name===name);if(rs.length!==1)throw new Error('FERMATI e chiedi: '+name+' ha '+rs.length+' corrispondenze');}
 if(dati.campo?.tipo!=='ARRAY'||dati.campo.udt!=='_text')throw new Error('FERMATI e chiedi: ruoli_coperti non è text[]');
 for(const r of dati.dishes){
  if(!Array.isArray(r.ruoli_coperti)||!r.ruoli_coperti.every(x=>typeof x==='string')||r.meal_slot!=='contorno')throw new Error('FERMATI e chiedi: forma inattesa per '+r.name);
  if(prima&&!r.ruoli_coperti.includes('proteina_principale'))throw new Error('FERMATI e chiedi: ruolo da togliere assente in '+r.name);
 }
}
function backup(){
 if(fs.existsSync(FILE))throw new Error('Backup già presente: non sovrascrivo');
 const prima=leggi();controlla(prima);
 const attese=structuredClone(prima.dishes);for(const r of attese)r.ruoli_coperti=r.ruoli_coperti.filter(x=>x!=='proteina_principale');
 const b={fonte:'decisione di progetto, 2 novembre 2026, PARTE 2D B',campo_modificato:'dishes.ruoli_coperti (text[])',prima,dishes_attese:attese};
 fs.mkdirSync(DIR,{recursive:true});scriviJson(FILE,b);
 console.log(JSON.stringify({backup:FILE,campo:b.campo_modificato,righe:prima.dishes.map(d=>({id:d.id,name:d.name,ruoli_coperti:d.ruoli_coperti,ruolo_primario:d.ruolo_primario}))},null,2));
}
function literal(x){const s=JSON.stringify(x);let tag='$json_2d$';while(s.includes(tag))tag=tag.slice(0,-1)+'x$';return tag+s+tag+'::jsonb';}
function transazione(b){
 const ids=b.prima.dishes.map(d=>{assert.match(d.id,/^[0-9a-f-]{36}$/);return "'"+d.id+"'::uuid";}).join(',');
 assert.ok(!JSON.stringify(b).includes('$operazione_2d$'));
 return `BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ WRITE;
 SET LOCAL statement_timeout='120s';
 SET LOCAL lock_timeout='10s';
 DO $operazione_2d$
 DECLARE corrente jsonb; n integer; dati jsonb;
 BEGIN
 PERFORM id FROM public.dishes WHERE id IN (${ids}) ORDER BY id FOR UPDATE;
 SELECT q.dati INTO dati FROM (${query()}) q;
 IF dati->'dishes' IS DISTINCT FROM ${literal(b.prima.dishes)} OR dati->'campo' IS DISTINCT FROM ${literal(b.prima.campo)} THEN RAISE EXCEPTION 'Stato/forma/nomi cambiati rispetto al backup: rollback'; END IF;
 UPDATE public.dishes SET ruoli_coperti=array_remove(ruoli_coperti,'proteina_principale') WHERE id IN (${ids});
 GET DIAGNOSTICS n=ROW_COUNT;
 IF n<>2 THEN RAISE EXCEPTION 'Attese due righe, ricevute %',n; END IF;
 SELECT q.dati INTO dati FROM (${query()}) q;
 IF dati->'dishes' IS DISTINCT FROM ${literal(b.dishes_attese)} THEN RAISE EXCEPTION 'Righe diverse dagli attesi: rollback'; END IF;
 IF dati->'hash' IS DISTINCT FROM ${literal(b.prima.hash)} THEN RAISE EXCEPTION 'Altri dati modificati: rollback'; END IF;
 END $operazione_2d$;
 COMMIT;`;
}
function verifica(){
 const b=JSON.parse(fs.readFileSync(FILE)),dopo=leggi();controlla(dopo,false);
 assert.deepEqual(dopo.dishes,b.dishes_attese);assert.deepEqual(dopo.hash,b.prima.hash);assert.deepEqual(dopo.dish_ingredients,b.prima.dish_ingredients);
 const righe=dopo.dishes.map(d=>{const p=b.prima.dishes.find(x=>x.id===d.id);const campi=Object.keys(d).filter(k=>JSON.stringify(p[k])!==JSON.stringify(d[k]));assert.deepEqual(campi,['ruoli_coperti']);return{id:d.id,name:d.name,verificata:true,campi_modificati:campi,prima:p.ruoli_coperti,dopo:d.ruoli_coperti,ruolo_primario_invariato:d.ruolo_primario};});
 const v={verificata_il:new Date().toISOString(),backup_sha256:sha(fs.readFileSync(FILE)),righe_verificate:2,campo_modificato:b.campo_modificato,ingredienti_invariati:true,altri_campi_e_ruoli_invariati:true,altre_tabelle_catalogo_invariate:true,catalogo_versione_prima:b.prima.catalogo_versione,catalogo_versione_dopo:dopo.catalogo_versione,righe};
 if(!fs.existsSync(VERIFICA))scriviJson(VERIFICA,v);console.log(JSON.stringify(v,null,2));return v;
}
function applica(){
 if(fs.existsSync(VERIFICA))throw new Error('Operazione già verificata: non ripeto');
 const b=JSON.parse(fs.readFileSync(FILE)),sql=transazione(b);
 fs.writeFileSync(path.join(DIR,'applica-catalogo-2D.sql'),sql+'\n',{flag:'wx'});
 console.log(sqlDb(sql,false).trim());verifica();
}
if(require.main===module){const op=process.argv[2];if(op==='--backup')backup();else if(op==='--applica')applica();else if(op==='--verifica')verifica();else throw new Error('Uso: node banco/catalogo-2d.js --backup | --applica | --verifica');}
module.exports={query,transazione};
