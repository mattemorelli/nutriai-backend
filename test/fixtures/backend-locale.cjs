'use strict';

const { readFileSync } = require('node:fs');
const { createRequire } = require('node:module');
const { runInThisContext } = require('node:vm');

function avviaBackendLocale({ leggi, archivio, servizio, adesso, fotografia, salva = true }) {
  const file = require.resolve('../../server');
  const carica = createRequire(file);
  const generatore = carica('./generatore-app');
  const express = carica('express');
  const { createClient } = carica('@supabase/supabase-js');
  const richiesteDb = [];
  let server;
  const moduli = {
    express: Object.assign(() => {
      const app = express();
      app.listen = (...args) => { server = express.application.listen.call(app, ...args); return server; };
      return app;
    }, express),
    dotenv: { config() {} },
    './interpreta-vincolo': new Proxy({}, { get: () => () => {
      throw new Error('Interprete legacy fuori dal collaudo locale');
    } }),
    '@supabase/supabase-js': {
      createClient(url, chiave) {
        const fetchFinto = async (input, init) => {
          const indirizzo = new URL(input);
          const metodo = init?.method ?? 'GET';
          richiesteDb.push({ metodo, percorso: indirizzo.pathname });
          if (indirizzo.origin !== 'http://db.invalid') throw new Error('Host DB inatteso');
          const auth = new Headers(init?.headers).get('authorization');
          const data = await leggi(indirizzo, auth);
          return Response.json(data);
        };
        return createClient(url, chiave, { global: { fetch: generatore.fetchSolaLettura(fetchFinto) } });
      },
    },
    './generatore-app': {
      ...generatore,
      acceso: () => true,
      creaGeneratoreApp: opzioni => generatore.creaGeneratoreApp({
        ...opzioni, archivio, servizio, adesso, ...(fotografia ? { fotografia } : {}), env: {
          QUADRIO_GENERATORE_PYTHON: '1', QUADRIO_GENERATORE_SALVA_LOCALE: salva ? '1' : '0',
        },
      }),
    },
  };
  const env = {
    PORT: '0', SUPABASE_URL: 'http://db.invalid', SUPABASE_KEY: 'finta',
    QUADRIO_GENERATORE_PYTHON: '1', QUADRIO_GENERATORE_SALVA_LOCALE: salva ? '1' : '0',
  };
  const esegui = runInThisContext('(function(require, __filename, process) {\n' + readFileSync(file, 'utf8') + '\n})');
  esegui(nome => moduli[nome] ?? carica(nome), file, { env });
  return { server, richiesteDb };
}

module.exports = { avviaBackendLocale };
