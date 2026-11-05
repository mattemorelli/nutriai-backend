'use strict';
const fs=require('node:fs');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const {ROOT,dataIt,sha,scriviJson,carica}=require('./util');
const soglie=require('./soglie.json');
let profili=require('./profili.json');
const {valuta,RIGIDI,verificaFonti}=require('./criteri');
function opzioni(args){
  profili=require('./profili.json');
  const farg=args.find(x=>x==='--file-profili'||x.startsWith('--file-profili='));
  if(farg){const i=args.indexOf(farg),name=farg.includes('=')?farg.slice(farg.indexOf('=')+1):args[i+1];if(!name)throw new Error('File profili mancante');const rows=JSON.parse(fs.readFileSync(path.resolve(name),'utf8'));if(!Array.isArray(rows)||!rows.length||new Set(rows.map(p=>p.id)).size!==rows.length)throw new Error('File profili non valido');profili=rows;}

  const o={adattatore:'vecchio',profili:profili.map(p=>p.id),semi:soglie.semi,catalogo:null};
  const visti=new Set();
  for(let i=0;i<args.length;i++){
    const [k,inline]=args[i].split('=');
    if(!['--adattatore','--profili','--semi','--catalogo','--file-profili'].includes(k)||visti.has(k))throw new Error('Opzione sconosciuta o duplicata: '+k);
    visti.add(k);const v=inline??args[++i];if(!v||v.startsWith('--'))throw new Error('Valore mancante: '+k);
    if(k==='--adattatore'){if(!/^[a-z][a-z0-9_-]*$/.test(v))throw new Error('Nome adattatore non valido');o.adattatore=v;}
    if(k==='--profili'){o.profili=v.split(',');if(o.profili.some(id=>!profili.some(p=>p.id===id))||new Set(o.profili).size!==o.profili.length)throw new Error('Profili sconosciuti o duplicati');}
    if(k==='--semi'){if(!/^\d+(,\d+)*$/.test(v))throw new Error('Semi non validi');o.semi=v.split(',').map(Number);if(o.semi.some(s=>s>0xffffffff)||new Set(o.semi).size!==o.semi.length)throw new Error('Semi fuori intervallo o duplicati');}
    if(k==='--catalogo')o.catalogo=path.resolve(v);if(k==='--file-profili')o.file_profili=path.resolve(v);
  }
  if(!o.catalogo){const files=fs.readdirSync(path.join(__dirname,'catalogo')).filter(f=>/^\d{4}-\d{2}-\d{2}(?:-[A-Za-z0-9_-]+)?\.json$/.test(f)).sort((a,b)=>a.replace(/\.json$/,'').localeCompare(b.replace(/\.json$/,'')));if(!files.length)throw new Error('Fotografia assente: eseguire fotografa-catalogo.js');o.catalogo=path.join(__dirname,'catalogo',files.at(-1));}
  return o;
}
function esitoProfilo(generazioni,semi){
  if(generazioni.some(g=>g.valutazione.esito==='FALLISCE'))return 'FALLISCE';
  if(generazioni.some(g=>g.valutazione.esito==='IMPOSSIBILE DICHIARATO'))return 'IMPOSSIBILE DICHIARATO';
  return soglie.semi.every(s=>semi.includes(s))?'PASSA':'PARZIALE';
}
function markdown(r){
  const {riepilogo:s}=r;
  const dataLocale=new Intl.DateTimeFormat('it-IT',{timeZone:'Europe/Rome',dateStyle:'short',timeStyle:'short'}).format(new Date(r.data));
  const out=[`# Banco di prova — ${dataLocale} (Europe/Rome)`,``,`${s.passano} profili su ${s.eseguiti+s.non_eseguiti} passano, ${s.impossibili_dichiarati} impossibili dichiarati, ${s.falliscono} falliscono.`,`${s.eseguiti} profili eseguiti; ${s.non_eseguiti} non eseguiti; ${s.parziali} con soli semi parziali.`,`${r.generazioni.length} generazioni. Adattatore: ${r.adattatore}. Catalogo SHA-256: ${r.catalogo.sha256}.`,``, `PASSA richiede tutti i semi 101, 202, 303. Un profilo è impossibile dichiarato se almeno un seme esaurisce davvero la ricerca e nessun seme fallisce.`, ``, `| Profilo | Esito | ${RIGIDI.join(' | ')} |`,`|---|---|${RIGIDI.map(()=> '---').join('|')}|`];
  for(const p of r.profili){const gs=r.generazioni.filter(g=>g.profilo===p.id);out.push(`| ${p.id} | ${p.esito} | ${RIGIDI.map(k=>gs.some(g=>g.valutazione.criteri[k]==='FALLISCE')?'✗':gs.some(g=>g.errore)?'ERRORE':gs.some(g=>g.valutazione.criteri[k]==='NON VALUTABILE')?'N/V':'✓').join(' | ')} |`);}
  out.push('', '## Esiti per seme','','| Profilo | Seme | Esito | Gradino | ms | Violazioni |','|---|---|---|---|---:|---:|');
  for(const g of r.generazioni)out.push(`| ${g.profilo} | ${g.seme} | ${g.valutazione.esito} | ${g.piano?.gradino?.id??'—'} | ${g.piano?.tempo_ms.toFixed(1)??'—'} | ${g.valutazione.violazioni.length} |`);
  out.push('','## Violazioni','','| Profilo | Seme | Giorno | Pasto | Criterio | Valore | Limite | Dettaglio |','|---|---|---|---|---|---|---|---|');
  const cell=v=>(typeof v==='number'?String(Math.round(v*10000)/10000):typeof v==='object'?JSON.stringify(v):String(v??'—')).replaceAll('|','/').replaceAll('\n',' ');
  for(const g of r.generazioni){
    if(g.errore)out.push(`| ${g.profilo} | ${g.seme} | — | — | errore esecuzione | ${cell(g.errore)} | — | Piano non valutabile |`);
    if(g.piano?.esito==='impossibile')out.push(`| ${g.profilo} | ${g.seme} | — | — | ricerca | ${cell(g.piano.motivo)} | esaurimento reale | ricerca_esaurita=${g.piano.ricerca_esaurita} |`);
    for(const v of g.valutazione.violazioni)out.push(`| ${v.profilo} | ${v.seme} | ${cell(v.giorno)} | ${cell(v.pasto)} | ${v.criterio} | ${cell(v.valore)} | ${cell(v.limite)} | ${cell(v.messaggio+'; '+(v.alimento||v.piatto||v.gruppo||''))} |`);
  }
  out.push('','## Misure senza bocciatura','');
  for(const g of r.generazioni){const a=g.valutazione.registrati;
    out.push(`- ${g.profilo}/${g.seme}: ingredienti non classificati ${a.ingredienti_non_classificati?.length??'N/V'}, non graditi ${a.non_graditi?.length??'N/V'}, generici ${a.generici?.length??'N/V'}, giorni sotto fibra ${a.fibra?.filter(x=>x.valore<x.minimo).length??'N/V'}. ${r.soglie.versione>=4?'Attrezzi verificati dalla fotografia.':'Attrezzi dichiarati, controllo disattivato.'}`);
  }
  out.push('','Il JSON conserva tutti i grammi senza arrotondamento, nutrienti, valori/limiti, ingredienti non classificati, generici, concessioni e log. Le cifre delle tabelle sono solo arrotondate per lettura.','','## Convenzioni e limiti','',...r.note.map(n=>'- '+n),'');
  return out.join('\n');
}
async function main(args=process.argv.slice(2)){
  verificaFonti();const o=opzioni(args),foto=carica(o.catalogo);
  for(const [f,h]of Object.entries(foto.codice))if(sha(fs.readFileSync(path.join(ROOT,f)))!==h)throw new Error('Codice diverso dalla fotografia: '+f);
  const adattatore=require(path.join(__dirname,'adattatori',o.adattatore));
  const d=dataIt();let dir=path.join(__dirname,'risultati',`${d.giorno}-${d.ora}`),i=1;while(fs.existsSync(dir))dir=path.join(__dirname,'risultati',`${d.giorno}-${d.ora}-${++i}`);
  fs.mkdirSync(dir,{recursive:true});
  const r={versione:1,data:new Date().toISOString(),adattatore:o.adattatore,codice_commit:execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT,encoding:'utf8'}).trim(),catalogo:{file:path.relative(ROOT,o.catalogo),sha256:sha(fs.readFileSync(o.catalogo)),conteggi:Object.fromEntries(Object.entries(foto.tabelle).map(([n,t])=>[n,t.conteggio]))},soglie,soglie_sha256:sha(fs.readFileSync(path.join(__dirname,'soglie.json'))),semi:o.semi,profili:[],generazioni:[],note:[...Object.values(soglie.interpretazioni).filter(x=>typeof x==='string'),'A-B: sesso/età servono ai riferimenti dei micronutrienti;target proteico da fabbisogno.js;calendario e attrezzi verificati dalla fotografia.','A-B: attrezzi attivi;nessun attrezzo opzionale significa fornelli/pentole impliciti.','Modello null indica struttura non riconosciuta e boccia il criterio modelli. I modelli sono ricostruiti, non dedotti dal solo elenco delle trasformazioni.','I profili fuori dalla selezione restano non eseguiti e non sono contati come passati o falliti.']};
  const checkpoint=(completo=false)=>{const f=path.join(dir,'checkpoint.json'),tmp=f+'.tmp';fs.writeFileSync(tmp,JSON.stringify({...r,checkpoint:{completo,aggiornato:new Date().toISOString(),previste:o.profili.length*o.semi.length}},null,2)+'\n');fs.renameSync(tmp,f);};
  checkpoint();
  for(const id of o.profili){
    const p=profili.find(x=>x.id===id);console.log(`Profilo ${id}: avvio (${o.semi.length} semi)`);
    for(const seme of o.semi){
      console.log(`  ${id}, seme ${seme}: generazione in memoria`);
      const g={profilo:id,seme};
      try{g.piano=await adattatore.genera({profilo:p,seme,fotografia:o.catalogo});g.valutazione=await valuta(g.piano,p,foto);}
      catch(e){g.errore=e.stack||e.message;g.valutazione={esito:'FALLISCE',criteri:Object.fromEntries(RIGIDI.map(k=>[k,'NON VALUTABILE'])),violazioni:[],registrati:{errore:g.errore}};}
      r.generazioni.push(g);checkpoint();console.log(`  ${id}/${seme}: ${g.valutazione.esito}, ${g.valutazione.violazioni.length} violazioni${g.errore?'; ERRORE: '+g.errore.split('\n')[0]:''}`);
    }
    const esito=esitoProfilo(r.generazioni.filter(g=>g.profilo===id),o.semi);r.profili.push({...p,esito});checkpoint();console.log(`Profilo ${id}: ${esito}`);
  }
  r.riepilogo={eseguiti:r.profili.length,non_eseguiti:profili.length-r.profili.length,passano:r.profili.filter(p=>p.esito==='PASSA').length,impossibili_dichiarati:r.profili.filter(p=>p.esito==='IMPOSSIBILE DICHIARATO').length,falliscono:r.profili.filter(p=>p.esito==='FALLISCE').length,parziali:r.profili.filter(p=>p.esito==='PARZIALE').length};
  scriviJson(path.join(dir,'risultati.json'),r);fs.writeFileSync(path.join(dir,'riassunto.md'),markdown(r),{flag:'wx'});
  checkpoint(true);
  console.log('Risultati: '+dir);console.log(r.riepilogo);
  if(r.riepilogo.falliscono)process.exitCode=1;
  return {dir,risultati:r};
}
if(require.main===module)main().catch(e=>{console.error(e.stack);process.exitCode=1;});
module.exports={main,opzioni,esitoProfilo,markdown};
