'use strict';

const { createServer } = require('node:http');
const { createHash } = require('node:crypto');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const { proteineTarget } = require('./fabbisogno');
const { ServizioPythonLocale } = require('./servizio-python-locale');
const { fotografiaCorrente } = require('./banco/catalogo-corrente');

const massimoBody = 4 * 1024 * 1024;

class ErroreRichiesta extends Error {
  constructor(stato, messaggio) {
    super(messaggio);
    this.stato = stato;
  }
}

async function leggiRichiesta(req) {
  if (req.headers['content-type']?.split(';')[0].trim() !== 'application/json') {
    throw new ErroreRichiesta(415, 'Invia il profilo come JSON.');
  }
  let bytes = 0;
  const parti = [];
  for await (const parte of req) {
    bytes += parte.length;
    if (bytes > massimoBody) throw new ErroreRichiesta(413, 'Richiesta troppo grande.');
    parti.push(parte);
  }
  try {
    const body = JSON.parse(Buffer.concat(parti).toString('utf8'));
    if (!body || typeof body !== 'object' || Array.isArray(body)) throw new Error();
    return body;
  } catch {
    throw new ErroreRichiesta(400, 'La richiesta JSON deve essere un oggetto.');
  }
}

function richiestaProfilo(body, fotografia, fotografia_sha256) {
  const { profilo, seme } = body;
  if (!profilo || !Number.isFinite(profilo.kcal) || profilo.kcal <= 0 ||
      !Number.isFinite(profilo.peso_kg) || profilo.peso_kg <= 0 ||
      !Number.isFinite(profilo.altezza_cm) || profilo.altezza_cm <= 0 ||
      !Number.isFinite(profilo.forza_min_settimana) || profilo.forza_min_settimana < 0 ||
      !Number.isInteger(seme) || seme < 0 || seme > 0xffffffff) {
    throw new ErroreRichiesta(400, 'Servono un profilo con kcal, peso, altezza e attività validi e un seme intero.');
  }
  const protein_g_min = proteineTarget({
    peso: profilo.peso_kg,
    altezzaCm: profilo.altezza_cm,
    minutiForza: profilo.forza_min_settimana,
  });
  const opzioni = {};
  for (const campo of ['riuso_ingredienti', 'sostenibili']) {
    if (!Object.hasOwn(body, campo)) continue;
    if (typeof body[campo] !== 'boolean') {
      throw new ErroreRichiesta(400, `${campo} deve essere un booleano.`);
    }
    opzioni[campo] = body[campo];
  }
  return { profilo, seme, kcal: profilo.kcal, protein_g_min, fotografia, fotografia_sha256, ...opzioni };
}

function rispostaJSON(res, stato, risposta) {
  res.writeHead(stato, { 'content-type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(risposta));
}

function creaServerPythonLocale({ fotografia, servizio = new ServizioPythonLocale() }) {
  const fotografia_sha256 = createHash('sha256').update(readFileSync(fotografia)).digest('hex');
  const azioni = {
    '/settimana': body => servizio.richiedi({
      ...richiestaProfilo(body, fotografia, fotografia_sha256),
      operazione: 'genera', prepara_sostituzioni: true,
    }),
    '/ripristino': body => servizio.ripristina(
      richiestaProfilo(body, fotografia, fotografia_sha256), body.piano,
    ),
    '/sostituzione': ({ piano, sessione_sostituzioni, casella }) => servizio.richiedi({
      operazione: 'sostituisci', piano, sessione_sostituzioni, casella,
    }),
  };
  const server = createServer(async (req, res) => {
    if (req.method !== 'POST' || !Object.hasOwn(azioni, req.url)) {
      return rispostaJSON(res, 404, { messaggio: 'Percorso locale non disponibile.' });
    }
    try {
      const risultato = await azioni[req.url](await leggiRichiesta(req));
      if (risultato.esito === 'impossibile') {
        const vincoli = ['VINCOLI_INCOMPATIBILI', 'SOSTENIBILI_INCOMPATIBILI'].includes(risultato.motivo?.codice_app);
        const rifiutoMedico = risultato.motivo?.codice === 'GRAVE_SOTTOPESO_MEDICO';
        const provato = rifiutoMedico || vincoli || (risultato.ricerca_esaurita === true &&
          (risultato.motivo?.minimo_dimostrato === true ||
            ['BUDGET_TROPPO_BASSO', 'CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI', 'CENA_TROPPO_BREVE', 'COLAZIONE_NON_BASTA', 'COLAZIONE_POCHI_NUTRIENTI'].includes(risultato.motivo?.codice)));
        const messaggio = ((vincoli || rifiutoMedico) && risultato.motivo.frase) || risultato.motivo?.spiegazione?.join(' ') ||
          (provato ? 'Nessun piano possibile.' : 'Nessun piano trovato in tempo.');
        return rispostaJSON(res, provato ? 422 : 503, { ...risultato, messaggio });
      }
      const stati = {
        errore_input: 400, errore_richiesta: 400, piano_non_preparabile: 422, sessione_scaduta: 409,
      };
      rispostaJSON(res, stati[risultato.esito] ?? 200, risultato);
    } catch (errore) {
      if (errore instanceof ErroreRichiesta) {
        if (!res.destroyed) rispostaJSON(res, errore.stato, { messaggio: errore.message });
        return;
      }
      rispostaJSON(res, 503, { messaggio: 'Il generatore locale non ha completato la richiesta.' });
    }
  });
  server.once('close', () => { void servizio.chiudi(); });
  return server;
}

if (require.main === module) {
  const fotografia = fotografiaCorrente();
  const servizio = new ServizioPythonLocale();
  const server = creaServerPythonLocale({ fotografia, servizio });
  server.listen(Number(process.env.PORT ?? 8787), process.env.QUADRIO_HOST ?? '127.0.0.1');
  process.once('SIGTERM', () => server.close());
}

module.exports = { creaServerPythonLocale };
