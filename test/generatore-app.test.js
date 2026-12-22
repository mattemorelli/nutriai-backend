'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');

function modulo() {
  try {
    return require('../generatore-app');
  } catch (e) {
    if (e.code !== 'MODULE_NOT_FOUND' || !e.message.includes("'../generatore-app'")) throw e;
    assert.fail('Il percorso Python dell’app manca');
  }
}

const esitoPiano = {
  esito: 'piano', seme: 101, giorni: [{ giorno: 1, pasti: [] }],
  avvisi: [{ codice: 'A' }], concessioni: [{ regola: 'B' }],
};
const dati = {
  utente: { sex: 'F', birth_year: 1990, height_cm: 170, diet: 'onnivoro', goal: 'mantenimento' },
  peso_kg: 70, target: { id: 'target', kcal: 2200 },
  vincoli: [{ kind: 'allergia', severity: 'assoluto', categoria: 'latte' }],
  minuti_forza: 90, attivita_ore_giorno: 0.5,
};

function dispositivo(risultato = esitoPiano, opzioni = {}) {
  const chiamate = [];
  const { creaGeneratoreApp } = modulo();
  const app = creaGeneratoreApp({
    env: { QUADRIO_GENERATORE_PYTHON: '1' },
    leggiDati: async () => dati, leggiPesate: async () => [],
    servizio: { richiedi: async richiesta => { chiamate.push(richiesta); return risultato; } },
    fotografia: { fotografia: 'catalogo', fotografia_sha256: 'sha' },
    ...opzioni,
  });
  return { app, chiamate };
}

test('interruttore spento non apre il percorso Python', () => {
  assert.equal(modulo().creaGeneratoreApp({ env: {} }), null);
});

test('la generazione passa tutte le scelte e restituisce il piano senza salvarlo', async () => {
  const { app, chiamate } = dispositivo();
  const esito = await app.genera('u', {
    seme: 101, pasti_scelti: 'solo_pranzo', budget_fascia: 'media', budget_settimanale_eur: 50,
    testo_other: 'no funghi', sostenibili: true, riuso_ingredienti: true,
    attivita_ore_giorno: 2.1, obiettivo: 'dimagrire',
    vincoli: [{ tipo: 'altro', severita: 'assoluto', categoria: 'pesce' }],
    fotografia: 'ignorata', kcal: 100,
  });
  const [r] = chiamate;
  assert.equal(r.operazione, 'genera');
  assert.equal(r.profilo.calendario.scelta, 'solo_pranzo');
  assert.equal(r.profilo.budget_fascia, 'media');
  assert.equal(r.profilo.budget_settimanale_eur, 50);
  assert.equal(r.profilo.testo_other, 'no funghi');
  assert.equal(r.profilo.attivita_ore_giorno, 2.1);
  assert.equal(r.profilo.obiettivo, 'dimagrire');
  assert.deepEqual(r.profilo.vincoli.map(v => v.categoria), ['latte', 'pesce']);
  assert.equal(r.sostenibili, true);
  assert.equal(r.riuso_ingredienti, true);
  assert.equal(r.fotografia, 'catalogo');
  assert.equal(r.kcal, 2200);
  assert.deepEqual(esito, { ...esitoPiano, salvato: false });
});

test('pasto fuori e sgarro passano il contesto e usano le calorie del piano originale', async () => {
  const { app, chiamate } = dispositivo();
  const piano_corrente = { ...esitoPiano, copertura: { D: 5, target_coperto_kcal: 10500 } };
  const contesto = { piano_corrente, oggi: 2, storico_esiti: [], bloccati: [], sostenibili: true };
  await app.genera('u', { ...contesto, operazione: 'cambia_pasto', giorno: 3, pasto: 'pranzo' });
  await app.genera('u', { ...contesto, operazione: 'imposta_sgarro', giorni: [4, 6] });
  assert.equal(chiamate[0].operazione, 'cambia_pasto');
  assert.equal(chiamate[0].giorno, 3);
  assert.equal(chiamate[0].pasto, 'pranzo');
  assert.equal(chiamate[0].oggi, 2);
  assert.equal(chiamate[0].sostenibili, true);
  assert.equal(chiamate[0].kcal, 2100);
  assert.deepEqual(chiamate[0].piano_corrente, piano_corrente);
  assert.deepEqual(chiamate[0].bloccati, []);
  assert.deepEqual(chiamate[0].storico_esiti, []);
  assert.deepEqual(chiamate[1].giorni, [4, 6]);
});

test('nessun piano ed errore input mantengono motivi, lingue e diagnostica', async () => {
  const motivo = { codice: 'BUDGET_TROPPO_BASSO', frase: 'Budget basso', frase_en: 'Low budget', minimo_eur: 85 };
  const risposta = { esito: 'impossibile', motivo, diagnostica: { prova: true } };
  const nessuno = await dispositivo(risposta).app.genera('u', {});
  assert.deepEqual(nessuno, { ...risposta, esito: 'nessun_piano', salvato: false });
  const errore = { esito: 'errore_input', motivo: { codice: 'INPUT_FUORI_LIMITE', proposta: { obiettivo: 'mantenere' } } };
  assert.deepEqual(await dispositivo(errore).app.genera('u', {}), { ...errore, salvato: false });
  assert.equal(modulo().statoRisposta(nessuno), 422);
  assert.equal(modulo().statoRisposta({ esito: 'nessun_piano', motivo: { codice: 'ricerca_non_conclusa' } }), 503);
  assert.equal(modulo().statoRisposta(errore), 400);
});

test('una prova di impossibilità risponde 422 con una frase definitiva, una ricerca aperta 503', async () => {
  for (const [status, chiusura] of [['INFEASIBLE', 'impossibilita_dimostrata'], ['IMPOSSIBILE_CAPACITA', 'impossibile_capacita']]) {
    const esito = await dispositivo({ esito: 'impossibile', stato_ricerca: 'ricerca_inconclusa',
      motivo: { codice: 'ricerca_non_conclusa', status, chiusura } }).app.genera('u', {});
    assert.equal(modulo().statoRisposta(esito), 422);
    assert.equal(esito.motivo.frase, 'Con queste scelte non possiamo preparare un piano.');
  }
  const aperta = await dispositivo({ esito: 'impossibile', stato_ricerca: 'ricerca_inconclusa',
    motivo: { codice: 'ricerca_non_conclusa', status: 'UNKNOWN', chiusura: 'tempo_esaurito' } }).app.genera('u', {});
  assert.equal(modulo().statoRisposta(aperta), 503);
});

test('JSON senza oggetto e nessun piano senza motivo hanno un esito leggibile', async () => {
  const { app, chiamate } = dispositivo({ esito: 'impossibile', motivo: null });
  assert.equal((await app.genera('u', [])).esito, 'errore_input');
  assert.equal(chiamate.length, 0);
  const risultato = await app.genera('u', {});
  assert.equal(risultato.esito, 'nessun_piano');
  assert.equal(risultato.motivo.codice, 'ricerca_non_conclusa');
  assert.ok(risultato.motivo.frase_en);
});

test('il trasporto Supabase locale respinge scritture e RPC POST', async () => {
  const chiamate = [];
  const leggi = modulo().fetchSolaLettura(async (...args) => chiamate.push(args));
  await leggi('https://esempio.invalid/rest/v1/users', { method: 'GET' });
  for (const method of ['POST', 'PATCH', 'DELETE', 'PUT']) {
    await assert.rejects(leggi('https://esempio.invalid/rest/v1/rpc/salva', { method }), /sola lettura/);
  }
  assert.equal(chiamate.length, 1);
});

test('calibrazione riservata ogni sette giorni per utente, con ultima correzione e kcal corrette', async () => {
  const { creaArchivioLocale } = modulo();
  const archivio = creaArchivioLocale(':memory:');
  let giorno = new Date('2026-12-10T12:00:00Z');
  const richieste = [];
  const { app } = dispositivo(esitoPiano, {
    archivio, adesso: () => giorno,
    leggiPesate: async () => [{ data: '2026-12-09', peso_kg: 70 }],
    servizio: { richiedi: async r => {
      richieste.push(r);
      return r.operazione === 'calibra'
        ? { esito: 'calibrazione', codice: 'CALIBRAZIONE_APPLICATA', correzione: true, kcal: 2150 }
        : esitoPiano;
    } },
  });
  const risposte = await Promise.all([app.calibra('u', {}), app.calibra('u', {})]);
  assert.ok(risposte.some(r => r.codice === 'NESSUNA_CORREZIONE_TROPPO_PRESTO'));
  assert.equal(richieste.length, 1);
  assert.equal(richieste[0].ultima_correzione, null);
  assert.equal(richieste[0].profilo.obiettivo, 'mantenimento');
  assert.equal(richieste[0].profilo.attivita_ore_giorno, 0.5);
  assert.ok(richieste[0].basale_kcal > 1200);
  assert.deepEqual(richieste[0].pesate, [{ data: '2026-12-09', peso_kg: 70 }]);
  await app.calibra('altro', {});
  await app.genera('u', {});
  assert.equal(richieste[2].kcal, 2150);
  giorno = new Date('2026-12-17T11:59:59Z');
  await app.calibra('u', {});
  assert.equal(richieste.length, 3);
  giorno = new Date('2026-12-17T12:00:00Z');
  await app.calibra('u', {});
  assert.equal(richieste[3].ultima_correzione, '2026-12-10');
  assert.equal(richieste[3].kcal, 2150);
});

test('salvataggio locale conserva il risultato intero in una riga e salta i rifiuti', async () => {
  const archivio = modulo().creaArchivioLocale(':memory:');
  const opzioni = { archivio, env: { QUADRIO_GENERATORE_PYTHON: '1', QUADRIO_GENERATORE_SALVA_LOCALE: '1' } };
  const risultato = await dispositivo(esitoPiano, opzioni).app.genera('u', {});
  assert.equal(risultato.salvato, true);
  assert.deepEqual(archivio.leggiPiano('u', risultato.id_locale), esitoPiano);
  assert.equal(archivio.leggiPiano('altro', risultato.id_locale), null);
  const rifiuto = await dispositivo({ esito: 'nessun_piano' }, opzioni).app.genera('u', {});
  assert.equal(rifiuto.salvato, false);
  assert.equal(rifiuto.id_locale, undefined);
});

for (const codice of [
  'NESSUNA_CORREZIONE_DATI_INSUFFICIENTI', 'NESSUNA_CORREZIONE_GIA_IN_LINEA',
  'NESSUNA_CORREZIONE_TROPPO_PRESTO', 'errore_input', 'errore Python',
]) {
  test(`un tentativo senza correzione (${codice}) permette di riprovare subito`, async t => {
    const { mkdtempSync, rmSync } = require('node:fs');
    const { tmpdir } = require('node:os');
    const { join } = require('node:path');
    const cartella = mkdtempSync(join(tmpdir(), 'calibrazione-'));
    t.after(() => rmSync(cartella, { recursive: true, force: true }));
    const percorso = join(cartella, 'archivio.sqlite');
    const { creaArchivioLocale } = modulo();
    const adesso = () => new Date('2026-12-10T12:00:00Z');
    let termina;
    let inizio;
    const iniziata = new Promise(resolve => { inizio = resolve; });
    const prima = dispositivo(esitoPiano, {
      archivio: creaArchivioLocale(percorso), adesso,
      servizio: { richiedi: () => new Promise((resolve, reject) => {
        termina = () => {
          if (codice === 'errore Python') reject(new Error(codice));
          else if (codice === 'errore_input') resolve({ esito: codice });
          else resolve({ esito: 'calibrazione', codice, correzione: false });
        };
        inizio();
      }) },
    }).app;
    let richieste = 0;
    const seconda = dispositivo(esitoPiano, {
      archivio: creaArchivioLocale(percorso), adesso,
      servizio: { richiedi: async () => {
        richieste++;
        return { esito: 'calibrazione', codice: 'CALIBRAZIONE_APPLICATA', correzione: true, kcal: 2150 };
      } },
    }).app;
    const attesa = prima.calibra('u');
    await iniziata;
    assert.equal((await seconda.calibra('u')).codice, 'NESSUNA_CORREZIONE_TROPPO_PRESTO');
    assert.equal(richieste, 0);
    termina();
    if (codice === 'errore Python') await assert.rejects(attesa, /errore Python/);
    else assert.equal((await attesa).esito, codice === 'errore_input' ? codice : 'calibrazione');
    assert.equal((await seconda.calibra('u')).codice, 'CALIBRAZIONE_APPLICATA');
    assert.equal((await prima.calibra('u')).codice, 'NESSUNA_CORREZIONE_TROPPO_PRESTO');
    assert.equal(richieste, 1);
  });
}
