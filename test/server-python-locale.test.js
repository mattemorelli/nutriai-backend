'use strict';
// Il server locale traduce gli esiti impossibili in 422 (dimostrato) o 503 (non dimostrato).
// Servizio finto: nessun processo Python.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { creaServerPythonLocale } = require('../server-python-locale');

const profilo = { kcal: 2000, peso_kg: 70, altezza_cm: 175, forza_min_settimana: 60 };

async function chiedi(risultato) {
  const cartella = fs.mkdtempSync(path.join(os.tmpdir(), 'server-locale-'));
  const fotografia = path.join(cartella, 'fotografia.json');
  fs.writeFileSync(fotografia, '{}');
  const servizio = { richiedi: async () => risultato, chiudi: async () => {} };
  const server = creaServerPythonLocale({ fotografia, servizio });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  try {
    const res = await fetch(`http://127.0.0.1:${server.address().port}/settimana`, {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ profilo, seme: 1 }),
    });
    return { stato: res.status, corpo: await res.json() };
  } finally {
    await new Promise(r => server.close(r));
    fs.rmSync(cartella, { recursive: true, force: true });
  }
}

const budgetBasso = extra => ({
  esito: 'impossibile', giorni: [],
  motivo: { codice: 'BUDGET_TROPPO_BASSO', spiegazione: ['Budget troppo basso.'] }, ...extra,
});

test('BUDGET_TROPPO_BASSO con ricerca_esaurita risponde 422', async () => {
  const { stato, corpo } = await chiedi(budgetBasso({ ricerca_esaurita: true }));
  assert.equal(stato, 422);
  assert.equal(corpo.messaggio, 'Budget troppo basso.');
});

test('BUDGET_TROPPO_BASSO senza ricerca_esaurita risponde 503', async () => {
  const { stato } = await chiedi(budgetBasso({ ricerca_esaurita: false }));
  assert.equal(stato, 503);
});

test('VINCOLI_INCOMPATIBILI (esclusioni alimentari senza piano) risponde 422 col messaggio per l\'utente', async () => {
  const frase = 'Con le tue esclusioni alimentari e le altre regole non riusciamo a preparare una settimana di pasti.';
  const { stato, corpo } = await chiedi({
    esito: 'impossibile', giorni: [], ricerca_esaurita: false,
    motivo: { codice: 'ricerca_non_conclusa', codice_app: 'VINCOLI_INCOMPATIBILI', frase, spiegazione: ['Limite aritmetico.'] },
  });
  assert.equal(stato, 422);
  assert.equal(corpo.messaggio, frase);
});

test('Un conflitto dimostrato anche senza il tetto risponde 422', async () => {
  const spiegazione = 'I vincoli del profilo sono in conflitto.';
  const { stato, corpo } = await chiedi({
    esito: 'impossibile', giorni: [], ricerca_esaurita: true,
    motivo: { codice: 'vincoli_in_conflitto', minimo_dimostrato: true, spiegazione: [spiegazione] },
  });
  assert.equal(stato, 422);
  assert.equal(corpo.messaggio, spiegazione);
});

test('errore_input di Python risponde 400 e conserva il motivo', async () => {
  const risultato = { esito: 'errore_input', motivo: { codice: 'INPUT_FUORI_LIMITE', campo: 'eta' } };
  const { stato, corpo } = await chiedi(risultato);
  assert.equal(stato, 400);
  assert.deepEqual(corpo, risultato);
});

test('GRAVE_SOTTOPESO_MEDICO risponde 422 con la spiegazione', async () => {
  const frase = 'Consulta un medico.';
  const { stato, corpo } = await chiedi({
    esito: 'impossibile', stato_ricerca: 'nessun_piano', ricerca_esaurita: true,
    motivo: { codice: 'GRAVE_SOTTOPESO_MEDICO', frase, spiegazione: [frase] },
  });
  assert.equal(stato, 422);
  assert.equal(corpo.messaggio, frase);
});
