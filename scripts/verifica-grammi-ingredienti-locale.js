// Test SQL distruttivi confinati a un DB usa-e-getta su PostgreSQL LOCALE.
// Non legge DATABASE_URL e rifiuta host remoti. Nessun account Supabase.
const {Client}=require('pg'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..'),config={host:'127.0.0.1',port:Number(process.env.PG_TEST_PORT||54341),user:process.env.PG_TEST_USER||'quadrio_grammi',database:'postgres',connectionTimeoutMillis:3000};
const nome='grammi_test_'+process.pid,prove=[];
const migrazione=fs.readFileSync(path.join(root,'supabase/migrations/20261030114516_grammi_ingredienti_piano.sql'),'utf8');
const rollback=fs.readFileSync(path.join(root,'migrazioni/rollback-grammi-ingredienti.sql'),'utf8');
const check=(nome,ok)=>{assert.ok(ok,nome);prove.push(nome);console.log('OK '+nome);};
(async()=>{
 const controllo=new Client(config);await controllo.connect();let db;
 try{
  for(const [ruolo,attributi]of [['anon',''],['authenticated',''],['service_role','BYPASSRLS']]){
   if(!(await controllo.query('select 1 from pg_roles where rolname=$1',[ruolo])).rowCount)await controllo.query('CREATE ROLE '+ruolo+' NOLOGIN '+attributi);
  }
  await controllo.query('CREATE DATABASE '+nome);
  db=new Client({...config,database:nome});await db.connect();
  await db.query(`CREATE SCHEMA quadrio_internal;
   GRANT USAGE ON SCHEMA quadrio_internal TO service_role;
   CREATE TABLE public.plans(id uuid PRIMARY KEY,user_id uuid NOT NULL);
   CREATE TABLE public.recipe_snapshots(id uuid PRIMARY KEY,dish_id uuid NOT NULL,ricetta jsonb NOT NULL);
   CREATE TABLE public.dish_ingredients(dish_id uuid,food_id text,grams numeric,PRIMARY KEY(dish_id,food_id));
   CREATE TABLE public.plan_items(id uuid PRIMARY KEY,plan_id uuid REFERENCES plans(id),dish_id uuid,portion_g numeric,
    recipe_snapshot_id uuid REFERENCES recipe_snapshots(id),kcal numeric,protein_g numeric,fibre_g numeric,sat_fat_g numeric,salt_g numeric,
    day_of_week integer,stato text,bloccato boolean,avanzi boolean);
   ALTER TABLE public.plans ENABLE ROW LEVEL SECURITY;ALTER TABLE public.plan_items ENABLE ROW LEVEL SECURITY;
   REVOKE ALL ON public.plans,public.plan_items FROM PUBLIC,anon,authenticated;
   GRANT ALL ON public.plans,public.plan_items TO service_role;
   GRANT SELECT ON public.recipe_snapshots,public.dish_ingredients TO service_role;`);
  const piano=crypto.randomUUID(),altroPiano=crypto.randomUUID(),dish=crypto.randomUUID(),snapshot=crypto.randomUUID(),legacy=crypto.randomUUID(),nuova=crypto.randomUUID();
  await db.query('insert into plans values($1,$2),($3,$4)',[piano,crypto.randomUUID(),altroPiano,crypto.randomUUID()]);
  await db.query("insert into dish_ingredients values($1,'riso',100),($1,'olio',10)",[dish]);
  await db.query('insert into recipe_snapshots values($1,$2,$3)',[snapshot,dish,JSON.stringify({ingredienti:[{food_id:'riso'},{food_id:'olio'}]})]);
  await db.query("insert into plan_items(id,plan_id,dish_id,portion_g,stato)values($1,$2,$3,110,'previsto')",[legacy,piano,dish]);
  const prima=(await db.query('select to_jsonb(i) r from plan_items i order by id')).rows;
  const acl=async()=>(await db.query("select relname,relacl::text,relrowsecurity from pg_class where oid in ('public.plans'::regclass,'public.plan_items'::regclass)order by relname")).rows;
  const permessi=await acl();await db.query('BEGIN');await db.query(migrazione);await db.query('COMMIT');
  assert.deepEqual(await acl(),permessi);check('RLS e permessi delle righe ereditati senza nuovi accessi',true);
  const dopo=(await db.query("select to_jsonb(i)-'ingredient_grams' r from plan_items i order by id")).rows;assert.deepEqual(dopo,prima);
  check('migrazione additiva: tutte le colonne e tutti i valori legacy conservati',true);
  check('colonna nullable senza backfill',!(await db.query('select ingredient_grams from plan_items where id=$1',[legacy])).rows[0].ingredient_grams);
  for(const ruolo of ['anon','authenticated']){
   await db.query('BEGIN');await db.query('SET LOCAL ROLE '+ruolo);
   await assert.rejects(db.query('select ingredient_grams from plan_items where plan_id=any($1::uuid[])',[[piano,altroPiano]]),e=>e.code==='42501');await db.query('ROLLBACK');
   check(ruolo+': nessuna lettura diretta di grammi propri o altrui',true);
  }
  const inserisci=async(grammi,id=crypto.randomUUID(),snap=snapshot)=>db.query('insert into plan_items(id,plan_id,dish_id,portion_g,recipe_snapshot_id,ingredient_grams)values($1,$2,$3,220,$4,$5)',[id,piano,dish,snap,JSON.stringify(grammi)]);
  await db.query('BEGIN');await db.query('SET LOCAL ROLE service_role');await inserisci({riso:210,olio:10},nuova);await db.query('COMMIT');check('backend salva grammi specifici validi e somma coerente',true);
  for(const [nome,valore]of [['vuoto',{}],['array',[210,10]],['null JSON',null],['stringhe',{riso:'210',olio:10}],['negativo',{riso:230,olio:-10}],['somma',{riso:200,olio:10}],['mancante',{riso:220}],['estraneo',{riso:200,olio:10,altro:10}],['tutti zero',{riso:0,olio:0}]]){
   await db.query('BEGIN');await assert.rejects(inserisci(valore),e=>['22023','23514'].includes(e.code));await db.query('ROLLBACK');check('SQL rifiuta dati presenti invalidi: '+nome,true);
  }
  await inserisci({riso:220,olio:0});check('zero esplicito ammesso senza eliminare ingrediente dalla struttura',true);
  await inserisci({riso:210.125,olio:9.875});check('grammi decimali conservati',true);
  await inserisci({riso:210,olio:10},crypto.randomUUID(),null);check('lettore predisposto anche per ricetta senza snapshot',true);
  await db.query('delete from dish_ingredients where dish_id=$1 and food_id=$2',[dish,'olio']);await inserisci({riso:210,olio:10});
  check('ricetta salvata usa gli ingredienti storici anche se catalogo cambia',true);
  await db.query("update plan_items set day_of_week=2,stato='saltato',bloccato=true where id=$1",[nuova]);
  assert.deepEqual((await db.query('select ingredient_grams from plan_items where id=$1',[nuova])).rows[0].ingredient_grams,{riso:210,olio:10});check('giorno, salto e Keep conservano grammi specifici',true);
  await db.query("update plan_items set stato='previsto',bloccato=false where id=$1",[nuova]);check('ripristino conserva grammi specifici',!!(await db.query('select ingredient_grams from plan_items where id=$1',[nuova])).rows[0].ingredient_grams);
  await db.query('update plan_items set portion_g=300 where id=$1',[nuova]);check('cambio porzione da writer precedente cancella grammi obsoleti',(await db.query('select ingredient_grams from plan_items where id=$1',[nuova])).rows[0].ingredient_grams===null);
  await assert.rejects(db.query(rollback),/Rollback fermato/);await db.query('ROLLBACK');
  check('rollback rifiuta di cancellare grammi gia salvati',!!(await db.query("select 1 from information_schema.columns where table_name='plan_items' and column_name='ingredient_grams'")).rowCount);
  await db.query('update plan_items set ingredient_grams=null');await db.query(rollback);
  check('rollback dedicato rimuove soltanto nuova colonna e suoi oggetti',!(await db.query("select 1 from information_schema.columns where table_name='plan_items' and column_name='ingredient_grams'")).rowCount);
  assert.deepEqual((await db.query('select to_jsonb(i) r from plan_items i where id=$1',[legacy])).rows,prima);check('piano legacy identico dopo applicazione e rollback',true);
  await db.query('BEGIN');await db.query(migrazione);await db.query('COMMIT');check('migrazione riapplicabile dopo rollback completo',true);
 }finally{
  if(db){await db.query('ROLLBACK').catch(()=>{});await db.end();}
  await controllo.query('DROP DATABASE IF EXISTS '+nome);await controllo.end();
 }
 const arg=process.argv.find(a=>a.startsWith('--output='));if(arg)fs.writeFileSync(arg.slice(9),JSON.stringify({verificato_il:new Date().toISOString(),ambiente:'PostgreSQL locale isolato; schema minimo, non produzione',prove,superate:prove.length,database_di_prova_rimosso:true},null,2));
 console.log(prove.length+' verifiche SQL locali superate; database sintetico rimosso.');
})().catch(e=>{console.error(e.stack);process.exitCode=1;});
