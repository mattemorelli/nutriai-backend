'use strict';
// Avvio dalla radice del repository: caffeinate -dimsu node diagnosi/esegui.cjs <cartella-misure> <jsonl-banco>
// Usa --solo-cambi per completare le repliche dopo una serie di misure già salvata.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto');
const {execFileSync,spawn}=require('node:child_process');
const {performance}=require('node:perf_hooks');
const {setTimeout:pausa}=require('node:timers/promises');
const {valuta,verificaFonti}=require(path.resolve('banco/criteri'));
const {carica}=require(path.resolve('banco/util'));
const {datiProfilo}=require(path.resolve('banco/client-memoria'));
const {genera}=require(path.resolve('banco/adattatori/python-due-fasi'));

const profiliSenzaPiano='BR-A01 BR-A07 BR-A09 BR-A10 BR-A11 BR-A12 BR-A13 BR-A15 BR-A16 BR-A17 BR-A18 BR-A19 BR-B08 BR-B11 BR-B13 BR-C01 BR-C03 BR-C07 BR-C09 BR-C11 BR-C13 BR-C16 BR-C17 BR-C19 BR-C20 BR-E06 BR-E08 BR-E14 BR-E16 E05 E06 E52 P25'.split(' ');
const saliti='BR-A02/303 BR-A05/202 BR-B04/303 BR-B17/101 BR-B19/303 P23/202 P27/202 P29/303 P32/202 E01/101 E23/303 E51/101'.split(' ');
const gen=path.resolve('generatore-py');
const fotografia=path.resolve('banco/catalogo/2026-11-06-2H.json');
const sha=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const foto=carica(fotografia);
const hash=sha(fotografia);
if(!process.argv[2]||!process.argv[3])throw Error('Specificare cartella misure e JSONL del banco finale');
const dir=path.resolve(process.argv[2]);
const storico=path.resolve(process.argv[3]);
const soloCambi=process.argv[4]==='--solo-cambi';
const log=path.join(dir,'misure.jsonl');
const scarti=path.join(dir,'scarti.jsonl');
const logCambi=path.join(dir,'cambi.jsonl');
const leggi=file=>fs.existsSync(file)?fs.readFileSync(file,'utf8').split('\n').filter(Boolean).map(JSON.parse):[];
const scrivi=(file,r)=>fs.appendFileSync(file,JSON.stringify(r)+'\n');

function verificaPerimetro(){
 execFileSync('git',['merge-base','--is-ancestor','fdef0c4','HEAD']);
 if(hash!=='03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6')
  throw Error('Commit o catalogo diverso dal banco');
 const diff=execFileSync('git',['diff','--name-only','0c230b8','--','banco','generatore-py/quadrio_gen'],{encoding:'utf8'});
 if(diff.trim())throw Error('Codice misurato diverso dal banco: '+diff);
 verificaFonti();
 for(const [file,digest] of Object.entries(foto.codice))if(sha(file)!==digest)throw Error('Codice diverso dalla fotografia: '+file);
 const impronte={
  'profili':'2f2dc0aaff7d4a6244b662917ec32becd3d98874bb8a81c3c74f94cfb7d7a24f',
  'profili-estremi':'92b2c344e281c11140d9436d60814b532b3fbd0f8cd3e6a645324a3c3abc533d',
  'profili-realistici':'b97b263708d147b1d0c70101db51dbde81c539f15a5a252e3269e931054f269d',
 };
 const profili=new Map(Object.entries(impronte).flatMap(([nome,digest])=>{
  const file=path.resolve('banco',nome+'.json');
  if(sha(file)!==digest)throw Error('Profili diversi dal banco: '+file);
  return JSON.parse(fs.readFileSync(file)).map(p=>[p.id,p]);
 }));
 const righe=leggi(storico);
 const perCaso=new Map(righe.map(r=>[r.caso,r]));
 if(profili.size!==168||righe.length!==504||perCaso.size!==504||righe.filter(r=>r.esito==='PASSA').length!==385||
    !righe.every(r=>r.commit?.startsWith('0c230b8')&&r.fotografia_sha256===hash))
  throw Error('Conteggi o provenienza del banco diversi dal riferimento');
 const perduti=[...profili.keys()].filter(id=>[101,202,303].every(s=>perCaso.get(id+'/'+s)?.esito==='FALLISCE'));
 const aumenti=righe.filter(r=>r.esito==='PASSA'&&r.base.esito==='PASSA'&&r.gradino>r.base.gradino&&!r.quote.length).map(r=>r.caso);
 const ordinati=arr=>JSON.stringify([...arr].sort());
 if(ordinati(perduti)!==ordinati(profiliSenzaPiano)||ordinati(aumenti)!==ordinati(saliti))
  throw Error('I 33 profili o i 12 cambi non coincidono col banco');
 return {profili,perCaso};
}

function condizioni(){
 const ioreg=(...args)=>execFileSync('/usr/sbin/ioreg',args,{encoding:'utf8'});
 const corrente=ioreg('-r','-c','AppleSmartBattery','-d','1').match(/^\s*"ExternalConnected"\s*=\s*(Yes|No)\s*$/m)?.[1];
 const coperchio=ioreg('-r','-k','AppleClamshellState','-d','3').match(/^\s*\|?\s*"AppleClamshellState"\s*=\s*(Yes|No)\s*$/m)?.[1];
 if(!corrente||!coperchio)throw Error('Lettura ioreg incompleta');
 return {corrente:corrente==='Yes',coperchio:coperchio==='No',carico:os.loadavg()[0]};
}

function esegui(modo,step,workers,request){
 return new Promise((resolve,reject)=>{
  const p=spawn(path.join(gen,'.venv/bin/python'),['-B',path.join(__dirname,'gradino.py'),modo,String(step),String(workers)],
   {env:{PATH:process.env.PATH,TZ:'Europe/Rome'},stdio:['pipe','pipe','pipe']});
  let out='',err='',errore,watchdog=false;
  p.stdout.on('data',b=>out+=b);
  p.stderr.on('data',b=>err+=b);
  p.on('error',e=>errore=e);
  p.stdin.on('error',e=>errore=e);
  // Il worker mantiene la scadenza CP-SAT a 600 s. Il watchdog lascia
  // tempo a postsolve, formattazione e uscita del processo.
  const timer=setTimeout(()=>{watchdog=p.kill('SIGKILL');},620000);
  p.on('close',(code,signal)=>{
   clearTimeout(timer);
   if(errore||code!==0){reject(errore??Error(`Python ${code??signal} (${modo}${watchdog?' watchdog':''}): ${err}`));return;}
   try{resolve(JSON.parse(out));}catch(e){reject(e);}
  });
  p.stdin.end(JSON.stringify(request));
 });
}

async function misura(modo,task,operazione){
 let attesa='';
 for(;;){
  let prima;
  while(!(prima=condizioni()).corrente||!prima.coperchio||prima.carico>=4){
   const motivo=!prima.corrente?'alimentazione':!prima.coperchio?'coperchio':'carico';
   if(motivo!==attesa)console.log('Attesa',motivo,prima);
   attesa=motivo;
   await pausa(3000);
  }
  attesa='';
  const avvio=new Date().toISOString(), t=performance.now();
  let risposta, errore;
  try{risposta=await operazione();}catch(e){errore=e;}
  const parete_s=(performance.now()-t)/1000;
  const dopo=condizioni();
  const meta={avvio,parete_s,prima,dopo};
  if(!dopo.corrente||!dopo.coperchio){
   scrivi(scarti,{...task,modo,...meta,motivo:!dopo.corrente?'alimentazione':'coperchio',errore:errore?.message});
   continue;
  }
  if(errore)throw errore;
  return {...risposta,...meta};
 }
}

async function giudica(out,profilo,request,step){
 const piano=out.piano;
 if(!piano)return;
 if(piano.seme!==request.seme||piano.protein_g_min!==request.protein_g_min||piano.gradino?.id!=='AB_'+step)
  throw Error('Risposta del generatore incoerente');
 const reale=await valuta(piano,profilo,foto);
 const regole=await valuta({...piano,tempo_ms:0},profilo,foto);
 const altre=reale.violazioni.filter(v=>!(v.criterio==='tempo'&&v.messaggio==='Generazione oltre 60 s'));
 if(JSON.stringify(altre)!==JSON.stringify(regole.violazioni))
  throw Error('Verdetti incoerenti fra piano originale e copia diagnostica');
 return {esito:reale.esito,violazioni:reale.violazioni,esito_regole:regole.esito,
         violazioni_regole:regole.violazioni,concessioni:piano.concessioni.map(c=>c.regola)};
}

async function verificaConcessioni(cambio,profilo){
 const {caso}=cambio, seme=Number(caso.split('/')[1]);
 const replica=await misura('replica banco',{caso},async()=>({piano:await genera({profilo,seme,fotografia})}));
 const {piano,...meta}=replica;
 const out={caso,...meta,gradino:piano.gradino?.id??null,tempo_s:piano.tempo_ms/1000,
  gradini:piano.diagnostica?.gradini_paralleli,esito:piano.esito,necessarie:[],compatibileA:null};
 if(piano.esito!=='piano')return out;
 const valutazione=await valuta(piano,profilo,foto);
 out.giudice=valutazione.esito;
 out.violazioni=valutazione.violazioni;
 out.dichiarate=piano.concessioni.map(c=>c.regola);
 out.stesso_gradino=out.gradino===cambio.gradino;
 out.quota_minima=out.dichiarate.includes('quota_minima');
 if(valutazione.esito!=='PASSA')return out;
 out.violazioniA=(await valuta({...piano,gradino:{...piano.gradino,id:'AB_0'},concessioni:[]},profilo,foto)).violazioni;
 out.compatibileA=out.violazioniA.length===0;
 for(const concessione of piano.concessioni){
  const concessioni=piano.concessioni.filter(c=>c!==concessione);
  const senza=await valuta({...piano,concessioni},profilo,foto);
  if(senza.violazioni.length)out.necessarie.push({regola:concessione.regola,
   violazioni:senza.violazioni.map(v=>({criterio:v.criterio,messaggio:v.messaggio,valore:v.valore,limite:v.limite}))});
 }
 fs.writeFileSync(path.join(dir,'replica-'+caso.replace('/','-')+'.piano.json'),JSON.stringify(piano)+'\n');
 return out;
}

async function main(){
 const {profili,perCaso}=verificaPerimetro();
 fs.mkdirSync(dir,{recursive:true});
 const tasks=[];
 for(const id of profiliSenzaPiano){
  const profilo=profili.get(id), semi=id==='BR-B08'?[101,202,303]:[101];
  const gradini=profilo.kcal>=3300?[[0,3],[2,2],[6,3],[7,2]]:[[0,4],[2,3],[6,3]];
  for(const seme of semi)for(const [step,workers] of gradini)
   tasks.push({id,seme,step,workers,caso:id+'/'+seme});
 }
 if(tasks.length!==124||new Set(tasks.map(t=>t.caso)).size!==35||new Set(tasks.map(t=>t.caso+'/'+t.step)).size!==124)
  throw Error('Conteggio delle misure inatteso');
 const gia=leggi(log);
 if(gia.some((r,i)=>r.caso!==tasks[i]?.caso||r.step!==tasks[i]?.step||!r.prima.corrente||
       !r.dopo.corrente||!r.prima.coperchio||!r.dopo.coperchio||r.prima.carico>=4))
  throw Error('Checkpoint fuori perimetro');
 const cambi=saliti.map(caso=>{
  const r=perCaso.get(caso),[id]=caso.split('/'), profilo=profili.get(id);
  return {caso,kcal:profilo.kcal,prima:r.base.gradino,gradino:r.gradino,
   tempo_s:r.tempo_s,gradini:r.gradini,spuntini:profilo.numero_spuntini??null};
 });
 fs.writeFileSync(path.join(dir,'perimetro.json'),JSON.stringify({tasks,cambi},null,2)+'\n');
 console.log(`Avvio ${tasks.length} gradini, ${gia.length} già validi`);
 for(const [i,task] of (soloCambi?[]:tasks).entries()){
  if(i<gia.length)continue;
  const profilo=profili.get(task.id);
  const {kcal,protein_g_min}=datiProfilo(profilo).energy_targets[0];
  const request={profilo,seme:task.seme,fotografia,fotografia_sha256:hash,kcal,protein_g_min};
  const out=await misura('misura',task,()=>esegui('misura',task.step,task.workers,request));
  if(!['OPTIMAL','FEASIBLE','INFEASIBLE','UNKNOWN'].includes(out.status)||
     (out.piano!==null)!==(out.primo_piano_s!==null))
   throw Error('Stato non previsto: '+JSON.stringify(task));
  const valutazione=await giudica(out,profilo,request,task.step);
  if(out.piano)fs.writeFileSync(path.join(dir,task.id+'-'+task.seme+'-AB_'+task.step+'.piano.json'),JSON.stringify(out.piano)+'\n');
  delete out.piano;
  const conflitto=out.status_gradino==='INFEASIBLE'?
   await misura('nucleo',task,()=>esegui('nucleo',task.step,task.workers,request)):null;
  const r={...task,...out,valutazione,conflitto};
  scrivi(log,r);
  if(['OPTIMAL','FEASIBLE'].includes(conflitto?.status))
   throw Error('Il modello con tutte le famiglie è fattibile dopo INFEASIBLE: '+task.caso+'/'+task.step);
  console.log(JSON.stringify({numero:i+1,caso:task.caso,step:task.step,status:out.status,
   esito:valutazione?.esito,esito_regole:valutazione?.esito_regole,secondi:out.secondi,nucleo:conflitto?.nucleo}));
 }
 const repliche=leggi(logCambi);
 if(repliche.some((r,i)=>r.caso!==cambi[i]?.caso))throw Error('Checkpoint delle repliche fuori perimetro');
 for(const cambio of cambi.slice(repliche.length)){
  const r=await verificaConcessioni(cambio,profili.get(cambio.caso.split('/')[0]));
  scrivi(logCambi,r);
  console.log(JSON.stringify({replica:r.caso,esito:r.giudice??r.esito,gradino:r.gradino,
   stesso_gradino:r.stesso_gradino,necessarie:r.necessarie.map(c=>c.regola)}));
 }
}
main().catch(e=>{console.error(e.stack||e);process.exitCode=1;});
