'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {valutaNuovi}=require('../criteri'),soglie=require('../soglie.json');
const foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-03-2F.json')));
const ingrediente=(food_id,gruppo,grammi)=>({food_id,gruppo,grammi});
const dish=(id,slot,ruoli,ingredienti)=>({dish_id:id,nome:id,slot,ruoli_coperti:ruoli,ingredienti});
function valuta(piatti,tipo='pranzo',f=foto){return valutaNuovi({seme:101,giorni:[{giorno:1,pasti:[{id:tipo,tipo,piatti}]}]},{id:'sintetico'},f);}
const filtro=(v,c)=>v.filter(x=>x.criterio===c);
test('amido_unico: passa una portata, viola primo più pane; colazione esclusa',()=>{
 const primo=dish('primo','primo',['base_amidacea'],[ingrediente('168877','pasta_riso',80)]);
 const verdura=dish('verdura','contorno',['verdura'],[ingrediente('170393','verdura',100)]);
 const pane=dish('pane','contorno',['base_amidacea'],[ingrediente('pane_integrale_it','pane',50)]);
 assert.equal(filtro(valuta([primo,verdura]),'amido_unico').length,0);
 assert.ok(filtro(valuta([primo,pane]),'amido_unico').some(v=>v.valore===2&&v.limite===1));
 assert.equal(filtro(valuta([primo,pane],'colazione'),'amido_unico').length,0);
});
test('amido_unico: a cena contorno patate passa, riso o misto patate/riso viola',()=>{
 const patate=dish('patate','contorno',['base_amidacea'],[ingrediente('patate_it','patate',100)]);
 const riso=dish('riso','contorno',['base_amidacea'],[ingrediente('168877','pasta_riso',80)]);
 assert.equal(filtro(valuta([patate],'cena'),'amido_unico').length,0);
 assert.equal(filtro(valuta([riso],'cena'),'amido_unico').length,1);
 patate.ingredienti.push(ingrediente('168877','pasta_riso',20));
 assert.equal(filtro(valuta([patate],'cena'),'amido_unico').length,1);
});
function ricettaOlio(){const f=structuredClone(foto);f.tabelle.dish_ingredients.righe.push({dish_id:'olio-test',food_id:'170393',grams:100},{dish_id:'olio-test',food_id:'171413',grams:10});return f;}
test('olio_minimo: passa 5 g oppure tutta la dose proporzionale sotto 5; sotto minimo viola',()=>{
 const f=ricettaOlio(),d=dish('olio-test','secondo',[],[ingrediente('170393','verdura',100),ingrediente('171413','olio',5)]);
 assert.equal(filtro(valuta([d],'pranzo',f),'olio_minimo').length,0);
 d.ingredienti[1].grammi=4;
 assert.ok(filtro(valuta([d],'pranzo',f),'olio_minimo').some(v=>v.valore===4&&v.limite===5));
 d.ingredienti[0].grammi=40;
 assert.equal(filtro(valuta([d],'pranzo',f),'olio_minimo').length,0);
});
test('olio_minimo: fattori diversi dei non oli sono un errore esplicito',()=>{
 const f=ricettaOlio();f.tabelle.dish_ingredients.righe.push({dish_id:'olio-test',food_id:'168877',grams:100});
 const d=dish('olio-test','secondo',[],[ingrediente('170393','verdura',100),ingrediente('171413','olio',5),ingrediente('168877','pasta_riso',110)]);
 assert.throws(()=>valuta([d],'pranzo',f),/non olio non proporzionali/);
});
test('ingrediente_giornaliero: due portate passano, terza anche come spuntino/avanzo viola',()=>{
 const d=()=>dish('test','contorno',[],[ingrediente('170393','verdura',50)]);
 assert.equal(filtro(valuta([d(),d()]),'ingrediente_giornaliero').length,0);
 const p={seme:101,giorni:[{giorno:1,pasti:[{id:'colazione',tipo:'colazione',piatti:[d()]},{id:'pranzo',tipo:'pranzo',piatti:[d()]},{id:'spuntino',tipo:'spuntino',piatti:[{...d(),avanzo:true}]}]}]};
 const v=filtro(valutaNuovi(p,{id:'sintetico'},foto),'ingrediente_giornaliero');assert.equal(v.length,1);assert.equal(v[0].valore,3);assert.equal(v[0].food_id,'170393');
});
test('ingrediente_giornaliero: solo gruppi ed elenco esplicito esclusi, duplicato nella stessa portata conta una volta',()=>{
 const d=dish('test','contorno',[],[ingrediente('171413','olio',5),ingrediente('pane_integrale_it','pane',20),ingrediente('169230',null,2)]);
 assert.equal(filtro(valuta([d,d,d]),'ingrediente_giornaliero').length,0);
 const x=dish('altro','contorno',[],[ingrediente('acqua_it',null,10),ingrediente('acqua_it',null,20)]);
 assert.equal(filtro(valuta([x,x]),'ingrediente_giornaliero').length,0);
 assert.equal(filtro(valuta([x,x,x]),'ingrediente_giornaliero')[0].food_id,'acqua_it');
 assert.deepEqual(soglie.criteri.ingrediente_giornaliero.valore.gruppi_esclusi,['olio','pane']);
});
