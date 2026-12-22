'use strict';

const { randomUUID } = require('node:crypto');
const { mkdirSync } = require('node:fs');
const { dirname } = require('node:path');
const { dataLocale } = require('./date-locali');

const SETTE_GIORNI_MS = 7 * 24 * 60 * 60 * 1000;
const DURATA_RISERVA_MS = 2 * 60 * 1000;

function creaArchivioLocale(percorso) {
  const { DatabaseSync } = require('node:sqlite');
  if (percorso !== ':memory:') mkdirSync(dirname(percorso), { recursive: true, mode: 0o700 });
  const db = new DatabaseSync(percorso);
  db.exec(`
    PRAGMA busy_timeout = 1000;
    CREATE TABLE IF NOT EXISTS piani (
      id TEXT PRIMARY KEY, utente TEXT NOT NULL, risultato TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS calibrazioni (
      utente TEXT PRIMARY KEY, tentativo INTEGER NOT NULL,
      ultima_correzione TEXT, target TEXT, obiettivo TEXT, kcal REAL
    );
    CREATE TABLE IF NOT EXISTS calibrazioni_in_corso (
      utente TEXT PRIMARY KEY, riserva TEXT NOT NULL, scadenza INTEGER NOT NULL
    );
  `);
  const salva = db.prepare('INSERT INTO piani (id, utente, risultato) VALUES (?, ?, ?)');
  const leggi = db.prepare('SELECT risultato FROM piani WHERE id = ? AND utente = ?');
  const ultimo = db.prepare('SELECT id FROM piani WHERE utente = ? ORDER BY rowid DESC LIMIT 1');
  const riserva = db.prepare(`
    INSERT INTO calibrazioni_in_corso (utente, riserva, scadenza) VALUES (?, ?, ?)
    ON CONFLICT(utente) DO UPDATE SET riserva = excluded.riserva, scadenza = excluded.scadenza
    WHERE calibrazioni_in_corso.scadenza <= ?
  `);
  const libera = db.prepare('DELETE FROM calibrazioni_in_corso WHERE utente = ? AND riserva = ?');
  const correzione = db.prepare(`
    INSERT INTO calibrazioni (utente, tentativo, ultima_correzione, target, obiettivo, kcal)
    SELECT utente, ?, ?, ?, ?, ? FROM calibrazioni_in_corso WHERE utente = ? AND riserva = ?
    ON CONFLICT(utente) DO UPDATE SET tentativo = excluded.tentativo,
      ultima_correzione = excluded.ultima_correzione, target = excluded.target,
      obiettivo = excluded.obiettivo, kcal = excluded.kcal
  `);
  const calibrazione = db.prepare('SELECT tentativo, ultima_correzione, target, obiettivo, kcal FROM calibrazioni WHERE utente = ?');
  return {
    salvaPiano(utente, piano) {
      // Un solo INSERT atomico conserva anche giorni vuoti, componenti e grammi.
      const id = randomUUID();
      salva.run(id, utente, JSON.stringify(piano));
      return id;
    },
    leggiPiano(utente, id) {
      const riga = leggi.get(id, utente);
      return riga ? JSON.parse(riga.risultato) : null;
    },
    ultimoPiano: utente => ultimo.get(utente)?.id ?? null,
    riservaCalibrazione(utente, adesso) {
      const id = randomUUID();
      if (riserva.run(utente, id, adesso + DURATA_RISERVA_MS, adesso).changes !== 1) return null;
      try {
        const { tentativo, ...precedente } = calibrazione.get(utente) ?? { ultima_correzione: null };
        // Negli archivi esistenti un tentativo posteriore può avere una data diversa dalla correzione.
        if (precedente.ultima_correzione && tentativo > adesso - SETTE_GIORNI_MS &&
            precedente.ultima_correzione === dataLocale(new Date(tentativo))) {
          libera.run(utente, id);
          return null;
        }
        return { id, precedente };
      } catch (errore) {
        libera.run(utente, id);
        throw errore;
      }
    },
    registraCorrezione(utente, id, tentativo, data, target, obiettivo, kcal) {
      return correzione.run(tentativo, data, target, obiettivo, kcal, utente, id).changes === 1;
    },
    liberaCalibrazione: (utente, id) => libera.run(utente, id),
    calibrazione(utente) {
      const riga = calibrazione.get(utente);
      if (!riga) return undefined;
      const { tentativo, ...precedente } = riga;
      return precedente;
    },
  };
}

module.exports = { creaArchivioLocale };
