'use strict';
const fs=require('node:fs');
const path=require('node:path');
const {fork}=require('node:child_process');
const {performance}=require('node:perf_hooks');
// Ogni generazione ha modulo/cache propri, zero credenziali e rete vietata.
function genera({profilo,seme,fotografia}) {
  return new Promise((resolve,reject)=>{
    const figlio=fork(__filename,[],{env:{PATH:process.env.PATH,TZ:'Europe/Rome'},stdio:['ignore','ignore','pipe','ipc']});
    let ricevuto=false,stderr='';figlio.stderr.on('data',b=>{stderr+=b;});
    figlio.on('message',m=>{ricevuto=true;if(m.errore)reject(new Error(m.errore));else resolve(m.piano);});
    figlio.on('error',reject);figlio.on('exit',code=>{if(!ricevuto)reject(new Error(`Adattatore terminato (${code}): ${stderr}`));});
    figlio.send({profilo,seme,fotografia});
  });
}
function bloccaRete(){
  const vietato=()=>{throw new Error('Accesso di rete proibito durante la generazione del banco');};
  const net=require('node:net');net.connect=vietato;net.createConnection=vietato;net.Socket.prototype.connect=vietato;
  require('node:tls').connect=vietato;
  for(const n of ['node:http','node:https']){const m=require(n);m.request=vietato;m.get=vietato;}
  globalThis.fetch=vietato;
}
function esaurita(r,logs){
  // Soltanto gli ultimi tentativi, al superset di allentamenti, possono
  // certificare l'esaurimento; i messaggi diagnostici basati sul tempo no.
  const finali=logs.filter(s=>/\[scala\] ultimo gradino .*esaurito per tutti i profili/.test(s));
  const recuperi=(r.diagnostica||[]).filter(s=>s.startsWith('recupero pranzo flessibile:'));
  const prove=[...finali,...recuperi];
  return finali.length===3&&prove.every(s=>{
    if(s.includes('tetto passi')||s.includes('tempo massimo'))return false;
    const testo=s.includes('esaurito per tutti i profili - ')?s.split('esaurito per tutti i profili - ')[1]:s.replace(/^recupero pranzo flessibile: /,'');
    return testo.split(/\s*\|\s*|, (?=[^,]+:)/).every(parte=>parte==='nessun profilo'||/^[^:]+: impossibile per aritmetica - .+$/.test(parte)||/^[^:]+: esaurimento reale(?: \(passi: \d+\))?$/.test(parte)||/^[^:]+: quote proteiche mai soddisfatte \(esaurimento reale\)$/.test(parte));
  });
}
async function eseguiFiglio({profilo,seme,fotografia}){
  bloccaRete();const logs=[];
  for(const metodo of ['log','warn','error'])console[metodo]=(...args)=>logs.push(args.map(String).join(' '));
  const {creaClient,ID,datiProfilo}=require('../client-memoria');
  const {generaESalva}=require('../../genera');
  const {indici,ricostruisci,modello,totaleVuoto}=require('../catalogo');
  const foto=JSON.parse(fs.readFileSync(fotografia,'utf8')),client=creaClient(foto,profilo);
  const inizio=performance.now();
  // Queste opzioni sono obbligatorie. maxPassiPerProfilo NON viene passato.
  const risultato=await generaESalva(client,ID,seme,{salva:false,dettagli:true,tempoMassimoMs:Infinity});
  const tempo_ms=performance.now()-inizio;
  return traduci({risultato,profilo,seme,foto,tempo_ms,logs,letture:client.letture});
}
function traduci({risultato,profilo,seme,foto,tempo_ms,logs,letture}){
  const {datiProfilo}=require('../client-memoria');
  const {indici,ricostruisci,modello,totaleVuoto}=require('../catalogo');
  if(risultato.plan_id)throw new Error('Il modo prova ha restituito un piano salvato');
  const base={versione_formato:1,esito:risultato.errore?'impossibile':'piano',ricerca_esaurita:false,motivo:null,gradino:null,concessioni:risultato.concessioni||[],tempo_ms,seme,protein_g_min:datiProfilo(profilo).energy_targets[0].protein_g_min,giorni:[],diagnostica:{logs,risposta_originale:risultato,letture,limite_passi:'default genera.js (5000 per profilo)',tempo_massimo:'Infinity',rete:'bloccata',attrezzi:'non rappresentabili nel generatore; controllo disattivato',campi_non_letti:['sesso','eta','altezza_cm','peso_kg','forza_min_settimana','attrezzi']}};
  if(risultato.errore){
    if(risultato.errore!=='piano_impossibile')throw new Error('Errore generatore: '+risultato.errore);
    base.ricerca_esaurita=esaurita(risultato,logs);
    base.motivo={codice:risultato.vincolo_bloccante,dettaglio:risultato.dettaglio,limite_passi_raggiunto:logs.some(s=>s.includes('tetto passi raggiunto'))};
    return base;
  }
  const successo=logs.findLast(s=>s.includes('[scala]')&&s.includes('RIUSCITO'));
  const soglia=successo?.match(/soglia ([\d.]+)/)?.[1]||(successo?.includes('recupero pranzo flessibile')?String(require('../../genera').GRADINI.at(-1).soglia):null);
  if(!soglia)throw new Error('Gradino non identificabile dai messaggi del generatore');
  base.gradino={id:risultato.gradino==='5'?`5-soglia-${soglia}`:risultato.gradino,originale:risultato.gradino,soglia_salute:Number(soglia)};
  if(!Array.isArray(risultato.righe))throw new Error('Righe del piano assenti');
  const idx=indici(foto);
  for(let giorno=1;giorno<=7;giorno++){
    const pasti=[];let nSpuntino=0;
    for(const r of risultato.righe.filter(r=>r.day_of_week===giorno)){
      // Gli slot spuntino/spuntino2/spuntino3 sono occasioni distinte.
      const id=r.meal==='spuntino'?`spuntino_${++nSpuntino}`:r.meal;
      let pasto=pasti.find(m=>m.id===id);if(!pasto){pasto={id,tipo:r.meal,modello:null,piatti:[]};pasti.push(pasto);}
      pasto.piatti.push(ricostruisci(r,idx));
    }
    const totali=totaleVuoto();
    for(const p of pasti){p.modello=['pranzo','cena'].includes(p.tipo)?modello(p.piatti):p.tipo;for(const d of p.piatti)for(const k of Object.keys(totali))totali[k]+=d.totali[k];}
    base.giorni.push({giorno,pasti,totali});
  }
  return base;
}
if(require.main===module){process.once('message',async args=>{try{const piano=await eseguiFiglio(args);process.send({piano},()=>process.disconnect());}catch(e){process.send({errore:e.stack||e.message},()=>process.disconnect());}});}
module.exports={genera,traduci,esaurita,bloccaRete};
