'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const {creaClient,datiProfilo,ID}=require('../client-memoria');
const {esaurita}=require('../adattatori/vecchio');
const {valuta,validaFormato,verificaFonti}=require('../criteri');
const {modello,ricostruisci,indici}=require('../catalogo');
const {menuDaCatalogo,piattoDaCatalogo,ricalcolaGiorno}=require('./supporto/menu-catalogo.cjs');
const {esitoProfilo,opzioni}=require('../esegui');
const profili=require('../profili.json');
const soglie=require('../soglie.json');
const foto=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/2026-11-02.json'),'utf8'));
const p=profili.find(p=>p.id==='P04');
test('36 profili, target BMI e traduzione senza alterare i dati',()=>{
  assert.equal(profili.length,36);assert.equal(new Set(profili.map(p=>p.id)).size,36);
  assert.equal(datiProfilo(p).energy_targets[0].protein_g_min,90);
  assert.equal(datiProfilo(profili[32]).energy_targets[0].protein_g_min,92);
  assert.deepEqual(profili[23].attrezzi,['piano cottura']);
  assert.equal(datiProfilo(profili[27]).users[0].pasti_casa[1].pranzo,false);
  assert.equal(datiProfilo(profili[27]).users[0].pasti_casa[6].pranzo,true);
});
test('client: colonne ignote anche su tabella vuota, operazioni e RPC vietate',async()=>{
  const c=creaClient(foto,p);
  assert.throws(()=>c.from('sconosciuta'),/Tabella sconosciuta/);
  assert.throws(()=>c.from('plans').select('colonna_inventata'),/Colonna sconosciuta/);
  assert.throws(()=>c.from('plans').select('id').order('colonna_inventata'),/Colonna sconosciuta/);
  assert.throws(()=>c.from('foods').insert({}),/scrittura proibita/);
  await assert.rejects(c.rpc('quadrio_salva_generazione_v3'),/scrittura proibita/);
  const r=await c.from('users').select('diet').eq('id',ID).maybeSingle();assert.equal(r.data.diet,'onnivoro');
});
test('client: paginazione reale, ordinamento, join e colonna annidata ignota',async()=>{
  const c=creaClient(foto,p);
  const a=await c.from('foods').select('id').order('id').range(0,9),b=await c.from('foods').select('id').order('id').range(10,19);
  assert.equal(a.data.length,10);assert.equal(b.data.length,10);assert.ok(a.data.at(-1).id<b.data[0].id);
  const j=await c.from('dish_ingredients').select('dish_id, food_id, foods (name_it, kcal_100g)').order('dish_id').order('food_id').range(0,1);
  assert.equal(j.data.length,2);assert.ok(j.data[0].foods.name_it);
  assert.throws(()=>c.from('dish_ingredients').select('foods (inventata)'),/Colonna sconosciuta/);
});
test('rete bloccata esplicitamente nel processo adattatore',()=>{
  const output=execFileSync(process.execPath,['-e',`require(${JSON.stringify(path.join(__dirname,'../adattatori/vecchio'))}).bloccaRete();try{require('net').connect(443,'example.com');process.exit(2)}catch(e){if(!e.message.includes('rete proibito'))throw e;process.stdout.write('bloccata')}`],{encoding:'utf8'});
  assert.equal(output,'bloccata');
});
test('esaurimento: limiti e diagnosi mancanti non diventano impossibilità',()=>{
  const log='[scala] ultimo gradino 5, tentativo 1/3 (soglia 6, senza tetto di tempo): esaurito per tutti i profili - mediterraneo: esaurimento reale';
  assert.equal(esaurita({},[log,log,log]),true);
  assert.equal(esaurita({},[log,log,log.replace('esaurimento reale','tetto passi raggiunto')]),false);
  assert.equal(esaurita({},[]),false);
  assert.equal(esaurita({},[log,log,log+' | altro: motivo sconosciuto']),false);
});
const catalogo=require('../catalogo/2026-11-03-2F.json');
const indice=indici(catalogo);
const ricette=[...indice.piatti.values()];
const italiane=ricette.filter(d=>d.paese==='italia'&&d.mercati?.includes('it'));
const unici=italiane.filter(d=>['primo','secondo'].includes(d.meal_slot)&&
  ['proteina_principale','base_amidacea','verdura'].every(r=>d.ruoli_coperti?.includes(r)));
const spuntini=ricette.filter(d=>d.meal_slot==='spuntino'&&d.mercati?.includes('it')&&
  (d.paese==='italia'||d.paese==='mediterraneo_generico'&&d.profilo==='neutro'));

function piano(kcal=p.kcal){
  return menuDaCatalogo(indice,i=>unici.slice(2*i,2*i+2),kcal);
}

function ricetta(nome){
  const d=italiane.find(r=>r.name===nome);
  assert.ok(d,nome);
  return d;
}

function porziona(d,gruppo,grammi){
  const base=piattoDaCatalogo(indice,d);
  const ingrediente=base.ingredienti.find(i=>i.gruppo===gruppo);
  assert.ok(ingrediente?.grammi>0,d.name);
  return piattoDaCatalogo(indice,d,grammi/ingrediente.grammi);
}

function sostituisci(giorno,tipo,...piatti){
  const pasto=giorno.pasti.find(m=>m.tipo===tipo);
  pasto.piatti=piatti;
  pasto.modello=['pranzo','cena'].includes(tipo)?modello(piatti):tipo;
  assert.ok(pasto.modello);
  ricalcolaGiorno(giorno);
}

function aggiungiSpuntino(giorno,d){
  const id='spuntino_'+(1+giorno.pasti.filter(m=>m.tipo==='spuntino').length);
  giorno.pasti.push({id,tipo:'spuntino',modello:'spuntino',piatti:[piattoDaCatalogo(indice,d)]});
  ricalcolaGiorno(giorno);
}

async function violazioni(x,criterio,profilo=p){
  return (await valuta(x,profilo,catalogo)).violazioni.filter(v=>v.criterio===criterio);
}

test('sale: ogni giorno deve restare sotto 5 g',async()=>{
  for(const sale of [4.99,5]){
    const x=piano(1400), giorno=x.giorni[0];
    const fattore=sale/giorno.totali.sale_g;
    for(const pasto of giorno.pasti){
      pasto.piatti=pasto.piatti.map(d=>piattoDaCatalogo(indice,indice.piatti.get(d.dish_id),
        d.porzione_g/piattoDaCatalogo(indice,indice.piatti.get(d.dish_id)).porzione_g*fattore));
    }
    ricalcolaGiorno(giorno);
    assert.ok(x.giorni.reduce((somma,g)=>somma+g.totali.sale_g,0)/7<5);
    const esiti=(await violazioni(x,'sale')).filter(v=>v.giorno===1);
    assert.deepEqual(esiti.map(v=>v.limite),sale===5?[5]:[]);
  }
});

test('porzioni: il cacao di una ricetta reale non ha un tetto di gruppo',async()=>{
  const x=piano(), cacao=piattoDaCatalogo(indice,ricetta('Latte e cacao con pane'));
  const ingrediente=cacao.ingredienti.find(i=>i.food_id==='cacao_it');
  assert.ok(ingrediente.grammi>0);
  assert.equal(ingrediente.gruppo,null);
  sostituisci(x.giorni[0],'colazione',cacao);
  assert.ok(!(await violazioni(x,'porzioni')).some(v=>v.giorno===1&&v.food_id===ingrediente.food_id));
});

function menuConOlio(pasti){
  const x=piano();
  for(const [tipo,principale,olioPrincipale,olioContorno] of pasti){
    const piatti=[porziona(ricetta(principale),'olio',olioPrincipale)];
    if(olioContorno)piatti.push(porziona(ricetta('Cicoria ripassata'),'olio',olioContorno));
    sostituisci(x.giorni[0],tipo,...piatti);
  }
  return x;
}

test('olio: si sommano le portate dello stesso pasto',async()=>{
  const x=menuConOlio([['cena','Uova con patate e verdura',9,9]]);
  const v=(await violazioni(x,'olio')).filter(e=>e.giorno===1&&e.pasto==='cena'&&e.limite===15);
  assert.deepEqual(v.map(e=>e.valore),[18]);
});

test('olio: il tetto giornaliero è 37 g',async()=>{
  for(const olioColazione of [7,7.01]){
    const x=menuConOlio([['colazione','Pane con ricotta e miele',olioColazione],
      ['pranzo','Uova con patate e verdura',15],['cena','Pasta integrale con pollo e zucchine',15]]);
    const v=(await violazioni(x,'olio')).filter(e=>e.giorno===1&&e.pasto===undefined);
    assert.deepEqual(v.map(e=>e.limite),olioColazione>7?[37]:[]);
  }
});

test('pane: vietato a colazione anche quando la ricetta è in catalogo',async()=>{
  const x=piano();
  sostituisci(x.giorni[0],'colazione',piattoDaCatalogo(indice,ricetta('Caffè con pane e marmellata')));
  assert.ok((await violazioni(x,'pane_colazione')).some(v=>v.giorno===1&&v.pasto==='colazione'));
});

test('porzioni: l’olio per ingrediente resta al tetto senza moltiplicatori',async()=>{
  for(const grammi of [15,15.01]){
    const d=porziona(ricetta('Uova con patate e verdura'),'olio',grammi);
    const olio=d.ingredienti.find(i=>i.gruppo==='olio');
    const x=piano();
    sostituisci(x.giorni[0],'cena',d);
    const v=(await violazioni(x,'porzioni')).filter(e=>e.giorno===1&&e.pasto==='cena'&&e.food_id===olio.food_id);
    assert.deepEqual(v.map(e=>e.limite),grammi>15?[15]:[]);
  }
});

test('tempo: i minuti delle portate si sommano a cena',async()=>{
  const x=piano();
  sostituisci(x.giorni[0],'cena',piattoDaCatalogo(indice,ricetta('Uova con patate e verdura')),
    piattoDaCatalogo(indice,ricetta('Cicoria ripassata')));
  const v=(await violazioni(x,'tempo')).filter(e=>e.giorno===1&&e.pasto==='cena');
  assert.deepEqual(v.map(e=>[e.valore,e.limite]),[[45,40]]);
});

test('spuntini: al fabbisogno di P04 il terzo spuntino supera il massimo',async()=>{
  const x=piano();
  assert.ok(spuntini.length>=3);
  for(const d of spuntini.slice(0,3))aggiungiSpuntino(x.giorni[0],d);
  const v=(await violazioni(x,'spuntini')).filter(e=>e.giorno===1);
  assert.deepEqual(v.map(e=>[e.valore,e.limite]),[[3,2]]);
});

test('ripetizioni: una seconda preparazione dello stesso principale supera il massimo',async()=>{
  const x=piano();
  const d=piattoDaCatalogo(indice,unici[0]);
  sostituisci(x.giorni[0],'pranzo',d);
  sostituisci(x.giorni[1],'pranzo',d);
  const v=(await violazioni(x,'ripetizioni')).filter(e=>e.limite===1);
  assert.deepEqual(v.map(e=>e.valore),[2]);
});

test('proteine: il minimo di P04 si calcola sul peso reale',async()=>{
  const x=piano(1000);
  const v=(await violazioni(x,'proteine_minime')).filter(e=>e.giorno===1);
  assert.deepEqual(v.map(e=>e.limite),[67.5]);
});

test('fibra: almeno 25 g ogni giorno',async()=>{
  const x=piano(1000);
  const v=(await violazioni(x,'fibra')).filter(e=>e.giorno===1);
  assert.deepEqual(v.map(e=>e.limite),[25]);
});

test('formato: nutrienti mancanti danno errore esplicito',()=>{
  const x=piano();
  delete x.giorni[0].pasti[0].piatti[0].ingredienti[0].nutrienti_100g.sale_g;
  assert.throws(()=>validaFormato(x),/Nutriente assente/);
});

test('formato: giorni duplicati danno errore esplicito',()=>{
  const x=piano();
  x.giorni[1].giorno=1;
  assert.throws(()=>validaFormato(x),/sette giorni/);
});

test('scelte: l’esclusione assoluta del glutine blocca una ricetta che lo contiene',async()=>{
  const x=piano();
  const d=piattoDaCatalogo(indice,ricetta('Caffè con pane e marmellata'));
  const glutine=d.ingredienti.find(i=>i.categorie.includes('glutine'));
  assert.ok(glutine);
  sostituisci(x.giorni[0],'colazione',d);
  const profilo={...p,vincoli:[{tipo:'allergia',severita:'assoluto',categoria:'glutine'}]};
  assert.ok((await violazioni(x,'scelte_utente',profilo)).some(v=>
    v.giorno===1&&v.pasto==='colazione'&&v.valore===glutine.food_id));
});

test('scelte: un non gradito nei gradini successivi resta distinto da una scelta assoluta',async()=>{
  const x=piano();
  const ingrediente=x.giorni[0].pasti[0].piatti[0].ingredienti[0];
  const profilo={...p,vincoli:[{tipo:'non_gradito',severita:'preferibile',alimento:ingrediente.food_id}]};
  x.gradino={id:'AB_2'};
  assert.ok(!(await violazioni(x,'scelte_utente',profilo)).some(v=>v.valore===ingrediente.food_id));
});

test('saturi: al massimo il 10% dell’energia ogni giorno',async()=>{
  const x=piano(1800);
  const d=piattoDaCatalogo(indice,ricetta('Pane con ricotta e miele'),2);
  sostituisci(x.giorni[0],'colazione',d);
  sostituisci(x.giorni[0],'cena',piattoDaCatalogo(indice,ricetta('Uova con patate e verdura'),2));
  const v=(await violazioni(x,'saturi')).filter(e=>e.giorno===1);
  assert.equal(v.length,1);
  assert.equal(v[0].limite,x.giorni[0].totali.kcal*.1);
  assert.ok(x.giorni.reduce((somma,g)=>somma+9*g.totali.saturi_g,0) <
    x.giorni.reduce((somma,g)=>somma+g.totali.kcal*.1,0));
});

test('Italia: il giudice ammette il generico neutro e respinge la ricetta estera',async()=>{
  const generico=ricette.find(d=>d.meal_slot==='colazione'&&d.mercati?.includes('it')&&
    d.paese==='mediterraneo_generico'&&d.profilo==='neutro');
  const estero=ricette.find(d=>d.meal_slot==='colazione'&&d.paese==='francia');
  assert.ok(generico&&estero);
  for(const [d,atteso] of [[generico,0],[estero,1]]){
    const x=piano();
    sostituisci(x.giorni[0],'colazione',piattoDaCatalogo(indice,d));
    const v=(await violazioni(x,'solo_italia')).filter(e=>e.giorno===1&&e.pasto==='colazione');
    assert.equal(v.length,atteso);
  }
});

const primiConPasta=italiane.filter(d=>d.meal_slot==='primo'&&!d.ruoli_coperti?.includes('proteina_principale')&&
  piattoDaCatalogo(indice,d).ingredienti.some(i=>i.gruppo==='pasta_riso'&&i.grammi>=55));
const secondi=italiane.filter(d=>d.meal_slot==='secondo'&&d.ruoli_coperti?.includes('proteina_principale'));
function pastoCompleto(i,grammi=100){
  const base=primiConPasta[i], primo=porziona(base,'pasta_riso',grammi);
  const secondo=secondi.map(d=>piattoDaCatalogo(indice,d)).find(d=>modello([primo,d])==='completo');
  assert.ok(secondo);
  return [primo,secondo];
}

for(const [nome,tetto,portate] of [
  ['piatto unico',110,grammi=>[porziona(ricetta('Pasta integrale con pollo e zucchine'),'pasta_riso',grammi)]],
  ['primo con secondo',100,grammi=>pastoCompleto(0,grammi)],
]){
  test('pasta/riso: tetto per '+nome,async()=>{
    for(const grammi of [tetto,tetto+1]){
      const x=piano(), piatti=portate(grammi);
      const pasta=piatti[0].ingredienti.find(i=>i.gruppo==='pasta_riso');
      sostituisci(x.giorni[0],'pranzo',...piatti);
      const v=(await violazioni(x,'porzioni')).filter(e=>e.giorno===1&&e.pasto==='pranzo'&&e.food_id===pasta.food_id);
      assert.deepEqual(v.map(e=>e.limite),grammi>tetto?[tetto]:[]);
    }
  });
}

test('esiti: un solo seme promosso lascia il profilo parziale',()=>{
  assert.equal(esitoProfilo([{valutazione:{esito:'PASSA'}}],[101]),'PARZIALE');
});

const impossibile={versione_formato:1,esito:'impossibile',motivo:{codice:'tetto'},gradino:null,
  concessioni:[],tempo_ms:1,seme:101,giorni:[]};
test('esiti: una ricerca inconclusa resta senza piano e senza certificato',async()=>{
  const x={...impossibile,stato_ricerca:'ricerca_inconclusa',ricerca_esaurita:false,
    motivo:{...impossibile.motivo,minimo_dimostrato:false}};
  const r=await valuta(x,p,catalogo);
  assert.equal(r.esito,'FALLISCE');
  assert.deepEqual(r.violazioni,[]);
});

test('esiti: dichiarare esaurimento senza prova per ogni gradino non certifica l’impossibilità',async()=>{
  const prove=Array.from({length:6},(_,passo)=>({passo,status:'INFEASIBLE',minimo_dimostrato:true,nucleo:['sale']}));
  const x={...impossibile,ricerca_esaurita:true,motivo:{...impossibile.motivo,minimo_dimostrato:true},
    diagnostica:{prove_allentamenti:prove}};
  const r=await valuta(x,p,catalogo);
  assert.equal(r.esito,'FALLISCE');
  assert.ok(r.violazioni.some(v=>v.criterio==='concessioni'&&/ogni gradino/.test(v.messaggio)));
});

test('fonti: il controllo all’avvio verifica i tetti e il riferimento CREA',()=>{
  assert.doesNotThrow(()=>verificaFonti());
});

test('pane: il limite approvato è per fascia calorica e vieta il pane a colazione',()=>{
  assert.deepEqual(soglie.criteri.pane.valore,
    {giorno_g_per_fascia:[125,175,225],confini_kcal:[1750,2250],colazione_g:0});
});

test('opzioni: un profilo sconosciuto è rifiutato',()=>{
  assert.throws(()=>opzioni(['--profili','P99']),/Profili sconosciuti/);
});

test('opzioni: i profili scelti conservano i tre semi ufficiali',()=>{
  assert.deepEqual(opzioni(['--profili','P04,P19,P24']).semi,[101,202,303]);
});

test('gruppo proteico: ancora dai nutrienti reali, non solo ripiego sui nomi',()=>{
  const x=structuredClone(foto),food=x.tabelle.foods.righe[0];
  Object.assign(food,{name:'nome senza indizi',name_it:'nome senza indizi',protein_100g:20,kcal_100g:100,fat_100g:1,sat_fat_100g:0,fibre_100g:5,salt_100g:0});
  const d=x.tabelle.dishes.righe[0];d.prep_min=10;
  x.tabelle.dish_ingredients.righe=[{dish_id:d.id,food_id:food.id,grams:100}];
  x.tabelle.categorie_alimenti.righe=[{food_id:food.id,categoria:'legumi'}];
  assert.equal(ricostruisci({dish_id:d.id,portion_g:100,slot:'secondo',avanzi:false},indici(x)).gruppo_proteico,'legumi');
});
test('calorie: la media passa entro il 3% ordinario e il 5% con concessione',async()=>{
  for(const [rapporto,concessione,atteso] of [[1.03,false,0],[1.04,false,1],[1.05,true,0],[1.06,true,1]]){
    const x=piano(p.kcal*rapporto);
    if(concessione)x.concessioni=[{regola:'calorie_media',frase:'Media calorica entro il 5%.'}];
    assert.deepEqual(await violazioni(x,'calorie'),[]);
    const v=await violazioni(x,'calorie_media');
    assert.equal(v.length,atteso);
    if(atteso)assert.equal(v[0].limite,p.kcal*(concessione?1.05:1.03));
  }
});

test('modelli: il terzo pasto completo viola il massimo settimanale',async()=>{
  const x=piano();
  for(let i=0;i<3;i++)sostituisci(x.giorni[i],'pranzo',...pastoCompleto(i));
  const v=(await violazioni(x,'modelli')).filter(e=>e.giorno===undefined);
  assert.deepEqual(v.map(e=>[e.valore,e.limite]),[[3,2]]);
});

test('ripetizioni: il quarto uso dello stesso spuntino viola il massimo settimanale',async()=>{
  const x=piano();
  for(const giorno of x.giorni.slice(0,4))aggiungiSpuntino(giorno,spuntini[0]);
  const v=(await violazioni(x,'ripetizioni')).filter(e=>e.limite===3);
  assert.deepEqual(v.map(e=>e.valore),[4]);
});
