// Uso: node valida.cjs <repo> <cartella-corsa>  -> giudizio.json (stesso giudice del banco)
const fs=require('node:fs'),path=require('node:path');
const [repo,temp]=process.argv.slice(2);
const foto=require(path.join(repo,'banco/catalogo/2026-12-03-2I.json'));
const {valuta}=require(path.join(repo,'banco/criteri'));
(async()=>{const o={};
 for(const n of fs.readdirSync(temp).filter(n=>/^P\d\d-\d\d$/.test(n))){
  const p=path.join(temp,n);
  if(!fs.existsSync(path.join(p,'risultato.json'))||!fs.statSync(path.join(p,'risultato.json')).size)continue;
  const req=JSON.parse(fs.readFileSync(path.join(p,'richiesta.json'))),res=JSON.parse(fs.readFileSync(path.join(p,'risultato.json')));
  o[n]=res.esito==='piano'?await valuta(res,req.profilo,foto):{esito:'SENZA PIANO'};
 }
 fs.writeFileSync(path.join(temp,'giudizio.json'),JSON.stringify(o,null,2)+'\n');
 console.log(Object.entries(o).map(([k,x])=>k+':'+x.esito).join(' '));
})().catch(e=>{console.error(e);process.exit(1)});
