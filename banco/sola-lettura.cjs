'use strict';
// Precaricato soltanto nel processo db.js: non modifica db.js su disco.
// Il pooler non applica necessariamente PGOPTIONS: apriamo esplicitamente
// una transazione READ ONLY prima che db.js esegua la SELECT del catalogo.
const pg=require('pg');
const Originale=pg.Client;
pg.Client=class extends Originale {
  async connect(){
    await super.connect();
    await super.query('BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY');
    await super.query("SET LOCAL statement_timeout='120s'");
  }
};
