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
const FOTOGRAFIA = path.join(__dirname, 'catalogo', '2026-12-18-lancio-italia.json');
const DATI = path.join(ROOT, 'generatore-py', 'dati', 'budget');
const RISULTATI = path.join(__dirname, 'risultati', '2026-12-19-blocco6-budget');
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
    ...(fascia ? {budget_fascia: fascia} : {})}, seme: SEME, fotografia: FOTOGRAFIA});
  const corsa = {out, ms: performance.now() - t};
  fs.writeFileSync(file, JSON.stringify(corsa));
  return corsa;
}

async function misura(dir, prezzi) {
  const righe = [], valori = [];
  for (const profilo of profili) {
    const file = path.join(dir, profilo.id + '.json');
    const {out, ms} = fs.existsSync(file) ? carica(file) : await esegui(profilo, null, file);
    const riga = {profilo: profilo.id, esito: out.esito, ms: Math.round(ms)};
    if (out.esito === 'piano') {
      const risultato = costo(out, prezzi);
      riga.costo_noto_eur = risultato.euro;
      riga.mancanti = risultato.mancanti;
      if (!risultato.mancanti.length) valori.push(risultato.euro);
    } else riga.motivo = out.motivo.codice + '/' + out.motivo.status;
    righe.push(riga);
    console.log(JSON.stringify(riga));
  }
  valori.sort((a, b) => a - b);
  const punti = Object.fromEntries([0, ...Object.values(FASCE), 100].map(p => [p, percentile(valori, p)]));
  const limiti = Object.fromEntries(Object.entries(FASCE)
    .map(([fascia, p]) => [fascia, Math.ceil(punti[p] * 100) / 100]));
  const dati = {stato: 'Da confermare con Matteo', settimana: DATA, seme: SEME,
    profili: righe.length, costi_completi: valori.length, percentili_eur: punti,
    metodo: 'Interpolazione lineare dei costi completi, arrotondamento del tetto al centesimo superiore',
    limiti_eur: limiti};
  fs.writeFileSync(path.join(DATI, 'fasce.json'), JSON.stringify(dati, null, 2) + '\n');
  fs.writeFileSync(path.join(RISULTATI, 'misura-senza-budget.txt'),
    righe.map(r => JSON.stringify(r)).concat(JSON.stringify(dati)).join('\n') + '\n');
  console.log(dati);
}

async function verifica(p, fascia, out, ms, prezzi, limiti) {
  assert.ok(ms < 60_000 && out.tempo_ms >= 0 && out.tempo_ms < 60_000, 'Tempo fuori contratto');
  if (out.esito === 'impossibile') {
    assert.deepEqual(out.giorni, []);
    const m = out.motivo;
    if (m.codice === 'BUDGET_TROPPO_BASSO') {
      assert.equal(out.ricerca_esaurita, true);
      assert.equal(m.status, 'INFEASIBLE');
      assert.ok(m.costo_minimo_eur > m.limite_eur && m.frase && m.frase_en);
      assert.equal(m.limite_eur, limiti[fascia]);
      assert.equal(typeof m.minimo_dimostrato, 'boolean');
    } else if (m.codice === 'BUDGET_RICHIEDE_CONCESSIONI') {
      assert.equal(out.ricerca_esaurita, true);
      assert.equal(out.stato_ricerca, 'impossibilita_dimostrata');
      assert.equal(m.status, 'INFEASIBLE');
      assert.ok(m.frase && m.frase_en);
      assert.equal(m.costo_minimo_eur, undefined);
    } else {
      assert.ok(['ricerca_non_conclusa', 'vincoli_in_conflitto',
        'CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI'].includes(m.codice));
      assert.ok(m.status && m.chiusura && m.spiegazione.length);
    }
    return [];
  }
  assert.equal(out.esito, 'piano');
  assert.equal(out.motivo, null);
  assert.deepEqual(out.concessioni, []);
  assert.equal(out.gradino.id, 'AB_0');
  const r = costo(out, prezzi);
  assert.deepEqual(r.mancanti, []);
  assert.equal(out.budget.fascia, fascia);
  assert.equal(out.budget.quota_calorie, 1);
  assert.equal(out.budget.limite_eur, limiti[fascia]);
  assert.ok(Math.abs(out.budget.costo_eur - r.euro) < 1e-8);
  assert.ok(r.euro <= limiti[fascia] + 1e-8, 'Il costo supera la fascia');
  const giudizio = await valuta(out, {...p, inizio_settimana: DATA}, FOTO,
    {percorso_fotografia: FOTOGRAFIA, fotografia_sha256: SHA});
  assert.ok(giudizio.esito === 'PASSA' || giudizio.violazioni.length, 'Piano non valutabile');
  return giudizio.violazioni;
}

async function prova(dir, prezzi) {
  const {limiti_eur: limiti} = carica(path.join(DATI, 'fasce.json'));
  const file = path.join(RISULTATI, 'riepilogo-prova.txt');
  const righe = [
    `Fotografia ${path.relative(ROOT, FOTOGRAFIA)} | SHA-256 ${SHA}`,
    `Seme ${SEME} | settimana ${DATA} | filtri: nessuno | limiti ${JSON.stringify(limiti)}`,
    'Profilo | fascia | esito | ms a parete | costo euro | motivo | minimo trovato',
  ];
  const salva = testo => {
    righe.push(testo);
    fs.writeFileSync(file, righe.join('\n') + '\n');
    console.log(testo);
  };
  const conti = {};
  for (const fascia of Object.keys(FASCE)) {
    const c = {piani: 0, senza_piano: 0, troppo_basso: 0, minimi_dimostrati: 0, concessioni: 0,
      inconclusi: 0, errori: 0, violazioni_salute: 0, max_ms: 0, somma_ms: 0};
    conti[fascia] = c;
    for (const p of profili) {
      const output = path.join(dir, [p.id, fascia].join('-') + '.json');
      try {
        const {out, ms} = fs.existsSync(output) ? carica(output) : await esegui(p, fascia, output);
        c.max_ms = Math.max(c.max_ms, Math.ceil(ms));
        c.somma_ms += ms;
        const violazioni = await verifica(p, fascia, out, ms, prezzi, limiti);
        if (violazioni.length) c.violazioni_salute++;
        if (out.esito === 'piano') c.piani++;
        else {
          c.senza_piano++;
          if (out.motivo.codice === 'BUDGET_TROPPO_BASSO') {
            c.troppo_basso++;
            if (out.motivo.minimo_dimostrato) c.minimi_dimostrati++;
          } else if (out.motivo.codice === 'BUDGET_RICHIEDE_CONCESSIONI') c.concessioni++;
          else if (['UNKNOWN', 'INTERROTTO'].includes(out.motivo.status)) c.inconclusi++;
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
  assert.ok(!resto.length && (!modo || ['--misura', '--prova'].includes(modo)),
    'Uso: node banco/esegui-budget.js [--misura|--prova] [cartella-temporanea]');
  const dir = cartella ? path.resolve(cartella) : fs.mkdtempSync(path.join(os.tmpdir(), 'quadrio-budget-'));
  assert.ok(dir !== ROOT && !dir.startsWith(ROOT + path.sep), 'Usa una cartella per i JSON fuori dal repo.');
  fs.mkdirSync(dir, {recursive: true});
  fs.mkdirSync(RISULTATI, {recursive: true});
  console.log('JSON delle corse in ' + dir);
  process.env.QUADRIO_CALENDARIO_SCELTA = 'tutti';
  const prezzi = listino();
  if (modo === '--misura') await misura(dir, prezzi);
  else await prova(dir, prezzi);
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
