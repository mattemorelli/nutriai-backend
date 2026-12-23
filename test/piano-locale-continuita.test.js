'use strict';

// Quello che la persona ha detto o toccato deve valere anche sulla settimana dopo.
const test = require('node:test');
const assert = require('node:assert/strict');
const { creaGeneratoreApp, creaArchivioLocale } = require('../generatore-app');
const { avvia, pianoEsempio } = require('./fixtures/piano-locale.cjs');

const senzaId = p => ({ ...p, giorni: p.giorni.map(g => ({ ...g, pasti: g.pasti.map(m => ({ ...m,
  piatti: m.piatti.map(({ plan_item_id, ...d }) => d) })) })) });
const glutine = { tipo: 'allergia', severita: 'assoluto', categoria: 'glutine' };
const dati = vincoli => ({ utente: { sex: 'F', birth_year: 1990, height_cm: 170, diet: 'onnivoro', goal: 'mantenimento' },
  peso_kg: 70, target: { id: 't', kcal: 2000 }, vincoli });

function app() {
  const archivio = creaArchivioLocale(':memory:'), chiamate = [];
  const generatore = creaGeneratoreApp({
    env: { QUADRIO_GENERATORE_PYTHON: '1', QUADRIO_GENERATORE_SALVA_LOCALE: '1' }, archivio,
    fotografia: { fotografia: 'f', fotografia_sha256: 'x' }, adesso: () => new Date('2026-12-22T10:00:00'),
    leggiSaltati: async () => ({}), leggiDati: async () => dati([]),
    servizio: { richiedi: async r => { chiamate.push(r); return senzaId(pianoEsempio()); } },
  });
  const cena = id => archivio.leggiPiano('u', id).giorni[0].pasti[1].piatti[0].plan_item_id;
  const cambia = piano => generatore.genera('u', { operazione: 'cambia_pasto', piano_corrente: piano, oggi: 1, giorno: 3, pasto: 'pranzo' });
  return { archivio, chiamate, generatore, cena, cambia };
}

test('un piatto rimasto al suo posto appartiene alla settimana nuova', async () => {
  const { archivio, generatore, cena, cambia } = app();
  const prima = await generatore.genera('u', {});
  archivio.segnaEsito('u', cena(prima.id_locale), prima.id_locale, 'uova', 'cucinato', null, null, '2026-12-22');
  const dopo = await cambia(archivio.leggiPiano('u', prima.id_locale));
  assert.equal(cena(dopo.id_locale), cena(prima.id_locale));
  assert.equal(archivio.pianoDellaPortata('u', cena(dopo.id_locale)), dopo.id_locale);
  assert.equal(archivio.esitiPiano('u', dopo.id_locale).length, 1);
});

test("le allergie dichiarate all'ingresso valgono anche per le settimane dopo", async () => {
  const { archivio, chiamate, generatore, cambia } = app();
  const vincoli = i => chiamate[i].profilo.vincoli.map(v => v.categoria);
  const prima = await generatore.genera('u', {}, dati([glutine]));
  const dopo = await cambia(archivio.leggiPiano('u', prima.id_locale));
  assert.ok(dopo.salvato);
  await generatore.genera('u', {});
  assert.deepEqual([vincoli(0), vincoli(1), vincoli(2)], [['glutine'], ['glutine'], ['glutine']]);
});

test("rifare l'ingresso non riporta i piatti rifiutati due volte", async () => {
  const { archivio, chiamate, generatore } = app();
  for (const p of ['a', 'b']) archivio.segnaEsito('u', p, 'x', 'uova', 'saltato', 'gusto', null, '2026-12-22');
  await generatore.genera('u', {}, dati([]));
  assert.equal(chiamate[0].storico_esiti?.length, 2);
});

test('un «non mi piace» resta anche se al posto di quel piatto se ne cucina un altro', async () => {
  const { archivio } = app();
  archivio.segnaEsito('u', 'a', 'x', 'uova', 'saltato', 'gusto', null, '2026-12-22');
  archivio.segnaEsito('u', 'a', 'x', 'pesce', 'cucinato', null, null, '2026-12-23');
  archivio.segnaEsito('u', 'a', 'x', 'pesce', 'modificato', null, null, '2026-12-24');
  assert.deepEqual(archivio.esitiUtente('u').map(e => [e.dish_id, e.status]), [['uova', 'saltato'], ['pesce', 'modificato']]);
});

test("l'esito del piatto sostituito non passa a quello nuovo, e il conteggio somma i vecchi", async t => {
  const { chiedi, nuovoPiano, item, archivio } = await avvia(t);
  const id = nuovoPiano(), portata = item('mar-cena');
  const r = await chiedi('/esito', { plan_item_id: portata, status: 'saltato', skip_reason: 'gusto' });
  assert.equal(r.json.rifiuti_gusto, 1);
  assert.equal((await chiedi('/esiti?plan_id=' + id)).json.esiti.length, 1);
  const { piano, versione } = archivio.statoPiano('proprietario', id.slice(7));
  piano.giorni[0].pasti[1].piatti[0].dish_id = 'pesce';
  archivio.aggiornaPiano('proprietario', id.slice(7), versione, piano);
  assert.deepEqual((await chiedi('/esiti?plan_id=' + id)).json.esiti, []);
});

test('un archivio vecchio si apre senza perdere gli esiti', () => {
  const { DatabaseSync } = require('node:sqlite');
  const cartella = require('node:fs').mkdtempSync(require('node:path').join(require('node:os').tmpdir(), 'archivio-'));
  const file = require('node:path').join(cartella, 'a.sqlite');
  const vecchio = new DatabaseSync(file);
  vecchio.exec(`CREATE TABLE esiti (utente TEXT NOT NULL, portata TEXT NOT NULL, piano TEXT NOT NULL, dish_id TEXT NOT NULL,
    status TEXT NOT NULL, skip_reason TEXT, liked INTEGER, quando TEXT NOT NULL, PRIMARY KEY (utente, portata));
    INSERT INTO esiti VALUES ('u', 'a', 'x', 'uova', 'saltato', 'gusto', NULL, '2026-12-22')`);
  vecchio.close();
  for (let i = 0; i < 2; i++) assert.deepEqual(creaArchivioLocale(file).esitiUtente('u').map(e => e.dish_id), ['uova']);
  creaArchivioLocale(file).segnaEsito('u', 'a', 'x', 'pesce', 'cucinato', null, null, '2026-12-23');
  assert.equal(creaArchivioLocale(file).esitiUtente('u').length, 2);
  require('node:fs').rmSync(cartella, { recursive: true });
});

test('chi giudica una modifica sa con quale calendario la settimana era nata', async () => {
  const { archivio, generatore } = app();
  const { id_locale } = await generatore.genera('u', {});
  const { contesto } = archivio.statoPiano('u', id_locale);
  const piano = archivio.leggiPiano('u', id_locale);
  piano.copertura = { scelta: 'tutti', giorni: [1, 2, 3, 4, 5, 6, 7].map(giorno => ({ giorno, da_portare: [], non_richiesto: [],
    richiesti: giorno === 5 ? ['colazione', 'pranzo'] : ['colazione', 'pranzo', 'cena'], fuori: giorno === 5 ? ['cena'] : [] })) };
  const r = await generatore.richiestaModifica('u', contesto, piano);
  assert.equal(r.profilo.calendario.stati[5].cena, 'fuori');
  assert.equal(r.calendario_origine.stati[5].cena, 'a_casa');
});
