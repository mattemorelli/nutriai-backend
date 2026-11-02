'use strict';
// Un'unica SELECT = un'unica fotografia MVCC, anche tra pagine e tabelle.
// db.js viene eseguito senza shell e con connessione forzata READ ONLY.
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {ROOT,dataIt,sha,scriviJson} = require('./util');
const TABELLE = {
  dishes:['id'], dish_ingredients:['dish_id','food_id'], foods:['id'],
  categorie:['codice'], categorie_alimenti:['food_id','categoria'],
  tag_nutrizionali:['food_id','tag'], alias_categoria:['alias'],
  'quadrio_internal.catalogo_versione':['id'],
};
function queryFotografia() {
  const parti = Object.entries(TABELLE).map(([nome,chiavi])=>{
    const [schema,tabella] = nome.includes('.') ? nome.split('.') : ['public',nome];
    const ordine = chiavi.map(c=>'"'+c+'"').join(',');
    return `SELECT '${nome}' AS nome, jsonb_build_object(
      'colonne',(SELECT jsonb_agg(column_name ORDER BY ordinal_position) FROM information_schema.columns WHERE table_schema='${schema}' AND table_name='${tabella}'),
      'ordine',to_jsonb(ARRAY[${chiavi.map(c=>`'${c}'`).join(',')}]),
      'conteggio',(SELECT count(*) FROM ${schema}.${tabella}),
      'chiavi_distinte',(SELECT count(DISTINCT jsonb_build_array(${ordine})) FROM ${schema}.${tabella}),
      'pagine',COALESCE((SELECT jsonb_agg(pagina ORDER BY offset_pagina) FROM
        generate_series(0,GREATEST((SELECT count(*)::bigint-1 FROM ${schema}.${tabella}),0),500) AS n(offset_pagina)
        CROSS JOIN LATERAL (SELECT COALESCE(jsonb_agg(to_jsonb(r) ORDER BY ${ordine}),'[]'::jsonb) AS pagina
          FROM (SELECT * FROM ${schema}.${tabella} ORDER BY ${ordine} LIMIT 500 OFFSET n.offset_pagina) r) p),'[]'::jsonb)) AS dati`;
  });
  return `SELECT jsonb_build_object('acquisita_il',statement_timestamp(),'sola_lettura',current_setting('transaction_read_only'),'tabelle',jsonb_object_agg(nome,dati)) AS fotografia FROM (${parti.join(' UNION ALL ')}) t`;
}
function fotografa(etichetta='') {
  if(etichetta&&!/^[a-zA-Z0-9_-]+$/.test(etichetta))throw new Error('Etichetta della fotografia non valida');
  const destinazione = path.join(__dirname,'catalogo',dataIt().giorno+(etichetta?'-'+etichetta:'')+'.json');
  if(fs.existsSync(destinazione))throw new Error('Fotografia già presente: non sovrascrivo '+destinazione);
  const sql = queryFotografia();
  const raw = execFileSync(process.execPath,['--require',path.join(__dirname,'sola-lettura.cjs'),path.join(ROOT,'db.js'),sql],{cwd:ROOT,encoding:'utf8',maxBuffer:100*1024*1024,env:{...process.env,PGOPTIONS:'-c default_transaction_read_only=on -c statement_timeout=120000'}});
  const foto = JSON.parse(raw)[0].fotografia;
  if(foto.sola_lettura!=='on')throw new Error('Connessione non in sola lettura');
  for(const [nome,t] of Object.entries(foto.tabelle)) {
    if(!t.colonne?.length)throw new Error('Schema assente: '+nome);
    t.righe=t.pagine.flat();delete t.pagine;
    if(t.righe.length!==t.conteggio || t.chiavi_distinte!==t.conteggio)throw new Error('Conteggio/ordinamento non univoco: '+nome);
  }
  foto.versione_formato=1;foto.query_sha256=sha(sql);foto.dimensione_pagina=500;
  foto.codice=Object.fromEntries(['genera.js','fabbisogno.js','gruppi-porzioni.js','modelli-pasto.js'].map(f=>[f,sha(fs.readFileSync(path.join(ROOT,f)))]));
  fs.mkdirSync(path.dirname(destinazione),{recursive:true});scriviJson(destinazione,foto);
  console.log(destinazione);
  console.log(Object.fromEntries(Object.entries(foto.tabelle).map(([n,t])=>[n,t.conteggio])));
  return destinazione;
}
if(require.main===module){const args=process.argv.slice(2);if(args.length&&(args.length!==2||args[0]!=='--etichetta'))throw new Error('Uso: node banco/fotografa-catalogo.js [--etichetta 2C]');fotografa(args[1]||'');}
module.exports={fotografa,queryFotografia,TABELLE};
