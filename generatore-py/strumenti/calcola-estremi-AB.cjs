'use strict';
// Calcolo offline: esegue il vero preparaTarget con sole risposte sintetiche.
const fs=require('node:fs'),path=require('node:path');
const repo=path.resolve(process.argv[2]),dest=path.resolve(process.argv[3]);
const {preparaTarget,MET}=require(path.join(repo,'fabbisogno'));
const sports=Object.keys(MET).map(activity=>({activity,minutes_per_week:360,intensity:'intensa'}));
function client(u,m,sessions){
  return {from(table){
    if(!['users','body_measurements','training_sessions'].includes(table))throw Error('Lettura inattesa: '+table);
    const d={users:u,body_measurements:m,training_sessions:sessions}[table],q={};
    for(const op of ['select','eq','order','limit','single','maybeSingle'])q[op]=()=>q;
    q.then=(a,b)=>Promise.resolve({data:d,error:null}).then(a,b);
    return q;
  }};
}
(async()=>{
  let lo=null,hi=null,n=0;
  for(const sex of ['M','F'])for(const age of [18,100])for(const weight of [40,220])for(const height of [140,210])for(const bf of [null,5,45])for(const job of ['sedentario','in_piedi','fisico','molto_fisico'])for(const goal of ['dimagrimento','mantenimento','massa'])for(const sessions of [[],sports]){
    const u={sex,birth_year:new Date().getFullYear()-age,height_cm:height,occupation_level:job,goal},m={weight_kg:weight,body_fat_pct:bf};
    if(goal==='dimagrimento'&&weight/(height/100)**2<18.5)continue;
    const t=await preparaTarget(client(u,m,sessions),'audit');n++;
    const x={kcal:t.kcal,profilo:u,misura:m,training_sessions:sessions,notes:t.notes};
    if(!lo||x.kcal<lo.kcal)lo=x;if(!hi||x.kcal>hi.kcal)hi=x;
  }
  const out={dominio:'app attuale: età 18–100, peso 40–220, altezza 140–210, massa grassa assente o 5–45, 8 sport una volta ciascuno, 360 min massimi per sport',casi_valutati:n,minimo:lo,massimo:hi,backend_massimo:'Non finito: allenamenti() non limita la lunghezza dell’array né i duplicati. La somma di sessioni da 1200 min non ha massimo. PAL legacy ha solo controllo >0.'};
  fs.writeFileSync(dest,JSON.stringify(out,null,2)+'\n');
  console.log(JSON.stringify({casi:n,minimo:lo.kcal,massimo:hi.kcal}));
})().catch(e=>{console.error(e);process.exitCode=1;});
