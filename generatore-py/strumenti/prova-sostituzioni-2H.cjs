'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),zlib=require('node:zlib');
const {spawn,execFileSync}=require('node:child_process'),{performance}=require('node:perf_hooks');
const ROOT=path.resolve(__dirname,'../..'),DIR=path.join(ROOT,'generatore-py');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const photo=path.join(ROOT,'banco/catalogo/2026-11-06-2H.json'),bytes=fs.readFileSync(photo),foto=JSON.parse(bytes);
const profile=JSON.parse(fs.readFileSync(path.join(ROOT,'banco/profili.json'),'utf8')).find(p=>p.id==='P04');
const {valuta}=require('../../banco/criteri');
const riferimento={percorso_fotografia:photo,fotografia_sha256:sha(bytes)};
async function main(){
 const child=spawn(path.join(DIR,'.venv/bin/python'),['-B','-m','quadrio_gen.servizio_jsonl'],{cwd:DIR,env:{PATH:process.env.PATH,TZ:'Europe/Rome'},stdio:['pipe','pipe','pipe']});
 let stdout='',stderr='',pending=[];const closed=new Promise(resolve=>child.once('close',resolve));
 child.stderr.on('data',b=>{stderr=(stderr+b).slice(-65536);});
 child.stdout.on('data',b=>{stdout+=b;if(Buffer.byteLength(stdout)>6*1024*1024){child.kill();for(const q of pending)q.reject(Error('Risposta oltre6MiB'));pending=[];return;}
  let i;while((i=stdout.indexOf('\n'))>=0){const line=stdout.slice(0,i);stdout=stdout.slice(i+1);const q=pending.shift();if(!q)continue;clearTimeout(q.timer);try{q.resolve({risposta:JSON.parse(line),tempo_parete_ms:performance.now()-q.start});}catch(e){q.reject(e);}}
 });
 child.on('close',code=>{for(const q of pending){clearTimeout(q.timer);q.reject(Error('Servizio terminato '+code+': '+stderr));}pending=[];});
 const send=request=>new Promise((resolve,reject)=>{const entry={resolve,reject,start:performance.now()};entry.timer=setTimeout(()=>{child.kill();reject(Error('Richiesta oltre30s'));},30000);pending.push(entry);child.stdin.write(JSON.stringify(request)+'\n');});
 const results=[];let base;
 const common={profilo:profile,seme:101,kcal:2400,protein_g_min:90,fotografia:photo,fotografia_sha256:sha(bytes)};
 try{
  const generated=await send({...common,operazione:'genera'});base=generated.risposta;
  if(base.esito!=='piano'||typeof base.sessione_sostituzioni!=='string')throw Error('Settimana o sessione non disponibili');
  const v=await valuta(base,profile,foto,riferimento);if(v.esito!=='PASSA')throw Error('Base non approvata');
  results.push({nome:'generazione_con_sessione',...generated,valutazione:v});
  const cells=[{giorno:1,pasto:'pranzo',posizione:0},{giorno:1,pasto:'colazione',posizione:0},{giorno:2,pasto:'colazione',posizione:0},{giorno:3,pasto:'spuntino_1',posizione:0}];
  for(const [index,cell]of cells.entries()){
   const result=await send({operazione:'sostituisci',sessione_sostituzioni:base.sessione_sostituzioni,piano:base,casella:cell});
   const answer=result.risposta;if(answer.esito!=='alternative'||answer.proposte.length!==3)throw Error('Non sono confermate tre alternative: '+JSON.stringify({cell,esito:answer.esito,n:answer.proposte?.length,messaggio:answer.messaggio,stati:answer.stati_ricerca}));
   if(result.tempo_parete_ms>2000||answer.tempo_ms>2000)throw Error('Sostituzione oltre2s');
   const assessments=[];
   for(const p of answer.proposte){
    const val=await valuta(p.piano,profile,foto,riferimento);assessments.push(val);if(val.esito!=='PASSA')throw Error('Proposta non approvata');
    for(const day of base.giorni)for(const meal of day.pasti){
     const other=p.piano.giorni.find(d=>d.giorno===day.giorno).pasti.find(m=>m.id===meal.id);
     if(meal.piatti.length!==other.piatti.length)throw Error('Numero di piatti modificato');
     for(const [pos,old]of meal.piatti.entries()){
      if(day.giorno===cell.giorno&&meal.id===cell.pasto&&pos===cell.posizione)continue;
      const now=other.piatti[pos];if(now.dish_id!==old.dish_id)throw Error('Ricetta fuori casella modificata');
      if(day.giorno!==cell.giorno&&JSON.stringify(now.ingredienti)!==JSON.stringify(old.ingredienti))throw Error('Grammi di un altro giorno modificati');
     }
    }
   }
   results.push({nome:'sostituzione_'+index,casella:cell,...result,valutazioni:assessments});
   if(index===0){const selected=answer.proposte[0];const chained=await send({operazione:'sostituisci',sessione_sostituzioni:selected.sessione_sostituzioni,piano:selected.piano,casella:{giorno:4,pasto:'cena',posizione:0}});
    if(chained.risposta.esito!=='alternative'||chained.risposta.proposte.length!==3||chained.tempo_parete_ms>2000)throw Error('Sostituzione successiva non confermata nei tempi');
    const checks=[];for(const p of chained.risposta.proposte){const val=await valuta(p.piano,profile,foto,riferimento);checks.push(val);if(val.esito!=='PASSA')throw Error('Proposta successiva non approvata');}
    results.push({nome:'seconda_sostituzione_sul_piano_scelto',...chained,valutazioni:checks});
   }
   // La sessione di partenza può essere scaduta dopo molte proposte:la
   // preparazione seguente verifica gli stessi grammi senza rigenerarli.
   if(index<cells.length-1){const loaded=await send({...common,operazione:'prepara_sostituzioni',piano:base});if(loaded.risposta.esito!=='piano_preparato')throw Error('Preparazione da piano salvato non riuscita');base=loaded.risposta.piano;results.push({nome:'preparazione_da_piano_'+index,...loaded});}
  }
  const missing=await send({operazione:'sostituisci',sessione_sostituzioni:'assente',piano:base,casella:cells[0]});if(missing.risposta.esito!=='sessione_scaduta')throw Error('Scadenza non dichiarata');results.push({nome:'sessione_assente',...missing});
 }finally{child.stdin.end();const code=await closed;if(code!==0)throw Error('Servizio non chiuso correttamente: '+stderr);}
 const archive={codice_commit:execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT,encoding:'utf8'}).trim(),fotografia_sha256:sha(bytes),profilo:profile,casi:results};
 const packed=zlib.gzipSync(Buffer.from(JSON.stringify(archive)));if(packed.length>2*1024*1024)throw Error('Archivio compresso oltre2MiB');
 const stat=fs.statfsSync(ROOT,{bigint:true});if(Number(stat.bavail*stat.bsize)-packed.length<512*1024*1024)throw Error('Riserva512MiB non garantita');
 const summary={codice_commit:archive.codice_commit,fotografia_sha256:archive.fotografia_sha256,archivio:'prova-sostituzioni-2H.json.gz',sha256_archivio:sha(packed),casi:results.map(r=>({nome:r.nome,esito:r.risposta.esito,tempo_parete_ms:r.tempo_parete_ms,tempo_servizio_ms:r.risposta.tempo_ms,proposte:r.risposta.proposte?.length||0,tutte_approvate:r.valutazioni?r.valutazioni.every(v=>v.esito==='PASSA'):r.valutazione?r.valutazione.esito==='PASSA':null}))};
 fs.writeFileSync(path.join(DIR,'resoconti/prova-sostituzioni-2H.json.gz'),packed,{flag:'wx'});fs.writeFileSync(path.join(DIR,'resoconti/prova-sostituzioni-2H-esito.json'),JSON.stringify(summary,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(summary,null,2));
}
if(require.main===module)main().catch(e=>{console.error(e.stack);process.exitCode=1;});
