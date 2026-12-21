'use strict';

const { randomUUID } = require('node:crypto');
const { mkdirSync } = require('node:fs');
const { dirname } = require('node:path');

const SETTE_GIORNI_MS = 7 * 24 * 60 * 60 * 1000;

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
  `);
  const salva = db.prepare('INSERT INTO piani (id, utente, risultato) VALUES (?, ?, ?)');
  const leggi = db.prepare('SELECT risultato FROM piani WHERE id = ? AND utente = ?');
  const ultimo = db.prepare('SELECT id FROM piani WHERE utente = ? ORDER BY rowid DESC LIMIT 1');
  const riserva = db.prepare(`
    INSERT INTO calibrazioni (utente, tentativo) VALUES (?, ?)
    ON CONFLICT(utente) DO UPDATE SET tentativo = excluded.tentativo
    WHERE calibrazioni.tentativo <= ?
    RETURNING ultima_correzione, target, obiettivo, kcal
  `);
  const correzione = db.prepare(`
    UPDATE calibrazioni SET ultima_correzione = ?, target = ?, obiettivo = ?, kcal = ?
    WHERE utente = ? AND tentativo = ?
  `);
  const calibrazione = db.prepare('SELECT ultima_correzione, target, obiettivo, kcal FROM calibrazioni WHERE utente = ?');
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
      return riserva.get(utente, adesso, adesso - SETTE_GIORNI_MS);
    },
    registraCorrezione(utente, tentativo, data, target, obiettivo, kcal) {
      return correzione.run(data, target, obiettivo, kcal, utente, tentativo).changes === 1;
    },
    calibrazione: utente => calibrazione.get(utente),
  };
}

module.exports = { creaArchivioLocale };
