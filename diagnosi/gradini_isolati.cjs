'use strict';

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawn, execFileSync } = require('node:child_process');
const { createHash } = require('node:crypto');
const { performance } = require('node:perf_hooks');
const { setTimeout: pausa } = require('node:timers/promises');

const root = process.cwd();
const banco = path.join(root, 'banco');
const { valuta, verificaFonti } = require(path.join(banco, 'criteri'));
const { carica } = require(path.join(banco, 'util'));
const { datiProfilo } = require(path.join(banco, 'client-memoria'));
const fotografia = path.join(banco, 'catalogo/2026-11-06-2H.json');
const ids = ['BR-A09', 'BR-A11', 'BR-A13', 'BR-A17', 'BR-A19', 'BR-C17', 'E05', 'E06', 'BR-E06'];
const casi = [7, 0].flatMap(step => ids.map(id => ({ id, step: step === 7 && id === 'BR-E06' ? 6 : step })));
const workers = os.availableParallelism();
const dir = path.resolve(process.argv[2]);
const fila = path.join(dir, 'risultati.jsonl');
const gen = path.join(root, 'generatore-py');
const seme = 101;
const git = (...args) => execFileSync('git', args, { encoding: 'utf8' }).trim();
const hash = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const scrivi = (file, record) => fs.appendFileSync(file, JSON.stringify(record) + '\n');

function ioreg(args) {
  return execFileSync('/usr/sbin/ioreg', args, { encoding: 'utf8', timeout: 3000 });
}

function corrente() {
  const valore = ioreg(['-r', '-c', 'AppleSmartBattery', '-d', '1'])
    .match(/^\s*"ExternalConnected"\s*=\s*(Yes|No)\s*$/m)?.[1];
  if (!valore) throw Error('ExternalConnected non leggibile');
  return valore === 'Yes';
}

function aperto() {
  return /"AppleClamshellState"\s*=\s*No\b/.test(ioreg(['-r', '-k', 'AppleClamshellState', '-d', '3']));
}

async function aspetta(id, step) {
  let precedente;
  for (;;) {
    const carico = os.loadavg()[0];
    const motivo = !corrente() ? 'corrente' : !aperto() ? 'coperchio' : carico >= 4 ? 'carico' : '';
    if (!motivo) return carico;
    if (motivo !== precedente) console.log('Attesa', id, step, motivo, carico.toFixed(2));
    precedente = motivo;
    await pausa(3000);
  }
}

function misura(richiesta, step) {
  return new Promise((resolve, reject) => {
    const t0 = performance.now();
    const figlio = spawn(path.join(gen, '.venv/bin/python'), ['-B', path.join(__dirname, 'gradini_isolati.py'), step, workers], {
      cwd: root, env: { PATH: process.env.PATH, TZ: 'Europe/Rome' }, detached: true,
      stdio: ['pipe', 'pipe', 'pipe'],
    });
    let stdout = '', stderr = '', motivo, errore;
    function ferma(causa) {
      if (motivo) return;
      motivo = causa;
      try { process.kill(-figlio.pid, 'SIGKILL'); }
      catch (e) { if (e.code !== 'ESRCH') errore = e; }
    }
    const timeout = setTimeout(() => ferma('stop_esterno'), 180_000);
    const alimentazione = setInterval(() => {
      try { if (!corrente()) ferma('batteria'); }
      catch (e) { errore = e; ferma('alimentazione'); }
    }, 1500);
    figlio.stdin.on('error', e => { errore = e; });
    figlio.on('error', e => { errore = e; });
    figlio.stdout.on('data', b => { stdout += b; });
    figlio.stderr.on('data', b => { stderr += b; });
    figlio.on('close', (code, signal) => {
      clearTimeout(timeout);
      clearInterval(alimentazione);
      const parete_s = (performance.now() - t0) / 1000;
      if (motivo === 'batteria' || motivo === 'stop_esterno') {
        resolve({ parete_s, stato: motivo, candidati: [], stderr });
        return;
      }
      if (errore || code !== 0) { reject(errore ?? Error(`Python terminato (${code ?? signal}): ${stderr}`)); return; }
      try { resolve({ ...JSON.parse(stdout), parete_s }); }
      catch (e) { reject(e); }
    });
    figlio.stdin.end(JSON.stringify(richiesta));
  });
}

async function main() {
  fs.mkdirSync(dir, { recursive: true });
  const commit = git('rev-parse', 'HEAD');
  const base = git('rev-parse', '09ba47a');
  const digest = hash(fotografia);
  if (git('diff', '--name-only', base, '--', 'generatore-py/quadrio_gen', 'banco') || workers !== 10
      || digest !== '03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6')
    throw Error('Repository, fotografia o numero di core divergono dalla misura di riferimento');
  verificaFonti();
  const foto = carica(fotografia);
  const profili = ['profili-realistici.json', 'profili-estremi.json'].flatMap(nome => {
    const p = path.join(banco, nome);
    const atteso = nome === 'profili-realistici.json' ? 'b97b263708d147b1d0c70101db51dbde81c539f15a5a252e3269e931054f269d'
      : '92b2c344e281c11140d9436d60814b532b3fbd0f8cd3e6a645324a3c3abc533d';
    if (hash(p) !== atteso) throw Error('Profili cambiati: ' + nome);
    return JSON.parse(fs.readFileSync(p));
  });
  if (ids.some(id => profili.filter(p => p.id === id).length !== 1)) throw Error('Caso mancante o duplicato');
  const gia = fs.existsSync(fila) ? fs.readFileSync(fila, 'utf8').split('\n').filter(Boolean).map(JSON.parse) : [];
  if (gia.some((r, i) => r.id !== casi[i]?.id || r.step !== casi[i].step || r.commit !== commit || r.seme !== seme))
    throw Error('Checkpoint incoerente');
  console.log(JSON.stringify({ commit, workers, casi: casi.length, gia: gia.length }));
  for (const { id, step } of casi.slice(gia.length)) {
    for (;;) {
      const carico = await aspetta(id, step);
      const profilo = profili.find(p => p.id === id);
      const { kcal, protein_g_min } = datiProfilo(profilo).energy_targets[0];
      const avvio = new Date().toISOString();
      console.log(JSON.stringify({ avvio, id, step, carico }));
      const risultato = await misura({ profilo, seme, fotografia, fotografia_sha256: digest, kcal, protein_g_min }, step);
      if (risultato.stato === 'batteria' || !corrente() || !aperto()) {
        scrivi(path.join(dir, 'scarti.jsonl'), { id, step, avvio, carico, stato: risultato.stato });
        continue;
      }
      if (risultato.stato === 'stop_esterno' || risultato.parete_s > 180) {
        scrivi(path.join(dir, 'interrotti.jsonl'), { id, step, avvio, ...risultato });
        throw Error(`Risposta oltre la scadenza per ${id}/${step}`);
      }
      const { piano_consegnato, ...r } = risultato;
      const piani = {};
      for (const c of r.candidati) {
        if (!c.piano) continue;
        const p = c.piano;
        delete c.piano;
        if (p.gradino.id !== 'AB_' + step || p.seme !== seme || p.protein_g_min !== protein_g_min)
          throw Error('Dati del candidato incoerenti con la misura');
        c.tempo_piano_ms = p.tempo_ms;
        c.giudice = await valuta(p, profilo, foto);
        piani[c.numero] = p;
      }
      if (piano_consegnato) piani.consegnato = piano_consegnato;
      if (Object.keys(piani).length) fs.writeFileSync(path.join(dir, `${id}-${seme}-AB_${step}.piani.json`), JSON.stringify(piani) + '\n');
      scrivi(fila, { id, step, seme, kcal, workers, carico, avvio, commit, ...r });
      console.log(JSON.stringify({ id, step, stato: r.stato, parete_s: r.parete_s,
        candidati: r.candidati.length, primo: r.candidati[0]?.arrivo_s,
        giudice: r.candidati.filter(c => c.giudice || c.errore_formato).map(c => [c.numero, c.giudice?.esito, c.errore_formato, c.giudice?.violazioni.map(v => v.criterio)]) }));
      break;
    }
  }
}

main().catch(e => { console.error(e.stack); process.exitCode = 1; });
