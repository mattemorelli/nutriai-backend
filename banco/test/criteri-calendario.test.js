'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const {valuta, quote, copertura, scelte} = require('../criteri-calendario');
const foto = require('../catalogo/2026-12-13-allineato.json');
const p01 = require('../profili.json')[0];
// Le quattro corse originali fissano data, ingredienti e stati. Nessun solve nei test.
function piano(s) {
  const leggi = nome => structuredClone(require('../risultati/calendario-2026-12-17T10-43-00.393Z/P01-'+nome+'-101.json').piano);
  if (s!=='tutti') return leggi(s);
  const a = leggi('pranzo_e_cena'), b = leggi('solo_colazione');
  a.giorni.forEach((g,i)=>g.pasti.unshift(...b.giorni[i].pasti));
  a.copertura = copertura(p01,s);
  return a;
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
negativo('Frutta fresca oltre 150 g','solo_colazione','frutta_fresca',(a,p,m)=>{
  m.piatti[0].ingredienti.find(i=>i.food_id==='pera_it').grammi++;
  m.piatti[0].porzione_g++;
});
negativo('Media oltre il 3% con totali promessi invariati','solo_pranzo','calorie_media',a=>{
  for (const g of a.giorni) for (const d of g.pasti[0].piatti) {
    d.porzione_g *= 1.01;
    d.ingredienti.forEach(i=>i.grammi*=1.01);
  }
});
negativo('Concessione vietata anche entro il 3%','solo_pranzo','calorie_media',a=>{
  a.concessioni.push({regola:'calorie_media',frase:'Tolleranza del 5%.'});
});
negativo('Allergia alle uova','solo_pranzo','scelte_utente',(a,p)=>{
  p.vincoli.push({tipo:'allergia',categoria:'uova'});
});
negativo('Non gradito assoluto','solo_colazione','scelte_utente',(a,p)=>{
  p.vincoli.push({tipo:'non_gradito',severita:'assoluto',alimento:'pera_it'});
});
negativo('Pranzo non trasportabile','solo_pranzo','trasportabili',(a,p)=>{
  p.pranzo_fuori_giorni = [1];
  a.copertura.giorni[0].da_portare = ['pranzo'];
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

test('Bastano 0,1 g di cornflakes per superare la media senza violare i limiti locali',()=>{
  const a = piano('solo_colazione'), d = a.giorni[0].pasti[0].piatti[0];
  d.ingredienti.find(i=>i.food_id==='cornflakes_it').grammi += .1;
  d.porzione_g += .1;
  const v = valuta(p01,'solo_colazione',a,foto);
  assert.deepEqual(v.violazioni.map(x=>x.criterio),['calorie_media']);
});

negativo('Due pasti con uova oltre il massimo per sette cene','solo_cena','quote',a=>{
  a.giorni[1].pasti = structuredClone(a.giorni[0].pasti);
});

test('Il tempo a parete vale anche con un tempo interno inferiore',()=>{
  const a = piano('solo_cena');
  assert.equal(valuta(p01,'solo_cena',a,foto,60000).esito,'PASSA');
  assert.equal(valuta(p01,'solo_cena',a,foto,60001).esito,'FALLISCE');
});
