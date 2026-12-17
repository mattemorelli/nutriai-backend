'use strict';
// Blocco 5, passo 1: il confronto in ombra non deve cambiare né rallentare l'app.
// Servizio e database finti. Il ponte locale verifica solo la conversione del calendario.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const {
  ombraAcceso, profiloPerPython, raccogliDatiUtente, riepilogoPython, riepilogoVecchio, creaOmbra, creaOmbraDaAmbiente, avviaConPrioritaBassa, SPENTA,
} = require('../ombra-python');
const { datiUtenteDaProfiloBanco } = require('../strumenti/ombra-banco');
const { proteineTarget } = require('../fabbisogno');

const ADESSO = new Date('2026-12-14T10:00:00Z');
const profiliBanco = (() => { const p = require('../banco/profili.json'); return Array.isArray(p) ? p : p.profili; })();
const cartellaTemp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'ombra-'));
const righe = cartella => {
  const file = path.join(cartella, 'confronti.jsonl');
  return fs.existsSync(file) ? fs.readFileSync(file, 'utf8').trim().split('\n').filter(Boolean).map(r => JSON.parse(r)) : [];
};
const attendi = ms => new Promise(r => setTimeout(r, ms));

function pianoPython({ gradino = 'AB_2' } = {}) {
  const giorno = n => ({
    giorno: n, totali: { kcal: 2000 + n, proteine_g: 100, fibra_g: 30 },
    pasti: [{ id: 'pranzo', tipo: 'pranzo', piatti: [{ dish_id: `piatto-${n}` }, { dish_id: 'piatto-comune' }] }],
  });
  return {
    versione_formato: 1, esito: 'piano', ricerca_esaurita: false, gradino: { id: gradino, soglia_salute: 6 },
    concessioni: [], tempo_ms: 31234.56, avvisi: [{ campo: 'iron_mg_100g', frase: 'Totale noto come minimo prudente.' }],
    giorni: [1, 2, 3, 4, 5, 6, 7].map(giorno),
  };
}
const vecchio = { plan_id: 'p1', seed: 303, gradino: '3', concessioni: [], giorni_conformi: 7, dish_ids: ['a', 'b', 'b', 'c'] };
const datiP01 = () => datiUtenteDaProfiloBanco(profiliBanco[0], ADESSO);

function nuova({ servizio, leggiDati = async () => datiP01(), cartella = cartellaTemp(), ...resto } = {}) {
  const chiamate = [];
  const finto = servizio ?? { richiedi: async r => { chiamate.push(r); return pianoPython(); } };
  const ombra = creaOmbra({ servizio: () => finto, leggiDati, fotografia: '/x/2026-12-13-allineato.json', fotografia_sha256: 'abc', cartella, adesso: () => ADESSO, ...resto });
  return { ombra, cartella, chiamate };
}

// ---------- interruttore ----------

test('interruttore: spento di default, acceso solo con 1 o true', () => {
  assert.equal(ombraAcceso({}), false);
  assert.equal(ombraAcceso({ QUADRIO_GENERATORE_OMBRA: '0' }), false);
  assert.equal(ombraAcceso({ QUADRIO_GENERATORE_OMBRA: '' }), false);
  assert.equal(ombraAcceso({ QUADRIO_GENERATORE_OMBRA: '1' }), true);
  assert.equal(ombraAcceso({ QUADRIO_GENERATORE_OMBRA: 'true' }), true);
});

test('interruttore spento: nessuna chiamata a Python, nessun file, nessuna lettura', async () => {
  let servizi = 0;
  let letture = 0;
  const cartella = cartellaTemp();
  const ombra = creaOmbraDaAmbiente({
    client: { from: () => { letture++; throw new Error('non deve leggere'); } },
    env: { QUADRIO_OMBRA_CARTELLA: cartella }, creaServizio: () => { servizi++; return { richiedi: async () => { servizi++; } }; },
  });
  assert.equal(ombra, SPENTA);
  await ombra.pianifica({ userId: 'u', vecchio, seme: 303, sorgente: 'genera-piano' });
  assert.equal(servizi, 0);
  assert.equal(letture, 0);
  assert.deepEqual(righe(cartella), []);
});

test('interruttore acceso da ambiente: legge solo (select), chiama Python e scrive il confronto', async () => {
  const cartella = cartellaTemp();
  const dati = datiP01();
  const tabelle = {
    users: dati.utente, body_measurements: { weight_kg: dati.peso_kg }, training_sessions: [],
    user_constraints: [], energy_targets: { id: 't1', kcal: 1500, protein_g_min: 60 },
  };
  const operazioni = [];
  const client = { from(tabella) {
    const q = {
      select() { operazioni.push(`select:${tabella}`); return q; }, eq() { return q; }, order() { return q; }, limit() { return q; }, range() { return q; },
      maybeSingle: async () => ({ data: tabelle[tabella], error: null }),
      then: (ok, ko) => Promise.resolve({ data: tabelle[tabella], error: null }).then(ok, ko),
      insert() { operazioni.push('SCRITTURA'); throw new Error('scrittura'); }, update() { operazioni.push('SCRITTURA'); throw new Error('scrittura'); },
      upsert() { operazioni.push('SCRITTURA'); throw new Error('scrittura'); }, delete() { operazioni.push('SCRITTURA'); throw new Error('scrittura'); },
      rpc() { operazioni.push('SCRITTURA'); throw new Error('scrittura'); },
    };
    return q;
  } };
  const richieste = [];
  const ombra = creaOmbraDaAmbiente({
    client, env: { QUADRIO_GENERATORE_OMBRA: '1', QUADRIO_OMBRA_CARTELLA: cartella },
    creaServizio: () => ({ richiedi: async r => { richieste.push(r); return pianoPython(); } }),
  });
  assert.equal(ombra.acceso, true);
  await ombra.pianifica({ userId: 'utente-vero-123', vecchio, seme: 303, sorgente: 'genera-piano' });
  assert.equal(richieste.length, 1);
  assert.ok(operazioni.length > 0 && operazioni.every(o => o.startsWith('select:')), operazioni.join());
  const [riga] = righe(cartella);
  assert.equal(riga.python.trovato, true);
  assert.ok(!JSON.stringify(riga).includes('utente-vero-123'), 'l\'id utente non deve comparire nel file');
});

// ---------- contratto della richiesta a Python ----------

test('richiesta a Python: seme, kcal del target confermato, proteine calcolate, fotografia e SHA, nessuna sostituzione', async () => {
  const { ombra, chiamate } = nuova({ leggiDati: async () => {
    const d = datiP01();
    return { ...d, target: { kcal: 1620 } }; // il target confermato vince su qualunque altro valore
  } });
  await ombra.pianifica({ userId: 'u', vecchio, seme: 303, sorgente: 'genera-piano' });
  const r = chiamate[0];
  assert.equal(r.operazione, 'genera');
  assert.equal(r.seme, 303);
  assert.equal(r.kcal, 1620);
  assert.equal(r.profilo.kcal, 1620);
  assert.equal(r.protein_g_min, proteineTarget({ peso: 55, altezzaCm: 160, minutiForza: 0 }));
  assert.equal(r.fotografia, '/x/2026-12-13-allineato.json');
  assert.equal(r.fotografia_sha256, 'abc');
  assert.equal(r.prepara_sostituzioni, false);
});

test('profilo: i profili di prova del banco tornano identici, attrezzi compresi', () => {
  let uguali = 0;
  for (const p of profiliBanco) {
    const { profilo, motivi } = profiloPerPython({ ...datiUtenteDaProfiloBanco(p, ADESSO), adesso: ADESSO });
    assert.deepEqual(motivi, [], p.id);
    const { id, descrizione, ...atteso } = p;
    const { calendario, pranzo_fuori_giorni, ...campiStorici } = profilo;
    assert.deepEqual(campiStorici, atteso, p.id);
    assert.deepEqual(calendario.giorni_cucina, p.giorni_cucina);
    assert.deepEqual(pranzo_fuori_giorni, p.pranzo_fuori ? [1, 2, 3, 4, 5] : []);
    uguali++;
  }
  assert.equal(uguali, profiliBanco.length);
});

test('profilo: casi non rappresentabili si saltano con il motivo, senza approssimare', () => {
  const base = datiP01();
  const incompleto = { ...base.utente, pasti_casa: { 1: { pranzo: true, cena: false } } };
  assert.match(profiloPerPython({ ...base, utente: incompleto }).motivi[0], /pasti_casa/);
  const vincoloStrano = { ...base, vincoli: [{ kind: 'sanitario', severity: 'assoluto', food_id: null, categoria: null, subject: 'x' }] };
  assert.match(profiloPerPython({ ...vincoloStrano, adesso: ADESSO }).motivi[0], /vincolo non rappresentabile/);
  assert.match(profiloPerPython({ ...base, peso_kg: null, adesso: ADESSO }).motivi[0], /peso/);
  assert.match(profiloPerPython({ ...base, target: null, adesso: ADESSO }).motivi[0], /target/);
  assert.deepEqual(profiloPerPython({ adesso: ADESSO }).motivi, ['utente non letto']);
});

test('lettura dati: un errore di lettura diventa un errore del confronto, non un\'eccezione', async () => {
  const client = { from: () => { const q = { select: () => q, eq: () => q, order: () => q, limit: () => q, range: () => q, maybeSingle: async () => ({ data: null, error: { message: 'rete' } }), then: ok => ok({ data: null, error: { message: 'rete' } }) }; return q; } };
  await assert.rejects(raccogliDatiUtente(client, 'u'), /rete/);
});

// ---------- il confronto scritto ----------

test('confronto: tempo, trovato, gradino, avvisi, calorie e proteine medie, piatti distinti, vecchio accanto', async () => {
  const { ombra, cartella } = nuova();
  await ombra.pianifica({ userId: 'u', vecchio, dettaglioVecchio: { kcal_media_giorno: 1480.5, proteine_media_giorno: 71 }, seme: 303, sorgente: 'onboarding' });
  const [r] = righe(cartella);
  assert.equal(r.sorgente, 'onboarding');
  assert.equal(r.seme, 303);
  assert.deepEqual(r.catalogo, { file: '2026-12-13-allineato.json', sha256: 'abc' });
  assert.equal(r.python.trovato, true);
  assert.equal(r.python.gradino, 'AB_2');
  assert.equal(r.python.tempo_ms, 31234.6);
  assert.deepEqual(r.python.avvisi, ['Totale noto come minimo prudente.']);
  assert.equal(r.python.avvisi_n, 1);
  assert.equal(r.python.kcal_media_giorno, 2004);
  assert.equal(r.python.proteine_media_giorno, 100);
  assert.equal(r.python.piatti_distinti, 8); // 7 piatti diversi + 1 comune a tutti i giorni
  assert.equal(typeof r.attesa_ms, 'number');
  assert.equal(r.errore, null);
  assert.deepEqual(r.vecchio, { gradino: '3', concessioni: 0, allentamenti_veri: 0, segnalazioni: 0, deviazione_sequenza: 0, sforamento_tetto: 0, violazioni_massimi: 0, altre_segnalazioni: 0, giorni_conformi: 7, piatti_distinti: 3, kcal_media_giorno: 1480.5, proteine_media_giorno: 71, tempo_ms: null });
});

test('confronto: gli avvisi uguali compaiono una volta, con il totale', () => {
  const r = riepilogoPython({ ...pianoPython(), avvisi: [{ frase: 'A' }, { frase: 'A' }, { frase: 'B' }, 'A'] });
  assert.deepEqual(r.avvisi, ['A', 'B']);
  assert.equal(r.avvisi_n, 4);
});

test('confronto: nessun piano Python (impossibile o scaduto) si registra come non trovato', () => {
  const r = riepilogoPython({ esito: 'impossibile', ricerca_esaurita: false, giorni: [], gradino: null, tempo_ms: 57400 });
  assert.equal(r.trovato, false);
  assert.equal(r.kcal_media_giorno, null);
  assert.equal(r.piatti_distinti, null);
  assert.equal(r.esito, 'impossibile');
});

// ---------- Python spento, lento o in errore ----------

test('Python in errore, lento o con risposta rotta: nessuna eccezione, l\'errore va nel file', async () => {
  const casi = [
    ['rifiuta', { richiedi: () => Promise.reject(new Error('Servizio Python terminato (SIGKILL)')) }, /terminato/],
    ['lancia subito', { richiedi: () => { throw new Error('non avviabile'); } }, /non avviabile/],
    ['risposta nulla', { richiedi: async () => null }, null],
    ['mai risposta', { richiedi: () => new Promise(() => {}) }, /limite di tempo/],
  ];
  for (const [nome, servizio, atteso] of casi) {
    const { ombra, cartella } = nuova({ servizio, limiteMs: 60 });
    await assert.doesNotReject(ombra.pianifica({ userId: 'u', vecchio, seme: 1, sorgente: 'genera-piano' }), nome);
    const [r] = righe(cartella);
    assert.ok(r, nome);
    if (atteso) assert.match(r.errore.messaggio, atteso, nome);
    else assert.equal(r.python.trovato, false, nome);
  }
});

test('lettura dei dati o scrittura del file in errore: nessuna eccezione', async () => {
  const { ombra, cartella } = nuova({ leggiDati: async () => { throw new Error('database non raggiungibile'); } });
  await assert.doesNotReject(ombra.pianifica({ userId: 'u', vecchio, seme: 1, sorgente: 'genera-piano' }));
  assert.match(righe(cartella)[0].errore.messaggio, /database non raggiungibile/);
  const file = path.join(cartellaTemp(), 'occupato');
  fs.writeFileSync(file, 'x'); // la "cartella" è un file: la scrittura fallisce
  const { ombra: guasta } = nuova({ cartella: file });
  await assert.doesNotReject(guasta.pianifica({ userId: 'u', vecchio, seme: 1, sorgente: 'genera-piano' }));
});

test('seme non valido o profilo non rappresentabile: nessuna chiamata a Python', async () => {
  const { ombra, chiamate, cartella } = nuova();
  await ombra.pianifica({ userId: 'u', vecchio, seme: undefined, sorgente: 'genera-piano' });
  assert.equal(chiamate.length, 0);
  assert.deepEqual(righe(cartella), []);
  const strano = nuova({ leggiDati: async () => ({ ...datiP01(), utente: { ...datiP01().utente, diet: 'fruttariano' } }) });
  await strano.ombra.pianifica({ userId: 'u', vecchio, seme: 5, sorgente: 'genera-piano' });
  assert.equal(strano.chiamate.length, 0);
  assert.match(righe(strano.cartella)[0].saltato[0], /dieta non rappresentabile/);
});

test('coda: un confronto in corso, uno in attesa, gli altri si saltano', async () => {
  let inCorso = 0;
  let massimo = 0;
  const servizio = { richiedi: async () => { inCorso++; massimo = Math.max(massimo, inCorso); await attendi(40); inCorso--; return pianoPython(); } };
  const { ombra, cartella } = nuova({ servizio });
  await Promise.all([1, 2, 3, 4, 5].map(seme => ombra.pianifica({ userId: 'u', vecchio, seme, sorgente: 'genera-piano' })));
  const r = righe(cartella);
  assert.equal(r.filter(x => x.python).length, 2);
  assert.equal(r.filter(x => x.saltato?.[0] === 'coda del confronto piena').length, 3);
  assert.ok(massimo <= 2);
});

// ---------- la risposta all'utente non cambia ----------

// Stessa forma delle due rotte vere: prima res.json(piano), poi (e solo poi) ombra.pianifica.
function avviaRotta(ombra, piano, ordine) {
  const server = http.createServer((req, res) => {
    const corpo = JSON.stringify({ ok: true, ...piano });
    res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' });
    res.end(corpo, () => ordine.push('risposta-inviata'));
    ordine.push('json-chiamato');
    ombra.pianifica({ userId: 'u', vecchio: piano, seme: piano.seed, sorgente: 'genera-piano' });
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve(server)));
}
function chiama(server) {
  return new Promise((resolve, reject) => {
    const inizio = Date.now();
    http.get({ host: '127.0.0.1', port: server.address().port, path: '/' }, res => {
      const parti = [];
      res.on('data', p => parti.push(p));
      res.on('end', () => resolve({ stato: res.statusCode, corpo: Buffer.concat(parti).toString('utf8'), ms: Date.now() - inizio }));
    }).on('error', reject);
  });
}

test('risposta all\'utente identica con interruttore spento, acceso, Python lento o rotto; e non aspetta Python', async () => {
  const piano = { plan_id: 'p1', giorni_conformi: 7, seed: 303, gradino: '3', concessioni: [], dish_ids: ['a', 'b'] };
  const scenari = {
    spento: SPENTA,
    acceso: nuova().ombra,
    'Python lento (400 ms)': nuova({ servizio: { richiedi: async () => { await attendi(400); return pianoPython(); } } }).ombra,
    'Python in errore': nuova({ servizio: { richiedi: () => Promise.reject(new Error('rotto')) } }).ombra,
    'Python che lancia': nuova({ servizio: { richiedi: () => { throw new Error('rotto'); } } }).ombra,
  };
  const risposte = {};
  for (const [nome, ombra] of Object.entries(scenari)) {
    const ordine = [];
    const server = await avviaRotta(ombra, piano, ordine);
    try { risposte[nome] = await chiama(server); } finally { await new Promise(r => server.close(r)); }
    assert.equal(ordine[0], 'json-chiamato', nome);
  }
  const base = risposte.spento;
  for (const [nome, r] of Object.entries(risposte)) {
    assert.equal(r.stato, 200, nome);
    assert.equal(r.corpo, base.corpo, nome);
  }
  assert.ok(risposte['Python lento (400 ms)'].ms < 300, `la risposta ha aspettato Python: ${risposte['Python lento (400 ms)'].ms} ms`);
  await attendi(450); // lascia chiudere i confronti in volo prima di cancellare le cartelle
});

test('il confronto non modifica il piano vecchio che sta per essere restituito', async () => {
  const piano = Object.freeze({ plan_id: 'p1', seed: 7, gradino: '3', concessioni: Object.freeze([]), dish_ids: Object.freeze(['a', 'b']) });
  const copia = structuredClone(piano);
  const { ombra } = nuova();
  await ombra.pianifica({ userId: 'u', vecchio: piano, seme: 7, sorgente: 'genera-piano' });
  assert.deepEqual(piano, copia);
});

// ---------- correzioni dopo la revisione ----------

test('profilo fuori dal perimetro di Python (kcal, eta, peso): si salta con il motivo, non è un errore di Python', async () => {
  for (const [campo, cambia, atteso] of [
    ['kcal', d => ({ ...d, target: { kcal: 1100 } }), /kcal fuori dal perimetro/],
    ['eta', d => ({ ...d, utente: { ...d.utente, birth_year: 2020 } }), /eta fuori dal perimetro/],
    ['peso', d => ({ ...d, peso_kg: 250 }), /peso_kg fuori dal perimetro/],
  ]) {
    const { ombra, chiamate, cartella } = nuova({ leggiDati: async () => cambia(datiP01()) });
    await ombra.pianifica({ userId: 'u', vecchio, seme: 9, sorgente: 'genera-piano' });
    assert.equal(chiamate.length, 0, campo);
    const [r] = righe(cartella);
    assert.match(r.saltato[0], atteso, campo);
    assert.equal(r.errore, undefined, campo);
  }
});

test('il limite di tempo parte quando il confronto inizia davvero, non mentre aspetta il precedente', async () => {
  let chiamate = 0;
  const servizio = { richiedi: async () => { chiamate++; await attendi(60); return pianoPython(); } };
  // limite 100 ms: il secondo confronto aspetta ~60 ms il primo e poi ne usa altri 60; da solo non scade
  const { ombra, cartella } = nuova({ servizio, limiteMs: 100 });
  await Promise.all([ombra.pianifica({ userId: 'u', vecchio, seme: 1, sorgente: 'genera-piano' }), ombra.pianifica({ userId: 'u', vecchio, seme: 2, sorgente: 'genera-piano' })]);
  const r = righe(cartella);
  assert.equal(chiamate, 2);
  assert.equal(r.filter(x => x.errore).length, 0);
  assert.equal(r.filter(x => x.python?.trovato).length, 2);
});

test('Python parte con priorità bassa (nice) e con gli stessi argomenti', () => {
  const chiamate = [];
  const avvia = avviaConPrioritaBassa((comando, argomenti, opzioni) => { chiamate.push([comando, argomenti, opzioni]); return 'figlio'; });
  assert.equal(avvia('/py/python', ['-B', '-m', 'quadrio_gen.servizio_jsonl'], { cwd: '/x' }), 'figlio');
  assert.deepEqual(chiamate[0], ['nice', ['-n', '10', '/py/python', '-B', '-m', 'quadrio_gen.servizio_jsonl'], { cwd: '/x' }]);
});

test('server.js: il confronto parte solo dopo res.json, in entrambe le rotte, e nasce da creaOmbraDaAmbiente', () => {
  const sorgente = fs.readFileSync(path.join(__dirname, '..', 'server.js'), 'utf8');
  assert.match(sorgente, /require\('\.\/ombra-python'\)\.creaOmbraDaAmbiente\(/);
  const blocco = (inizio, fine) => {
    const a = sorgente.indexOf(inizio);
    const b = sorgente.indexOf(fine, a);
    assert.ok(a >= 0 && b > a, inizio);
    return sorgente.slice(a, b);
  };
  for (const [rotta, fine, risposta] of [
    ["app.post('/genera-piano'", "app.post('/esito'", 'res.json({ ok: true, ...piano });'],
    ["app.post('/onboarding'", 'SCHERMATA "YOU"', 'res.json(giornoGratisGiaUsato'],
  ]) {
    const b = blocco(rotta, fine);
    assert.equal(b.split('ombra.pianifica(').length - 1, 1, rotta);
    assert.ok(b.indexOf(risposta) >= 0, rotta);
    assert.ok(b.indexOf('ombra.pianifica(') > b.indexOf(risposta), rotta + ': il confronto deve stare dopo la risposta');
    assert.ok(!/await\s+ombra\./.test(b), rotta + ': la risposta non aspetta il confronto');
  }
});

// ---------- concessioni del vecchio: allentamenti veri e segnalazioni ----------

const segnalazione = tipo => ({ gradino: null, tipo, giorno: 3, slot: 'secondo', vincolo: 'x', prima: 'a', dopo: 'b' });
const allentamento = gradino => ({ gradino, tipo: 'allentamento', giorno: 4, slot: 'secondo', vincolo: 'ripetizione_piatto', prima: 'a', dopo: 'b' });
const conta = concessioni => { const { concessioni: totale, allentamenti_veri, segnalazioni, deviazione_sequenza, sforamento_tetto, violazioni_massimi, altre_segnalazioni } = riepilogoVecchio({ concessioni }); return { totale, allentamenti_veri, segnalazioni, deviazione_sequenza, sforamento_tetto, violazioni_massimi, altre_segnalazioni }; };

test('concessioni: solo segnalazioni (gradino 0) -> zero allentamenti veri, il totale resta col nome di prima', () => {
  const r = conta([segnalazione('deviazione_sequenza'), segnalazione('deviazione_sequenza'), segnalazione('deviazione_sequenza'), segnalazione('sforamento_tetto')]);
  assert.deepEqual(r, { totale: 4, allentamenti_veri: 0, segnalazioni: 4, deviazione_sequenza: 3, sforamento_tetto: 1, violazioni_massimi: 1, altre_segnalazioni: 0 });
});

test('concessioni: un allentamento vero (ripetizione del piatto, gradino 1) non e\' una segnalazione', () => {
  const r = conta([allentamento('1')]);
  assert.deepEqual(r, { totale: 1, allentamenti_veri: 1, segnalazioni: 0, deviazione_sequenza: 0, sforamento_tetto: 0, violazioni_massimi: 0, altre_segnalazioni: 0 });
});

test('concessioni: caso misto, e le segnalazioni di un altro tipo non spariscono', () => {
  const r = conta([segnalazione('deviazione_sequenza'), allentamento('1'), allentamento('4b'), segnalazione('sforamento_tetto'), segnalazione('giornata_incompleta')]);
  assert.deepEqual(r, { totale: 5, allentamenti_veri: 2, segnalazioni: 3, deviazione_sequenza: 1, sforamento_tetto: 1, violazioni_massimi: 1, altre_segnalazioni: 1 });
  assert.equal(r.allentamenti_veri + r.segnalazioni, r.totale);
});

test('concessioni: assenti o illeggibili -> null, nessun errore; e il confronto scrive i numeri separati nel file', async () => {
  assert.deepEqual(conta(undefined), { totale: null, allentamenti_veri: null, segnalazioni: null, deviazione_sequenza: null, sforamento_tetto: null, violazioni_massimi: null, altre_segnalazioni: null });
  const { ombra, cartella } = nuova();
  await ombra.pianifica({ userId: 'u', vecchio: { ...vecchio, concessioni: [segnalazione('deviazione_sequenza'), allentamento('2')] }, seme: 303, sorgente: 'genera-piano' });
  const [riga] = righe(cartella);
  assert.equal(riga.vecchio.concessioni, 2);
  assert.equal(riga.vecchio.allentamenti_veri, 1);
  assert.equal(riga.vecchio.segnalazioni, 1);
  assert.equal(riga.vecchio.deviazione_sequenza, 1);
});

test('violazioni_massimi: i tetti delle quote superati (sforamento_tetto) si contano a parte e finiscono nel file del confronto', async () => {
  // P01 seme 101: pesce 6 volte con massimo 3. Nel vecchio generatore il massimo non e' un vincolo duro.
  const sforo = { gradino: null, tipo: 'sforamento_tetto', giorno: null, slot: null, vincolo: 'quota_massima_gruppo_proteico', prima: 3, dopo: 6, gruppo: 'pesce' };
  const r = riepilogoVecchio({ concessioni: [sforo, sforo, segnalazione('deviazione_sequenza'), allentamento('2')] });
  assert.equal(r.violazioni_massimi, 2);
  assert.equal(r.concessioni, 4); // il totale non cambia
  assert.equal(riepilogoVecchio({ concessioni: [segnalazione('deviazione_sequenza')] }).violazioni_massimi, 0);
  const { ombra, cartella } = nuova();
  await ombra.pianifica({ userId: 'u', vecchio: { ...vecchio, concessioni: [sforo] }, seme: 303, sorgente: 'genera-piano' });
  assert.equal(righe(cartella)[0].vecchio.violazioni_massimi, 1);
});

const { casi } = require('../generatore-py/tests/fixture_calendario_utenti_reali.json');
const settimana = [1, 2, 3, 4, 5, 6, 7];
const attesi = {
  feriali_a_casa_weekend_senza_cena: [[], [1, 2, 3, 4, 5]],
  pranzi_weekend_fuori: [[6, 7], settimana],
  tutto_a_casa: [[], settimana],
  griglia_nulla_pranzo_fuori_6_giorni_cucina: [settimana, [1, 2, 3, 4, 5, 6]],
  griglia_nulla_pranzo_fuori_senza_sabato: [settimana, [1, 2, 3, 4, 5, 7]],
};
function conCalendario(caso) {
  const d = datiP01();
  return { ...d, utente: { ...d.utente, ...caso }, adesso: ADESSO };
}

for (const caso of casi) test('calendario in ombra: ' + caso.nome, async () => {
  const [pranzi, cucina] = attesi[caso.nome];
  const { ombra, cartella, chiamate } = nuova({ leggiDati: async () => conCalendario(caso) });
  await ombra.pianifica({ userId: 'anonimo', vecchio, seme: 101 });
  assert.equal(chiamate.length, 1);
  const { profilo } = chiamate[0];
  assert.deepEqual(profilo.pranzo_fuori_giorni, pranzi);
  assert.equal(profilo.pranzo_fuori, !!pranzi.length);
  assert.deepEqual(profilo.giorni_cucina, cucina);
  assert.deepEqual(profilo.calendario, {
    scelta: 'tutti', giorni_cucina: cucina,
    stati: Object.fromEntries(settimana.map(g => [g, {
      colazione: 'a_casa', cena: 'a_casa', pranzo: pranzi.includes(g) ? 'da_portare' : 'a_casa',
    }])),
  });
  const [r] = righe(cartella);
  assert.deepEqual(r.calendario, { pranzi_da_portare: pranzi.length, cene_con_cucina: cucina.length, giorni_cucina: cucina });
  assert.deepEqual(r.equivalenza, { node: r.calendario, confronto_equivalente: true, motivo_non_equivalente: [] });
});

test('ponte offline: JS coincide con da_dati_vecchi e campi_profilo', t => {
  const cwd = path.join(__dirname, '..', 'generatore-py');
  const python = path.join(cwd, '.venv/bin/python');
  if (!fs.existsSync(python)) return t.skip('Ambiente Python locale assente');
  const esempi = [...casi, ...[null, [], [7, 1, 6], [6, 7]].map(cook_days => ({ ...casi[0], cook_days }))];
  const script = `
import json, sys
from quadrio_gen.calendario import da_dati_vecchi
out = []
for r in json.load(sys.stdin):
    c = da_dati_vecchi(r['pasti_casa'], r['cook_days'], r['lunch_away'])
    out.append(dict(c.campi_profilo(), calendario=c.come_dict()))
print(json.dumps(out))`;
  const dati = require('node:child_process').execFileSync(python, ['-B', '-c', script], { cwd, input: JSON.stringify(esempi) });
  const profili = esempi.map(c => {
    const { calendario, pranzo_fuori, pranzo_fuori_giorni, giorni_cucina } = profiloPerPython(conCalendario(c)).profilo;
    return { calendario, pranzo_fuori, pranzo_fuori_giorni, giorni_cucina };
  });
  assert.deepEqual(profili, JSON.parse(dati));
});

test('cene fuori che tolgono alcuni o tutti i giorni di cucina: confronto eseguito e non equivalente', async () => {
  for (const cook_days of [[1, 6], [6, 7]]) {
    const { ombra, cartella, chiamate } = nuova({ leggiDati: async () => conCalendario({ ...casi[0], cook_days }) });
    await ombra.pianifica({ userId: 'anonimo', vecchio, seme: 101 });
    const [r] = righe(cartella);
    assert.deepEqual(chiamate[0].profilo.giorni_cucina, cook_days.filter(g => g === 1));
    assert.deepEqual(r.equivalenza.node.giorni_cucina, cook_days);
    assert.equal(r.equivalenza.confronto_equivalente, false);
    assert.match(r.equivalenza.motivo_non_equivalente[0], /cene fuori/);
    assert.equal(r.errore, null);
    assert.equal(r.saltato, undefined);
  }
});

test('calendario: dati malformati saltati e precedenza della griglia sul booleano', () => {
  for (const cook_days of [[1, 1], [0], [8], ['1'], false])
    assert.match(profiloPerPython(conCalendario({ cook_days })).motivi[0], /cook_days/);
  const errato = { pasti_casa: null, lunch_away: 'true' };
  assert.match(profiloPerPython(conCalendario(errato)).motivi[0], /lunch_away/);
  assert.equal(profiloPerPython(conCalendario({ ...casi[2], lunch_away: true })).profilo.pranzo_fuori, false);
  for (const cook_days of [[], null])
    assert.deepEqual(profiloPerPython(conCalendario({ cook_days, pasti_casa: null })).profilo.giorni_cucina, settimana);
});

const { prova } = require('../strumenti/prova-ombra-utenti-veri');
const utenteFinto = (id, caso = casi[1]) => ({ id, email: id + '@posta.it', ...caso });

test('utenti veri --lista: pagine SQL ordinate, niente profili né Python, esclusi i test', async () => {
  const righe = Array.from({ length: 250 }, (_, i) => utenteFinto('casa-' + i, casi[2]));
  for (const [i, email] of ['Testino@posta.it', 'a@nutriai-test.invalid', 'b@posta.INVALID', 'c@EXAMPLE.org'].entries())
    righe[i] = { ...utenteFinto('prova-' + i), email };
  righe[4] = utenteFinto(require('../test-users').TEST_USERS.basso.id);
  righe[5].lunch_away = true;
  righe.push(utenteFinto('cena', casi[0]), utenteFinto('pranzo'), utenteFinto('nulla', casi[3]));
  const pagine = [];
  const sql = testo => {
    assert.match(testo, /^SELECT .*\s+FROM public.users u JOIN auth.users a ON a.id = u.id\s+ORDER BY u.id LIMIT 250 OFFSET \d+$/);
    const offset = Number(testo.split(' OFFSET ')[1]);
    pagine.push(offset);
    return righe.slice(offset, offset + 250);
  };
  assert.deepEqual(await prova({ lista: true, sql }), { conteggio: 3 });
  assert.deepEqual(pagine, [0, 250]);
});

function clientFinto(utenti) {
  return { from(tabella) {
    let id;
    const q = {
      select: () => q, eq(_, valore) { id = valore; return q; }, order: () => q, limit: () => q,
      async maybeSingle() {
        const u = utenti.find(r => r.id === id);
        return { data: { users: conCalendario(u).utente, body_measurements: { weight_kg: 55 },
          energy_targets: u.senzaTarget ? null : { kcal: 1620 } }[tabella] };
      },
      async range(da, a) {
        const righe = tabella === 'training_sessions' ? Array(501).fill({ activity: 'pesi', minutes_per_week: 1 }) : [];
        return { data: righe.slice(da, a + 1) };
      },
    };
    return q;
  } };
}

test('utenti veri: dry, salti, paginazione e chiamate locali, nessun piano o identificativo nel JSON', async () => {
  const utenti = [utenteFinto('riservato-a', { ...casi[0], cook_days: [6] }),
    { ...utenteFinto('riservato-b'), senzaTarget: true }, utenteFinto('riservato-c', casi[3])];
  const richieste = [];
  const opzioni = { sql: () => utenti, client: clientFinto(utenti), catalogo: { fotografia: '/finta', fotografia_sha256: 'abc' },
    servizio: () => ({ async richiedi(r) {
      richieste.push(r);
      if (richieste.length === 2) throw new Error('riservato-c');
      return pianoPython();
    } }) };
  const dry = await prova({ ...opzioni, dry: true });
  assert.equal(richieste.length, 0);
  assert.equal(dry.risultati[0].valido, null);
  assert.equal(dry.risultati[2].calendario.pranzi_da_portare, 7);
  const rapporto = await prova(opzioni);
  const [a, b, c] = rapporto.risultati;
  assert.equal(richieste.length, 2);
  assert.equal(richieste[0].profilo.forza_min_settimana, 501);
  assert.equal(richieste[0].prepara_sostituzioni, false);
  assert.equal(richieste[0].fotografia_sha256, 'abc');
  assert.equal(a.equivalenza.confronto_equivalente, false);
  assert.equal(a.errore, null);
  assert.deepEqual([a.valido, a.esito, a.gradino, a.tempo_ms], [true, 'piano', 'AB_2', 31234.6]);
  assert.match(a.utente, /^[0-9a-f]{12}$/);
  assert.deepEqual(b.saltato, ['target calorico non letto']);
  assert.equal(c.errore, 'servizio Python');
  assert.doesNotMatch(JSON.stringify([dry, rapporto, richieste]), /riservato|@posta|piatto-comune/);
});

test('ombra: anche un errore SQL che riporta lo UUID lascia solo l’impronta', async () => {
  const userId = 'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee';
  const { ombra, cartella } = nuova({ leggiDati: async id => { throw new Error('lettura ' + id); } });
  await ombra.pianifica({ userId, vecchio, seme: 101 });
  const [r] = righe(cartella);
  assert.equal(r.errore.messaggio, 'lettura ' + r.utente);
  assert.ok(!JSON.stringify(r).includes(userId));
});
