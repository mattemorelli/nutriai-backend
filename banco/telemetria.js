'use strict';

const fs = require('node:fs');
const os = require('node:os');
const {execFile} = require('node:child_process');
const {performance} = require('node:perf_hooks');

const INTERVALLO_MS = 1500;

function contatoriCpu() {
  return os.cpus().reduce((somma, cpu) => {
    somma.totale += Object.values(cpu.times).reduce((a, b) => a + b, 0);
    somma.inattiva += cpu.times.idle;
    return somma;
  }, {totale: 0, inattiva: 0});
}

function numeroProcessi() {
  return new Promise(resolve => {
    execFile('ps', ['-A', '-o', 'pid='], {timeout: 1000}, (err, stdout) => {
      if (err) return resolve({errore: err.code || err.signal || 'ps non disponibile'});
      const numero = stdout.split('\n').filter(riga => /^\s*\d+\s*$/.test(riga)).length;
      resolve(numero > 0 ? {numero} : {errore: 'nessun PID leggibile'});
    });
  });
}

function csv(campi) {
  return campi.map(campo => '"' + String(campo ?? '').replaceAll('"', '""') + '"').join(',') + '\n';
}

function registraSistema(file, contestoCorrente) {
  const inizio = performance.now();
  const fd = fs.openSync(file, 'wx');
  fs.writeSync(fd, csv(['istante', 'trascorsi_ms', 'profilo', 'seme', 'cpu_pct',
    'memoria_libera_byte', 'memoria_totale_byte', 'processi', 'errore_processi']));
  const memoriaTotale = os.totalmem();
  let precedente, inCorso, erroreScrittura, erroriProcessi = 0;

  function campiona() {
    if (inCorso || erroreScrittura) return inCorso;
    const {profilo, seme} = contestoCorrente() || {};
    const istante = new Date().toISOString();
    const trascorsi = performance.now() - inizio;
    const cpu = contatoriCpu();
    const memoriaLibera = os.freemem();
    const totale = precedente ? cpu.totale - precedente.totale : 0;
    const inattiva = precedente ? cpu.inattiva - precedente.inattiva : 0;
    const uso = totale > 0 && inattiva >= 0 && inattiva <= totale
      ? (100 * (totale - inattiva) / totale).toFixed(1)
      : null;
    precedente = cpu;
    inCorso = numeroProcessi().then(({numero, errore}) => {
      if (errore) erroriProcessi++;
      fs.writeSync(fd, csv([istante, trascorsi.toFixed(1), profilo, seme,
        uso, memoriaLibera, memoriaTotale, numero, errore]));
    }).catch(err => { erroreScrittura = err; }).finally(() => { inCorso = null; });
    return inCorso;
  }

  campiona();
  const timer = setInterval(campiona, INTERVALLO_MS);
  return {
    async chiudi() {
      clearInterval(timer);
      try {
        await inCorso;
        await campiona();
        if (erroreScrittura) throw erroreScrittura;
      } finally {
        fs.closeSync(fd);
      }
      return erroriProcessi;
    },
  };
}

function leggiFasi(file) {
  try {
    let inizio, fine, primoSolve;
    for (const riga of fs.readFileSync(file, 'utf8').split('\n')) {
      if (!riga) continue;
      const {evento, istante, gradino} = JSON.parse(riga);
      if (!Number.isFinite(istante)) throw new Error('Istante non valido');
      if (evento === 'generazione_avvio' && gradino === null) inizio = istante;
      if (evento === 'generazione_risposta' && gradino === null) fine = istante;
      if (evento === 'solve_inizio') primoSolve = Math.min(primoSolve ?? istante, istante);
    }
    if (inizio === undefined || fine === undefined || fine < inizio ||
        (primoSolve !== undefined && (primoSolve < inizio || primoSolve > fine))) {
      return {esito_fasi: 'traccia incompleta o incoerente'};
    }
    const confine = primoSolve ?? fine;
    return {
      esito_fasi: primoSolve === undefined ? 'nessun solve avviato' : 'misurate',
      avvio_ms: (confine - inizio) * 1000,
      ricerca_ms: (fine - confine) * 1000,
    };
  } catch (err) {
    if (err.code === 'ENOENT') return {esito_fasi: 'traccia assente'};
    if (err instanceof SyntaxError) return {esito_fasi: 'traccia non leggibile'};
    throw err;
  }
}

module.exports = {registraSistema, leggiFasi, INTERVALLO_MS};
