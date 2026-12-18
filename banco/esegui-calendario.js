'use strict';

const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {ROOT, sha, carica} = require('./util');
const {fotografiaCorrente} = require('./catalogo-corrente');
const {genera} = require('./adattatori/python-due-fasi');
const {valuta, scelte} = require('./criteri-calendario');
const profili = require('./profili.json');
const variabile = 'QUADRIO_CALENDARIO_SCELTA';

function opzioni(args) {
  const valide = {profili:profili.map(p=>p.id), scelte:Object.keys(scelte), semi:['101','202','303']};
  const o = {};
  for (let i=0; i<args.length; i++) {
    const m = /^--(profili|scelte|semi|riprendi)(?:=(.*))?$/.exec(args[i]);
    if (!m || Object.hasOwn(o,m[1])) throw Error('Opzione errata o duplicata '+args[i]);
    const k = m[1], v = m[2] ?? args[++i];
    if (!v || v.startsWith('--')) throw Error('Valore mancante per '+k);
    if (k==='riprendi') o[k] = path.resolve(v);
    else {
      const lista = v.split(',');
      if (new Set(lista).size!==lista.length || lista.some(x=>!valide[k].includes(x)))
        throw Error('Selezione errata per '+k);
      o[k] = k==='semi' ? lista.map(Number) : lista;
    }
  }
  return o;
}

function salva(file, contenuto) {
  const tmp = file+'.'+process.pid+'.tmp';
  fs.writeFileSync(tmp,contenuto);
  fs.renameSync(tmp,file);
}

function tempi(corse) {
  const t = corse.map(x=>x.parete_ms/1000).sort((a,b)=>a-b), n = t.length;
  if (!n) return '— | — | —';
  return [t.reduce((a,b)=>a+b)/n,(t[Math.floor((n-1)/2)]+t[Math.floor(n/2)])/2,t[n-1]]
    .map(x=>x.toFixed(3)).join(' | ');
}

function riassunto(r) {
  const {corse,config} = r;
  const righe = ['# Calendario pasti','',r.adattatore+' · '+r.variabile+' · commit '+r.commit,
    '','Catalogo '+r.catalogo+' · SHA-256 '+r.sha256,'',
    corse.length+' / '+config.profili.length*config.scelte.length*config.semi.length+' corse. Tempi a parete in secondi.',
    '', '| Scelta | Profilo | Piani validi | Messaggi chiari | Fallimenti | Media | Mediana | Massimo |',
    '|---|---|---:|---:|---:|---:|---:|---:|'];
  function riga(s,p,c) {
    const n = ['PASSA','MESSAGGIO CHIARO','FALLISCE'].map(e=>c.filter(x=>x.esito===e).length);
    righe.push('| '+[s,p,...n,tempi(c)].join(' | ')+' |');
  }
  riga('Totale','Tutti',corse);
  for (const s of config.scelte) {
    const c = corse.filter(x=>x.scelta===s);
    riga(s,'Totale',c);
    for (const p of config.profili) riga(s,p,c.filter(x=>x.profilo===p));
  }
  righe.push('','## Corse fallite','','| Scelta | Profilo | Seme | Motivo |','|---|---|---:|---|');
  const conteggi = new Map();
  for (const c of corse) {
    if (c.esito!=='FALLISCE') continue;
    const motivi = c.violazioni.map(v=>[v.criterio,v.giorno,v.pasto,v.gruppo,v.messaggio,v.valore,v.limite]
      .filter(x=>x!=null).join(' ')).join(' · ').replace(/[|\r\n]/g,' ');
    righe.push('| '+[c.scelta,c.profilo,c.seme,motivi].join(' | ')+' |');
    for (const k of new Set(c.violazioni.map(v=>v.criterio))) conteggi.set(k,(conteggi.get(k)||0)+1);
  }
  righe.push('','## Criteri violati','','| Criterio | Corse |','|---|---:|');
  for (const [k,n] of conteggi) righe.push('| '+k+' | '+n+' |');
  if (!conteggi.size) righe.push('| Nessuno | 0 |');
  return righe.join('\n')+'\n';
}

async function esegui(args) {
  const {riprendi,...filtri} = opzioni(args);
  const fotografia = fotografiaCorrente(), foto = carica(fotografia);
  for (const [file,hash] of Object.entries(foto.codice)) {
    if (sha(fs.readFileSync(path.join(ROOT,file)))!==hash)
      throw new Error('Codice diverso dalla fotografia: '+file);
  }
  const meta = {adattatore:'python-due-fasi',variabile,catalogo:path.relative(ROOT,fotografia),
    sha256:sha(fs.readFileSync(fotografia)),
    commit:execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT,encoding:'utf8'}).trim()};
  const dir = riprendi || path.join(__dirname,'risultati','calendario-'+new Date().toISOString().replaceAll(':','-'));
  const file = path.join(dir,'checkpoint.json');
  let r;
  if (riprendi) {
    r = carica(file);
    if (Object.keys(meta).some(k=>r[k]!==meta[k]) ||
        Object.keys(filtri).some(k=>JSON.stringify(filtri[k])!==JSON.stringify(r.config[k])))
      throw Error('Checkpoint incompatibile con catalogo, commit o selezione');
  } else {
    fs.mkdirSync(dir);
    r = {...meta,config:{profili:profili.map(p=>p.id),scelte:Object.keys(scelte).filter(s=>s!=='tutti'),
      semi:[101,202,303],...filtri},corse:[]};
  }
  console.log(dir);
  function checkpoint() {
    salva(file,JSON.stringify(r,null,2)+'\n');
    salva(path.join(dir,'riassunto.md'),riassunto(r));
  }
  checkpoint();
  for (const scelta of r.config.scelte) for (const id of r.config.profili) for (const seme of r.config.semi) {
    if (r.corse.some(c=>c.scelta===scelta && c.profilo===id && c.seme===seme)) continue;
    const profilo = profili.find(p=>p.id===id);
    const c = {scelta,profilo:id,seme};
    process.env[variabile] = scelta;
    const t = performance.now();
    let piano;
    try {
      piano = await genera({profilo,seme,fotografia});
    } catch (e) {
      c.esito = 'FALLISCE';
      c.violazioni = [{criterio:'esecuzione',messaggio:e.message}];
    }
    c.parete_ms = performance.now()-t;
    if (piano) {
      c.tempo_ms = piano.tempo_ms;
      c.file = [id,scelta,seme].join('-')+'.json';
      const verifica = valuta(profilo,scelta,piano,foto,c.parete_ms);
      salva(path.join(dir,c.file),JSON.stringify({piano,verifica})+'\n');
      c.esito = verifica.esito;
      c.violazioni = verifica.violazioni;
    }
    r.corse.push(c);
    checkpoint();
    console.log(id,scelta,seme,c.esito,c.parete_ms.toFixed(0)+' ms',c.violazioni.length);
  }
  if (r.corse.some(c=>c.esito==='FALLISCE')) process.exitCode = 1;
}
if (require.main===module) esegui(process.argv.slice(2)).catch(e=>{ console.error(e); process.exitCode=1; });
module.exports = {esegui};
