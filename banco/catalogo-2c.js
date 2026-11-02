'use strict';
// Operazione una tantum approvata: letture e transazione passano da db.js.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {ROOT,sha,scriviJson}=require('./util');
const piano=require('./operazioni-catalogo-2c.json');
const CARTELLA=path.join(__dirname,'backup'),BACKUP=path.join(CARTELLA,'catalogo-pre-2C.json');
const ids=piano.paese_italia.map(x=>x.id),tutti=[...ids,piano.escludi_mercato_it.id].sort();
assert.equal(ids.length,27);assert.equal(new Set(tutti).size,28);
function lista(xs){assert.ok(xs.every(id=>/^[0-9a-f-]{36}$/.test(id)));return xs.map(id=>`'${id}'::uuid`).join(',');}
function letterale(obj){const s=JSON.stringify(obj);let tag='$banco_json$';while(s.includes(tag))tag=tag.slice(0,-1)+'x$';return tag+s+tag;}
function sqlDb(sql,lettura=true){
 const arg=lettura?['--require',path.join(__dirname,'sola-lettura.cjs')]:[];
 return execFileSync(process.execPath,[...arg,path.join(ROOT,'db.js'),sql],{cwd:ROOT,encoding:'utf8',maxBuffer:50*1024*1024,env:{...process.env,PGOPTIONS:'-c statement_timeout=120000'}});
}
function queryLettura(){
 const hash=(tab,ordine,filtro='')=>`(SELECT md5(COALESCE(string_agg(to_jsonb(t)::text,'' ORDER BY ${ordine}),'')) FROM ${tab} t ${filtro})`;
 return `SELECT jsonb_build_object('acquisita_il',statement_timestamp(),
 'dishes',(SELECT jsonb_agg(to_jsonb(d) ORDER BY id) FROM public.dishes d WHERE id IN (${lista(tutti)})),
 'dish_ingredients',(SELECT jsonb_agg(to_jsonb(i) ORDER BY dish_id,food_id) FROM public.dish_ingredients i WHERE dish_id IN (${lista(tutti)})),
 'sei_protetti',(SELECT jsonb_agg(to_jsonb(d) ORDER BY id) FROM public.dishes d WHERE id IN (${lista(piano.non_modificare.map(x=>x.id))})),
 'catalogo_versione',(SELECT jsonb_agg(to_jsonb(v) ORDER BY id) FROM quadrio_internal.catalogo_versione v),
 'hash',jsonb_build_object(
 'altre_dishes',${hash('public.dishes','id',`WHERE id NOT IN (${lista(tutti)})`)},
 'dish_ingredients',${hash('public.dish_ingredients','dish_id,food_id')},
 'foods',${hash('public.foods','id')},
 'categorie',${hash('public.categorie','codice')},
 'categorie_alimenti',${hash('public.categorie_alimenti','food_id,categoria')},
 'tag_nutrizionali',${hash('public.tag_nutrizionali','food_id,tag')},
 'alias_categoria',${hash('public.alias_categoria','alias')}),
 'trigger_dishes',(SELECT jsonb_agg(jsonb_build_object('trigger',t.tgname,'funzione',p.proname) ORDER BY t.tgname) FROM pg_trigger t JOIN pg_proc p ON p.oid=t.tgfoid WHERE t.tgrelid='public.dishes'::regclass AND NOT t.tgisinternal)
 ) AS dati`;
}
function leggi(){return JSON.parse(sqlDb(queryLettura()))[0].dati;}
function attesi(prima){
 const rows=structuredClone(prima.dishes);
 for(const r of rows){
  if(ids.includes(r.id))r.paese='italia';
  if(r.id===piano.rinomina.id){r.name=piano.rinomina.name_dopo;r.name_en=piano.rinomina.name_en_dopo;}
  if(r.id===piano.escludi_mercato_it.id)r.mercati=r.mercati.filter(m=>m!=='it');
 }
 return rows;
}
function backup(){
 if(fs.existsSync(BACKUP))throw new Error('Backup già presente: non sovrascrivo');
 const dati=leggi();assert.equal(dati.dishes?.length,28,'Numero di piatti inatteso');
 const perId=new Map([...dati.dishes,...dati.sei_protetti].map(d=>[d.id,d]));
 for(const r of [...piano.paese_italia,...piano.non_modificare,piano.escludi_mercato_it])if(perId.get(r.id)?.name!==r.name)throw new Error(`FERMATI e chiedi: nome/id non corrispondenti ${r.id}: atteso ${r.name}, trovato ${perId.get(r.id)?.name}`);
 const sal=perId.get(piano.escludi_mercato_it.id);
 if(!Array.isArray(sal.mercati)||!sal.mercati.every(x=>typeof x==='string'))throw new Error('FERMATI e chiedi: mercati non ha la forma di array di stringhe');
 assert.ok(sal.mercati.includes('it'),'Salmorejo già escluso da it: verificare lo stato prima di applicare');
 const originale=perId.get(piano.rinomina.id);assert.equal(originale.name,piano.rinomina.name_prima);
 // Traduzione approvata in coerenza con il nuovo nome italiano.
 assert.equal(piano.rinomina.name_en_dopo,'Eggs and broccoli in a pan');
 const b={versione:1,fonte:piano.fonte,piano:structuredClone(piano),prima:dati};
 b.dishes_attese=attesi(dati);
 fs.mkdirSync(CARTELLA,{recursive:true});scriviJson(BACKUP,b);
 console.log(JSON.stringify({backup:BACKUP,righe_dishes:28,cambi_paese:27,titolo_inglese_prima:originale.name_en,titolo_inglese_dopo:piano.rinomina.name_en_dopo,mercati_salmorejo:sal.mercati,trigger:dati.trigger_dishes},null,2));
}
function sqlTransazione(b){
 assert.ok(!JSON.stringify(b).includes('$banco_2c$'),'Delimitatore SQL presente nei dati: interrompo');
 // Usare il piano congelato del backup, non parametri da riga di comando.
 const before=letterale(b.prima.dishes),after=letterale(b.dishes_attese),hash=letterale(b.prima.hash);
 const rin=letterale(b.piano.rinomina),prot=letterale(b.prima.sei_protetti);
 return `BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ WRITE;
 SET LOCAL statement_timeout='120s';
 SET LOCAL lock_timeout='10s';
 DO $banco_2c$
 DECLARE n integer; corrente jsonb; hash_attuali jsonb;
 BEGIN
 PERFORM id FROM public.dishes WHERE id IN (${lista([...tutti,...piano.non_modificare.map(x=>x.id)])}) ORDER BY id FOR UPDATE;
 SELECT jsonb_agg(to_jsonb(d) ORDER BY id) INTO corrente FROM public.dishes d WHERE id IN (${lista(tutti)});
 IF corrente IS DISTINCT FROM ${before}::jsonb THEN RAISE EXCEPTION 'Backup non corrisponde alle righe attuali: nessuna modifica applicata'; END IF;
 IF (SELECT jsonb_agg(to_jsonb(d) ORDER BY id) FROM public.dishes d WHERE id IN (${lista(piano.non_modificare.map(x=>x.id))})) IS DISTINCT FROM ${prot}::jsonb THEN RAISE EXCEPTION 'Sei piatti protetti modificati rispetto al backup'; END IF;
 UPDATE public.dishes SET paese='italia' WHERE id IN (${lista(ids)});
 GET DIAGNOSTICS n=ROW_COUNT;
 IF n<>27 THEN RAISE EXCEPTION 'Aggiornamento paese: attese 27 righe, ottenute %',n; END IF;
 UPDATE public.dishes SET name=${rin}::jsonb->>'name_dopo',name_en=${rin}::jsonb->>'name_en_dopo' WHERE id='${piano.rinomina.id}'::uuid;
 GET DIAGNOSTICS n=ROW_COUNT;
 IF n<>1 THEN RAISE EXCEPTION 'Rinomina: attesa una riga'; END IF;
 UPDATE public.dishes SET mercati=array_remove(mercati,'it') WHERE id='${piano.escludi_mercato_it.id}'::uuid;
 GET DIAGNOSTICS n=ROW_COUNT;
 IF n<>1 THEN RAISE EXCEPTION 'Rimozione mercato: attesa una riga'; END IF;
 SELECT jsonb_agg(to_jsonb(d) ORDER BY id) INTO corrente FROM public.dishes d WHERE id IN (${lista(tutti)});
 IF corrente IS DISTINCT FROM ${after}::jsonb THEN RAISE EXCEPTION 'Verifica riga per riga fallita: rollback'; END IF;
 SELECT dati->'hash' INTO hash_attuali FROM (${queryLettura()}) q;
 IF hash_attuali IS DISTINCT FROM ${hash}::jsonb THEN RAISE EXCEPTION 'Altre ricette/ingredienti/alimenti/categorie modificati: rollback'; END IF;
 END $banco_2c$;
 COMMIT;`;
}
function verifica(){
 const b=JSON.parse(fs.readFileSync(BACKUP,'utf8'));
 // Il titolo inglese deciso al backup è necessario anche al controllo.
 piano.rinomina.name_en_dopo=b.piano.rinomina.name_en_dopo;
 const dopo=leggi();assert.deepEqual(dopo.dishes,b.dishes_attese,'Verifica post-commit riga per riga fallita');
 assert.deepEqual(dopo.hash,b.prima.hash,'Dati fuori perimetro modificati');assert.deepEqual(dopo.sei_protetti,b.prima.sei_protetti);
 assert.deepEqual(dopo.dish_ingredients,b.prima.dish_ingredients,'Ingredienti modificati');
 const righe=dopo.dishes.map(d=>{const prima=b.prima.dishes.find(x=>x.id===d.id);return{id:d.id,name:d.name,verificata:true,campi_modificati:Object.keys(d).filter(k=>JSON.stringify(d[k])!==JSON.stringify(prima[k])).map(campo=>({campo,prima:prima[campo],dopo:d[campo]}))};});
 const ris={backup_sha256:sha(fs.readFileSync(BACKUP)),verificata_il:new Date().toISOString(),righe_verificate:28,cambi_paese:righe.filter(r=>r.campi_modificati.some(c=>c.campo==='paese')).length,rinomine:righe.filter(r=>r.campi_modificati.some(c=>c.campo==='name')).length,rimozioni_mercato:righe.filter(r=>r.campi_modificati.some(c=>c.campo==='mercati')).length,ingredienti_invariati:true,sei_piatti_protetti_invariati:true,hash_altre_tabelle_invariati:true,catalogo_versione_prima:b.prima.catalogo_versione,catalogo_versione_dopo:dopo.catalogo_versione,righe};
 const file=path.join(CARTELLA,'verifica-catalogo-2C.json');if(!fs.existsSync(file))scriviJson(file,ris);
 console.log(JSON.stringify(ris,null,2));return ris;
}
function applica(){
 const b=JSON.parse(fs.readFileSync(BACKUP,'utf8'));
 if(fs.existsSync(path.join(CARTELLA,'verifica-catalogo-2C.json')))throw new Error('Operazione già verificata: non la ripeto');
 const sql=sqlTransazione(b);fs.writeFileSync(path.join(CARTELLA,'applica-catalogo-2C.sql'),sql+'\n',{flag:'wx'});
 const out=sqlDb(sql,false);console.log(out.trim());verifica();
}
if(require.main===module){const op=process.argv[2];if(op==='--backup')backup();else if(op==='--applica')applica();else if(op==='--verifica')verifica();else throw new Error('Uso: node banco/catalogo-2c.js --backup | --applica | --verifica');}
module.exports={queryLettura,sqlTransazione};
