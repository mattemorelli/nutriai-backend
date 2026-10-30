// Sola lettura del DB. I dump contengono dati personali: directory 0700,
// file 0600, mai nel repository. Nessuna password in argomenti o log.
require('dotenv').config({quiet:true});
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {execFileSync}=require('node:child_process'),{Client}=require('pg');
(async()=>{
 const destinazione=process.argv[2];
 if(!destinazione||!path.isAbsolute(destinazione))throw new Error('Indicare una directory assoluta nuova per il backup');
 const url=new URL(process.env.DATABASE_URL),bin=process.env.PG_BIN||'/opt/homebrew/opt/postgresql@17/bin';
 const env={...process.env,PGHOST:url.hostname,PGPORT:url.port||'5432',PGUSER:decodeURIComponent(url.username),PGPASSWORD:decodeURIComponent(url.password),PGDATABASE:decodeURIComponent(url.pathname.slice(1)),PGCONNECT_TIMEOUT:'15'};
 if(url.searchParams.has('sslmode'))env.PGSSLMODE=url.searchParams.get('sslmode');
 const db=new Client({connectionString:process.env.DATABASE_URL,connectionTimeoutMillis:15000});
 await db.connect();
 try{
  await db.query('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY');
  const snapshot=(await db.query('select pg_export_snapshot() s')).rows[0].s;
  fs.mkdirSync(destinazione,{mode:0o700});
  const schema=path.join(destinazione,'schema-prima.sql'),dati=path.join(destinazione,'piani-prima.dump');
  const comuni=['--no-password','--snapshot='+snapshot];
  execFileSync(path.join(bin,'pg_dump'),[...comuni,'--schema-only','--file='+schema],{env,stdio:'pipe',timeout:120000});
  execFileSync(path.join(bin,'pg_dump'),[...comuni,'--format=custom','--table=public.plans','--table=public.plan_items','--table=public.recipe_snapshots','--file='+dati],{env,stdio:'pipe',timeout:120000});
  execFileSync(path.join(bin,'pg_restore'),['--list',dati],{stdio:'pipe',timeout:15000});
  const file=[schema,dati].map(p=>{fs.chmodSync(p,0o600);return{nome:path.basename(p),byte:fs.statSync(p).size,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')};});
  fs.writeFileSync(path.join(destinazione,'manifest.json'),JSON.stringify({creato_il:new Date().toISOString(),snapshot_coerente:true,archivio_leggibile:true,file},null,2),{mode:0o600});
  await db.query('ROLLBACK');console.log('Backup verificato: '+destinazione);
 }finally{await db.query('ROLLBACK').catch(()=>{});await db.end();}
})().catch(e=>{console.error('Backup non completato: '+(e.code||e.message));process.exitCode=1;});
