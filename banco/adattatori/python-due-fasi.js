'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {spawn}=require('node:child_process');
const {datiProfilo}=require('../client-memoria');
const ROOT=path.resolve(__dirname,'../..'),DIR=path.join(ROOT,'generatore-py');
function genera({profilo,seme,fotografia,tracciaTempi,opzioni={}}){
 const bytes=fs.readFileSync(fotografia),target=datiProfilo(profilo).energy_targets[0];
 const richiesta={profilo,seme,fotografia:path.resolve(fotografia),fotografia_sha256:crypto.createHash('sha256').update(bytes).digest('hex'),kcal:target.kcal,protein_g_min:target.protein_g_min};
 for(const nome of ['riuso_ingredienti','sostenibili'])if(Object.hasOwn(opzioni,nome))richiesta[nome]=opzioni[nome];
 const env={PATH:process.env.PATH,TZ:'Europe/Rome'};
 if(process.env.QUADRIO_CALENDARIO_SCELTA!==undefined)env.QUADRIO_CALENDARIO_SCELTA=process.env.QUADRIO_CALENDARIO_SCELTA;
 if(tracciaTempi)env.QUADRIO_LOG_TEMPI_CP_SAT=tracciaTempi;
 return new Promise((resolve,reject)=>{
  const figlio=spawn(path.join(DIR,'.venv/bin/python'),['-B','-m','quadrio_gen.due_fasi_calcio'],{cwd:DIR,env,stdio:['pipe','pipe','pipe']});
  let stdout='',stderr='';figlio.stdout.on('data',b=>stdout+=b);figlio.stderr.on('data',b=>stderr+=b);
  figlio.on('error',reject);figlio.stdin.on('error',reject);
  figlio.on('close',code=>{if(code!==0)return reject(new Error(`Python terminato (${code}): ${stderr}`));
   try{const piano=JSON.parse(stdout);if(piano.seme!==seme||piano.protein_g_min!==target.protein_g_min)throw new Error('Target/seme alterati dal servizio');resolve(piano);}catch(e){reject(e);}
  });figlio.stdin.end(JSON.stringify(richiesta));
 });
}
module.exports={genera,supportaTracciaTempi:true};
