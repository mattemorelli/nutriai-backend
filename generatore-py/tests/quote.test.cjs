'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const ROOT=path.resolve(__dirname,'../..');
test('3b: assetto quote dei 36 profili e gruppo formaggi di tutte le ricette coincidono con il banco',()=>{
 const codice=`import json,sys
sys.path.insert(0,'tests')
from _catalogo import carica_fotografia
from quadrio_gen.quote import assetto,gruppo
req=json.load(sys.stdin);c=carica_fotografia();out={}
for p in req['profili']:
 a,b,cats,ng=assetto(p);out[p['id']]={'limiti':{k:{'min':v[0],'max':v[1]} for k,v in a.items()},'consigliate':{k:float(v) for k,v in b.items()},'esenti':cats,'non_graditi':ng}
json.dump({'assetti':out,'gruppi':{r.riga['id']:gruppo(r,c) for r in c.ricette}},sys.stdout)`;
 const foto=JSON.parse(fs.readFileSync(path.join(ROOT,'banco/catalogo/2026-11-03-2F.json'))),profili=require('../../banco/profili.json');
 const py=JSON.parse(execFileSync(path.join(ROOT,'generatore-py/.venv/bin/python'),['-B','-c',codice],{cwd:path.join(ROOT,'generatore-py'),input:JSON.stringify({profili}),encoding:'utf8',maxBuffer:20*1024*1024}));
 const {assettoQuote,gruppoQuota}=require('../../banco/criteri'),{indici,ricostruisci}=require('../../banco/catalogo'),idx=indici(foto);
 for(const p of profili)assert.deepEqual(py.assetti[p.id],assettoQuote(p),p.id);
 let n=0;for(const [dish_id,gr] of Object.entries(py.gruppi)){
  const d=idx.piatti.get(dish_id),peso=idx.ingredienti.get(dish_id).reduce((s,i)=>s+i.grams,0),r=ricostruisci({dish_id,slot:d.meal_slot,portion_g:peso},idx);
  assert.equal(gr,gruppoQuota(r,idx),d.name);n++;
 }
 assert.equal(n,2113);
});
