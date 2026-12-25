'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),path=require('node:path');
const ROOT=path.resolve(__dirname,'../..'),fotografia=path.join(ROOT,'banco/catalogo/2026-11-03-2F.json');
test('adattatore: processo senza credenziali, formato v1 accettato e nutrienti verificati',async()=>{
 const cp=require('node:child_process'),originale=cp.spawn;let ambiente,risposta="";
 cp.spawn=(file,args,opzioni)=>{ambiente=opzioni.env;const figlio=originale(file,args,opzioni);figlio.stdout.on("data",b=>risposta+=b);return figlio;};
 const {genera}=require('../../banco/adattatori/python');cp.spawn=originale;
 // Era P20 (senza glutine): con le regole dei pasti del 24/12 la fotografia di novembre, senza i piatti nuovi, non gli basta.
 // P20 col catalogo attuale lo provano i banchi. Qui conta il formato, quindi basta P01.
 const profilo=require('../../banco/profili.json').find(p=>p.id==='P01');
 const {validaFormato,valuta}=require('../../banco/criteri');
 const foto=JSON.parse(require('node:fs').readFileSync(fotografia));
 const p=await genera({profilo,seme:101,fotografia});
 assert.deepEqual(Object.keys(ambiente).sort(),['PATH','TZ']);
 assert.deepEqual(p,JSON.parse(risposta));assert.equal(p.esito,'piano');assert.doesNotThrow(()=>validaFormato(p));
 const r=await valuta(p,profilo,foto);for(const k of ['calorie','scelte_utente','solo_italia','porzioni','olio','pane','sale','saturi','tempo','proteine_minime','spuntini','modelli','ripetizioni','quote','amido_unico','olio_minimo','ingrediente_giornaliero','varieta_settimanale','varieta_giornaliera'])assert.equal(r.criteri[k],'PASSA',k);
 assert.ok(p.giorni.flatMap(g=>g.pasti).flatMap(m=>m.piatti).flatMap(d=>d.ingredienti).some(i=>i.gruppo!==null));
});
