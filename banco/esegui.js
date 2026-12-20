'use strict';
const fs=require('node:fs');
const path=require('node:path');
const os=require('node:os');
const {performance}=require('node:perf_hooks');
const {execFileSync}=require('node:child_process');
const {ROOT,dataIt,sha,scriviJson,carica}=require('./util');
const {fotografiaCorrente}=require('./catalogo-corrente');
const soglie=require('./soglie.json');
let profili=require('./profili.json');
const {valuta,RIGIDI,verificaFonti}=require('./criteri');
const {registraSistema,leggiFasi,INTERVALLO_MS}=require('./telemetria');
function opzioni(args){
  profili=require('./profili.json');
  const farg=args.find(x=>x==='--file-profili'||x.startsWith('--file-profili='));
  if(farg){const i=args.indexOf(farg),name=farg.includes('=')?farg.slice(farg.indexOf('=')+1):args[i+1];if(!name)throw new Error('File profili mancante');const rows=JSON.parse(fs.readFileSync(path.resolve(name),'utf8'));if(!Array.isArray(rows)||!rows.length||new Set(rows.map(p=>p.id)).size!==rows.length)throw new Error('File profili non valido');profili=rows;}

  const o={adattatore:'vecchio',profili:profili.map(p=>p.id),semi:soglie.semi,catalogo:null,telemetria:true,opzioni:{}};
  const visti=new Set();
  for(let i=0;i<args.length;i++){
    const [k,inline]=args[i].split('=');
    if(!['--adattatore','--profili','--semi','--catalogo','--file-profili','--senza-telemetria','--riuso-ingredienti','--sostenibili','--cartella-risultati'].includes(k)||visti.has(k))throw new Error('Opzione sconosciuta o duplicata: '+k);
    visti.add(k);
    if(k==='--senza-telemetria'){
      if(inline!==undefined)throw new Error('--senza-telemetria non accetta un valore');
      o.telemetria=false;
      continue;
    }
    const v=inline??args[++i];if(!v||v.startsWith('--'))throw new Error('Valore mancante: '+k);
    if(k==='--riuso-ingredienti'||k==='--sostenibili'){
      if(!['true','false'].includes(v))throw new Error('Atteso true oppure false per '+k);
      o.opzioni[k.slice(2).replace('-', '_')]=v==='true';
    }
    if(k==='--cartella-risultati')o.cartella_risultati=path.resolve(v);
    if(k==='--adattatore'){if(!/^[a-z][a-z0-9_-]*$/.test(v))throw new Error('Nome adattatore non valido');o.adattatore=v;}
    if(k==='--profili'){o.profili=v.split(',');if(o.profili.some(id=>!profili.some(p=>p.id===id))||new Set(o.profili).size!==o.profili.length)throw new Error('Profili sconosciuti o duplicati');}
    if(k==='--semi'){if(!/^\d+(,\d+)*$/.test(v))throw new Error('Semi non validi');o.semi=v.split(',').map(Number);if(o.semi.some(s=>s>0xffffffff)||new Set(o.semi).size!==o.semi.length)throw new Error('Semi fuori intervallo o duplicati');}
    if(k==='--catalogo')o.catalogo=path.resolve(v);if(k==='--file-profili')o.file_profili=path.resolve(v);
  }
  if(Object.keys(o.opzioni).length&&o.adattatore!=='python-due-fasi')throw new Error('Le opzioni richiedono l’adattatore python-due-fasi.');
  if(!o.catalogo)o.catalogo=fotografiaCorrente();
  return o;
}
function esitoProfilo(generazioni,semi){
  if(generazioni.some(g=>g.valutazione.esito==='FALLISCE'))return 'FALLISCE';
  if(generazioni.some(g=>g.valutazione.esito==='IMPOSSIBILE DICHIARATO'))return 'IMPOSSIBILE DICHIARATO';
  return soglie.semi.every(s=>semi.includes(s))?'PASSA':'PARZIALE';
}
function mediaTempi(generazioni, chiave){
  const misurati=generazioni.map(g=>g.tempi?.[chiave]).filter(Number.isFinite);
  return misurati.length ? misurati.reduce((a,b)=>a+b,0)/misurati.length : null;
}
const ms=x=>Number.isFinite(x)?x.toFixed(1):'—';

function markdown(r){
  const {riepilogo:s}=r;
  const dataLocale=new Intl.DateTimeFormat('it-IT',{timeZone:'Europe/Rome',dateStyle:'short',timeStyle:'short'}).format(new Date(r.data));
  const out=[`# Banco di prova — ${dataLocale} (Europe/Rome)`,``,`${s.passano} profili su ${s.eseguiti+s.non_eseguiti} passano, ${s.impossibili_dichiarati} impossibili dichiarati, ${s.falliscono} falliscono.`,`${s.eseguiti} profili eseguiti; ${s.non_eseguiti} non eseguiti; ${s.parziali} con soli semi parziali.`,`${r.generazioni.length} generazioni. Adattatore: ${r.adattatore}. Catalogo SHA-256: ${r.catalogo.sha256}.`,``, `PASSA richiede tutti i semi 101, 202, 303. Un profilo è impossibile dichiarato se almeno un seme esaurisce davvero la ricerca e nessun seme fallisce.`, ``, `| Profilo | Esito | Avvio medio (ms) | Ricerca e chiusura medie (ms) | ${RIGIDI.join(' | ')} |`,`|---|---|---:|---:|${RIGIDI.map(()=> '---').join('|')}|`];
  for(const p of r.profili){const gs=r.generazioni.filter(g=>g.profilo===p.id);out.push(`| ${p.id} | ${p.esito} | ${ms(p.tempi?.avvio_ms)} | ${ms(p.tempi?.ricerca_ms)} | ${RIGIDI.map(k=>gs.some(g=>g.valutazione.criteri[k]==='FALLISCE')?'✗':gs.some(g=>g.errore)?'ERRORE':gs.some(g=>g.valutazione.criteri[k]==='NON VALUTABILE')?'N/V':'✓').join(' | ')} |`);}
  out.push('', '## Esiti per seme','','| Profilo | Seme | Esito | Gradino | ms piano | ms a parete | Avvio (ms) | Ricerca e chiusura (ms) | Stato tempi | Violazioni |','|---|---|---|---|---:|---:|---:|---:|---|---:|');
  for(const g of r.generazioni)out.push(`| ${g.profilo} | ${g.seme} | ${g.valutazione.esito} | ${g.piano?.gradino?.id??'—'} | ${ms(g.piano?.tempo_ms)} | ${ms(g.tempi?.parete_ms)} | ${ms(g.tempi?.avvio_ms)} | ${ms(g.tempi?.ricerca_ms)} | ${g.tempi?.esito_fasi??'—'} | ${g.valutazione.violazioni.length} |`);
  out.push('','## Violazioni','','| Profilo | Seme | Giorno | Pasto | Criterio | Valore | Limite | Dettaglio |','|---|---|---|---|---|---|---|---|');
  const cell=v=>(typeof v==='number'?String(Math.round(v*10000)/10000):typeof v==='object'?JSON.stringify(v):String(v??'—')).replaceAll('|','/').replaceAll('\n',' ');
  for(const g of r.generazioni){
    if(g.errore)out.push(`| ${g.profilo} | ${g.seme} | — | — | errore esecuzione | ${cell(g.errore)} | — | Piano non valutabile |`);
    if(g.piano?.esito==='impossibile')out.push(`| ${g.profilo} | ${g.seme} | — | — | ricerca | ${cell(g.piano.motivo)} | esaurimento reale | ricerca_esaurita=${g.piano.ricerca_esaurita} |`);
    for(const v of g.valutazione.violazioni)out.push(`| ${v.profilo} | ${v.seme} | ${cell(v.giorno)} | ${cell(v.pasto)} | ${v.criterio} | ${cell(v.valore)} | ${cell(v.limite)} | ${cell(v.messaggio+'; '+(v.alimento||v.piatto||v.gruppo||''))} |`);
  }
  out.push('','## Misure senza bocciatura','');
  for(const g of r.generazioni){const a=g.valutazione.registrati;
    const target=a.proteine_obiettivo?.[0]?.obiettivo;
    out.push(`- ${g.profilo}/${g.seme}: ingredienti non classificati ${a.ingredienti_non_classificati?.length??'N/V'}, non graditi ${a.non_graditi?.length??'N/V'}, generici ${a.generici?.length??'N/V'}, giorni sotto fibra ${a.fibra?.filter(x=>x.valore<x.minimo).length??'N/V'}${target==null?'':`, target proteico ${target} g/giorno`}. ${r.soglie.versione>=4?'Attrezzi verificati dalla fotografia.':'Attrezzi dichiarati, controllo disattivato.'}`);
  }
  out.push('','Il JSON conserva tutti i grammi senza arrotondamento, nutrienti, valori/limiti, ingredienti non classificati, generici, concessioni e log. Le cifre delle tabelle sono solo arrotondate per lettura.','','## Convenzioni e limiti','',...r.note.map(n=>'- '+n),'');
  return out.join('\n');
}
async function main(args=process.argv.slice(2)){
  verificaFonti();const o=opzioni(args),foto=carica(o.catalogo);
  for(const [f,h]of Object.entries(foto.codice))if(sha(fs.readFileSync(path.join(ROOT,f)))!==h)throw new Error('Codice diverso dalla fotografia: '+f);
  const adattatore=require(path.join(__dirname,'adattatori',o.adattatore));
  const d=dataIt();let dir=o.cartella_risultati??path.join(__dirname,'risultati',`${d.giorno}-${d.ora}`),i=1;
  if(o.cartella_risultati&&fs.existsSync(dir))throw new Error('Cartella risultati già esistente: '+dir);
  while(fs.existsSync(dir))dir=path.join(__dirname,'risultati',`${d.giorno}-${d.ora}-${++i}`);
  fs.mkdirSync(dir,{recursive:true});
  const r={versione:1,data:new Date().toISOString(),adattatore:o.adattatore,codice_commit:execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT,encoding:'utf8'}).trim(),catalogo:{file:path.relative(ROOT,o.catalogo),sha256:sha(fs.readFileSync(o.catalogo)),conteggi:Object.fromEntries(Object.entries(foto.tabelle).map(([n,t])=>[n,t.conteggio]))},soglie,soglie_sha256:sha(fs.readFileSync(path.join(__dirname,'soglie.json'))),semi:o.semi,profili:[],generazioni:[],note:[...Object.values(soglie.interpretazioni).filter(x=>typeof x==='string'),'A-B: sesso/età servono ai riferimenti dei micronutrienti;target proteico da fabbisogno.js;calendario e attrezzi verificati dalla fotografia.','A-B: attrezzi attivi;nessun attrezzo opzionale significa fornelli/pentole impliciti.','Modello null indica struttura non riconosciuta e boccia il criterio modelli. I modelli sono ricostruiti, non dedotti dal solo elenco delle trasformazioni.','I profili fuori dalla selezione restano non eseguiti e non sono contati come passati o falliti.']};
  if(Object.keys(o.opzioni).length)r.opzioni=o.opzioni;
  const checkpoint=(completo=false)=>{const f=path.join(dir,'checkpoint.json'),tmp=f+'.tmp';fs.writeFileSync(tmp,JSON.stringify({...r,checkpoint:{completo,aggiornato:new Date().toISOString(),previste:o.profili.length*o.semi.length}},null,2)+'\n');fs.renameSync(tmp,f);};
  r.telemetria={attiva:o.telemetria};
  if(o.telemetria){
    Object.assign(r.telemetria,{file:'stato-sistema.csv',intervallo_ms:INTERVALLO_MS});
    r.note.push('Avvio: dal marcatore di avvio del generatore Python al primo solve CP-SAT di un gradino. Ricerca e chiusura: dal primo solve alla risposta. Senza solve, l’intera durata tracciata è avvio. Il tempo a parete misura la chiamata all’adattatore. Le fasi sono disponibili per python-due-fasi.');
  }
  let contesto=null;
  const cartellaTracce=o.telemetria&&adattatore.supportaTracciaTempi
    ?fs.mkdtempSync(path.join(os.tmpdir(),'quadrio-banco-'))
    :null;
  const sistema=o.telemetria?registraSistema(path.join(dir,r.telemetria.file),()=>contesto):null;
  try{
    checkpoint();
    for(const id of o.profili){
      const p=profili.find(x=>x.id===id);console.log(`Profilo ${id}: avvio (${o.semi.length} semi)`);
      for(const seme of o.semi){
        console.log(`  ${id}, seme ${seme}: generazione in memoria`);
        const g={profilo:id,seme};
        contesto=g;
        const tracciaTempi=cartellaTracce?path.join(cartellaTracce,r.generazioni.length+'.jsonl'):undefined;
        const partenza=performance.now();
        try{
          try{g.piano=await adattatore.genera({profilo:p,seme,fotografia:o.catalogo,tracciaTempi,opzioni:o.opzioni});}
          finally{g.tempi={parete_ms:performance.now()-partenza};}
          g.valutazione=await valuta(g.piano,p,foto,{percorso_fotografia:o.catalogo,fotografia_sha256:r.catalogo.sha256});
        }
        catch(e){g.errore=e.stack||e.message;g.valutazione={esito:'FALLISCE',criteri:Object.fromEntries(RIGIDI.map(k=>[k,'NON VALUTABILE'])),violazioni:[],registrati:{errore:g.errore}};}
        if(tracciaTempi){
          Object.assign(g.tempi,leggiFasi(tracciaTempi));
          fs.rmSync(tracciaTempi,{force:true});
        }else{
          g.tempi.esito_fasi=o.telemetria?'adattatore senza traccia':'telemetria disattivata';
        }
        r.generazioni.push(g);checkpoint();console.log(`  ${id}/${seme}: ${g.valutazione.esito}, ${g.valutazione.violazioni.length} violazioni${g.errore?'; ERRORE: '+g.errore.split('\n')[0]:''}`);
      }
      const generazioni=r.generazioni.filter(g=>g.profilo===id);
      const esito=esitoProfilo(generazioni,o.semi);
      const tempi={avvio_ms:mediaTempi(generazioni,'avvio_ms'),ricerca_ms:mediaTempi(generazioni,'ricerca_ms')};
      r.profili.push({...p,esito,tempi});checkpoint();console.log(`Profilo ${id}: ${esito}`);
    }
  }finally{
    contesto=null;
    try{
      if(sistema){
        const errori=await sistema.chiudi();
        r.telemetria.campioni_senza_conteggio_processi=errori;
        if(errori)console.warn(`Conteggio dei processi non disponibile in ${errori} campioni. Vedi ${r.telemetria.file}.`);
      }
    }finally{
      if(cartellaTracce)fs.rmSync(cartellaTracce,{recursive:true,force:true});
    }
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
