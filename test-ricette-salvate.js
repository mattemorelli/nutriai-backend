const {test}=require('node:test'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {chiaveRicetta,caricaRicetteSalvate,calcolaIngredienti,ingredientiPorzionati,valoriIngredientiRiga,improntaQuantita}=require('./ricette-salvate');
const {creaCaricatorePiattiPiano,piattoDellaRiga,conPiatto}=require('./piatti-piano');
const {arricchisciPiattiDaCache}=require('./genera');
const {riepilogoIngredienti}=require('./ingredienti-piano');
const {preservaQuantitaGiornaliere}=require('./quantita-modifiche');
const {listaSpesa,ingredientiPiatto}=require('./spesa');
const t=require('./test/fixtures/amido-canonico.json').tabelle;
const d=t.dishes.find(d=>t.dish_ingredients.some(i=>i.dish_id===d.id));
function copia(fattore=1){return{id:crypto.randomUUID(),dish_id:d.id,ricetta:{piatto:{...d,name:'Nome originale'},ingredienti:t.dish_ingredients.filter(i=>i.dish_id===d.id).map(i=>({...i,grams:Number(i.grams)*fattore,foods:structuredClone(t.foods.find(f=>f.id===i.food_id)||i.foods)})),passi:[{ordine:1,testo_it:'Passaggio originale'}],info:{prep_anticipo_it:'Anticipo originale'},categorie:t.categorie_alimenti.filter(c=>t.dish_ingredients.some(i=>i.dish_id===d.id&&i.food_id===c.food_id)),tag:[]}};}
const riga=(snapshot,id='r',porzione=100)=>({id,plan_id:'p',dish_id:d.id,recipe_snapshot_id:snapshot?.id??null,portion_g:porzione,day_of_week:1,meal:'cena',slot:d.meal_slot,stato:'previsto',bloccato:true});
function client(tabelle){const letture=[],catalogo_id=crypto.randomUUID();return{letture,rpc:async()=>({data:{catalogo_id,catalogo_versione:'1'},error:null}),from(tab){letture.push(tab);assert.ok(Object.hasOwn(tabelle,tab),'Lettura inattesa '+tab);const filtri=[];let da=0,a=Infinity;const ris=one=>({data:one?tabelle[tab].find(r=>filtri.every(f=>f(r)))||null:tabelle[tab].filter(r=>filtri.every(f=>f(r))).slice(da,a),error:null});const q={select:()=>q,contains:(k,vs)=>{filtri.push(r=>vs.every(v=>(r[k]||[]).includes(v)));return q;},eq:(k,v)=>{filtri.push(r=>r[k]===v);return q;},in:(k,vs)=>{filtri.push(r=>vs.includes(r[k]));return q;},order:()=>q,limit:n=>{a=n;return q;},range:(x,y)=>{da=x;a=y+1;return q;},single:async()=>ris(true),maybeSingle:async()=>ris(true),then:(ok,no)=>Promise.resolve(ris(false)).then(ok,no)};return q;}};}
const caricatore=creaCaricatorePiattiPiano({arricchisciPiattiDaCache,caricaPiattiPerId:async()=>assert.fail('Catalogo attuale letto al posto della copia')});
test('due revisioni dello stesso piatto hanno chiavi distinte',()=>{const a=copia(),b=copia();assert.notEqual(chiaveRicetta(riga(a)),chiaveRicetta(riga(b)));assert.equal(chiaveRicetta(riga(null)),d.id);});
function conGrammi(r,ingredienti){return{...r,ingredient_grams:Object.fromEntries(ingredientiPorzionati(r,ingredienti).map(i=>[i.food_id,i.grams]))};}
test('spesa: piano vecchio e grammi espliciti coincidenti danno la stessa lista completa',async()=>{
 const a=copia(),r={...riga(a),bloccato:true},esplicita=conGrammi(r,a.ricetta.ingredienti);
 const prima=await listaSpesa(spesaClient([a],[r]),'u','p');
 const dopo=await listaSpesa(spesaClient([a],[esplicita]),'u','p');assert.deepEqual(dopo,prima);
});
test('spesa legacy senza snapshot: stessa lista con o senza grammi per ingrediente',async()=>{
 const a=copia(),r={...riga(null),bloccato:true};
 const dati={plan_items:[r],plans:[{id:'p',user_id:'u',week_start:'2026-10-26'}],users:[{id:'u',household_size:2}],pantry_items:[],scorte_settimana:[],impatto_categorie:[],dishes:[d],dish_ingredients:a.ricetta.ingredienti};
 const prima=await listaSpesa(client(dati),'u','p');
 const dopo=await listaSpesa(client({...dati,plan_items:[conGrammi(r,a.ricetta.ingredienti)]}),'u','p');assert.deepEqual(dopo,prima);
});
test('spesa e Cook: composizione diversa a peso uguale senza seconda scalatura',async()=>{
 const a=copia(),r=conGrammi(riga(a),a.ricetta.ingredienti),ids=Object.keys(r.ingredient_grams);
 const q=r.ingredient_grams,delta=Math.min(q[ids[1]]/2,5);q[ids[0]]+=delta;q[ids[1]]-=delta;
 const lista=await listaSpesa(spesaClient([a],[r]),'u','p');const voci=lista.reparti.flatMap(r=>r.voci);
 for(const i of a.ricetta.ingredienti)assert.equal(voci.find(v=>v.food_id===i.food_id).grammi,Math.round(q[i.food_id]*2));
 const ingredienti=await ingredientiPiatto(client({recipe_snapshots:[a]}),d.id,100,r);
 for(const i of ingredienti)assert.equal(i.grammi,Math.round(q[i.food_id]));
});
test('spesa esplicita: avanzi, filtro giorno, famiglia e saltati conservano i pesi',async()=>{
 const a=copia(),r1=conGrammi(riga(a,'a',100),a.ricetta.ingredienti),r2=conGrammi({...riga(a,'b',200),avanzi:true,day_of_week:2},a.ricetta.ingredienti);
 const quantita=s=>s.reparti.flatMap(r=>r.voci).reduce((s,v)=>s+v.grammi,0);
 const tutte=await listaSpesa(spesaClient([a],[r1,r2]),'u','p'),giorno=await listaSpesa(spesaClient([a],[r1,r2]),'u','p',2);
 assert.ok(Math.abs(quantita(tutte)-600)<=2);assert.ok(Math.abs(quantita(giorno)-400)<=2);
 const saltata=await listaSpesa(spesaClient([a],[r1,{...r2,stato:'saltato'}]),'u','p');assert.ok(Math.abs(quantita(saltata)-200)<=2);
});
test('grammi corrotti: spesa, ingredienti e API piano falliscono invece di inventare pesi',async()=>{
 const a=copia(),r={...riga(a),ingredient_grams:{}};
 await assert.rejects(listaSpesa(spesaClient([a],[r]),'u','p'),/non verificabili/);
 await assert.rejects(ingredientiPiatto(client({recipe_snapshots:[a]}),d.id,100,r),/non verificabili/);
 const res=await leggiPiano([a],[r]);assert.equal(res.codice,500);assert.match(res.corpo.errore,/non verificabili/);
});
test('API piano: nutrienti complementari e riepilogo dalla composizione effettiva',async()=>{
 const a=copia(),r=conGrammi(riga(a),a.ricetta.ingredienti),ids=Object.keys(r.ingredient_grams),delta=r.ingredient_grams[ids[1]]/2;
 r.ingredient_grams[ids[0]]+=delta;r.ingredient_grams[ids[1]]-=delta;
 const res=await leggiPiano([a],[r]),p=res.corpo.dati[0].pasti[0];assert.equal(res.codice,200);
 const v=calcolaIngredienti(ingredientiPorzionati(r,a.ricetta.ingredienti));
 assert.equal(p.carboidrati_g,Number(v.carb.toFixed(1)));assert.equal(p.grassi_g,Number(v.fat.toFixed(1)));
 assert.equal(p.origine_quantita,'ingredient_grams');assert.equal(p.versione_quantita,improntaQuantita(r));
 for(const i of res.corpo.riepilogo_ingredienti[0].ingredienti)assert.equal(i.grammi,Math.round(r.ingredient_grams[i.food_id]*10)/10);
});
test('API piano: due composizioni stessa ricetta non condividono i nutrienti in cache',async()=>{
 const a=copia(),ra=conGrammi(riga(a,'a'),a.ricetta.ingredienti),rb=structuredClone({...ra,id:'b'}),ids=Object.keys(rb.ingredient_grams),delta=rb.ingredient_grams[ids[1]]/2;
 rb.ingredient_grams[ids[0]]+=delta;rb.ingredient_grams[ids[1]]-=delta;
 const res=await leggiPiano([a],[ra,rb]);assert.equal(res.codice,200);const [pa,pb]=res.corpo.dati[0].pasti;
 assert.notEqual(pa.versione_quantita,pb.versione_quantita);
 for(const [r,p]of [[ra,pa],[rb,pb]]){const v=calcolaIngredienti(ingredientiPorzionati(r,a.ricetta.ingredienti));assert.equal(p.grassi_g,Number(v.fat.toFixed(1)));}
});
test('spesa: dati di un altro proprietario non vengono letti',async()=>{
 const a=copia(),c=spesaClient([a],[conGrammi(riga(a),a.ricetta.ingredienti)]);
 await assert.rejects(listaSpesa(c,'altro','p'),/Non autorizzato/);assert.deepEqual(c.letture,['plans']);
});
test('lettura stabile: ingredienti, istruzioni e preparazione dalla copia originale',async()=>{const a=copia(),r=riga(a),c=client({recipe_snapshots:[a]});const m=await caricaRicetteSalvate(c,[r]);assert.deepEqual(m.get(chiaveRicetta(r)),a.ricetta);assert.deepEqual(c.letture,['recipe_snapshots']);});
test('copie assenti: nessuna query aggiuntiva per un piano precedente',async()=>{const c=client({});assert.equal((await caricaRicetteSalvate(c,[riga(null)])).size,0);assert.deepEqual(c.letture,[]);});
test('copia mancante non ricade sul catalogo attuale',async()=>{const a=copia();await assert.rejects(caricaRicetteSalvate(client({recipe_snapshots:[]}),[riga(a)]),/non verificabile/);});
for(const [nome,corrompi]of [['piatto diverso',s=>{s.dish_id=t.dishes.find(x=>x.id!==d.id).id;}],['ingredienti vuoti',s=>{s.ricetta.ingredienti=[];}],['grammi non numerici',s=>{s.ricetta.ingredienti[0].grams='dato assente';}],['alimento assente',s=>{s.ricetta.ingredienti[0].foods=null;}],['istruzioni assenti',s=>{delete s.ricetta.passi;}]])test('copia corrotta: '+nome,async()=>{const a=copia(),r=riga(a);corrompi(a);await assert.rejects(caricaRicetteSalvate(client({recipe_snapshots:[a]}),[r]),/non verificabile/);});
test('errore del database non diventa una copia assente',async()=>{const c={from:()=>({select(){return this;},in(){return this;},order(){return this;},range:async()=>({error:{message:'rete interrotta'}})})};await assert.rejects(caricaRicetteSalvate(c,[riga(copia())]),/rete interrotta/);});
test('oltre mille copie: lettura completa a blocchi con un ordinamento unico',async()=>{const copie=Array.from({length:1103},()=>copia()),righe=copie.map((s,i)=>riga(s,String(i)));const c=client({recipe_snapshots:copie});assert.equal((await caricaRicetteSalvate(c,righe)).size,1103);assert.equal(c.letture.length,12);});
test('calcoli storici: stessa funzione di arricchimento del generatore',async()=>{const a=copia(),r=riga(a),m=await caricatore(client({recipe_snapshots:[a]}),[r]),p=piattoDellaRiga(m,r),v=calcolaIngredienti(a.ricetta.ingredienti);for(const k of ['kcal','protein','fat','satFat','fibre','salt','grams'])assert.ok(Math.abs(p[k]-v[k])<1e-8,k);assert.equal(p.name,'Nome originale');});
test('due revisioni convivono senza sovrascrivere i nutrienti della prima',async()=>{const a=copia(),b=copia();b.ricetta.ingredienti[0].foods.fat_100g=90;const ra=riga(a,'a'),rb=riga(b,'b');const m=await caricatore(client({recipe_snapshots:[a,b]}),[ra,rb]);assert.notEqual(piattoDellaRiga(m,ra).fat,piattoDellaRiga(m,rb).fat);assert.equal(m.size,2);});
test('sostituzione esplicita cancella il vecchio riferimento; modifica del giorno lo conserva',()=>{const a=copia(),r=riga(a);assert.equal(conPiatto(r,d.id).recipe_snapshot_id,null);assert.equal(({...r,day_of_week:2}).recipe_snapshot_id,a.id);assert.equal(r.recipe_snapshot_id,a.id);});
test('riepilogo ingredienti somma correttamente due revisioni dello stesso piatto',async()=>{const a=copia(),b=copia(),ra=riga(a,'a',100),rb=riga(b,'b',200);b.ricetta.ingredienti[0].grams*=4;const m=await caricatore(client({recipe_snapshots:[a,b]}),[ra,rb]);const riepilogo=riepilogoIngredienti([ra,rb],m,2000)[0];assert.equal(riepilogo.completo,true);assert.ok(Math.abs(riepilogo.ingredienti.reduce((s,i)=>s+i.grammi,0)-300)<1);});
test('bilanciamento giornaliero legge la revisione della portata',async()=>{const a=copia(),b=copia(),ra=riga(a,'a'),rb=riga(b,'a');for(const i of b.ricetta.ingredienti)i.foods.fat_100g=95;const m=await caricatore(client({recipe_snapshots:[a,b]}),[ra,rb]);assert.equal(preservaQuantitaGiornaliere([ra],[rb],m,{kcal:2000},[1]),false);});
function spesaClient(copie,righe){return client({recipe_snapshots:copie,plan_items:righe,plans:[{id:'p',user_id:'u',week_start:'2026-10-26'}],users:[{id:'u',household_size:2}],pantry_items:[],scorte_settimana:[],impatto_categorie:[]});}
test('spesa di un piano salvato usa soltanto la copia e scala per la famiglia',async()=>{const a=copia(),r=riga(a),c=spesaClient([a],[r]);const s=await listaSpesa(c,'u','p');assert.ok(Math.abs(s.reparti.flatMap(r=>r.voci).reduce((s,i)=>s+i.grammi,0)-200)<=2);assert.ok(!c.letture.includes('dish_ingredients')&&!c.letture.includes('dishes'));});
test('spesa: due revisioni dello stesso piatto e filtro del giorno gratuito',async()=>{const a=copia(),b=copia(),ra=riga(a,'a',100),rb={...riga(b,'b',200),day_of_week:2};b.ricetta.ingredienti[0].grams*=4;const c=spesaClient([a,b],[ra,rb]);const s=await listaSpesa(c,'u','p',2);assert.ok(Math.abs(s.reparti.flatMap(r=>r.voci).reduce((s,i)=>s+i.grammi,0)-400)<=2);});
test('spesa: una copia mancante interrompe il calcolo',async()=>{const a=copia();await assert.rejects(listaSpesa(spesaClient([],[riga(a)]),'u','p'),/non verificabile/);});
test('ingredienti del piatto non cambiano quando il catalogo e corretto',async()=>{const a=copia(),r=riga(a),c=client({recipe_snapshots:[a]});const i=await ingredientiPiatto(c,d.id,200,r);assert.ok(Math.abs(i.reduce((s,i)=>s+i.grammi,0)-200)<=2);assert.deepEqual(c.letture,['recipe_snapshots']);});
test('avanzi: la preparazione originale deve appartenere alla stessa revisione',()=>{const {origineAvanzo}=require('./modifiche-piano');const a=copia(),b=copia();const originale={...riga(a,'a'),day_of_week:1},diversa={...riga(b,'b'),day_of_week:2},avanzo={...riga(a,'c'),day_of_week:3,avanzi:true};assert.equal(origineAvanzo([originale,diversa,avanzo],avanzo).id,'a');assert.equal(origineAvanzo([diversa,avanzo],avanzo),null);});

for(const [nome,scelta,dieta,aspettato]of [
 ['allergia aggiunta dopo il salvataggio',{kind:'allergia',severity:'obbligatorio',categoria:'glutine',subject:'glutine'},'vegetariano','ammesso'],
 ['preferenza aggiunta dopo il salvataggio',{kind:'non_gradito',severity:'preferibile',categoria:'glutine',subject:'glutine'},'vegetariano','gradito'],
 ['dieta cambiata dopo il salvataggio',null,'vegano','ammesso'],
])test('categorie storiche: '+nome,async()=>{
 const {caricaVincoli}=require('./genera');
 const dati=structuredClone(t);dati.user_constraints=scelta?[{...scelta,user_id:'u'}]:[];
 const vincoli=await caricaVincoli(client(dati),'u',dieta);
 const tofu=t.categorie_alimenti.find(c=>c.categoria==='soia').food_id;
 const p={ingredienti:[{food_id:tofu}]};
 assert.equal(vincoli[aspettato](p),true);
 assert.equal(vincoli[aspettato]({...p,categorieSalvate:new Set([dieta==='vegano'?'carne_bianca':'glutine'])}),false);
});
async function leggiPiano(copie,righe,opzioni={}){
 const vm=require('node:vm'),fs=require('node:fs'),testo=fs.readFileSync(require.resolve('./server'),'utf8');
 const start=testo.indexOf("app.get('/piano/:planId'"),fine=testo.indexOf('// ---------- PREFERENZE CUCINA',start);assert.ok(start>0&&fine>start);
 const piano={id:'p',user_id:'u',week_start:'2026-10-26',giorno_gratis:1,energy_target_id:'target',catalogo_origine:{id:crypto.randomUUID(),versione:'2'},...opzioni.piano};
 const supabase=client({recipe_snapshots:copie,plan_items:righe,plans:[piano],energy_targets:[{id:'target',user_id:'u',kcal:2000,protein_g_min:85}]});
 let handler;vm.runInNewContext(testo.slice(start,fine),{app:{get:(url,auth,fn)=>{handler=fn;}},richiedeAuth:()=>{},supabase,generatoreLocale:null,isPro:async()=>opzioni.pro!==false,chiaveRicetta,caricaRicetteSalvate,calcolaIngredienti,valoriIngredientiRiga,improntaQuantita,calcolaPiatto:opzioni.calcolaPiatto||(()=>assert.fail('Catalogo attuale letto per una portata salvata')),riepilogoIngredienti,riepilogoNutrizionale:require('./modifiche-piano').riepilogoNutrizionale,rispondiServePro:res=>res.status(403).json({errore:'serve_pro'})});
 const res={codice:200,status(c){this.codice=c;return this;},json(c){this.corpo=c;return this;}};
 await handler({params:{planId:'p'},utente:{id:opzioni.userId||'u'}},res);return{...res,letture:supabase.letture};
}
test('piano: nome, Cook e nutrienti complementari restano quelli della copia salvata',async()=>{
 const a=copia(),r={...riga(a),kcal:300,protein_g:25,sat_fat_g:1,fibre_g:4,salt_g:.3,dishes:{name:'Titolo attuale',steps:['Passaggio attuale']}};
 const res=await leggiPiano([a],[r]);assert.equal(res.codice,200);const p=res.corpo.dati[0].pasti[0],valori=calcolaIngredienti(a.ricetta.ingredienti);
 assert.equal(p.piatto,'Nome originale');assert.equal(p.kcal,300);assert.equal(p.proteine_g,25);assert.equal(p.carboidrati_g,Number((valori.carb*100/valori.grams).toFixed(1)));assert.equal(p.origine_ricetta,'salvata');assert.equal(p.passaggi_strutturati[0].testo_it,'Passaggio originale');assert.equal(p.preparazione_anticipo.prep_anticipo_it,'Anticipo originale');
});
test('piano: copia mancante restituisce errore, senza una ricetta differente al suo posto',async()=>{const res=await leggiPiano([],[riga(copia())]);assert.equal(res.codice,500);assert.match(res.corpo.errore,/non verificabile/);});
test('piano: proprietario controllato prima di leggere copie e ingredienti',async()=>{const res=await leggiPiano([],[riga(copia())],{userId:'altro'});assert.equal(res.codice,403);assert.deepEqual(res.letture,['plans']);});
test('piano gratuito: istruzioni e nomi dei giorni bloccati restano esclusi',async()=>{const a=copia(),b=copia();b.ricetta.piatto.name='Ricetta del giorno bloccato';b.ricetta.passi[0].testo_it='Istruzione del giorno bloccato';const res=await leggiPiano([a,b],[riga(a,'a'),{...riga(b,'b'),day_of_week:2}],{pro:false});assert.equal(res.codice,200);assert.equal(res.corpo.dati.length,1);assert.equal(res.corpo.dati[0].giorno,1);assert.ok(!JSON.stringify(res.corpo).includes('del giorno bloccato'));});
test('piano precedente: origine dichiarata attuale senza attribuire una versione storica',async()=>{const r={...riga(null),dishes:{name:'Titolo attuale',steps:['Passaggio attuale']}};const res=await leggiPiano([],[r],{piano:{catalogo_origine:null},calcolaPiatto:async()=>calcolaIngredienti(copia().ricetta.ingredienti)});assert.equal(res.codice,200);assert.equal(res.corpo.catalogo_origine,null);assert.equal(res.corpo.dati[0].pasti[0].origine_ricetta,'catalogo_attuale');});
for(const [nome,corrompi]of [['ingrediente nullo',s=>{s.ricetta.ingredienti[0]=null;}],['alimento come testo',s=>{s.ricetta.ingredienti[0].foods='dato assente';}],['categoria non verificabile',s=>{s.ricetta.categorie=[null];}],['tag non verificabile',s=>{s.ricetta.tag=[{food_id:s.ricetta.ingredienti[0].food_id,tag:null}];}]])test('copia incompleta: '+nome,async()=>{const a=copia(),r=riga(a);corrompi(a);await assert.rejects(caricaRicetteSalvate(client({recipe_snapshots:[a]}),[r]),/non verificabile/);});
