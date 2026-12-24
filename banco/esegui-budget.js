'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {carica, ROOT, sha} = require('./util');
const {genera} = require('./adattatori/python-due-fasi');
const {valuta} = require('./criteri');
const profili = require('./profili.json');

const DATA = '2026-12-14';
const SEME = 101;
const FASCE = {bassa: 10, media: 50, alta: 90};
const CONCESSIONI = ['calorie_media', 'varieta_settimanale', 'olio_minimo', 'modelli',
  'ingrediente_giornaliero', 'spuntini', 'amido_unico'];
const FOTOGRAFIA = require('./catalogo-corrente').fotografiaCorrente();
const DATI = path.join(ROOT, 'generatore-py', 'dati', 'budget');
const FOTO = carica(FOTOGRAFIA);
const SHA = sha(fs.readFileSync(FOTOGRAFIA));

function listino() {
  const base = carica(path.join(DATI, 'prezzi-alimenti.json')).prezzi;
  const aggiornamenti = carica(path.join(DATI, 'aggiornamenti.json'));
  const valori = new Map(Object.entries(base).filter(([, dato]) => !dato.stimato)
    .map(([id, dato]) => [id, dato.eur_per_g]));
  for (const [id, dato] of Object.entries(aggiornamenti)) {
    if (dato.eur_per_g === undefined) valori.delete(id);
    else valori.set(id, dato.eur_per_g);
  }
  return valori;
}

// Chi esclude il glutine ha moltiplicatori suoi: la sua spesa è più alta per forza.
const gruppoDieta = p => (p.vincoli || []).some(v => v.categoria === 'glutine' && v.severita === 'assoluto') ? 'senza_glutine' : null;

function sogliaFascia(profilo, fascia) {
  const {curva, soglie, soglie_diete = {}} = carica(path.join(DATI, 'fasce.json'));
  return (soglie_diete[gruppoDieta(profilo)] ?? soglie)[fascia]*(curva.base+curva.per_1000_kcal*1000/profilo.kcal);
}

function costo(piano, prezzi) {
  let euro = 0;
  const mancanti = new Set();
  for (const giorno of piano.giorni) for (const pasto of giorno.pasti)
    for (const piatto of pasto.piatti) for (const i of piatto.ingredienti) {
      if (!(i.grammi > 0)) continue;
      if (prezzi.has(i.food_id)) euro += prezzi.get(i.food_id) * i.grammi;
      else mancanti.add(i.food_id);
    }
  return {euro, mancanti: [...mancanti].sort()};
}

function percentile(valori, p) {
  assert.ok(valori.length > 1, 'Servono almeno due piani con costo completo');
  const indice = (valori.length - 1) * p / 100;
  const sotto = Math.floor(indice);
  return valori[sotto] + (valori[Math.ceil(indice)] - valori[sotto]) * (indice - sotto);
}

async function esegui(profilo, fascia, file) {
  const t = performance.now();
  const out = await genera({profilo: {...profilo, inizio_settimana: DATA,
    budget_fascia: null, budget_settimanale_eur: null,
    ...(fascia ? {budget_fascia: fascia} : {})}, seme: SEME, fotografia: FOTOGRAFIA});
  const corsa = {out, ms: performance.now() - t};
  fs.writeFileSync(file, JSON.stringify(corsa));
  return corsa;
}

async function misura(dir, prezzi) {
  const righe = [], valori = [];
  for (const profilo of profili) {
    const file = path.join(dir, profilo.id + '.json');
    const {out, ms} = await esegui(profilo, null, file);
    const riga = {profilo: profilo.id, esito: out.esito, ms: Math.round(ms)};
    if (out.esito === 'piano') {
      const risultato = costo(out, prezzi);
      riga.kcal_pianificate_settimana = out.copertura.target_coperto_kcal;
      riga.kcal_menu_settimana = out.giorni.reduce((kcal, giorno) => kcal + giorno.totali.kcal, 0);
      riga.costo_noto_eur = risultato.euro;
      riga.mancanti = risultato.mancanti;
      riga.euro_per_1000_kcal = !risultato.mancanti.length && riga.kcal_pianificate_settimana > 0
        ? risultato.euro * 1000 / riga.kcal_pianificate_settimana
        : null;
      if (riga.euro_per_1000_kcal !== null) valori.push(riga.euro_per_1000_kcal);
    } else riga.motivo = out.motivo.codice + '/' + out.motivo.status;
    righe.push(riga);
    console.log(JSON.stringify(riga));
  }
  valori.sort((a, b) => a - b);
  const punti = valori.length > 1
    ? Object.fromEntries([0, ...Object.values(FASCE), 100].map(p => [p, percentile(valori, p)]))
    : null;
  const soglie = Object.fromEntries(Object.entries(FASCE)
    .map(([fascia, p]) => [fascia, punti ? Math.ceil(punti[p] * 100) / 100 : null]));
  const escluse = righe.filter(riga => riga.euro_per_1000_kcal == null);
  const dati = {stato: 'da_confermare', unita: 'EUR/1000_kcal', settimana: DATA, seme: SEME,
    fotografia_sha256: SHA, profili: righe.length, rapporti_completi: valori.length,
    profili_esclusi: escluse.map(riga => riga.profilo),
    ingredienti_senza_prezzo: [...new Set(escluse.flatMap(riga => riga.mancanti ?? []))].sort(),
    percentili_soglie: FASCE, percentili: punti,
    metodo: 'Interpolazione lineare dei rapporti completi di un solo seme e di una sola settimana. ' +
      'Percentili arrotondati per eccesso al centesimo. Denominatore: kcal pianificate a casa e da portare.',
    soglie};
  fs.writeFileSync(path.join(dir, 'misura-costo-per-kcal.txt'),
    righe.map(r => JSON.stringify(r)).concat(JSON.stringify(dati)).join('\n') + '\n');
  console.log('Misura salvata nella cartella della corsa. fasce.json resta invariato.');
  console.log(dati);
}

function verificaScalaStandard(piano, profilo) {
  const gradino = /^AB_([0-7])$/.exec(piano.gradino?.id);
  assert.ok(gradino && (gradino[1] !== '7' || profilo.kcal >= 3300), 'Gradino fuori scala standard');
  const passo = Number(gradino[1]);
  const attese = new Set(CONCESSIONI.slice(0, passo));
  if (profilo.kcal < 3200 || ![null, undefined, 3].includes(profilo.numero_spuntini)) attese.delete('spuntini');
  const ammesse = new Set(attese);
  if (passo > 0) ammesse.add('non_gradito');
  if ([2, 6, 7].includes(passo)) ammesse.add('quota_minima');
  assert.ok(Array.isArray(piano.concessioni) &&
    piano.concessioni.every(c => ammesse.has(c?.regola)), 'Concessioni fuori scala standard per il gradino');
  const dichiarate = new Set(piano.concessioni.map(c => c.regola));
  assert.ok([...attese].every(regola => dichiarate.has(regola)), 'Concessioni standard del gradino non dichiarate');
}

async function verifica(p, fascia, out, ms, prezzi) {
  assert.ok(ms < 60_000 && out.tempo_ms >= 0 && out.tempo_ms < 60_000, 'Tempo fuori contratto');
  // Il banco "tutti" pianifica sette giorni interi, compresi i pasti da portare.
  const kcalPianificate = p.kcal * 7;
  const limite = sogliaFascia(p, fascia) * kcalPianificate / 1000;
  if (out.esito === 'impossibile') {
    assert.deepEqual(out.giorni, []);
    const m = out.motivo;
    if (m.codice === 'BUDGET_TROPPO_BASSO') {
      assert.equal(out.ricerca_esaurita, true);
      assert.equal(m.status, 'INFEASIBLE');
      assert.ok(m.costo_minimo_eur > m.limite_eur && m.frase && m.frase_en);
      assert.ok(Math.abs(m.limite_eur - limite) < 1e-8);
      assert.equal(typeof m.minimo_dimostrato, 'boolean');
    } else {
      assert.ok(['ricerca_non_conclusa', 'vincoli_in_conflitto',
        'CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI'].includes(m.codice));
      assert.ok(m.status && m.chiusura && m.spiegazione.length);
    }
    return [];
  }
  assert.equal(out.esito, 'piano');
  assert.equal(out.motivo, null);
  verificaScalaStandard(out, p);
  const r = costo(out, prezzi);
  assert.deepEqual(r.mancanti, []);
  assert.equal(out.copertura.target_coperto_kcal, kcalPianificate);
  assert.equal(out.budget_fascia, fascia);
  assert.ok(Math.abs(out.budget_limite_euro_settimana - limite) < 1e-8);
  assert.ok(Math.abs(out.costo_piano_euro_settimana - r.euro) < 1e-8);
  assert.ok(r.euro <= limite + 1e-8, 'Il costo supera la fascia');
  const giudizio = await valuta(out, {...p, inizio_settimana: DATA}, FOTO,
    {percorso_fotografia: FOTOGRAFIA, fotografia_sha256: SHA});
  assert.ok(giudizio.esito === 'PASSA' || giudizio.violazioni.length, 'Piano non valutabile');
  return giudizio.violazioni;
}

async function prova(dir, prezzi) {
  const {unita, soglie: limiti} = carica(path.join(DATI, 'fasce.json'));
  assert.equal(unita, 'EUR/1000_kcal');
  for (const fascia of Object.keys(FASCE)) {
    assert.ok(limiti[fascia] != null, 'Soglia ancora da misurare per la fascia ' + fascia);
    assert.ok(Number.isFinite(limiti[fascia]) && limiti[fascia] > 0,
      'Soglia non valida per la fascia ' + fascia);
  }
  const file = path.join(dir, 'riepilogo-prova.txt');
  const righe = [
    `Fotografia ${path.relative(ROOT, FOTOGRAFIA)} | SHA-256 ${SHA}`,
    `Seme ${SEME} | settimana ${DATA} | filtri: nessuno | soglie ${unita} ${JSON.stringify(limiti)}`,
    'Profilo | fascia | esito | ms a parete | costo euro | motivo | minimo trovato',
  ];
  const salva = testo => {
    righe.push(testo);
    fs.writeFileSync(file, righe.join('\n') + '\n');
    console.log(testo);
  };
  const conti = {};
  for (const fascia of Object.keys(FASCE)) {
    const c = {piani: 0, senza_piano: 0, troppo_basso: 0, minimi_dimostrati: 0, con_concessioni: 0,
      inconclusi: 0, errori: 0, violazioni_salute: 0, max_ms: 0, somma_ms: 0};
    conti[fascia] = c;
    for (const p of profili) {
      const output = path.join(dir, [p.id, fascia].join('-') + '.json');
      try {
        const {out, ms} = await esegui(p, fascia, output);
        c.max_ms = Math.max(c.max_ms, Math.ceil(ms));
        c.somma_ms += ms;
        const violazioni = await verifica(p, fascia, out, ms, prezzi);
        if (violazioni.length) c.violazioni_salute++;
        if (out.esito === 'piano') {
          c.piani++;
          if (out.concessioni.length) c.con_concessioni++;
        } else {
          c.senza_piano++;
          if (out.motivo.codice === 'BUDGET_TROPPO_BASSO') {
            c.troppo_basso++;
            if (out.motivo.minimo_dimostrato) c.minimi_dimostrati++;
          } else if (['UNKNOWN', 'INTERROTTO'].includes(out.motivo.status)) c.inconclusi++;
        }
        salva([p.id, fascia, out.esito, Math.round(ms), out.budget?.costo_eur ?? '',
          out.motivo && out.motivo.codice + '/' + out.motivo.status,
          out.motivo?.costo_minimo_eur ?? '', ...(violazioni.length ? [JSON.stringify(violazioni)] : [])].join(' | '));
      } catch (error) {
        c.errori++;
        salva([p.id, fascia, 'errore', error.message.slice(0, 1000)].join(' | '));
      }
    }
    c.media_ms = Math.round(c.somma_ms / profili.length);
    delete c.somma_ms;
    salva(JSON.stringify({fascia, ...c}));
  }
  salva(JSON.stringify(conti));
  if (Object.values(conti).some(c => c.errori || c.violazioni_salute)) process.exitCode = 1;
}

async function main() {
  const [modo, cartella, ...resto] = process.argv.slice(2);
  assert.ok(!resto.length && (!modo || ['--misura', '--misura-costo-per-kcal', '--prova'].includes(modo)),
    'Uso: node banco/esegui-budget.js [--misura-costo-per-kcal|--misura|--prova] [cartella-temporanea]');
  const base = cartella ? path.resolve(cartella) : os.tmpdir();
  assert.ok(base !== ROOT && !base.startsWith(ROOT + path.sep), 'Usa una cartella per i JSON fuori dal repo.');
  fs.mkdirSync(base, {recursive: true});
  const dir = fs.mkdtempSync(path.join(base, 'quadrio-budget-'));
  console.log('JSON delle corse in ' + dir);
  process.env.QUADRIO_CALENDARIO_SCELTA = 'tutti';
  const prezzi = listino();
  if (modo === '--misura' || modo === '--misura-costo-per-kcal') await misura(dir, prezzi);
  else await prova(dir, prezzi);
}

if (require.main === module) {
  main().catch(error => {
    console.error(error);
    process.exitCode = 1;
  });
}

module.exports = {verificaScalaStandard, listino, costo, gruppoDieta, sogliaFascia};
