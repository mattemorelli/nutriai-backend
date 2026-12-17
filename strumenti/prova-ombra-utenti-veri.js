'use strict';

// node strumenti/prova-ombra-utenti-veri.js [--lista | --dry]
// Solo SELECT. Gli identificativi servono in memoria per raccogliDatiUtente.
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const { createHash } = require('node:crypto');
const { TEST_USERS } = require('../test-users');
const { impronta, raccogliDatiUtente, profiloPerPython, richiediPiano,
  riepilogoPython, avviaConPrioritaBassa } = require('../ombra-python');

const idProva = new Set(Object.values(TEST_USERS).map(u => u.id));

function selezionato({ id, email, pasti_casa, lunch_away }) {
  const indirizzo = (email ?? '').trim().toLowerCase();
  if (idProva.has(id) || /^test|@nutriai-test\.invalid$|\.invalid$|@example\./.test(indirizzo)) return false;
  return pasti_casa == null ? lunch_away === true :
    Object.values(pasti_casa).some(r => r?.pranzo === false || r?.cena === false);
}

function leggiSql(sql) {
  const testo = execFileSync(process.execPath, [path.join(__dirname, '..', 'db.js'), sql],
    { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
  return testo === 'OK — 0 righe' ? [] : JSON.parse(testo);
}

function seleziona(sql) {
  const ids = [];
  const limite = 250;
  for (let offset = 0; ; offset += limite) {
    const pagina = sql(`SELECT u.id, a.email, u.pasti_casa, u.lunch_away
      FROM public.users u JOIN auth.users a ON a.id = u.id
      ORDER BY u.id LIMIT ${limite} OFFSET ${offset}`);
    for (const r of pagina) if (selezionato(r)) ids.push(r.id);
    if (pagina.length < limite) return ids;
  }
}

async function prova({ sql = leggiSql, client, servizio, catalogo, lista = false, dry = false }) {
  const ids = seleziona(sql);
  if (lista) return { conteggio: ids.length };
  const seme = 101;
  const risultati = [];
  for (const id of ids) {
    const riga = { utente: impronta(id), calendario: null, equivalenza: null,
      valido: null, esito: null, gradino: null, tempo_ms: null, saltato: [], errore: null };
    risultati.push(riga);
    let fase = 'lettura profilo';
    try {
      const dati = await raccogliDatiUtente(client, id);
      const preparato = profiloPerPython(dati);
      Object.assign(riga, preparato.confronto);
      // Scarta i dettagli liberi dei vincoli e i valori personali nei motivi.
      riga.saltato = preparato.motivi.map(m => m.split(':')[0]);
      if (riga.saltato.length || dry) continue;
      fase = 'servizio Python';
      const risposta = await richiediPiano({ ...preparato, ...catalogo, servizio, seme });
      const { trovato, esito, gradino, tempo_ms } = riepilogoPython(risposta);
      // Stessa definizione dell'ombra: il servizio restituisce un piano di sette giorni.
      Object.assign(riga, { valido: trovato, esito, gradino, tempo_ms });
      if (!esito || esito === 'errore_richiesta') riga.errore = fase;
    } catch {
      riga.errore = fase; // niente messaggi grezzi del database o del servizio
    }
  }
  return { conteggio: ids.length, dry, seme, risultati };
}

async function main(args) {
  if (args.length > 1 || args.some(a => !['--lista', '--dry'].includes(a))) {
    console.error('Uso: node strumenti/prova-ombra-utenti-veri.js [--lista | --dry]');
    process.exitCode = 2;
    return;
  }
  require('dotenv').config({ quiet: true });
  const lista = args.includes('--lista');
  const dry = args.includes('--dry');
  const opzioni = { lista, dry };
  if (!lista) {
    const { createClient } = require('@supabase/supabase-js');
    opzioni.client = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_KEY || process.env.SUPABASE_KEY);
  }
  let python;
  if (!lista && !dry) {
    const fotografia = require('../banco/catalogo-corrente').fotografiaCorrente();
    opzioni.catalogo = { fotografia, fotografia_sha256: createHash('sha256').update(fs.readFileSync(fotografia)).digest('hex') };
    const { ServizioPythonLocale } = require('../servizio-python-locale');
    opzioni.servizio = () => python ??= new ServizioPythonLocale({ avvia: avviaConPrioritaBassa() });
  }
  try {
    const rapporto = await prova(opzioni);
    const testo = JSON.stringify(rapporto, null, 2);
    console.log(testo);
    if (lista) return;
    const cartella = process.env.QUADRIO_OMBRA_CARTELLA || path.join(__dirname, '..', 'dati', 'ombra');
    fs.mkdirSync(cartella, { recursive: true });
    const file = path.join(cartella, `utenti-veri${dry ? '-dry' : ''}-${Date.now()}.json`);
    fs.writeFileSync(file, testo + '\n', { flag: 'wx', mode: 0o600 });
    console.error('Rapporto scritto in', file);
    if (rapporto.risultati.some(r => r.errore)) process.exitCode = 1;
  } finally {
    await python?.chiudi();
  }
}

if (require.main === module) main(process.argv.slice(2)).catch(() => {
  console.error('Prova interrotta. Verifica ambiente, lettura SQL con db.js, catalogo e cartella di uscita.');
  process.exitCode = 1;
});
module.exports = { prova };
