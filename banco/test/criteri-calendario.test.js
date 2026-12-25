'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const {valuta, quote, copertura, scelte} = require('../criteri-calendario');
const foto = require('../catalogo/2026-12-24-piatti-nuovi.json');
const p01 = require('../profili.json')[0];
// Cinque corse del generatore con seme 101 fissano data, ingredienti e stati. Nessun solve nei test.
function piano(s) {
  return structuredClone(require('./supporto/calendario-P01-'+s+'-101.json').piano);
}
for (const s of Object.keys(scelte)) test('P01 '+s,()=>{
  const v = valuta(p01,s,piano(s),foto);
  assert.deepEqual(v.violazioni,[]);
  assert.equal(v.esito,'PASSA');
});

function negativo(nome,s,k,muta) {
  test(nome,()=>{
    const p = structuredClone(p01), a = piano(s);
    muta(a,p,a.giorni[0].pasti[0]);
    const v = valuta(p,s,a,foto);
    assert.equal(v.esito,'FALLISCE');
    assert.ok(v.violazioni.some(x=>x.criterio===k),JSON.stringify(v.violazioni));
  });
}
negativo('Cena aggiunta','solo_pranzo','pasti',a=>a.giorni[0].pasti.push(piano('solo_cena').giorni[0].pasti[0]));
negativo('Spuntino aggiunto','solo_cena','pasti',(a,p,m)=>{
  a.giorni[0].pasti.push({...m,id:'spuntino_1',tipo:'spuntino'});
});
negativo('Porzione tripla','solo_pranzo','porzioni',(a,p,m)=>{
  const d = m.piatti[0];
  d.porzione_g *= 3;
  d.ingredienti.forEach(i=>i.grammi*=3);
});
negativo('Frutta fresca oltre 225 g','solo_colazione','frutta_fresca',(a,p,m)=>{
  const d = a.giorni[3].pasti[0].piatti[0];
  d.ingredienti.find(i=>i.food_id==='melagrana_it').grammi += 106; // da 119,55 a 225,55 g
  d.porzione_g += 106;
});
test('Frutta fresca: 225 g per pasto, come nelle regole di Matteo del 24/12',()=>{
  const a = piano('solo_colazione'), d = a.giorni[3].pasti[0].piatti[0];
  d.ingredienti.find(i=>i.food_id==='melagrana_it').grammi += 105;
  d.porzione_g += 105;
  assert.ok(!valuta(p01,'solo_colazione',a,foto).violazioni.some(x=>x.criterio==='frutta_fresca'));
});
negativo('Media oltre il 3% con totali promessi invariati','solo_pranzo','calorie_media',a=>{
  for (const g of a.giorni) for (const d of g.pasti[0].piatti) {
    d.porzione_g *= 1.07;
    d.ingredienti.forEach(i=>i.grammi*=1.07);
  }
});
negativo('Concessione vietata anche entro il 3%','solo_pranzo','calorie_media',a=>{
  a.concessioni.push({regola:'calorie_media',frase:'Tolleranza del 5%.'});
});
negativo('Allergia alle uova','pranzo_e_cena','scelte_utente',(a,p)=>{
  p.vincoli.push({tipo:'allergia',categoria:'uova'});
});
negativo('Non gradito assoluto','solo_colazione','scelte_utente',(a,p)=>{
  p.vincoli.push({tipo:'non_gradito',severita:'assoluto',alimento:'melagrana_it'});
});
negativo('Pranzo non trasportabile','solo_pranzo','trasportabili',(a,p)=>{
  p.pranzo_fuori_giorni = [3]; // il terzo giorno ha un contorno non trasportabile
  a.copertura.giorni[2].da_portare = ['pranzo'];
});
negativo('Cena oltre il tempo scelto','solo_cena','tempo_pasto',(a,p)=>{p.cena_min=1;});
negativo('Cottura non consentita','solo_cena','giorni_cucina',(a,p)=>p.giorni_cucina.shift());
negativo('Copertura falsa','solo_cena','copertura',a=>{a.copertura.D=7;});
negativo('Tempo oltre un minuto','solo_cena','tempo',a=>{a.tempo_ms=60001;});
negativo('Energia del pasto','pranzo_e_cena','calorie_pasto',(a,p,m)=>{
  m.piatti.forEach(d=>d.ingredienti.forEach(i=>i.grammi*=.5));
});

test('Quote, rotazione dei pari, massimi e azzeramenti',()=>{
  const prima = quote({...p01,inizio_settimana:'2026-12-14'},7);
  const dopo = quote({...p01,inizio_settimana:'2026-12-21'},7);
  assert.deepEqual([prima.uova.min,prima.carne_bianca.min,dopo.uova.min,dopo.carne_bianca.min],[1,0,0,1]);
  assert.deepEqual(prima.pesce,{min:1,max:2,consigliata:1});
  assert.equal(prima.legumi.max,null);
  assert.equal(quote({...p01,dieta:'vegano'},7).pesce.max,0);
  assert.deepEqual(quote(p01,0),{});
});
test('Nessuna cucina richiesta, nessun credito e nessun piatto',()=>{
  const stati = {}, a = piano('solo_cena');
  for (const d of a.giorni) {
    stati[d.giorno] = {colazione:'a_casa',pranzo:'a_casa',cena:'fuori'};
    d.pasti = [];
  }
  const p = {...p01,calendario:{stati}};
  a.copertura = copertura(p,'solo_cena');
  assert.equal(valuta(p,'solo_cena',a,foto).esito,'PASSA');
  a.giorni[0].pasti = piano('solo_cena').giorni[0].pasti;
  assert.equal(valuta(p,'solo_cena',a,foto).esito,'FALLISCE');
});
test('Chiusura definitiva, interruzione, timeout e spiegazione assente',()=>{
  const a = {esito:'impossibile',tempo_ms:60000,stato_ricerca:'ricerca_inconclusa',ricerca_esaurita:false};
  for (const [status,chiusura,esito] of [
    ['IMPOSSIBILE_CAPACITA','impossibile_capacita','MESSAGGIO CHIARO'],
    ['INFEASIBLE','impossibilita_dimostrata','MESSAGGIO CHIARO'],
    ['UNKNOWN','tempo_esaurito','FALLISCE'],['INTERROTTO','processo_interrotto','FALLISCE']
  ]) {
    a.motivo = {status,chiusura,spiegazione:['Il limite calorico richiesto è irraggiungibile.']};
    assert.equal(valuta(p01,'solo_pranzo',a,foto).esito,esito);
    a.motivo.spiegazione = [];
    assert.equal(valuta(p01,'solo_pranzo',a,foto).esito,'FALLISCE');
  }
});

const spuntino = (i=1) => ({
  id:'spuntino_'+i, tipo:'spuntino', modello:'spuntino',
  piatti:[{dish_id:'c5000001-0000-0000-0000-000000000005',porzione_g:75,
    ingredienti:[{food_id:'more_it',grammi:75}]}],
});

test('Spuntino parziale con avviso, calorie incluse e quota del pasto fissa',()=>{
  const scelta = 'solo_colazione', a = piano(scelta);
  a.giorni[0].pasti.push(spuntino());
  a.avvisi = [{codice:'SPUNTINO_AGGIUNTO'}];
  const valido = valuta(p01,scelta,a,foto);
  assert.deepEqual(valido.violazioni,[]);
  assert.equal(valido.esito,'PASSA');
  assert.equal(valido.misure.giorni[0].kcalSnack,32.25);
  a.giorni[2].pasti.push(spuntino());
  const oltreGiorno = valuta(p01,scelta,a,foto).violazioni;
  assert.ok(oltreGiorno.some(v=>v.giorno===3 && v.criterio==='calorie_giorno'));
  assert.ok(!oltreGiorno.some(v=>v.giorno===3 && v.criterio==='calorie_pasto'));
  a.avvisi = [];
  assert.ok(valuta(p01,scelta,a,foto).violazioni.some(v=>v.criterio==='pasti' && v.pasto==='spuntino'));
});

test('Spuntini parziali, soglia per il terzo e giorni a quota zero',()=>{
  const scelta = 'solo_colazione', a = piano(scelta);
  const stati = Object.fromEntries(a.giorni.map(d=>[d.giorno,{
    colazione:d.giorno===1?'fuori':'a_casa', pranzo:'a_casa', cena:'a_casa',
  }]));
  const p = {...p01,kcal:3199,calendario:{stati}};
  a.avvisi = [{codice:'SPUNTINO_AGGIUNTO'}];
  a.giorni[0].pasti = [spuntino()];
  a.giorni[1].pasti.push(spuntino(),spuntino(2),spuntino(3));
  const violazioni = kcal => {
    p.kcal = kcal;
    a.copertura = copertura(p,scelta);
    return valuta(p,scelta,a,foto).violazioni;
  };
  assert.ok(violazioni(3199).some(v=>v.criterio==='spuntini' && v.giorno===2 && v.limite===2));
  const a3200 = violazioni(3200);
  assert.ok(!a3200.some(v=>v.criterio==='spuntini' && v.giorno===2));
  assert.ok(a3200.some(v=>v.criterio==='pasti' && v.giorno===1 && v.pasto==='spuntino'));
  a.giorni[1].pasti.push(spuntino(4));
  assert.ok(violazioni(3200).some(v=>v.criterio==='spuntini' && v.giorno===2 && v.limite===3));
  assert.ok(violazioni(3300).some(v=>v.criterio==='spuntini' && v.giorno===3 && v.limite===2));
});

const calorieNonRaggiungibili = () => ({esito:'impossibile',tempo_ms:10,giorni:[],motivo:{
  codice:'CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI',status:'IMPOSSIBILE_CAPACITA',
  chiusura:'impossibile_capacita',spiegazione:['Le calorie sono insufficienti.'],
  frase:'Calorie insufficienti.',frase_en:'Insufficient calories.',
  kcal_massime_giorno:100,kcal_massime_media_settimana:90,kcal_minime_richieste:270,
  criterio:'giorno',quota_minima_provata:true,
}});

test('Calorie non raggiungibili, messaggio chiaro solo con testi e misure',()=>{
  const a = calorieNonRaggiungibili();
  assert.equal(valuta(p01,'solo_colazione',a,foto).esito,'MESSAGGIO CHIARO');
  for (const k of ['frase','frase_en','kcal_massime_giorno','kcal_massime_media_settimana','kcal_minime_richieste','quota_minima_provata']) {
    const incompleto = structuredClone(a);
    delete incompleto.motivo[k];
    assert.equal(valuta(p01,'solo_colazione',incompleto,foto).esito,'FALLISCE',k);
  }
});

test('Calorie non raggiungibili, criterio mancante o sconosciuto',()=>{
  const a = calorieNonRaggiungibili();
  delete a.motivo.criterio;
  assert.equal(valuta(p01,'solo_colazione',a,foto).esito,'FALLISCE');
  a.motivo.criterio = 'pasto';
  assert.equal(valuta(p01,'solo_colazione',a,foto).esito,'FALLISCE');
});

for (const [criterio,massimo] of [['giorno',100],['media_settimanale',90]]) {
  test('Calorie non raggiungibili, minimo sopra il massimo per '+criterio,()=>{
    const a = calorieNonRaggiungibili();
    a.motivo.criterio = criterio;
    for (const [minimo,esito] of [[massimo+1,'MESSAGGIO CHIARO'],[massimo,'FALLISCE'],[massimo-1,'FALLISCE']]) {
      a.motivo.kcal_minime_richieste = minimo;
      assert.equal(valuta(p01,'solo_colazione',a,foto).esito,esito,`Minimo ${minimo}, massimo ${massimo}`);
    }
  });
}

test('Bastano 12 g di yogurt in meno per uscire dalla media senza violare i limiti locali',()=>{
  const a = piano('solo_colazione'), d = a.giorni[3].pasti[0].piatti[0];
  d.ingredienti.find(i=>i.food_id==='yogurt_magro_it').grammi -= 12;
  d.porzione_g -= 12;
  const v = valuta(p01,'solo_colazione',a,foto);
  const criteri = v.violazioni.map(x=>x.criterio);
  assert.ok(criteri.includes('calorie_media'));
  assert.ok(!criteri.some(k=>['calorie_giorno','calorie_pasto','porzioni'].includes(k)));
});

test('Due pasti con uova oltre il massimo per sette cene',()=>{
  const a = piano('solo_cena'), uova = piano('pranzo_e_cena').giorni[1].pasti.find(m=>m.tipo==='cena');
  const troppe = () => valuta(p01,'solo_cena',a,foto).violazioni.filter(v=>v.criterio==='quote' && JSON.stringify(v).includes('uova'));
  a.giorni[0].pasti = [structuredClone(uova)];
  assert.deepEqual(troppe(),[]);
  a.giorni[1].pasti = [structuredClone(uova)];
  assert.equal(troppe().length,1);
});

test('Il tempo a parete vale anche con un tempo interno inferiore',()=>{
  const a = piano('solo_cena');
  assert.equal(valuta(p01,'solo_cena',a,foto,60000).esito,'PASSA');
  assert.equal(valuta(p01,'solo_cena',a,foto,60001).esito,'FALLISCE');
});

test('Quote per fascia di calorie, uguali a quelle del generatore',()=>{
  const cena = kcal => copertura({...p01,kcal},'solo_cena').giorni[0].quota;
  assert.deepEqual([1749,1750,2250,2251,2800,5000].map(cena),[.33,.32,.32,.32,.3,.3]); // 25-35% della cena, REGOLE-PASTI
  assert.equal(copertura({...p01,kcal:3200},'solo_cena',true).giorni[0].quota,.25);
});
negativo('Quota minima dichiarata ma pasti da quota centrale','solo_cena','copertura',a=>{a.copertura.quota_pasti='minima';});
negativo('Kcal coperte non dichiarate','solo_cena','copertura',a=>{delete a.copertura.giorni[0].kcal_pasti_scelti;});
negativo('Kcal restanti senza frase','solo_cena','copertura',a=>{delete a.copertura.frase;});
test('Non gradito leggero: ammesso solo se dichiarato e oltre il gradino AB_0',()=>{
  const p = structuredClone(p01), a = piano('solo_colazione');
  p.vincoli = [...(p.vincoli || []),{tipo:'non_gradito',severita:'preferibile',alimento:'melagrana_it'}];
  const critici = () => valuta(p,'solo_colazione',a,foto).violazioni.map(v=>v.criterio);
  assert.ok(critici().includes('concessioni'));
  a.gradino.id = 'AB_1';
  assert.ok(critici().includes('concessioni'));
  a.concessioni.push({regola:'non_gradito',food_id:'melagrana_it',alimento:'Melagrana',volte:1,frase:'Melagrana compare in 1 pasto.'});
  assert.deepEqual(critici(),[]);
  assert.equal(quote({...p01,vincoli:[{tipo:'non_gradito',severita:'preferibile',categoria:'pesce'}]},7).pesce.min,0);
  assert.ok(quote({...p01,vincoli:[{tipo:'non_gradito',severita:'preferibile',categoria:'pesce'}]},7).pesce.max>0);
  assert.equal(quote({...p01,vincoli:[{tipo:'allergia',categoria:'pesce'}]},7).pesce.max,0);
});
