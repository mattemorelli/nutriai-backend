'use strict';

const {indici, gruppoIngrediente, modello, ricostruisci, CAMPI, totaleVuoto} = require('./catalogo');
const {soglieMicro, budget, attrezziUtente, provaRisolutore, composizioneColazione} = require('./criteri-ab');
const {assettoQuote, gruppoQuota} = require('./criteri');
const {limitiPasto} = require('./regole-pasti');
const {dataIt} = require('./util');
const soglie = require('./soglie.json');
const {gruppi: ruoli, tetto_latte_yogurt_g: latte} = require('../generatore-py/dati/ruoli-colazione.json');
const EPS = 1e-7;
const valido = x => Number.isFinite(x) && x >= 0;
const {fasce: fasceQuote} = require('../generatore-py/dati/quote-pasti.json');
const PASTI = ['colazione','pranzo','cena'];
// Quote misurate nelle settimane complete della stessa fascia di calorie (Fase 2, 24/12/2026).
const pesiPasti = (kcal, minima = false) => fasceQuote.find(f =>
  kcal < (f.kcal_sotto ?? Infinity) && kcal <= (f.kcal_fino_a ?? Infinity))[minima ? 'minima' : 'centrale'];
const scelte = {
  pranzo_e_cena: ['pranzo','cena'], solo_colazione: ['colazione'],
  solo_pranzo: ['pranzo'], solo_cena: ['cena'], tutti: PASTI
};

// Tetti non esportati da criteri-ab. La fascia dipende dal fabbisogno intero.
const SOGLIA_ALTA = 3300;
const AMIDI_ALT=[{pane:80,patate:330,cereali_colazione:60,fette_biscottate:40,biscotti_secchi:50,farine_cereali:105},
                 {pane:90,patate:375,cereali_colazione:70,fette_biscottate:45,biscotti_secchi:55,farine_cereali:120}];
const PROTEINE_ALTE={carne_rossa:125,carne_bianca:185,pesce_fresco:225,pesce_conservato:100,uova:125,legumi:250,
                    crostacei_molluschi:225,formaggio_leggero:125,formaggio_grasso:60};
const BASI_SECCHE_COLAZIONE=new Set(['cereali_colazione','fette_biscottate','biscotti_secchi']);
const nomeCibo=food=>food.name_it||food.name||'';
const ePasta=food=>/\b(past[ae]|spaghett\w*|penne|fusill\w*|farfalle|tagliatell\w*|lasagn\w*|noodle\w*|soba|raviol\w*|tortellin\w*)\b/i.test(nomeCibo(food));
function tettoPorzione(gr,food,unico,kcal){
 const base=soglie.criteri.porzioni.valore;
 if(gr==='pasta_riso'){
  if(kcal>=SOGLIA_ALTA&&(ePasta(food)||/\briso\b/i.test(nomeCibo(food))))return kcal>=4000?(unico?160:150):(unico?145:130);
  return base.pasta_riso[unico?'piatto_unico':'primo_con_secondo'];
 }
 if(kcal>=SOGLIA_ALTA&&!/\bpolenta\b/i.test(nomeCibo(food)))return AMIDI_ALT[Number(kcal>=4000)][gr]??PROTEINE_ALTE[gr]??base.gruppi[gr];
 return base.gruppi[gr];
}
const paneGiorno=kcal=>kcal>=4000?340:kcal>=SOGLIA_ALTA?300:kcal<1750?125:kcal<=2250?175:225;

function copertura(p, scelta, minima = false) {
  if (!Object.hasOwn(scelte, scelta)) throw Error('Scelta sconosciuta');
  let punti = 0, N = 0;
  const pesi = pesiPasti(p.kcal, minima), principali = PASTI.reduce((s,t) => s+pesi[t], 0);
  // Con «tutti» la giornata comprende gli spuntini, salvo chi non li vuole.
  const spuntini = scelta === 'tutti' && p.numero_spuntini !== 0;
  const intero = scelta === 'tutti' && !spuntini ? principali : 100;
  const giorni = Array.from({length:7}, (_, i) => {
    const giorno = i+1, stati = p.calendario?.stati?.[giorno];
    const porta = p.pasti_casa ? p.pasti_casa[giorno]?.pranzo === false :
      p.pranzo_fuori_giorni?.includes(giorno) ?? (p.pranzo_fuori && giorno <= 5);
    const r = {giorno, richiesti:[], da_portare:[], fuori:[], non_richiesto:[]};
    for (const tipo of PASTI) {
      const stato = !scelte[scelta].includes(tipo) ? 'non_richiesto' :
        stati ? stati[tipo] : tipo === 'pranzo' && porta ? 'da_portare' : 'a_casa';
      if (stato !== 'a_casa') {
        if (!['da_portare','fuori','non_richiesto'].includes(stato)) throw Error('Stato calendario errato');
        r[stato].push(tipo);
      }
      if (['a_casa','da_portare'].includes(stato)) {
        r.richiesti.push(tipo);
        if (tipo !== 'colazione') N++;
      }
    }
    const n = r.richiesti.length;
    const somma = !n ? 0 : n === PASTI.length ? intero : r.richiesti.reduce((s,t) => s+pesi[t], 0) + (spuntini ? pesi.spuntini : 0);
    punti += somma;
    const quota = somma/intero;
    return {...r, quota, kcal_pasti_scelti:p.kcal*quota, kcal_resto_giornata:p.kcal*(1-quota)};
  });
  return {scelta, D:punti/intero, N, target_coperto_kcal:p.kcal*punti/intero, giorni, intero, pesi,
    quota_pasti:minima ? 'minima' : 'centrale'};
}

function lunedi() {
  const d = new Date(dataIt().giorno);
  d.setUTCDate(d.getUTCDate() - (d.getUTCDay()+6)%7);
  return d.toISOString().slice(0,10);
}

function quote(p, n, parziale = n < 14) {
  if (!n) return {};
  const {limiti, consigliate} = assettoQuote(p);
  // Nel parziale anche le categorie omonime escluse hanno massimo zero. Un «non gradito» leggero
  // azzera solo il minimo, come nelle settimane complete.
  for (const v of p.vincoli || []) {
    if (parziale && !v.alimento && !(v.tipo === 'non_gradito' && v.severita === 'preferibile') && Object.hasOwn(limiti,v.categoria)) {
      limiti[v.categoria] = {min:0,max:0};
      consigliate[v.categoria] = 0;
    }
  }
  const out = {}, resti = new Map();
  let numeratore = 0, interi = 0;
  for (const [gr,{min,max}] of Object.entries(limiti)) {
    const a = min*n, b = max === null ? null : Math.min(max,Math.ceil(max*n/14));
    out[gr] = {min:Math.floor(a/14), max:b, consigliata:consigliate[gr]*n/14};
    numeratore += a;
    interi += out[gr].min;
    if (a%14 && (b === null || b > out[gr].min)) {
      if (!resti.has(a%14)) resti.set(a%14,[]);
      resti.get(a%14).push(gr);
    }
  }
  // Ordinale gregoriano, giorno 1 = 01/01/0001. Parità in ordine di tabella.
  const settimana = Math.floor((Date.parse(p.inizio_settimana || lunedi())/86400000+719163)/7);
  let posti = Math.round(numeratore/14)-interi;
  for (const resto of [...resti.keys()].sort((a,b)=>b-a)) {
    const pari = resti.get(resto);
    for (let i=0; i<pari.length && posti>0; i++,posti--)
      out[pari[(settimana+i)%pari.length]].min++;
  }
  return out;
}

function esclusioni(p) {
  const categorie = new Set(require('../genera').CATEGORIE_DIETA[p.dieta] || []), cibi = new Set();
  for (const v of p.vincoli || []) {
    if (v.tipo === 'non_gradito' && v.severita === 'preferibile') continue;
    if (v.alimento) cibi.add(v.alimento);
    if (v.categoria) categorie.add(v.categoria);
  }
  if (categorie.has('latticini')) categorie.add('lattosio');
  if (categorie.has('carne_rossa')) categorie.add('maiale');
  return {categorie,cibi};
}

function valuta(p, scelta, piano, foto, parete_ms) {
  const violazioni = [], misure = {};
  let ctx = {};
  const errore = (criterio,messaggio,valore,limite) =>
    violazioni.push({...ctx,criterio,messaggio,valore,limite});
  const max = (k,v,l) => { if (!valido(l) || v>l+EPS) errore(k,'Oltre il massimo',v,l); };
  const min = (k,v,l) => { if (v+EPS<l) errore(k,'Sotto il minimo',v,l); };
  const fascia = (k,v,t,m) => { min(k,v,t*(1-m)); max(k,v,t*(1+m)); };
  const fine = () => ({esito:violazioni.length ? 'FALLISCE' :
    piano.esito === 'piano' ? 'PASSA' : 'MESSAGGIO CHIARO', violazioni, misure});
  try {
    if (!valido(piano?.tempo_ms)) errore('tempo','Durata mancante o errata');
    else max('tempo',piano.tempo_ms,60000);
    if (parete_ms !== undefined) max('tempo_parete',parete_ms,60000);
    if (piano?.esito === 'impossibile') {
      const m = piano.motivo || {};
      const frasi = Array.isArray(m.spiegazione) ? m.spiegazione : [m.spiegazione];
      // Due fasi usa ricerca_inconclusa anche per chiusure definitive senza nuclei minimi.
      const definitiva = (m.status === 'INFEASIBLE' && m.chiusura === 'impossibilita_dimostrata') ||
        (m.status === 'IMPOSSIBILE_CAPACITA' && m.chiusura === 'impossibile_capacita');
      const provata = piano.ricerca_esaurita === true && piano.stato_ricerca !== 'ricerca_inconclusa' && m.codice;
      if ((!definitiva && !provata) || ['UNKNOWN','INTERROTTO'].includes(m.status) ||
          ['tempo_esaurito','processo_interrotto'].includes(m.chiusura) || piano.giorni?.length ||
          !frasi.some(x => typeof x === 'string' && /[a-zà-ù]{2,}\s+[a-zà-ù]{2,}/i.test(x) &&
            !/tempo (esaurito|disponibile)|ricerca (inconclusa|non conclusa)|timeout/i.test(x)))
        errore('esito','Ricerca inconclusa o spiegazione insufficiente',m.chiusura || m.status || m.codice);
      if (m.codice === 'CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI') {
        const testo = x => typeof x === 'string' && x.trim().split(/\s+/).length >= 2;
        if (!testo(m.frase) || !testo(m.frase_en) ||
            ![m.kcal_massime_giorno,m.kcal_massime_media_settimana,m.kcal_minime_richieste].every(valido) ||
            m.quota_minima_provata !== true) {
          errore('esito','Servono i testi IT e EN, i limiti calorici e la prova con la quota minima',m.codice);
        } else if (m.criterio !== 'giorno' && m.criterio !== 'media_settimanale') {
          errore('esito','Il criterio deve essere giorno o media_settimanale',m.criterio);
        } else {
          const massimo = m.criterio === 'giorno' ? m.kcal_massime_giorno : m.kcal_massime_media_settimana;
          if (m.kcal_minime_richieste <= massimo)
            errore('esito','Il minimo richiesto deve superare il massimo del criterio',m.kcal_minime_richieste,massimo);
        }
      }
      return fine();
    }
    if (piano?.esito !== 'piano') {
      errore('esito','Esito non riconosciuto');
      return fine();
    }
    const prova = provaRisolutore(piano,p,foto); // Solo dichiarazioni del piano, nessun replay Python.
    if (!prova.ok) errore('concessioni',prova.motivo);
    const regole = new Set((piano.concessioni || []).map(x=>x.regola));
    if (regole.has('calorie_media')) errore('calorie_media','Concessione vietata');
    const minima = piano.copertura?.quota_pasti === 'minima', cal = copertura(p,scelta,minima), {D,N} = cal;
    const spuntiniAggiunti = scelta !== 'tutti' &&
      (piano.avvisi || []).some(a => a?.codice === 'SPUNTINO_AGGIUNTO');
    const c = piano.copertura;
    if (c?.scelta !== scelta || c.D !== D || c.N !== N || !valido(c.target_coperto_kcal) ||
        Math.abs(c.target_coperto_kcal-cal.target_coperto_kcal)>EPS || c.giorni?.length !== 7)
      errore('copertura','Scelta, D, N o target incoerenti');
    if (D !== 7) {
      if (!['centrale','minima'].includes(c?.quota_pasti)) errore('copertura','Quota dei pasti non dichiarata');
      if (D && ![c?.frase,c?.frase_en].every(x => typeof x === 'string' && x.trim()))
        errore('copertura','Il piano non dice quante kcal copre e quante restano');
    }
    if (piano.giorni.length !== 7 || new Set(piano.giorni.map(d=>d.giorno)).size !== 7)
      throw Error('Servono sette giorni distinti');
    const idx = indici(foto), {categorie,cibi} = esclusioni(p), attrezzi = attrezziUtente(p);
    const cucina = new Set(p.calendario?.giorni_cucina ?? p.giorni_cucina ?? cal.giorni.map(r=>r.giorno));
    const preparati = new Map(), frequenze = {}, settimana = totaleVuoto();
    const obiettivi = soglieMicro(p), micro = {}, ignoti = {};
    for (const k of Object.keys(obiettivi)) micro[k] = ignoti[k] = 0;
    const sgraditi = new Set((p.vincoli||[]).filter(v=>v.tipo==='non_gradito' && v.severita==='preferibile').map(v=>v.alimento || v.categoria));
    if (sgraditi.has('latticini')) sgraditi.add('lattosio');
    if (sgraditi.has('carne_rossa')) sgraditi.add('maiale');
    const serviti = new Map();
    const mq = (p.altezza_cm/100)**2, peso = p.peso_kg/mq>30 ? 25*mq : p.peso_kg;
    let fv = 0;
    Object.assign(misure,{D,N,settimana,frequenze,micro,grammi_senza_dato:ignoti,giorni:[]});
    for (const r of cal.giorni) {
      const g = r.giorno, {pasti} = piano.giorni.find(x=>x.giorno===g);
      ctx = {giorno:g};
      const dichiarata = c?.giorni?.find(x=>x.giorno===g);
      if (dichiarata?.quota !== r.quota || ['richiesti','da_portare','fuori','non_richiesto'].some(k =>
        !Array.isArray(dichiarata[k]) || dichiarata[k].length !== r[k].length || r[k].some(t=>!dichiarata[k].includes(t))))
        errore('copertura','Pasti richiesti o stati incoerenti');
      if (D !== 7 && !(Math.abs(dichiarata?.kcal_pasti_scelti-p.kcal*r.quota)<=1e-6 &&
          Math.abs(dichiarata?.kcal_resto_giornata-p.kcal*(1-r.quota))<=1e-6))
        errore('copertura','Kcal coperte o restanti incoerenti',dichiarata?.kcal_pasti_scelti,p.kcal*r.quota);
      if (new Set(pasti.map(m=>m.id)).size !== pasti.length) errore('pasti','ID pasto duplicato');
      for (const tipo of r.richiesti)
        if (pasti.filter(m=>m.tipo===tipo).length !== 1) errore('pasti','Pasto mancante o duplicato',tipo);
      const snack = pasti.filter(m=>m.tipo==='spuntino').length;
      if (scelta==='tutti' && r.quota) {
        max('spuntini',snack,regole.has('spuntini') || (p.kcal>=3200 && p.numero_spuntini===3) ? 3 : 2);
        if (p.numero_spuntini != null && snack !== p.numero_spuntini)
          errore('spuntini','Numero diverso dalla scelta',snack,p.numero_spuntini);
      }
      if (spuntiniAggiunti && r.quota) {
        max('spuntini',snack,p.kcal>=3200 ? 3 : 2);
        if (p.kcal>=SOGLIA_ALTA) min('spuntini',snack,2);
      }
      const giorno = totaleVuoto(), energie = {};
      let olio = 0, pane = 0, zuccheri = 0, kcalSnack = 0;
      for (const m of pasti) {
        ctx = {giorno:g,pasto:m.tipo};
        if (m.tipo==='spuntino' ? !(scelta==='tutti' || spuntiniAggiunti) || !r.quota : !r.richiesti.includes(m.tipo)) {
          errore('pasti','Pasto non richiesto',m.tipo);
          continue;
        }
        if (!m.piatti?.length) throw Error('Pasto vuoto');
        const principale = ['pranzo','cena'].includes(m.tipo), gruppi = new Set();
        const fonti = m.piatti.map(d=>idx.piatti.get(d.dish_id));
        const struttura = principale && modello(fonti.map(f=>({slot:f?.meal_slot,ruoli_coperti:f?.ruoli_coperti || []})));
        if (principale && !struttura) errore('modelli','Struttura non riconosciuta');
        let minuti = 0, frutta = 0, olioP = 0, paneP = 0, kcal = 0;
        for (const [j,d] of m.piatti.entries()) {
          ctx.dish_id = d.dish_id;
          const f = fonti[j], base = idx.ingredienti.get(d.dish_id);
          const composta = !f && m.tipo==='colazione' && composizioneColazione(d,idx);
          if (!composta && (!f || !base?.length)) throw Error('Ricetta assente o colazione non valida');
          if (f && (principale ? !['primo','secondo','contorno'].includes(f.meal_slot) : f.meal_slot !== m.tipo))
            errore('pasti','Portata incompatibile',f.meal_slot);
          if (f?.id==='950107bb-00a2-4b6b-9983-b01e4f8c779e' && !categorie.has('glutine'))
            errore('scelte_utente','Pane riservato a chi esclude il glutine');
          if (f && (!Array.isArray(f.attrezzi) || f.attrezzi.some(a=>!attrezzi.has(a))))
            errore('attrezzi','Attrezzi assenti o non disponibili',f.attrezzi);
          if (r.da_portare.includes(m.tipo) && !composta && f.trasportabile !== true)
            errore('trasportabili','Piatto non trasportabile');
          const ids = new Set(d.ingredienti.map(i=>i.food_id));
          if (!ids.size || ids.size !== d.ingredienti.length ||
              (base && (base.length !== ids.size || base.some(i=>!ids.has(i.food_id)))))
            errore('porzioni','Ingredienti alterati o duplicati');
          let massa = 0, scala, olioD = 0, olioBase = 0, pronto = true;
          for (const {food_id:id,grammi:x} of d.ingredienti) {
            const food = idx.alimenti.get(id), cats = idx.categorie[id] || new Set();
            if (!food || !valido(x)) throw Error('Alimento o grammi non validi');
            const gr = gruppoIngrediente(food,cats), ruolo = ruoli[id];
            if (x>0 && (cibi.has(id) || [...cats].some(a=>categorie.has(a))))
              errore('scelte_utente','Alimento escluso',id);
            if (x>0 && (sgraditi.has(id) || [...cats].some(a=>sgraditi.has(a)))) {
              if (!serviti.has(id)) serviti.set(id,new Set());
              serviti.get(id).add(g+m.id);
            }
            massa += x;
            const nominale = base?.find(i=>i.food_id===id)?.grams;
            if (gr==='olio') { olioD += x; olioBase += nominale || 0; }
            else if (nominale>0) {
              scala ??= x/nominale;
              if (Math.abs(x/nominale-scala)>EPS*Math.max(1,scala)) errore('porzioni','Scala incoerente',id);
            } else if (nominale===0 && x>0) errore('porzioni','Ingrediente a base zero aumentato',id);
            const gruppo = composta ? ruolo ?? gr : gr;
            // La colazione assemblata unisce tre porzioni indipendenti (latte, base, frutta).
            if (composta) {
              const nominale = ['latte','yogurt'].includes(ruolo) ? 125 :
                BASI_SECCHE_COLAZIONE.has(ruolo) ? 30 : ruolo==='frutta_fresca' ? 150 : null;
              if (!nominale || ids.size!==3) errore('porzioni','Componente colazione inatteso',id);
              else {
                min('porzioni',x,nominale/2);
                max('porzioni',x,nominale*2);
              }
            }
            const latticino = (composta && ['latte','yogurt'].includes(gruppo)) ||
              (m.tipo==='colazione' && ['latte_soia_it','yogurt_soia_it'].includes(id));
            if (gruppo != null || latticino)
              max('porzioni',x,latticino ? latte : tettoPorzione(gruppo,food,struttura==='piatto_unico',p.kcal));
            if (gr==='pane') paneP += x;
            if (!/\b(succo|succhi|juice)\b/i.test(nomeCibo(food).split(',')[0])) {
              if (gr==='frutta_fresca') frutta += x;
              if (['frutta_fresca','verdura'].includes(gr)) fv += x;
            }
            pronto &&= soglie.interpretazioni.pronti.gruppi.includes(gr) ||
              (m.tipo==='colazione' && BASI_SECCHE_COLAZIONE.has(ruolo)) ||
              /sale|miele|zucchero|cannella|cacao/i.test(food.name_it || '');
            for (const [k,col] of Object.entries(CAMPI)) {
              if (!valido(food[col])) throw Error('Dato nutrizionale assente '+col);
              giorno[k] += x*food[col]/100;
            }
            kcal += x*food.kcal_100g/100;
            if (!valido(food.free_sugar_g_100g)) throw Error('Zuccheri liberi ignoti');
            zuccheri += x*food.free_sugar_g_100g/100;
            for (const k of Object.keys(micro)) {
              if (valido(food[k])) micro[k] += x*food[k]/100;
              else ignoti[k] += x;
            }
          }
          if (base) {
            const pesoBase = base.reduce((a,i)=>a+i.grams,0);
            min('porzioni',massa,pesoBase/2);
            max('porzioni',massa,pesoBase*2);
            max('olio',olioD,olioBase*(scala ?? 0));
            if (principale && ['primo','secondo'].includes(f.meal_slot) && f.ruoli_coperti.includes('proteina_principale')) {
              const gr = gruppoQuota(ricostruisci({dish_id:f.id,slot:f.meal_slot,portion_g:pesoBase},idx),idx);
              if (gr) gruppi.add(gr);
            }
          }
          if (d.porzione_g != null && (!valido(d.porzione_g) || Math.abs(d.porzione_g-massa)>EPS*Math.max(1,massa)))
            errore('porzioni','Peso dichiarato incoerente',d.porzione_g,massa);
          olioP += olioD;
          pronto = composta || (pronto && !/boll|cuoc|cook|boil|roast|heat|toast|forno|griglia|rosol|tosta/i.test(JSON.stringify(f.steps || [])));
          const puoCucinare = cucina.has(g) && p.pasti_casa?.[g]?.cena !== false;
          if (d.avanzo) {
            const origine = preparati.get(d.dish_id);
            if (!origine || g-origine>2) errore('avanzi','Manca preparazione nei due giorni precedenti');
          } else {
            if (!puoCucinare && !pronto && !f.freddo) errore('giorni_cucina','Cottura non consentita');
            if (!pronto) {
              if (!valido(f.prep_min)) throw Error('Tempo di preparazione assente');
              minuti += f.prep_min;
            }
          }
        }
        delete ctx.dish_id;
        for (const gr of gruppi) frequenze[gr] = (frequenze[gr] || 0)+1;
        const limite = budget(m.tipo,g,p);
        max('tempo_pasto',minuti,m.modello==='freddo_veloce' ? Math.min(10,limite) : limite);
        max('frutta_fresca',frutta,225); // REGOLE-PASTI.md, punto 2 (Matteo, 24/12)
        max('olio',olioP,15);
        if (p.kcal>=3300) max('pane',paneP,p.kcal>=4000 ? 90 : 80);
        olio += olioP;
        pane += paneP;
        if (m.tipo==='spuntino') kcalSnack += kcal;
        else energie[m.tipo] = kcal;
      }
      ctx = {giorno:g};
      // Solo al termine del giorno una preparazione può diventare origine di avanzi.
      if (cucina.has(g) && p.pasti_casa?.[g]?.cena !== false)
        for (const m of pasti) for (const d of m.piatti) if (!d.avanzo) preparati.set(d.dish_id,g);
      // Limiti di ogni pasto approvati il 24/12/2026 (REGOLE-PASTI.md, punto 1): prendono il posto del ±20% sulla quota.
      const target = p.kcal*r.quota;
      for (const [tipo,kcal] of Object.entries(energie)) {
        ctx.pasto = tipo;
        const [basso,alto] = limitiPasto(tipo,Math.min(p.kcal,5000),scelta==='tutti' ? snack : null);
        min('calorie_pasto',kcal,basso);
        max('calorie_pasto',kcal,alto);
      }
      delete ctx.pasto;
      fascia('calorie_giorno',giorno.kcal,target,.10);
      min('proteine_minime',giorno.proteine_g,peso*(p.eta>=65 ? 1.1 : .9)*r.quota);
      max('olio',olio,37);
      max('pane',pane,paneGiorno(p.kcal));
      if (r.quota && zuccheri*4>=giorno.kcal*.1-EPS) errore('zuccheri_liberi','Almeno 10% delle kcal giornaliere');
      for (const k of Object.keys(CAMPI)) settimana[k] += giorno[k];
      misure.giorni.push({giorno:g,...giorno,energie,kcalSnack});
    }
    ctx = {};
    misure.frutta_verdura_g = fv;
    // Budget settimanali. Nessun minimo quotidiano aggiuntivo per fibra e vegetali.
    if (D) {
      fascia('calorie_media',settimana.kcal,cal.target_coperto_kcal,.03);
      min('frutta_verdura',fv,400*D);
      min('fibra',settimana.fibra_g,25*D);
      if (settimana.sale_g>=5*D-EPS) errore('sale','Sale al limite o oltre',settimana.sale_g,5*D);
      max('saturi',9*settimana.saturi_g,.10*settimana.kcal);
      for (const [k,v] of Object.entries(obiettivi)) {
        ctx = {campo:k};
        if (foto.origine_offline?.copertura_micronutrienti?.[k]?.stato==='obbligatorio')
          min('micronutrienti',micro[k],v*D);
      }
      ctx = {};
    }
    misure.quote = quote({...p,inizio_settimana:p.inizio_settimana || piano.inizio_settimana},N,D<7);
    for (const [gr,q] of Object.entries(misure.quote)) {
      ctx = {gruppo:gr};
      const n = frequenze[gr] || 0;
      const mancano = Math.max(0,q.min-n);
      if (mancano !== (prova.quoteMinime?.get(gr) || 0)) errore('quote','Minimo o concessione incoerente',n,q.min);
      if (q.max !== null) max('quote',n,q.max);
    }
    ctx = {};
    // Un «non gradito» leggero passa solo come concessione dichiarata, mai nel gradino AB_0.
    for (const [id,volte] of serviti)
      if (piano.gradino?.id==='AB_0' || prova.nonGraditi?.get(id)?.volte !== volte.size)
        errore('concessioni','Alimento non gradito senza dichiarazione corrispondente',id,volte.size);
    for (const id of prova.nonGraditi?.keys() || [])
      if (!serviti.has(id)) errore('concessioni','Alimento non gradito dichiarato ma non servito',id);
    if (!N && prova.quoteMinime?.size) errore('quote','Concessione senza principali');
  } catch (e) {
    errore('formato',e.message);
  }
  return fine();
}
module.exports = {valuta, quote, copertura, scelte, pesiPasti};
