'use strict';
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'../..'),{valuta}=require('../../banco/criteri-ab');
(async()=>{
 const fotografia=path.join(root,'banco/catalogo/2026-11-05-2G.json'),raw=fs.readFileSync(fotografia);
 const riferimento={percorso_fotografia:fotografia,fotografia_sha256:require('crypto').createHash('sha256').update(raw).digest('hex')};
 const source=path.join(root,'banco/risultati/2026-11-04-1744/risultati.json'),bytes=fs.readFileSync(source),old=JSON.parse(bytes),foto=JSON.parse(raw),profiles=require('../../banco/profili.json');
 const out={archivio:'2026-11-04-1744',rigenerazioni:0,fonte_sha256:require('crypto').createHash('sha256').update(bytes).digest('hex'),generazioni:[],criteri:{}};
 for(const g of old.generazioni){
  let r;try{r=await valuta(g.piano,profiles.find(p=>p.id===g.profilo),foto,riferimento);}catch(e){r={esito:'ERRORE',errore:e.message,violazioni:[]};}
  const changed=new Set(r.violazioni.map(v=>v.criterio));for(const k of changed)out.criteri[k]=(out.criteri[k]||0)+1;
  out.generazioni.push({profilo:g.profilo,seme:g.seme,prima:g.valutazione.esito,dopo:r.esito,violazioni:r.violazioni,errore:r.errore});
 }
 out.riepilogo=out.generazioni.reduce((a,g)=>(a[g.dopo]=(a[g.dopo]||0)+1,a),{});
 const dir=path.join(root,'generatore-py/fase-A');fs.writeFileSync(path.join(dir,'rivalutazione-archivio-AB.json'),JSON.stringify(out,null,2)+'\n');
 let md='# Rivalutazione archivio 2026-11-04-1744\n\nNessuna rigenerazione. Fotografia2G offline,regoleA-B aggiornate. I piani storici non sono dichiarati conformi alle nuove regole.\n\n| Criterio | Casi con nuove violazioni |\n| --- | --- |\n';
 for(const [k,v]of Object.entries(out.criteri))md+=`| ${k} | ${v} |\n`;
 md+='\n| Profilo | Seme | Prima | Dopo | Errore |\n| --- | --- | --- | --- | --- |\n';for(const g of out.generazioni)md+=`| ${g.profilo} | ${g.seme} | ${g.prima} | ${g.dopo} | ${g.errore||''} |\n`;
 fs.writeFileSync(path.join(dir,'rivalutazione-archivio-AB.md'),md);console.log(JSON.stringify({riepilogo:out.riepilogo,criteri:out.criteri,rigenerazioni:0}));
})().catch(e=>{console.error(e);process.exitCode=1;});
