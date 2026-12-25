'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {carica, ROOT, sha} = require('./util');
const {fotografiaCorrente} = require('./catalogo-corrente');
const {datiProfilo} = require('./client-memoria');
const {indici} = require('./catalogo');
const {copertura} = require('./criteri-calendario');
const {limitiPasto} = require('./regole-pasti');
const profili = require('./profili.json');

const PROFILI = ['P01','P02','P04','P05','P08','P10','P12','P16','P19','P23','P28','P30'];
const SEMI = [101, 202, 303];
const GRUPPI = [[6], [4, 6], [2, 4, 6]];
const OGGI = 1;
const PRINCIPALI = ['colazione', 'pranzo', 'cena'];
const LIMITE_MS = 60_000;
const CARTELLA = path.join(__dirname, 'risultati', '2026-12-19-blocco5-sgarro');

function python(modulo, richiesta) {
  const inizio = performance.now();
  const raw = execFileSync(path.join(ROOT, 'generatore-py/.venv/bin/python'),
    ['-B', '-m', 'quadrio_gen.' + modulo], {
      input: JSON.stringify(richiesta), cwd: ROOT, encoding: 'utf8', timeout: LIMITE_MS,
      maxBuffer: 4 * 1024 * 1024, env: {PATH: process.env.PATH, TZ: 'Europe/Rome', PYTHONPATH: 'generatore-py'},
    });
  const out = JSON.parse(raw);
  const parete = performance.now() - inizio;
  assert.ok(parete < LIMITE_MS && Number.isFinite(out.tempo_ms) && out.tempo_ms >= 0
    && out.tempo_ms < LIMITE_MS, 'Tempo fuori contratto');
  return {out, parete};
}

function energia(pasto, alimenti) {
  return pasto.piatti.flatMap(p => p.ingredienti)
    .reduce((kcal, i) => kcal + alimenti.get(i.food_id).kcal_100g * i.grammi / 100, 0);
}

function verificaQuota(effettive, quota, tolleranza, contesto) {
  assert.ok(Math.abs(effettive - quota) <= tolleranza * quota + 1e-7,
    contesto + ' fuori fascia: ' + effettive + ' kcal per una quota di ' + quota);
}

function verificaSpesa(base, nuovo, delta) {
  const saldo = new Map(), visti = new Set();
  const aggiungi = (id, grammi) => saldo.set(id, (saldo.get(id) || 0) + grammi);
  for (const [piano, segno] of [[base, 1], [nuovo, -1]]) {
    for (const giorno of piano.giorni) for (const pasto of giorno.pasti)
      for (const piatto of pasto.piatti) for (const i of piatto.ingredienti)
        aggiungi(i.food_id, segno * i.grammi);
  }
  for (const [chiave, segno] of [['aggiunti', 1], ['tolti', -1]]) {
    assert.ok(Array.isArray(delta[chiave]));
    for (const {food_id, grammi} of delta[chiave]) {
      assert.ok(saldo.has(food_id) && !visti.has(food_id) && Number.isFinite(grammi) && grammi > 0);
      visti.add(food_id);
      aggiungi(food_id, segno * grammi);
    }
  }
  assert.ok([...saldo.values()].every(g => Math.abs(g) <= 1e-7), 'Saldo della spesa errato');
}

function piattiModificabili(piano, giorni) {
  return piano.giorni.slice(OGGI + 1).flatMap(g => g.pasti
    .filter(m => m.id !== 'cena' || !giorni.includes(g.giorno - 1))
    .flatMap(m => m.piatti.map(p => JSON.stringify([g.giorno, m.id, p.dish_id]))));
}

/** Quota di ogni giorno con le quote misurate (Fase 2, punto 3); le cene libere non contano. */
function quoteGiorni(base, giorni, profilo) {
  const stati = Object.fromEntries(base.copertura.giorni.map((g, i) => [g.giorno, Object.fromEntries(PRINCIPALI.map(pasto =>
    [pasto, giorni.includes(i) && pasto === 'cena' ? 'fuori' : g.richiesti.includes(pasto) ? 'a_casa' : 'non_richiesto']))]));
  return copertura({...profilo, calendario: {stati}}, base.copertura.scelta, base.copertura.quota_pasti === 'minima')
    .giorni.map(g => g.quota);
}

function verifica(base, out, giorni, profilo, alimenti) {
  const {kcal} = profilo;
  if (out.esito === 'nessun_piano') {
    const m = out.motivo;
    assert.ok(['VINCOLI_INCOMPATIBILI', 'ricerca_non_conclusa'].includes(m.codice)
      && giorni.includes(m.giorno) && m.pasto === 'cena' && m.stato === 'libero'
      && [m.frase, m.frase_en, m.status].every(s => typeof s === 'string' && s.trim())
      && !Object.hasOwn(out, 'piano'), 'Motivo incompleto o esito incoerente');
    if (m.codice === 'VINCOLI_INCOMPATIBILI') assert.equal(m.status, 'INFEASIBLE');
    return;
  }
  assert.equal(out.esito, 'piano', JSON.stringify(out.motivo));
  assert.equal(out.motivo, null);
  assert.deepEqual(out.registrati, []);
  const nuovo = out.piano;
  assert.equal(nuovo.esito, 'piano');
  assert.equal(nuovo.seme, base.seme);
  assert.equal(nuovo.giorni.length, 7);
  assert.equal(nuovo.copertura.giorni.length, 7);
  assert.equal(JSON.stringify(nuovo.giorni.slice(0, OGGI + 1)),
    JSON.stringify(base.giorni.slice(0, OGGI + 1)), 'Giorni fissi modificati');

  let coperta = 0, pastiPrincipali = 0;
  const quote = quoteGiorni(base, giorni, profilo);
  for (const [indice, cop] of nuovo.copertura.giorni.entries()) {
    const libero = giorni.includes(indice);
    const prima = base.copertura.giorni[indice];
    const richiesti = prima.richiesti.filter(p => p !== 'cena' || !libero);
    const quota = quote[indice];
    assert.deepEqual(cop.libero, libero ? ['cena'] : []);
    assert.deepEqual(cop.richiesti, richiesti);
    for (const stato of ['fuori', 'non_richiesto', 'da_portare']) {
      assert.deepEqual(cop[stato], prima[stato].filter(p => p !== 'cena' || !libero));
    }
    assert.equal(cop.giorno, indice + 1);
    assert.ok(Math.abs(cop.quota - quota) <= 1e-9);
    coperta += quota;
    pastiPrincipali += richiesti.filter(p => p !== 'colazione').length;
    const g = nuovo.giorni[indice];
    assert.equal(g.giorno, indice + 1);
    assert.deepEqual(g.pasti.filter(m => PRINCIPALI.includes(m.id)).map(m => m.id).sort(),
      [...richiesti].sort());
    if (indice <= OGGI) continue;
    // Limiti di ogni pasto (REGOLE-PASTI.md, punto 1) al posto del ±20%: valgono in ogni giorno, anche in quelli interi.
    const spuntini = base.copertura.scelta === 'tutti' ? g.pasti.filter(m => m.tipo === 'spuntino').length : null;
    const valori = g.pasti.map(m => {
      const k = energia(m, alimenti);
      const [basso, alto] = limitiPasto(m.tipo, Math.min(kcal, 5000), spuntini);
      assert.ok(k >= basso - 1e-7 && k <= alto + 1e-7,
        'Giorno ' + g.giorno + ', ' + m.id + ' fuori dai limiti: ' + k + ' kcal, limiti ' + basso + '-' + alto);
      return k;
    });
    verificaQuota(valori.reduce((n, k) => n + k, 0), kcal * quota, .03, 'Giorno ' + g.giorno);
  }
  assert.ok(Math.abs(nuovo.copertura.D - coperta) <= 1e-9);
  assert.equal(nuovo.copertura.N, pastiPrincipali);
  assert.ok(Math.abs(nuovo.copertura.target_coperto_kcal - kcal * coperta) <= 1e-7);
  assert.equal(nuovo.copertura.scelta, base.copertura.scelta);
  const primaIds = piattiModificabili(base, giorni);
  const dopoIds = new Set(piattiModificabili(nuovo, giorni));
  assert.equal(out.piatti_totali_modificabili, primaIds.length);
  assert.equal(out.piatti_invariati, primaIds.filter(id => dopoIds.has(id)).length);
  verificaSpesa(base, nuovo, out.differenza_spesa);
}

function esegui() {
  const fotografia = fotografiaCorrente();
  const fotografia_sha256 = sha(fs.readFileSync(fotografia));
  const {alimenti} = indici(carica(fotografia));
  fs.mkdirSync(CARTELLA, {recursive: true});
  const file = path.join(CARTELLA, 'riepilogo-prova.txt');
  const righe = [
    'Fotografia ' + path.relative(ROOT, fotografia) + ' (' + fotografia_sha256 + ')',
    'Profili ' + PROFILI.join(', ') + ' | Semi ' + SEMI.join(', ') + ' | Giorni ' + JSON.stringify(GRUPPI),
  ];
  const salva = riga => {
    righe.push(riga);
    fs.writeFileSync(file, righe.join('\n') + '\n');
    console.log(riga);
  };
  const conti = {basi: 0, corse: 0, piano: 0, nessun_piano: 0, violazioni: 0};
  const perNumero = GRUPPI.map(() => ({piano: 0, nessun_piano: 0}));
  let max = 0, baseMax = 0;
  try {
    for (const id of PROFILI) for (const seme of SEMI) {
      const profilo = {...profili.find(p => p.id === id), inizio_settimana: '2026-12-14'};
      const {kcal, protein_g_min} = datiProfilo(profilo).energy_targets[0];
      const richiesta = {profilo, kcal, fotografia, fotografia_sha256};
      let fase = 'base';
      try {
        const {out: base, parete} = python('due_fasi_calcio', {...richiesta, seme, protein_g_min});
        assert.equal(base.esito, 'piano', JSON.stringify(base.motivo));
        conti.basi++;
        baseMax = Math.max(baseMax, parete);
        for (const giorni of GRUPPI) {
          fase = giorni.length + ' sgarri';
          const {out, parete: ms} = python('sgarro', {...richiesta, piano_corrente: base, giorni, oggi: OGGI});
          conti.corse++;
          verifica(base, out, giorni, {...profilo, kcal}, alimenti);
          conti[out.esito]++;
          perNumero[giorni.length - 1][out.esito]++;
          max = Math.max(max, ms);
          salva([id, seme, fase, out.esito, Math.round(ms) + ' ms', out.motivo?.codice].filter(Boolean).join(' | '));
        }
      } catch (e) {
        conti.violazioni++;
        salva([id, seme, fase, 'violazione', e.message.slice(0, 500)].join(' | '));
        throw e;
      }
    }
    assert.equal(conti.corse, PROFILI.length * SEMI.length * GRUPPI.length);
  } finally {
    salva(JSON.stringify({...conti, perNumero, max_ms: Math.ceil(max), base_max_ms: Math.ceil(baseMax)}));
  }
}

try {
  esegui();
} catch (e) {
  console.error(e.message);
  process.exitCode = 1;
}
