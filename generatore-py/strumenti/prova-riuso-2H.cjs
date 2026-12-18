'use strict';
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),crypto=require('node:crypto');
const {spawnSync,execFileSync}=require('node:child_process');
const ROOT=path.resolve(__dirname,'../..'),DIR=path.join(ROOT,'generatore-py');
const {datiProfilo}=require('../../banco/client-memoria'),{valuta}=require('../../banco/criteri');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const photo=path.join(ROOT,'banco/catalogo/2026-11-06-2H.json'),raw=fs.readFileSync(photo),foto=JSON.parse(raw);
const profiles=JSON.parse(fs.readFileSync(path.join(ROOT,'banco/profili.json'),'utf8'));
const main=p=>p.giorni.flatMap(d=>d.pasti.flatMap(m=>m.piatti.filter(x=>['primo','secondo'].includes(x.slot)||m.modello==='piatto_unico').map(x=>[d.giorno,m.id,x.dish_id]))).sort();
const foodCount=p=>new Set(p.giorni.flatMap(d=>d.pasti.flatMap(m=>m.piatti.flatMap(x=>x.ingredienti.filter(i=>i.grammi>0).map(i=>i.food_id))))).size;
const layout=p=>p.giorni.map(d=>[d.giorno,d.pasti.map(m=>[m.id,m.piatti.map(x=>[x.dish_id,x.ingredienti.map(i=>[i.food_id,i.grammi])])])]);
async function mainRun(){
 const cases=[];
 for(const id of ['P04','P08','P18']){
  const p={...profiles.find(p=>p.id===id),household_size:id==='P18'?2:1},target=datiProfilo(p).energy_targets[0];
  const request={profilo:p,seme:101,kcal:target.kcal,protein_g_min:target.protein_g_min,fotografia:photo,fotografia_sha256:sha(raw),riuso_ingredienti:true};
  const child=spawnSync(path.join(DIR,'.venv/bin/python'),['-B',path.join(__dirname,'prova-riuso-2H.py')],{cwd:DIR,env:{PATH:process.env.PATH,TZ:'Europe/Rome'},input:JSON.stringify(request),encoding:'utf8',timeout:30000,maxBuffer:4*1024*1024});
  if(child.status!==0)throw Error(id+': '+child.stderr);
  const result=JSON.parse(child.stdout);if(!result.prima||result.dopo.esito!=='piano')throw Error('Piano non disponibile '+id);
  const riferimento={percorso_fotografia:photo,fotografia_sha256:request.fotografia_sha256};
  const v0=await valuta(result.prima,p,foto,riferimento),v1=await valuta(result.dopo,p,foto,riferimento);
  if(v0.esito!=='PASSA'||v1.esito!=='PASSA')throw Error('Criteri non approvati '+id);
  if(JSON.stringify(main(result.prima))!==JSON.stringify(main(result.dopo)))throw Error('Principali cambiati '+id);
  const d=result.dopo.diagnostica.riuso_ingredienti;
  if(d.prima!==foodCount(result.prima)||d.dopo!==foodCount(result.dopo)||d.dopo>d.prima)throw Error('Conteggio ingredienti non confermato '+id);
  if(!d.applicato&&JSON.stringify(layout(result.prima))!==JSON.stringify(layout(result.dopo)))throw Error('Fallback non identico '+id);
  if(d.status==='MODEL_INVALID'||result.dopo.tempo_ms>20000)throw Error('Errore o tempo oltre20s '+id);
  cases.push({profilo:p,prima:result.prima,dopo:result.dopo,valutazione_prima:v0,valutazione_dopo:v1});console.log(id,d.prima,d.dopo,d.status,result.dopo.tempo_ms/1000);
 }
 const archive={codice_commit:execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT,encoding:'utf8'}).trim(),fotografia_sha256:sha(raw),casi:cases};
 const data=zlib.gzipSync(Buffer.from(JSON.stringify(archive)));if(data.length>2*1024*1024)throw Error('Archivio oltre2MiB');
 const stat=fs.statfsSync(ROOT,{bigint:true});if(Number(stat.bavail*stat.bsize)-data.length<512*1024*1024)throw Error('Riserva512MiB non garantita');
 const summary={codice_commit:archive.codice_commit,fotografia_sha256:archive.fotografia_sha256,archivio:'prova-riuso-2H.json.gz',sha256_archivio:sha(data),casi:cases.map(c=>({profilo:c.profilo.id,household_size:c.profilo.household_size,esito_prima:c.valutazione_prima.esito,esito_dopo:c.valutazione_dopo.esito,tempo_totale_s:c.dopo.tempo_ms/1000,...c.dopo.diagnostica.riuso_ingredienti}))};
 fs.writeFileSync(path.join(DIR,'resoconti/prova-riuso-2H.json.gz'),data,{flag:'wx'});fs.writeFileSync(path.join(DIR,'resoconti/prova-riuso-2H-esito.json'),JSON.stringify(summary,null,2)+'\n',{flag:'wx'});
}
if(require.main===module)mainRun().catch(e=>{console.error(e.stack);process.exitCode=1;});
