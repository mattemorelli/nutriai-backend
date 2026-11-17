'use strict';

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawn, execFile, execFileSync } = require('node:child_process');
const { setTimeout: pausa } = require('node:timers/promises');
const { promisify } = require('node:util');
const { createHash } = require('node:crypto');
const root = path.join(__dirname, '..');
const { valuta, verificaFonti } = require(path.join(root, 'banco/criteri'));
const { carica } = require(path.join(root, 'banco/util'));
const { PORZIONE } = require(path.join(root, 'gruppi-porzioni'));
const ids = ['BR-A09', 'BR-A11', 'BR-A13', 'BR-A17', 'BR-A19', 'BR-C17', 'E05', 'E06', 'BR-E06'];
const fileRichieste = path.resolve(process.argv[2]);
const dir = path.resolve(process.argv[3]);
const foto = path.join(root, 'banco/catalogo/2026-11-06-2H.json');
const hash = createHash('sha256').update(fs.readFileSync(foto)).digest('hex');
const unita = path.join(dir, 'porzioni.json');
const log = path.join(dir, 'risultati.jsonl');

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

async function aspetta(id) {
  let precedente = '';
  for (;;) {
    const carico = os.loadavg()[0];
    const motivo = !corrente() ? 'alimentazione' : !aperto() ? 'coperchio' : carico >= 4 ? 'carico' : '';
    if (!motivo) return carico;
    if (motivo !== precedente) console.log('Attesa', id, motivo, carico.toFixed(2));
    precedente = motivo;
    await pausa(3000);
  }
}

const FINE_S = 90;
const MARGINE_S = 10;
const esegui = promisify(execFile);
let figlioAttivo;
for (const segnale of ['SIGINT', 'SIGTERM']) {
  process.once(segnale, () => {
    figlioAttivo?.kill('SIGKILL');
    process.exit(segnale === 'SIGINT' ? 130 : 143);
  });
}

function leggi(file) {
  return fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : null;
}

function misura(caso, fase, directory, candidato) {
  return new Promise((resolve, reject) => {
    fs.mkdirSync(directory, { recursive: true });
    const args = ['-B', path.join(__dirname, 'corse_elastiche.py'), unita, directory, fase];
    if (candidato) args.push(candidato);
    const t0 = performance.now();
    const figlio = spawn(path.join(root, 'generatore-py/.venv/bin/python'), args,
      { cwd: root, stdio: ['pipe', 'pipe', 'pipe'] });
    figlioAttivo = figlio;
    const elapsed = () => (performance.now() - t0)/1000;
    const fileProgressi = path.join(directory, 'progressi.log');
    const progressi = fs.createWriteStream(fileProgressi);
    let stdout = '', stderr = '', interrotta = false, errore, soft = null, hard = null;
    let chiuso = false, controllo = false;
    const timer = setInterval(async () => {
      if (controllo || chiuso) return;
      controllo = true;
      try {
        const risposte = await Promise.all([
          esegui('/usr/sbin/ioreg', ['-r', '-c', 'AppleSmartBattery', '-d', '1'], { timeout: 3000 }),
          esegui('/usr/sbin/ioreg', ['-r', '-k', 'AppleClamshellState', '-d', '3'], { timeout: 3000 }),
        ]);
        if (chiuso) return;
        const alimentazione = risposte[0].stdout.match(/^\s*"ExternalConnected"\s*=\s*(Yes|No)\s*$/m);
        if (!alimentazione) throw Error('ExternalConnected non leggibile');
        if (alimentazione[1] === 'Yes' && /"AppleClamshellState"\s*=\s*No\b/.test(risposte[1].stdout)) return;
        interrotta = true;
      } catch (e) { if (!chiuso) errore = e; }
      finally { controllo = false; }
      if (!chiuso) figlio.kill('SIGKILL');
    }, 1500);
    const arrestoMorbido = setTimeout(() => {
      if (chiuso) return;
      try {
        fs.writeFileSync(path.join(directory, 'richiesta-stop'), '');
        soft = elapsed();
      } catch (e) {
        errore = e;
        figlio.kill('SIGKILL');
      }
    }, 1000*FINE_S);
    const arrestoRigido = setTimeout(() => {
      if (chiuso) return;
      hard = elapsed();
      figlio.kill('SIGKILL');
    }, 1000*(FINE_S+MARGINE_S));
    figlio.stdout.on('data', dati => { stdout += dati; });
    figlio.stderr.on('data', dati => { stderr = (stderr + dati).slice(-4000); });
    figlio.stderr.pipe(progressi);
    figlio.stdin.on('error', e => { if (!interrotta && hard === null) errore = e; });
    figlio.on('error', e => { errore = e; });
    figlio.on('close', (code, signal) => {
      const reale = elapsed();
      chiuso = true;
      figlioAttivo = undefined;
      clearInterval(timer);
      clearTimeout(arrestoMorbido);
      clearTimeout(arrestoRigido);
      if (errore) return reject(errore);
      if (interrotta) return resolve(null);
      if (code !== 0 && hard === null) return reject(Error(`Diagnostica terminata (${code ?? signal}): ${stderr}`));
      try {
        const files = fs.readdirSync(directory).filter(f => /^candidato-\d+\.json$/.test(f)).sort();
        const finale = path.join(directory, 'soluzione-finale.json');
        const candidato = fs.existsSync(finale) ? finale : files.length ? path.join(directory, files.at(-1)) : null;
        const r = code === 0 ? JSON.parse(stdout) : leggi(path.join(directory, 'modello.json')) ?? {};
        const id = caso.richiesta.profilo.id;
        const statoCP = r.stato ?? null;
        const stop = leggi(path.join(directory, 'stop-eseguito.json'));
        const inizio = leggi(path.join(directory, 'inizio-solve.json'));
        const stato = soft === null ? statoCP : 'INTERROTTO_ESTERNO';
        resolve({ ...r, caso: id, seme: caso.richiesta.seme, step: caso.gradino, stato, fase,
          stato_cp_sat: statoCP, tempo_reale_s: reale, candidato, candidati: files.length,
          prima_soluzione_s: files.length ? leggi(path.join(directory, files[0])).secondi : null,
          stop_richiesto_s: soft, stop_chiamato_solve_s: stop && inizio ? stop.istante-inizio.istante : null,
          stop_rigido_s: hard, tipo_stop: hard !== null ? 'rigido' : soft !== null ? 'morbido' : 'naturale',
          log_progressi: fileProgressi });
      } catch (e) { reject(e); }
    });
    figlio.stdin.end(JSON.stringify(caso));
  });
}

async function main() {
  if (os.availableParallelism() !== 10 || hash !== '03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6')
    throw Error('Numero di core o fotografia diverso dal protocollo');
  const casi = JSON.parse(fs.readFileSync(fileRichieste));
  if (casi.length !== ids.length || casi.some((c, i) => c.richiesta.profilo.id !== ids[i] || c.richiesta.fotografia_sha256 !== hash))
    throw Error('Profili o hash delle richieste diversi dal protocollo');
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(unita, JSON.stringify(PORZIONE));
  verificaFonti();
  const catalogo = carica(foto);
  const runLog = path.join(dir, 'run.jsonl');
  const registra = r => fs.appendFileSync(runLog, JSON.stringify(r)+'\n');
  const archivio = fs.existsSync(log) ? fs.readFileSync(log, 'utf8').trim().split('\n').filter(Boolean).map(JSON.parse) : [];
  if (archivio.some((c, i) => c.caso !== ids[i] || c.seme !== 101)) throw Error('Checkpoint incoerente');
  for (const c of casi.slice(archivio.length)) {
    const id = c.richiesta.profilo.id;
    for (let tentativo = 1;; tentativo++) {
      const carico = await aspetta(id);
      const directory = fs.mkdtempSync(path.join(dir, id + '-'));
      const fase = (nome, candidato) => misura(c, nome, path.join(directory, nome), candidato);
      console.log(JSON.stringify({ id, tipo:'avvio', carico, istante: new Date().toISOString() }));
      const r = await fase('elastico');
      if (!r || !corrente() || !aperto()) {
        fs.appendFileSync(path.join(dir, 'scarti.jsonl'), JSON.stringify({ id, carico, motivo: 'alimentazione_o_coperchio' })+'\n');
        continue;
      }
      if (r.caso !== id || r.seme !== 101 || r.step !== c.gradino) throw Error('Identità della misura non coincide');
      registra({ ...r, carico, corrente: true, tentativo });
      if (r.candidato && r.famiglie === undefined) {
        const recuperato = await fase('recupera_elastico', r.candidato);
        if (!recuperato || recuperato.tipo_stop !== 'naturale' || recuperato.famiglie === undefined)
          throw Error('Recupero candidato elastico non concluso per ' + id);
        Object.assign(r, { famiglie: recuperato.famiglie, violazioni: recuperato.violazioni,
          score: recuperato.score, obiettivo_ricostruito: recuperato.obiettivo_ricostruito,
          recupero_s: recuperato.tempo_reale_s });
      }
      if (r.famiglie === 0) {
        const caricoHint = await aspetta(id);
        const h = await fase('hint', r.candidato);
        if (!h || !corrente() || !aperto()) throw Error('Alimentazione o coperchio cambiato nel rilancio ' + id);
        registra({ ...h, piano: undefined, carico: caricoHint, corrente: true, tentativo });
        if (h.candidato && !h.piano) {
          const recuperato = await fase('recupera_hint', h.candidato);
          if (!recuperato?.piano) throw Error('Recupero candidato originale non concluso per ' + id);
          h.piano = recuperato.piano;
          h.recupero_s = recuperato.tempo_reale_s;
        }
        if (h.piano) {
          r.giudice = await valuta(h.piano, c.richiesta.profilo, catalogo);
          fs.writeFileSync(path.join(dir, id + '.piano.json'), JSON.stringify(h.piano));
          delete h.piano;
        }
        r.rilancio = h;
      }
      fs.appendFileSync(log, JSON.stringify({ ...r, carico, corrente: true })+'\n');
      console.log(JSON.stringify({ id, stato:r.stato, tempoReale:r.tempo_reale_s, candidati:r.candidati,
        motivo:r.tipo_stop, statoCP:r.stato_cp_sat, famiglie:r.famiglie, hint:r.rilancio?.stato, giudice:r.giudice?.esito }));
      break;
    }
  }
}

main().catch(e => { console.error(e.stack); process.exitCode = 1; });
