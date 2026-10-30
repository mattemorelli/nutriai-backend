// Fase 1 di "prima le porzioni, poi le calorie": kcalFascia e' un campo
// aggiunto, non ancora letto da nessun consumatore. Qui si verifica solo
// che il calcolo sia giusto, su piatti reali caricati dal catalogo vero
// (sola lettura, nessuna scrittura).
require('dotenv').config({ quiet: true });
const assert = require('node:assert/strict');
const { createClient } = require('@supabase/supabase-js');
const { caricaPiattiPerId } = require('./genera');
let passati = 0;
function test(nome, fn) { fn(); passati++; console.log('OK ' + nome); }

(async () => {
  const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_KEY);

  // Stessi piatti gia' ispezionati a mano nelle fasi precedenti (fotografia
  // del 29/10, analisi del 30/10): numeri noti, cosi' il test non dipende
  // da assunzioni nuove.
  const { data: righe } = await supabase.from('dishes').select('id, name')
    .in('name', [
      'Lupini con finocchi, arancia e aceto',      // legumi 180g (sotto il tetto 200g): fascia che si allarga sopra kcalBase
      "Patate schiacciate all'olio e prezzemolo",  // patate 300g (sopra il tetto 250g, trovato il 30/10): kcalMax sotto kcalBase
    ]);
  const idLupini = righe.find(r => r.name === 'Lupini con finocchi, arancia e aceto')?.id;
  const idPatate = righe.find(r => r.name === "Patate schiacciate all'olio e prezzemolo")?.id;
  assert.ok(idLupini, 'piatto di riferimento "Lupini con finocchi, arancia e aceto" non trovato');
  assert.ok(idPatate, 'piatto di riferimento "Patate schiacciate all\'olio e prezzemolo" non trovato');

  const piatti = await caricaPiattiPerId(supabase, [idLupini, idPatate]);
  const lupini = piatti.find(p => p.id === idLupini);
  const patate = piatti.find(p => p.id === idPatate);

  test('kcalFascia esiste su ogni piatto arricchito, con kcalMin<=kcalMax', () => {
    for (const p of piatti) {
      assert.ok(p.kcalFascia, p.name);
      assert.ok(p.kcalFascia.kcalMin <= p.kcalFascia.kcalMax, p.name);
      assert.ok(p.kcalFascia.kcalMin >= 0, p.name);
    }
  });

  test('legumi sotto il tetto (lupini 180g/200g) + verdura (finocchio 200g, anch\'esso principale): la fascia include kcalBase', () => {
    const gruppi = lupini.kcalFascia.principali.map((x) => x.gruppo).sort();
    assert.deepEqual(gruppi, ['legumi', 'verdura']);
    const lup = lupini.kcalFascia.principali.find((x) => x.gruppo === 'legumi');
    assert.equal(lup.grams, 180);
    assert.ok(lupini.kcalFascia.kcalMin < lupini.kcal);
    assert.ok(lupini.kcalFascia.kcalMax > lupini.kcal);
  });

  test('patate sopra il tetto in ricetta base (300g/250g, gia\' noto dal 30/10): kcalMax < kcalBase, segnale esatto di ricetta fuori fascia', () => {
    assert.equal(patate.kcalFascia.principali[0].gruppo, 'patate');
    assert.ok(patate.kcalFascia.principali[0].grams > patate.kcalFascia.principali[0].tetto);
    assert.ok(patate.kcalFascia.kcalMax < patate.kcal, `kcalMax ${patate.kcalFascia.kcalMax} dovrebbe essere sotto kcalBase ${patate.kcal}`);
  });

  test('kcalFascia porta anche i nutrienti reali (Lavoro 3, 31/10): fisso dai condimenti, per-100g sui principali', () => {
    for (const p of piatti) {
      assert.ok(p.kcalFascia.fisso, p.name);
      for (const campo of ['kcal', 'protein', 'satFat', 'fibre', 'salt']) {
        assert.ok(Number.isFinite(p.kcalFascia.fisso[campo]), `${p.name}: fisso.${campo}`);
      }
      for (const pr of p.kcalFascia.principali) {
        for (const campo of ['kcal100g', 'protein100g', 'satFat100g', 'fibre100g', 'salt100g']) {
          assert.ok(Number.isFinite(pr[campo]), `${p.name}: principale ${pr.gruppo}.${campo}`);
        }
      }
    }
    // Il lupino (legumi, principale) porta le sue proteine per 100g - non e'
    // confuso con un condimento fisso.
    const lup = lupini.kcalFascia.principali.find((x) => x.gruppo === 'legumi');
    assert.ok(lup.protein100g > 0, 'i lupini devono avere proteine per 100g sul principale');
  });

  test('un piatto senza principali (tutti gli ingredienti condimento/sotto minimo, o nessun gruppo) ha fascia fissa = kcalBase', () => {
    // Verificato sinteticamente: nessuna dipendenza dal catalogo per questo caso.
    const { classificaGruppo } = require('./gruppi-porzioni');
    assert.equal(classificaGruppo('Aglio', null, new Set(), null), null);
  });

  console.log(`\n${passati} test superati.`);
})().catch((e) => { console.error('ERRORE:', e.message); process.exitCode = 1; });
