'use strict';

const { spawn } = require('node:child_process');
const path = require('node:path');
const { createInterface } = require('node:readline');

const cartella = path.join(__dirname, 'generatore-py');
const limiteRichiesta = 4 * 1024 * 1024;

class ServizioPythonLocale {
  #processo;
  #inChiusura = Promise.resolve();
  #coda = Promise.resolve();
  #chiuso = false;

  constructor({ avvia = spawn, timeoutMs = 65000 } = {}) {
    this.avvia = avvia;
    this.timeoutMs = timeoutMs;
  }

  richiedi(richiesta) {
    if (this.#chiuso) return Promise.reject(new Error('Servizio Python chiuso'));
    const riga = JSON.stringify(richiesta) + '\n';
    if (Buffer.byteLength(riga) > limiteRichiesta) {
      return Promise.reject(new Error('Richiesta oltre 4 MiB'));
    }
    const lavoro = this.#coda.then(() => this.#invia(riga));
    this.#coda = lavoro.catch(() => {});
    return lavoro;
  }

  ripristina(richiesta, piano) {
    return this.richiedi({ ...richiesta, operazione: 'prepara_sostituzioni', piano });
  }

  #avvia() {
    const figlio = this.avvia(path.join(cartella, '.venv/bin/python'),
      ['-B', '-m', 'quadrio_gen.servizio_jsonl'], {
        cwd: cartella,
        env: { PATH: process.env.PATH, TZ: 'Europe/Rome' },
        stdio: ['pipe', 'pipe', 'pipe'],
      });
    const righe = createInterface({ input: figlio.stdout });
    const stato = {
      figlio, attesa: null,
      chiuso: new Promise(resolve => figlio.once('close', resolve)),
    };
    figlio.stderr.resume();
    righe.on('line', riga => {
      if (!stato.attesa) return;
      let risposta;
      try {
        risposta = JSON.parse(riga);
      } catch {
        this.#arresta(stato, new Error('Risposta Python non JSON'));
        return;
      }
      this.#completa(stato, null, risposta);
    });
    figlio.on('error', errore => this.#arresta(stato, errore));
    figlio.stdin.on('error', errore => this.#arresta(stato, errore));
    figlio.once('close', (codice, segnale) => {
      if (this.#processo === stato) this.#processo = null;
      righe.close();
      this.#completa(stato, new Error(`Servizio Python terminato (${segnale ?? codice})`));
    });
    this.#processo = stato;
    return stato;
  }

  #completa(stato, errore, risultato) {
    const attesa = stato.attesa;
    if (!attesa) return;
    stato.attesa = null;
    clearTimeout(attesa.timer);
    if (errore) attesa.reject(errore);
    else attesa.resolve(risultato);
  }

  #arresta(stato, errore) {
    if (this.#processo === stato) {
      this.#processo = null;
      this.#inChiusura = stato.chiuso;
      stato.figlio.kill('SIGKILL');
    }
    this.#completa(stato, errore);
  }

  async #invia(riga) {
    await this.#inChiusura;
    const stato = this.#processo ?? this.#avvia();
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.#arresta(stato, new Error('Tempo esaurito per la risposta del servizio Python'));
      }, this.timeoutMs);
      stato.attesa = { resolve, reject, timer };
      stato.figlio.stdin.write(riga, errore => {
        if (errore) this.#arresta(stato, errore);
      });
    });
  }

  async chiudi() {
    this.#chiuso = true;
    await this.#coda;
    const stato = this.#processo;
    if (stato) {
      stato.figlio.stdin.end();
      const timer = setTimeout(() => stato.figlio.kill('SIGKILL'), this.timeoutMs);
      try {
        await stato.chiuso;
      } finally {
        clearTimeout(timer);
      }
    }
    await this.#inChiusura;
  }
}

module.exports = { ServizioPythonLocale };
