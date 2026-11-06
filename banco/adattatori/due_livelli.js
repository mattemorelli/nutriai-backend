'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {spawn}=require('node:child_process');
const {datiProfilo}=require('../client-memoria');
const ROOT=path.resolve(__dirname,'../..'),DIR=path.join(ROOT,'generatore-py');
function genera({profilo,seme,fotografia}){
 const bytes=fs.readFileSync(fotografia),target=datiProfilo(profilo).energy_targets[0];
 const richiesta={profilo,seme,fotografia:path.resolve(fotografia),fotografia_sha256:crypto.createHash('sha256').update(bytes).digest('hex'),kcal:target.kcal,protein_g_min:target.protein_g_min};
 return new Promise((resolve,reject)=>{
  const figlio=spawn(path.join(DIR,'.venv/bin/python'),['-B','-m','quadrio_gen.due_livelli.main'],{cwd:DIR,env:{PATH:process.env.PATH,TZ:'Europe/Rome'},stdio:['pipe','pipe','pipe']});
  let stdout='',stderr='';figlio.stdout.on('data',b=>stdout+=b);figlio.stderr.on('data',b=>stderr+=b);
  figlio.on('error',reject);figlio.stdin.on('error',reject);
  figlio.on('close',code=>{if(code!==0)return reject(new Error(`Python terminato (${code}): ${stderr}`));
   try{const piano=JSON.parse(stdout);if(piano.seme!==seme||piano.protein_g_min!==target.protein_g_min)throw new Error('Target/seme alterati dal servizio');resolve(piano);}catch(e){reject(e);}
  });figlio.stdin.end(JSON.stringify(richiesta));
 });
}
module.exports={genera};
