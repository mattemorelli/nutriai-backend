'use strict';

const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const { createHash } = require('node:crypto');
const { mkdtempSync, readFileSync, rmSync, appendFileSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join } = require('node:path');
const { createRequire } = require('node:module');
const { createInterface } = require('node:readline');
const { runInThisContext } = require('node:vm');
const { DatabaseSync } = require('node:sqlite');
const { avviaBackendLocale } = require('../../test/fixtures/backend-locale.cjs');
const { creaArchivioLocale } = require('../../archivio-generatore-locale');
const { ServizioPythonLocale } = require('../../servizio-python-locale');
const { datiProfilo } = require('../../banco/client-memoria');
const { fotografiaCorrente } = require('../../banco/catalogo-corrente');
const { indici } = require('../../banco/catalogo');
const { valuta } = require('../../banco/criteri');
const { valuta: valutaCalendario } = require('../../banco/criteri-calendario');
const profili = require('../../banco/profili.json');

const fotografia = fotografiaCorrente();
const fotoBytes = readFileSync(fotografia);
const foto = JSON.parse(fotoBytes);
const fotografia_sha256 = createHash('sha256').update(fotoBytes).digest('hex');
const casi = {
  P01: { seme: 101 }, P19: { seme: 101 },
  P08: { seme: 101, pasti_scelti: 'pranzo_e_cena' },
  P10: { seme: 101 }, P06: { seme: 101, budget_fascia: 'bassa' },
};
const destinazione = process.argv[2];
assert.ok(destinazione, 'Indicare il percorso del log JSONL');
const tempoFisso = Date.now();
const anno = new Date(tempoFisso).getFullYear();

function giudiceCambio() {
  // Riusa la funzione del banco senza avviarne la CLI e senza modificarla.
  const file = require.resolve('../../banco/esegui-cambi');
  const codice = readFileSync(file, 'utf8');
  const fine = codice.lastIndexOf('\nesegui().catch(');
  assert.ok(fine > 0);
  return runInThisContext('(function(require) {\n' + codice.slice(0, fine) + '\nreturn verifica;\n})')(createRequire(file));
}

function profilo(id) {
  return profili.find(p => p.id === id);
}

function leggi(url, auth) {
  const filtro = url.searchParams.get('id') ?? url.searchParams.get('user_id');
  const id = (filtro?.slice(3) ?? auth?.slice(7));
  const p = profilo(id);
  assert.ok(p, 'Utente finto sconosciuto');
  const dati = datiProfilo(p);
  switch (url.pathname) {
    case '/auth/v1/user': return { id };
    case '/rest/v1/users': return [{ ...dati.users[0], sex: p.sesso, birth_year: anno - p.eta,
      height_cm: p.altezza_cm, attrezzi: p.attrezzi.filter(a => a !== 'piano cottura'), goal: 'mantenimento' }];
    case '/rest/v1/energy_targets': return [{ ...dati.energy_targets[0], tdee_predetto: p.kcal }];
    case '/rest/v1/user_constraints': return dati.user_constraints;
    case '/rest/v1/training_sessions': return p.forza_min_settimana ? [{ activity: 'pesi', minutes_per_week: p.forza_min_settimana }] : [];
    case '/rest/v1/body_measurements':
      if (url.searchParams.has('limit')) return [{ weight_kg: p.peso_kg, body_fat_pct: null }];
      return Array.from({ length: 28 }, (_, i) => ({
        measured_on: new Date(tempoFisso - (27 - i) * 86400000).toISOString().slice(0, 10),
        weight_kg: p.peso_kg + i * 0.05,
      }));
    default: throw new Error('Lettura DB inattesa ' + url.pathname);
  }
}

const input = [];
const output = [];
const servizio = new ServizioPythonLocale({ avvia(file, args, opzioni) {
  const figlio = spawn(file, args, opzioni);
  const scrivi = figlio.stdin.write.bind(figlio.stdin);
  figlio.stdin.write = (riga, ...resto) => {
    input.push(JSON.parse(riga));
    return scrivi(riga, ...resto);
  };
  createInterface({ input: figlio.stdout }).on('line', riga => output.push(JSON.parse(riga)));
  figlio.stderr.on('data', dati => process.stderr.write(dati));
  return figlio;
} });

const scriviLog = dati => appendFileSync(destinazione, JSON.stringify(dati) + '\n');
const testi = motivo => assert.ok(motivo?.codice && motivo.frase?.trim() && motivo.frase_en?.trim());

async function main() {
  const cartella = mkdtempSync(join(tmpdir(), 'punto-E-'));
  const sqlite = join(cartella, 'archivio.sqlite');
  const archivio = creaArchivioLocale(sqlite);
  const verificaCambio = giudiceCambio();
  const { server, richiesteDb } = avviaBackendLocale({ leggi, archivio, servizio, adesso: () => new Date(tempoFisso) });
  await once(server, 'listening');
  let errori = 0;
  let ultimo;
  const prova = async (nome, callback) => {
    ultimo = undefined;
    try {
      const risultato = await callback();
      if (risultato.violazioni?.length) errori++;
      scriviLog({ nome, ...risultato, errori: risultato.violazioni?.map(v => v.messaggio) ?? [] });
      console.log(nome, JSON.stringify(risultato));
    } catch (e) {
      errori++;
      scriviLog({ nome, ...ultimo, errori: [e.message] });
      console.error(nome, e.message);
    }
  };

  async function http(id, percorso, body) {
    const n = input.length;
    const inizio = performance.now();
    const res = await fetch('http://127.0.0.1:' + server.address().port + percorso, {
      method: body === undefined ? 'GET' : 'POST',
      headers: { authorization: 'Bearer ' + id, 'content-type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    const json = await res.json();
    const risultato = { stato: res.status, json, ms: Math.round(performance.now() - inizio), input: input[n], output: output[n] };
    scriviLog({ id, percorso, ...risultato });
    ultimo = { stato: res.status, ms: risultato.ms, esito: json.esito, codice: json.motivo?.codice };
    return risultato;
  }

  function controllaProfilo(id, richiesta, opzioni, operazione = 'genera') {
    const p = profilo(id);
    assert.ok(richiesta, 'Python non ha ricevuto la richiesta');
    assert.equal(richiesta.operazione, operazione);
    const campi = ['sesso', 'eta', 'altezza_cm', 'peso_kg', 'kcal', 'forza_min_settimana',
      'dieta', 'vincoli', 'cena_min', 'pranzo_fuori', 'giorni_cucina', 'attrezzi'];
    for (const nome of campi) assert.deepEqual(richiesta.profilo[nome], p[nome], nome);
    assert.equal(richiesta.profilo.obiettivo, 'mantenimento');
    assert.equal(richiesta.profilo.attivita_ore_giorno, p.forza_min_settimana / 420);
    assert.equal(richiesta.profilo.household_size, 1);
    assert.equal(richiesta.kcal, p.kcal);
    if (operazione !== 'calibra') {
      assert.equal(richiesta.fotografia_sha256, fotografia_sha256);
      assert.equal(richiesta.protein_g_min, datiProfilo(p).energy_targets[0].protein_g_min);
    }
    if (operazione === 'genera') {
      assert.equal(richiesta.seme, opzioni.seme);
      assert.equal(richiesta.profilo.calendario.scelta, opzioni.pasti_scelti ?? 'tutti');
      assert.equal(richiesta.profilo.budget_fascia, opzioni.budget_fascia);
      for (const stati of Object.values(richiesta.profilo.calendario.stati)) {
        assert.deepEqual(stati, { colazione: 'a_casa', pranzo: 'a_casa', cena: 'a_casa' });
      }
    }
  }

  async function roundtrip(id, r) {
    const { salvato, id_locale, ...raccolto } = r.json;
    assert.equal(salvato, r.json.esito === 'piano');
    assert.ok(r.output, 'Risposta Python assente');
    for (const [k, v] of Object.entries(r.output)) {
      if (k === 'esito' && v === 'impossibile') assert.equal(raccolto.esito, 'nessun_piano');
      else if (k === 'motivo' && v) {
        for (const [campo, valore] of Object.entries(v)) assert.deepEqual(raccolto.motivo[campo], valore, campo);
      } else assert.deepEqual(raccolto[k], v, k);
    }
    if (salvato) {
      assert.match(id_locale, /^[0-9a-f-]{36}$/);
      const lettura = await http(id, '/piano-locale/' + id_locale);
      assert.equal(lettura.stato, 200);
      assert.deepEqual(lettura.json, r.json);
    } else assert.equal(id_locale, undefined);
  }

  function riepilogo(r, violazioni = []) {
    const piano = r.json.piano ?? r.json;
    return { stato: r.stato, esito: r.json.esito, codice: r.json.motivo?.codice,
      ms: r.ms, python_ms: Math.round(r.json.tempo_ms), avvisi: piano.avvisi?.length,
      concessioni: piano.concessioni?.length, violazioni };
  }

  try {
    let normale;
    let baseCambio;
    for (const [id, opzioni] of Object.entries(casi)) {
      await prova(id, async () => {
        const r = await http(id, '/genera-piano', opzioni);
        if (id === 'P01') normale = r;
        if (id === 'P10') baseCambio = r;
        controllaProfilo(id, r.input, opzioni);
        await roundtrip(id, r);
        if (r.json.esito !== 'piano') {
          assert.equal(id, 'P06', 'Il caso con un piano atteso non ha restituito un piano');
          testi(r.json.motivo);
          if (r.stato === 503) {
            assert.equal(r.json.motivo.codice, 'ricerca_non_conclusa');
            assert.equal(r.json.ricerca_esaurita, false);
          } else {
            assert.equal(r.stato, 422);
            assert.equal(r.json.motivo.codice, 'BUDGET_TROPPO_BASSO');
            assert.ok(r.json.motivo.costo_minimo_eur > r.json.motivo.limite_eur);
          }
          assert.deepEqual(r.json.giorni, []);
          return { ...riepilogo(r), giudicePiano: 'non applicabile' };
        }
        assert.equal(r.stato, 200);
        assert.equal(r.json.giorni.length, 7);
        assert.ok(Array.isArray(r.json.avvisi) && Array.isArray(r.json.concessioni));
        const p = { ...profilo(id), inizio_settimana: r.json.inizio_settimana };
        const v = opzioni.pasti_scelti
          ? valutaCalendario(p, opzioni.pasti_scelti, r.json, foto, r.ms)
          : await valuta(r.json, p, foto, { percorso_fotografia: fotografia, fotografia_sha256 });
        if (id === 'P06') assert.ok(r.json.costo_piano_euro_settimana <= r.json.budget_limite_euro_settimana);
        return riepilogo(r, v.violazioni);
      });
    }
    await prova('determinismo P01', async () => {
      const r = await http('P01', '/genera-piano', casi.P01);
      assert.deepEqual(r.input, normale.input);
      assert.equal(r.stato, normale.stato);
      assert.equal(r.json.esito, 'piano');
      assert.equal(r.json.esito, normale.json.esito);
      assert.deepEqual(r.json.giorni, normale.json.giorni);
      return riepilogo(r);
    });
    for (const [nome, giorno] of [['ieri', 0], ['domani', 2]]) {
      await prova('P10 mangio fuori ' + nome, async () => {
        const cambio = { oggi: 1, giorno, pasto: 'cena' };
        const r = await http('P10', '/genera-piano', {
          ...casi.P10, operazione: 'cambia_pasto', piano_corrente: baseCambio.json, ...cambio,
        });
        controllaProfilo('P10', r.input, {}, 'cambia_pasto');
        assert.deepEqual(r.input.piano_corrente, baseCambio.json);
        for (const [k, v] of Object.entries(cambio)) assert.equal(r.input[k], v);
        await roundtrip('P10', r);
        if (nome === 'ieri') {
          assert.equal(r.stato, 200);
          assert.deepEqual(r.json.registrato, { giorno, pasto: 'cena', stato: 'fuori' });
          assert.deepEqual(r.json.piano, baseCambio.json);
          const p = { ...profilo('P10'), inizio_settimana: baseCambio.json.inizio_settimana };
          return riepilogo(r, (await valuta(r.json.piano, p, foto)).violazioni);
        }
        if (r.json.esito === 'nessun_piano') testi(r.json.motivo);
        const v = await verificaCambio(baseCambio.json, { out: r.json, parete_ms: r.ms }, cambio, profilo('P10'), foto, indici(foto));
        return riepilogo(r, v.violazioni);
      });
    }
    await prova('errore input Python', async () => {
      const r = await http('P01', '/genera-piano', { seme: 101, attivita_ore_giorno: 999 });
      assert.equal(r.input.attivita_ore_giorno ?? r.input.profilo.attivita_ore_giorno, 999);
      assert.equal(r.stato, 400);
      assert.equal(r.json.esito, 'errore_input');
      testi(r.json.motivo);
      await roundtrip('P01', r);
      return riepilogo(r);
    });
    await prova('calibrazione', async () => {
      const primo = await http('P01', '/calibra', {});
      assert.equal(primo.stato, 200);
      assert.equal(primo.json.esito, 'calibrazione');
      controllaProfilo('P01', primo.input, {}, 'calibra');
      assert.equal(primo.input.pesate.length, 28);
      assert.deepEqual(primo.json, primo.output);
      const db = new DatabaseSync(sqlite, { readOnly: true });
      const stato = () => db.prepare('SELECT * FROM calibrazioni ORDER BY utente').all();
      try {
        const righe = stato();
        assert.equal(righe.length, 1);
        const versione = db.prepare('PRAGMA data_version');
        const prima = versione.get();
        const bytes = readFileSync(sqlite);
        const secondo = await http('P01', '/calibra', {});
        assert.equal(secondo.stato, 200);
        assert.equal(secondo.json.codice, 'NESSUNA_CORREZIONE_TROPPO_PRESTO');
        assert.equal(secondo.json.correzione, false);
        assert.equal(secondo.input, undefined);
        assert.deepEqual(stato(), righe);
        assert.deepEqual(versione.get(), prima);
        assert.deepEqual(readFileSync(sqlite), bytes);
        return { primo: primo.json.codice, secondo: secondo.json.codice, ms: [primo.ms, secondo.ms], scrittureSeconda: 0 };
      } finally {
        db.close();
      }
    });
    assert.ok(richiesteDb.length > 0 && richiesteDb.every(r => r.metodo === 'GET' || r.metodo === 'HEAD'));
    scriviLog({ richiesteDb: richiesteDb.length, errori });
    process.exitCode = errori ? 1 : 0;
  } finally {
    await servizio.chiudi();
    await new Promise(resolve => server.close(resolve));
    rmSync(cartella, { recursive: true, force: true });
  }
}

main().catch(e => { console.error(e); process.exitCode = 1; });
