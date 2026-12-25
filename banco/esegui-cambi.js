'use strict';

const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {parseArgs} = require('node:util');
const {carica, ROOT, sha} = require('./util');
const {fotografiaCorrente} = require('./catalogo-corrente');
const {datiProfilo} = require('./client-memoria');
const {valuta: valutaAB, soglieMicro} = require('./criteri-ab');
const {valuta: valutaCalendario, copertura} = require('./criteri-calendario');
const {limitiPasto} = require('./regole-pasti');
const {indici} = require('./catalogo');
const {giudicaCalcio} = require('./avviso-calcio');
const profili = require('./profili.json');

const PROFILI = ['P01','P02','P04','P05','P08','P10','P12','P16','P19','P23','P28','P30'];
const SEMI = ['101','202','303'];
const CAMBI = [{giorno: 2, pasto: 'cena', oggi: 1}, {giorno: 5, pasto: 'cena', oggi: 1}];

function selezione(valore, ammessi) {
  const voci = valore === undefined ? ammessi : valore.split(',');
  if (new Set(voci).size !== voci.length || voci.some(v => !ammessi.includes(v))) {
    throw new Error('Selezione non valida: ' + valore);
  }
  return voci;
}

function python(modulo, richiesta, timeout) {
  const inizio = performance.now();
  const raw = execFileSync(path.join(ROOT, 'generatore-py/.venv/bin/python'),
    ['-B', '-m', 'quadrio_gen.' + modulo], {
      input: JSON.stringify(richiesta), cwd: ROOT, encoding: 'utf8', timeout,
      maxBuffer: 4 * 1024 * 1024, env: {PATH: process.env.PATH, TZ: 'Europe/Rome', PYTHONPATH: 'generatore-py'},
    });
  return {out: JSON.parse(raw), parete_ms: performance.now() - inizio};
}

const valide = n => Number.isFinite(n) && n >= 0;
const testo = s => typeof s === 'string' && s.trim().length > 0;
const stessiByte = (a,b) => JSON.stringify(a) === JSON.stringify(b);
const somma = (m,k,n) => m.set(k, (m.get(k) || 0) + n);
const blocchiAB = new Set(['calorie','calorie_media','quote','micronutrienti']);

function spesa(piano) {
  const grammi = new Map();
  for (const giorno of piano.giorni) for (const pasto of giorno.pasti)
    for (const piatto of pasto.piatti) for (const i of piatto.ingredienti) somma(grammi, i.food_id, i.grammi);
  return grammi;
}

function verificaSpesa(prima, dopo, delta) {
  const atteso = spesa(dopo), effettivo = spesa(prima), visti = new Set();
  for (const [k, segno] of [['aggiunti', 1], ['tolti', -1]]) {
    for (const {food_id, grammi} of delta[k]) {
      if (visti.has(food_id) || !testo(food_id) || !valide(grammi) || grammi === 0) return false;
      visti.add(food_id);
      somma(effettivo, food_id, segno * grammi);
    }
  }
  return [...new Set([...atteso.keys(), ...effettivo.keys()])]
    .every(id => Math.abs((atteso.get(id) || 0) - (effettivo.get(id) || 0)) <= 1e-7);
}

function idsModificabili(piano, {oggi, giorno, pasto}) {
  return new Set(piano.giorni.flatMap(g => g.giorno <= oggi+1 ? [] : g.pasti
    .filter(m => g.giorno !== giorno+1 || m.id !== pasto)
    .flatMap(m => m.piatti.map(d => JSON.stringify([g.giorno, m.id, d.dish_id])))));
}

function calendarioCambiato(base, cambio, profilo) {
  const stati = {};
  for (const g of base.copertura.giorni) {
    stati[g.giorno] = Object.fromEntries(['colazione','pranzo','cena'].map(pasto => [pasto,
      g.giorno === cambio.giorno+1 && pasto === cambio.pasto ? 'fuori' :
        ['fuori','non_richiesto','da_portare'].find(s => g[s].includes(pasto)) || 'a_casa']));
  }
  return {scelta: base.copertura.scelta, giorni_cucina: profilo.giorni_cucina, stati};
}

async function verifica(base, {out, parete_ms}, cambio, profilo, foto, idx) {
  const violazioni = [];
  const errore = (criterio, messaggio, extra) => violazioni.push({criterio, messaggio, ...extra});
  if (!valide(out.tempo_ms) || out.tempo_ms >= 60_000 || parete_ms >= 60_000) {
    errore('tempo', 'Il cambio deve terminare in meno di 60 s');
  }
  const r = {...cambio, esito: out.esito, parete_ms: Math.round(parete_ms), violazioni};
  if (out.esito === 'nessun_piano') {
    const m = out.motivo;
    if (!m || !['VINCOLI_INCOMPATIBILI','ricerca_non_conclusa'].includes(m.codice)
        || !testo(m.frase) || !testo(m.frase_en) || m.giorno !== cambio.giorno
        || m.pasto !== cambio.pasto || m.stato !== 'fuori' || Object.hasOwn(out, 'piano')) {
      errore('esito', 'Motivo incompleto o esito incoerente');
    }
    r.motivo = m?.codice;
    return r;
  }
  if (out.esito !== 'piano' || out.piano?.esito !== 'piano' || out.motivo !== null || out.registrato !== null) {
    errore('esito', 'Su una richiesta valida serve un piano o un motivo per cui manca');
    return r;
  }
  const dopo = out.piano;
  const fissi = p => p.giorni.filter(g => g.giorno <= cambio.oggi+1);
  if (!stessiByte(fissi(base), fissi(dopo))) errore('passato', 'Giorni fissi modificati');
  if (dopo.giorni.find(g => g.giorno === cambio.giorno+1).pasti.some(m => m.id === cambio.pasto)) {
    errore('fuori', 'Il pasto fuori contiene piatti');
  }
  const primaIds = idsModificabili(base, cambio), dopoIds = idsModificabili(dopo, cambio);
  const invariati = [...primaIds].filter(id => dopoIds.has(id)).length;
  if (out.piatti_invariati !== invariati || out.piatti_totali_modificabili !== primaIds.size) {
    errore('piatti_invariati', 'Conteggio diverso dal riscontro tra i due piani');
  }
  Object.assign(r, {piatti_invariati: invariati, piatti_totali_modificabili: primaIds.size,
    quota_invariata: primaIds.size ? invariati/primaIds.size : null});
  if (!verificaSpesa(base, dopo, out.differenza_spesa)) errore('spesa', 'Il saldo non dà la nuova lista');
  const calendario = calendarioCambiato(base, cambio, profilo);
  const p = {...profilo, calendario, inizio_settimana: base.inizio_settimana,
    pranzo_fuori_giorni: Object.keys(calendario.stati).map(Number)
      .filter(g => calendario.stati[g].pranzo === 'da_portare')};
  const verificaCal = valutaCalendario(p, calendario.scelta, dopo, foto, parete_ms);
  // Le calorie qui si misurano sulla parte modificabile. Il calendario
  // ordinario usa tutte le righe, compresi i pasti ormai fissi.
  // Il calcio è giudicato qui sotto: togliendo un pasto può restare basso, ma solo con l'avviso.
  violazioni.push(...verificaCal.violazioni.filter(v => !['calorie_media','calorie_pasto','calorie_giorno'].includes(v.criterio)
    && !(v.criterio === 'micronutrienti' && v.campo === 'calcium_mg_100g')));
  const calcio = giudicaCalcio(dopo, verificaCal.misure.micro.calcium_mg_100g, soglieMicro(p).calcium_mg_100g * verificaCal.misure.D);
  if (calcio.errore) errore('calcio', calcio.errore);
  r.avviso_calcio = calcio.avviso && !calcio.errore;
  const verificaAB = await valutaAB(dopo, p, foto);
  violazioni.push(...verificaAB.violazioni.filter(v => !blocchiAB.has(v.criterio)
    && v.messaggio !== 'Quota minima dichiarata diversa dal ricalcolo'
    && !(v.giorno === cambio.giorno+1 && (['fibra','frutta_verdura','proteine_minime'].includes(v.criterio)
      || v.messaggio === 'Pasto obbligatorio assente'))));
  // Il cambio nasce da settimane intere: vale la quota centrale, con gli spuntini.
  const cop = copertura(p, calendario.scelta);
  for (const g of dopo.giorni.filter(g => g.giorno > cambio.oggi+1)) {
    const obiettivo = p.kcal * cop.giorni.find(r => r.giorno === g.giorno).quota;
    const kcal = g.pasti.flatMap(m => m.piatti).flatMap(d => d.ingredienti)
      .reduce((tot,i) => tot + idx.alimenti.get(i.food_id).kcal_100g * i.grammi / 100, 0);
    if (Math.abs(kcal-obiettivo) > .03*obiettivo + 1e-7) {
      errore('calorie_modificabili', 'Fuori dal ±3% dei pasti scelti nel giorno', {giorno:g.giorno, kcal, obiettivo});
    }
    if (g.giorno === cambio.giorno+1) {
      const spuntini = calendario.scelta === 'tutti' ? g.pasti.filter(m => m.tipo === 'spuntino').length : null;
      const energia = verificaCal.misure.giorni.find(m => m.giorno === g.giorno)?.energie || {};
      for (const [pasto, valore] of Object.entries(energia)) {
        // Limiti di ogni pasto (REGOLE-PASTI.md, punto 1) al posto del ±20% sulla quota, come in criteri-calendario.js.
        const [basso, alto] = limitiPasto(pasto, Math.min(p.kcal, 5000), spuntini);
        if (valore < basso - 1e-7 || valore > alto + 1e-7) {
          errore('calorie_pasto', 'Fuori dai limiti del pasto', {giorno:g.giorno, pasto, valore, basso, alto});
        }
      }
    }
  }
  return r;
}

async function esegui() {
  const {values} = parseArgs({options: {profili: {type:'string'}, semi: {type:'string'}}});
  const config = {profili: selezione(values.profili, PROFILI), semi: selezione(values.semi, SEMI).map(Number)};
  const fotografia = fotografiaCorrente(), foto = carica(fotografia), idx = indici(foto);
  const fotografia_sha256 = sha(fs.readFileSync(fotografia));
  const file = path.join(__dirname, 'risultati', 'cambi-' + new Date().toISOString().replaceAll(':','-') + '.json');
  const rapporto = {config, fotografia: path.relative(ROOT, fotografia), fotografia_sha256, corse: []};
  console.log(file);
  for (const id of config.profili) for (const seme of config.semi) {
    const profilo = {...profili.find(p => p.id === id), inizio_settimana: '2026-12-14'};
    const {kcal, protein_g_min} = datiProfilo(profilo).energy_targets[0];
    const richiesta = {profilo, seme, kcal, protein_g_min, fotografia, fotografia_sha256};
    const corsa = {profilo: id, seme, cambi: []};
    try {
      const base = python('due_fasi_calcio', richiesta, 62_000);
      corsa.base = {esito: base.out.esito, parete_ms: Math.round(base.parete_ms)};
      if (base.out.esito !== 'piano') {
        corsa.base.motivo = base.out.motivo?.codice;
        corsa.errore = 'Piano base assente';
      } else {
        const valutazione = await valutaAB(base.out, {...profilo, kcal}, foto);
        corsa.base.violazioni = valutazione.violazioni;
        for (const cambio of CAMBI) {
          try {
            const risultato = python('cambio_pasto',
              {profilo, kcal, fotografia, fotografia_sha256, piano_corrente: base.out, ...cambio}, 60_000);
            corsa.cambi.push(await verifica(base.out, risultato, cambio, {...profilo, kcal}, foto, idx));
          } catch (e) {
            corsa.cambi.push({...cambio, violazioni: [{criterio:'esecuzione', messaggio:e.message.slice(0, 500)}]});
          }
        }
      }
    } catch (e) {
      corsa.errore = e.message.slice(0, 500);
    }
    rapporto.corse.push(corsa);
    const cambi = rapporto.corse.flatMap(c => c.cambi);
    rapporto.totali = {basi: rapporto.corse.length, cambi: cambi.length,
      piani: cambi.filter(c => c.esito === 'piano').length,
      accettati_con_avviso_calcio: cambi.filter(c => c.avviso_calcio).length,
      nessun_piano: cambi.filter(c => c.esito === 'nessun_piano').length,
      violazioni: rapporto.corse.reduce((n,c) => n + Number(Boolean(c.errore)) + (c.base?.violazioni?.length || 0)
        + c.cambi.reduce((nc,x) => nc + x.violazioni.length, 0), 0)};
    fs.writeFileSync(file, JSON.stringify(rapporto, null, 2) + '\n');
    console.log(id, seme, corsa.base?.esito, ...corsa.cambi.map(c =>
      [c.esito, c.parete_ms, c.quota_invariata, c.violazioni.length].join('/')), corsa.errore || '');
  }
  if (rapporto.totali.violazioni) process.exitCode = 1;
}

esegui().catch(e => { console.error(e); process.exitCode = 1; });
