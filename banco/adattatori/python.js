'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {spawn}=require('node:child_process');
const {datiProfilo}=require('../client-memoria');
const ROOT=path.resolve(__dirname,'../..'),DIR=path.join(ROOT,'generatore-py');
function genera({profilo,seme,fotografia}){
 const bytes=fs.readFileSync(fotografia),foto=JSON.parse(bytes),target=datiProfilo(profilo).energy_targets[0];
 const richiesta={profilo,seme,fotografia:path.resolve(fotografia),fotografia_sha256:crypto.createHash('sha256').update(bytes).digest('hex'),kcal:target.kcal,protein_g_min:target.protein_g_min};
 return new Promise((resolve,reject)=>{
  const figlio=spawn(path.join(DIR,'.venv/bin/python'),['-B','-m','quadrio_gen.main'],{cwd:DIR,env:{PATH:process.env.PATH,TZ:'Europe/Rome'},stdio:['pipe','pipe','pipe']});
  let stdout='',stderr='';figlio.stdout.on('data',b=>stdout+=b);figlio.stderr.on('data',b=>stderr+=b);
  figlio.on('error',reject);figlio.stdin.on('error',reject);
  figlio.on('close',code=>{if(code!==0)return reject(new Error(`Python terminato (${code}): ${stderr}`));
   try{const piano=JSON.parse(stdout);if(piano.seme!==seme||piano.protein_g_min!==target.protein_g_min)throw new Error('Target/seme alterati dal servizio');resolve(completaMetadati(piano,foto));}catch(e){reject(e);}
  });figlio.stdin.end(JSON.stringify(richiesta));
 });
}
function completaMetadati(piano,foto){
 if(piano.esito!=='piano')return piano;
 // Stesso arricchimento descrittivo del vecchio adattatore, DOPO la ricerca.
 // Grammi, nutrienti e tempo Python sono verificati/conservati, mai sostituiti.
 const {indici,ricostruisci,modello,CAMPI}=require('../catalogo'),idx=indici(foto);
 const uguale=(a,b)=>typeof a==='number'&&Number.isFinite(a)&&Math.abs(a-b)<=1e-8*Math.max(1,Math.abs(b));
 for(const g of piano.giorni)for(const m of g.pasti){
  for(const d of m.piatti){
   const atteso=ricostruisci({dish_id:d.dish_id,slot:d.slot,portion_g:d.porzione_g},idx);
   if(d.ingredienti.length!==atteso.ingredienti.length)throw new Error('Ingredienti Python non corrispondenti alla ricetta');
   for(const i of d.ingredienti){const a=atteso.ingredienti.find(x=>x.food_id===i.food_id);if(!a||!uguale(i.grammi,a.grammi))throw new Error('Grammi Python non corrispondenti');
    for(const k of Object.keys(CAMPI))if(i.nutrienti_100g[k]!==a.nutrienti_100g[k])throw new Error('Nutriente Python non corrispondente');
    i.gruppo=a.gruppo;
   }
   for(const k of Object.keys(CAMPI))if(!uguale(d.totali[k],atteso.totali[k]))throw new Error('Totale Python non corrispondente');
   for(const k of ['minuti','minuti_catalogo','componente_pronto','gruppo_proteico'])d[k]=atteso[k];
  }
  if(['pranzo','cena'].includes(m.tipo))m.modello=modello(m.piatti);
 }
 return piano;
}
module.exports={genera,completaMetadati};
