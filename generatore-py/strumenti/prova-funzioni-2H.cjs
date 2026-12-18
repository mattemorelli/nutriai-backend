'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),{spawnSync,execFileSync}=require('node:child_process');
const ROOT=path.resolve(__dirname,'../..');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const source='banco/risultati/2026-11-05-2155/risultati.json',sourceBytes=fs.readFileSync(path.join(ROOT,source)),archive=JSON.parse(sourceBytes);
const base=archive.generazioni.find(g=>g.profilo==='P04'&&g.seme===101);
if(base.valutazione.esito!=='PASSA')throw Error('Manca la settimana base approvata');
const profile=JSON.parse(JSON.stringify(archive.profili.find(p=>p.id==='P04')));delete profile.esito;
const photo=path.join(ROOT,'banco/catalogo/2026-11-06-2H.json'),photoHash=sha(fs.readFileSync(photo));
const giorno=base.piano.giorni[0],fourth=base.piano.giorni[3],dinner=fourth.pasti.find(m=>m.id==='cena');
const composed=base.piano.giorni.flatMap(d=>d.pasti.flatMap(m=>m.piatti.map((dish,i)=>({giorno:d.giorno,pasto:m.id,posizione:i,piatto:dish})))).find(x=>x.piatto.componenti_colazione);
if(!composed)throw Error('Manca la colazione componibile base');
const cases=[
 {nome:'giorno_e_piatto',seme:202,bloccati:[{giorno:giorno.giorno,pasti:giorno.pasti},{giorno:fourth.giorno,pasto:'cena',posizione:dinner.piatti.length-1,piatto:dinner.piatti.at(-1)}]},
 {nome:'colazione_componibile',seme:202,bloccati:[composed]},
 {nome:'settimana_intera',seme:101,bloccati:base.piano.giorni.map(d=>({giorno:d.giorno,pasti:d.pasti}))},
 {nome:'calibrazione_2250',seme:101,kcal:2250}
];
function grammi(d){const amounts=new Map();for(const i of d.ingredienti)amounts.set(i.food_id,(amounts.get(i.food_id)||0)+i.grammi);return amounts;}
function verificaBlocchi(plan,blocks){
 let count=0;
 for(const b of blocks){
  const day=plan.giorni.find(d=>d.giorno===b.giorno);if(!day)throw Error('Giorno assente');
  const rows=b.pasti?b.pasti.flatMap(m=>m.piatti.map((piatto,posizione)=>({pasto:m.id,posizione,piatto}))):[b];
  if(b.pasti&&JSON.stringify(day.pasti.map(m=>[m.id,m.piatti.length]).sort())!==JSON.stringify(b.pasti.map(m=>[m.id,m.piatti.length]).sort()))throw Error('Giorno intero cambiato');
  for(const r of rows){
   const actual=day.pasti.find(m=>m.id===r.pasto)?.piatti[r.posizione];if(actual?.dish_id!==r.piatto.dish_id)throw Error('Piatto o posizione cambiati');
   const aa=grammi(actual),ee=grammi(r.piatto);if(aa.size!==ee.size||[...ee].some(([id,g])=>!aa.has(id)||Math.abs(aa.get(id)-g)>1e-8))throw Error('Grammi bloccati cambiati');count++;
  }
 }
 return count;
}
async function main(){
 const {valuta}=require('../../banco/criteri');const foto=JSON.parse(fs.readFileSync(photo));
 const out={versione:1,codice_commit:execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT,encoding:'utf8'}).trim(),fotografia_sha256:photoHash,base:{file:source,sha256:sha(sourceBytes)},casi:[]};
 for(const c of cases){
  const req={profilo:profile,seme:c.seme,kcal:c.kcal||profile.kcal,protein_g_min:base.piano.protein_g_min,fotografia:photo,fotografia_sha256:photoHash};if(c.bloccati)req.bloccati=c.bloccati;
  const result=spawnSync(path.join(ROOT,'generatore-py/.venv/bin/python'),['-B','-m','quadrio_gen.main'],{cwd:path.join(ROOT,'generatore-py'),env:{PATH:process.env.PATH,TZ:'Europe/Rome'},input:JSON.stringify(req),encoding:'utf8',timeout:30000,maxBuffer:2*1024*1024});
  if(result.status!==0)throw Error(c.nome+': '+result.stderr);
  const plan=JSON.parse(result.stdout),assessment=await valuta(plan,{...profile,kcal:req.kcal},foto,{percorso_fotografia:photo,fotografia_sha256:photoHash});
  const row={nome:c.nome,seme:c.seme,esito:assessment.esito,tempo_s:plan.tempo_ms/1000,caselle_bloccate_verificate:0,violazioni:assessment.violazioni,piano:plan};
  if(plan.esito==='piano'){
   row.caselle_bloccate_verificate=verificaBlocchi(plan,c.bloccati||[]);
   row.media_kcal=plan.giorni.reduce((s,d)=>s+d.totali.kcal,0)/7;
   const fullDays=new Set((c.bloccati||[]).filter(b=>b.pasti).map(b=>b.giorno));let changed=0;
   for(const day of plan.giorni)for(const meal of day.pasti)for(const [i,d]of meal.piatti.entries()){
    if(fullDays.has(day.giorno)||(c.bloccati||[]).some(b=>!b.pasti&&b.giorno===day.giorno&&b.pasto===meal.id&&b.posizione===i))continue;
    const old=base.piano.giorni.find(x=>x.giorno===day.giorno)?.pasti.find(x=>x.id===meal.id)?.piatti[i];changed+=old?.dish_id!==d.dish_id;
   }
   row.piatti_non_bloccati_cambiati=changed;
  }
  out.casi.push(row);console.log(c.nome,assessment.esito,row.caselle_bloccate_verificate,row.tempo_s);
 }
 const data=JSON.stringify(out,null,2)+'\n';if(Buffer.byteLength(data)>2*1024*1024)throw Error('Risultato oltre2MiB');
 const stat=fs.statfsSync(ROOT,{bigint:true});if(Number(stat.bavail*stat.bsize)-Buffer.byteLength(data)<512*1024*1024)throw Error('Riserva512MiB non garantita');
 fs.writeFileSync(path.join(ROOT,'generatore-py/resoconti/prova-funzioni-2H.json'),data,{flag:'wx'});
 if(out.casi.some(c=>c.esito!=='PASSA'))process.exitCode=1;
}
if(require.main===module)main().catch(e=>{console.error(e.stack);process.exitCode=1;});
