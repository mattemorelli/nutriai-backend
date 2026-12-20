'use strict';
// Blocco 7 (parti C e D): mini-banco di 12 profili, ognuno con un vincolo allergenico e un testo Other.
// Controllo indipendente dal generatore: gli alimenti vietati si ricavano qui dalla fotografia (tag di
// categorie_alimenti e nomi), non dal codice Python. Zero violazioni, ogni esito nel contratto.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {ROOT, sha} = require('./util');
const {fotografiaCorrente} = require('./catalogo-corrente');
const {datiProfilo} = require('./client-memoria');
const profili = require('./profili.json');

const CONTENUTE = {carne_rossa: ['maiale'], latticini: ['lattosio']};
const ALIAS = {latte: 'proteine_latte'};
// profilo, vincolo allergenico, testo Other, espressione sui nomi degli alimenti che il testo deve togliere.
const PROVE = [
  ['P01', 'crostacei', 'niente funghi e coriandolo', /^(funghi|coriandolo)/i],
  ['P02', 'uova', 'allergico alle pesche', /^pesche/i],
  ['P03', 'pesce', 'no peperoni e cipolla cruda', /^(peperone|cipolla|cipolle)/i],
  ['P05', 'soia', 'niente broccoli, latte di cocco', /^broccoli/i],
  ['P08', 'frutta_guscio', 'I hate cilantro', /^coriandolo/i],
  ['P10', 'sedano', 'no mushrooms', /^funghi/i],
  ['P11', 'sesamo', 'niente melanzane e zucchine', /^(melanzane|zucchina)/i],
  ['P16', 'solfiti', 'niente piccante', /^(peperoncino|curry)/i],
  ['P19', 'molluschi', 'olio di arachide', null],
  ['P24', 'latte', 'niente carote', /^carota/i],
  ['P28', 'arachidi', 'no kimchi', null],
  ['P33', 'glutine', 'no onions', /^(cipolle|cipolla)/i],
];
const SEME = 101;
const CARTELLA = path.join(__dirname, 'risultati', '2026-12-20-blocco7');

function python(richiesta) {
  const inizio = performance.now();
  const raw = execFileSync(path.join(ROOT, 'generatore-py/.venv/bin/python'), ['-B', '-m', 'quadrio_gen.due_fasi_calcio'], {
    input: JSON.stringify(richiesta), cwd: ROOT, encoding: 'utf8', timeout: 70_000, maxBuffer: 8 * 1024 * 1024,
    env: {PATH: process.env.PATH, TZ: 'Europe/Rome', PYTHONPATH: 'generatore-py'},
  });
  return {out: JSON.parse(raw), parete: performance.now() - inizio};
}

function vietati(foto, categoria, nomeRegex) {
  const cat = ALIAS[categoria] || categoria;
  const codici = new Set([cat, ...(CONTENUTE[cat] || [])]);
  const {foods, categorie_alimenti: tag} = Object.fromEntries(Object.entries(foto.tabelle).map(([k, v]) => [k, v.righe]));
  const perCategoria = new Set(tag.filter(r => codici.has(r.categoria)).map(r => r.food_id));
  const perNome = new Set(nomeRegex ? foods.filter(f => nomeRegex.test(f.name_it || f.name)).map(f => f.id) : []);
  return {perCategoria, perNome};
}

function esegui() {
  const fotografia = fotografiaCorrente();
  const raw = fs.readFileSync(fotografia);
  const foto = JSON.parse(raw);
  const fotografia_sha256 = sha(raw);
  fs.mkdirSync(CARTELLA, {recursive: true});
  const file = path.join(CARTELLA, 'mini-banco-vincoli.txt');
  const righe = ['Fotografia ' + path.relative(ROOT, fotografia) + ' (' + fotografia_sha256 + ')', 'Seme ' + SEME];
  const salva = r => { righe.push(r); fs.writeFileSync(file, righe.join('\n') + '\n'); console.log(r); };
  const conti = {corse: 0, piano: 0, impossibile: 0, violazioni: 0, fuori_contratto: 0};
  for (const [id, vincolo, testo, nomeRegex] of PROVE) {
    const base = profili.find(p => p.id === id);
    const profilo = {...base, inizio_settimana: '2026-12-14', testo_other: testo,
      vincoli: [...base.vincoli, {tipo: 'allergia', severita: 'assoluto', categoria: vincolo}]};
    const {kcal, protein_g_min} = datiProfilo(profilo).energy_targets[0];
    const {out, parete} = python({profilo, seme: SEME, kcal, protein_g_min, fotografia, fotografia_sha256});
    conti.corse++;
    const vietatiVincolo = vietati(foto, vincolo, null).perCategoria;
    const vietatiOther = vietati(foto, '', nomeRegex).perNome;
    let esito = out.esito, dettaglio = '';
    try {
      assert.ok(['piano', 'impossibile'].includes(out.esito), 'esito fuori contratto ' + out.esito);
      assert.ok(Array.isArray(out.avvisi));
      for (const a of out.avvisi.filter(x => typeof x === 'object' && /^(TESTO_OTHER|VINCOLO_)/.test(x.codice || ''))) {
        assert.ok(a.frase && a.frase_en, 'avviso senza i due testi ' + a.codice);
      }
      const nonCapite = out.avvisi.filter(a => a.codice === 'TESTO_OTHER_NON_RICONOSCIUTO').map(a => a.parola);
      if (/cocco/.test(testo)) assert.deepEqual(nonCapite, ['cocco']);
      if (/kimchi/.test(testo)) assert.deepEqual(nonCapite, ['kimchi']);
      assert.ok(out.testo_other && out.testo_other.interpretazioni.length >= 1, 'manca testo_other.interpretazioni');
      if (out.esito === 'piano') {
        conti.piano++;
        const usati = new Set(out.giorni.flatMap(g => g.pasti.flatMap(m => m.piatti.flatMap(p => p.ingredienti.map(i => i.food_id)))));
        const male = [...usati].filter(f => vietatiVincolo.has(f) || vietatiOther.has(f));
        assert.deepEqual(male, [], 'ingredienti vietati nel piano: ' + male.join(','));
        dettaglio = 'ingredienti ' + usati.size + ', vietati ' + (vietatiVincolo.size + vietatiOther.size);
      } else {
        conti.impossibile++;
        assert.ok(out.motivo && out.motivo.codice && (out.giorni || []).length === 0, 'motivo mancante');
        dettaglio = 'codice ' + out.motivo.codice + (out.motivo.codice_app ? ' / ' + out.motivo.codice_app : '');
      }
    } catch (e) {
      conti.violazioni++;
      esito = 'VIOLAZIONE';
      dettaglio = e.message.slice(0, 300);
    }
    salva([id, vincolo, JSON.stringify(testo), esito, Math.round(parete) + ' ms', dettaglio].join(' | '));
  }
  salva(JSON.stringify(conti));
  if (conti.violazioni) process.exitCode = 1;
}

esegui();
