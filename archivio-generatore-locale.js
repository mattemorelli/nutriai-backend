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
    CREATE TABLE IF NOT EXISTS portate (id TEXT PRIMARY KEY, piano TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS esiti (
      utente TEXT NOT NULL, portata TEXT NOT NULL, piano TEXT NOT NULL, dish_id TEXT NOT NULL,
      status TEXT NOT NULL, skip_reason TEXT, liked INTEGER, quando TEXT NOT NULL,
      PRIMARY KEY (utente, portata, dish_id)
    );
    CREATE TABLE IF NOT EXISTS proposte (
      piano TEXT NOT NULL, portata TEXT NOT NULL, versione INTEGER NOT NULL,
      dish_id TEXT NOT NULL, risultato TEXT NOT NULL,
      PRIMARY KEY (piano, portata, dish_id)
    );
  `);
  // Gli archivi creati prima non hanno la versione ne' il contesto di generazione.
  const colonne = new Set(db.prepare('PRAGMA table_info(piani)').all().map(c => c.name));
  if (!colonne.has('versione')) db.exec('ALTER TABLE piani ADD COLUMN versione INTEGER NOT NULL DEFAULT 1');
  if (!colonne.has('contesto')) db.exec('ALTER TABLE piani ADD COLUMN contesto TEXT');
  // Prima c'era un esito solo per portata: cambiando piatto si perdeva il «non mi piace» di quello tolto.
  if (!db.prepare('PRAGMA table_info(esiti)').all().find(c => c.name === 'dish_id').pk) {
    db.exec(`BEGIN;
      ALTER TABLE esiti RENAME TO esiti_prima;
      CREATE TABLE esiti (
        utente TEXT NOT NULL, portata TEXT NOT NULL, piano TEXT NOT NULL, dish_id TEXT NOT NULL,
        status TEXT NOT NULL, skip_reason TEXT, liked INTEGER, quando TEXT NOT NULL,
        PRIMARY KEY (utente, portata, dish_id)
      );
      INSERT INTO esiti SELECT utente, portata, piano, dish_id, status, skip_reason, liked, quando FROM esiti_prima;
      DROP TABLE esiti_prima;
      COMMIT;`);
  }
  const salva = db.prepare('INSERT INTO piani (id, utente, risultato, contesto) VALUES (?, ?, ?, ?)');
  const segnaPortata = db.prepare('INSERT OR IGNORE INTO portate (id, piano) VALUES (?, ?)');
  // Una portata rimasta al suo posto in una settimana nuova appartiene a quella, non piu' alla vecchia.
  const passaPortata = db.prepare(`INSERT INTO portate (id, piano) VALUES (?, ?)
    ON CONFLICT(id) DO UPDATE SET piano = excluded.piano`);
  const stato = db.prepare('SELECT risultato, contesto, versione FROM piani WHERE id = ? AND utente = ?');
  const aggiorna = db.prepare(`UPDATE piani SET risultato = ?, versione = versione + 1
    WHERE id = ? AND utente = ? AND versione = ?`);
  const dellaPortata = db.prepare(`SELECT p.id FROM portate r JOIN piani p ON p.id = r.piano
    WHERE r.id = ? AND p.utente = ?`);
  const segnaEsito = db.prepare(`INSERT INTO esiti (utente, portata, piano, dish_id, status, skip_reason, liked, quando)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(utente, portata, dish_id) DO UPDATE SET status = excluded.status,
      skip_reason = excluded.skip_reason, liked = excluded.liked, quando = excluded.quando`);
  const esitiPiano = db.prepare(`SELECT portata, dish_id, status, skip_reason FROM esiti
    WHERE utente = ? AND (piano = ? OR portata IN (SELECT id FROM portate WHERE piano = ?))`);
  const esitiUtente = db.prepare('SELECT dish_id, status, skip_reason FROM esiti WHERE utente = ? ORDER BY quando, portata');
  const togliProposte = db.prepare('DELETE FROM proposte WHERE piano = ? AND portata = ?');
  const segnaProposta = db.prepare('INSERT INTO proposte (piano, portata, versione, dish_id, risultato) VALUES (?, ?, ?, ?, ?)');
  const proposta = db.prepare('SELECT versione, risultato FROM proposte WHERE piano = ? AND portata = ? AND dish_id = ?');
  const portateDi = risultato => (risultato.piano ?? risultato).giorni?.flatMap(g => (g.pasti ?? [])
    .flatMap(m => (m.piatti ?? []).map(d => d.plan_item_id))).filter(Boolean) ?? [];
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
    salvaPiano(utente, piano, contesto = null) {
      // Un solo INSERT atomico conserva anche giorni vuoti, componenti e grammi.
      const id = randomUUID();
      salva.run(id, utente, JSON.stringify(piano), contesto && JSON.stringify(contesto));
      for (const portata of portateDi(piano)) passaPortata.run(portata, id);
      return id;
    },
    statoPiano(utente, id) {
      const riga = stato.get(id, utente);
      return riga ? { piano: JSON.parse(riga.risultato), contesto: JSON.parse(riga.contesto ?? 'null'), versione: riga.versione } : null;
    },
    // Si scrive solo se nessuno ha cambiato il piano dopo la lettura.
    aggiornaPiano(utente, id, versione, piano) {
      if (aggiorna.run(JSON.stringify(piano), id, utente, versione).changes !== 1) return false;
      for (const portata of portateDi(piano)) segnaPortata.run(portata, id);
      return true;
    },
    pianoDellaPortata: (utente, portata) => dellaPortata.get(portata, utente)?.id ?? null,
    segnaEsito(utente, portata, piano, dishId, status, motivo, liked, quando) {
      segnaEsito.run(utente, portata, piano, dishId, status, motivo, liked, quando);
    },
    esitiPiano: (utente, piano) => esitiPiano.all(utente, piano, piano),
    esitiUtente: utente => esitiUtente.all(utente),
    salvaProposte(piano, portata, versione, alternative) {
      togliProposte.run(piano, portata);
      for (const [dishId, risultato] of alternative) segnaProposta.run(piano, portata, versione, dishId, JSON.stringify(risultato));
    },
    proposta(piano, portata, dishId) {
      const riga = proposta.get(piano, portata, dishId);
      return riga ? { versione: riga.versione, piano: JSON.parse(riga.risultato) } : null;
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
