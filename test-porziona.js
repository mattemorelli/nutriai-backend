const assert = require('node:assert/strict');
const { porziona } = require('./porziona');
let passati = 0;
function test(nome, fn) { fn(); passati++; console.log('OK ' + nome); }

function piatto(id, kcalMin, kcalMax) {
  return { piatto: { id, kcalFascia: { kcalMin, kcalMax, principali: [] } } };
}
function giornoBase() {
  return [
    { ...piatto('colazione', 300, 400), meal: 'colazione', slot: 'colazione' },
    { ...piatto('primo', 400, 600), meal: 'pranzo', slot: 'primo' },
    { ...piatto('contorno_pranzo', 100, 200), meal: 'pranzo', slot: 'contorno' },
    { ...piatto('secondo', 350, 550), meal: 'cena', slot: 'secondo' },
    { ...piatto('contorno_cena', 100, 200), meal: 'cena', slot: 'contorno' },
  ];
}
// totale: min=1250, max=1950

test('dentro la fascia: ogni piatto resta fra il suo kcalMin e kcalMax, qualunque target intermedio', () => {
  for (const target of [1250, 1400, 1600, 1950]) {
    const r = porziona(giornoBase(), { kcal: target });
    assert.equal(r.raggiungibile, true);
    assert.equal(r.motivo, 'dentro_la_fascia');
    for (const p of r.pasti) {
      assert.ok(p.kcal >= p.piatto.kcalFascia.kcalMin - 1e-6, p.piatto.id);
      assert.ok(p.kcal <= p.piatto.kcalFascia.kcalMax + 1e-6, p.piatto.id);
    }
    const somma = r.pasti.reduce((s, p) => s + p.kcal, 0);
    assert.ok(Math.abs(somma - target) < 1e-6, `somma ${somma} != target ${target}`);
  }
});

test('mai una porzione oltre il tetto: anche con un gap enorme, ogni piatto si ferma al suo kcalMax', () => {
  const r = porziona(giornoBase(), { kcal: 5000 }, {});
  for (const p of r.pasti) assert.ok(p.kcal <= p.piatto.kcalFascia.kcalMax + 1e-6, p.piatto.id);
});

test('sotto il minimo: raggiungibile=false, il chiamante deve scegliere piatti piu leggeri (porziona non lo fa da sola)', () => {
  const r = porziona(giornoBase(), { kcal: 900 });
  assert.equal(r.raggiungibile, false);
  assert.equal(r.motivo, 'sotto_il_minimo_giorno');
  assert.ok(r.kcal_oltre_minimo > 0);
});

test('sopra il massimo: le leve si usano nell\'ordine esatto pane -> frutta/yogurt -> colazione componibile -> pasto completo -> spuntini', () => {
  const leve = {
    pane: { kcal: 100 },
    fruttaOYogurt: { kcal: 80 },
    colazioneComponibile: { kcal: 150 },
    pastoCompleto: { kcal: 300 },
    spuntino: { kcal: 120 },
  };
  // gap totale = 2200-1950 = 250: deve usare SOLO pane (100) e fruttaOYogurt (80) e fermarsi
  // a meta' di colazioneComponibile (70 su 150), mai saltare un gradino.
  const r = porziona(giornoBase(), { kcal: 2200 }, { leve, numeroSpuntini: 2 });
  assert.equal(r.raggiungibile, true);
  assert.deepEqual(r.leveUsate.map((l) => l.leva), ['pane', 'fruttaOYogurt', 'colazioneComponibile']);
  assert.equal(r.leveUsate[0].kcal, 100);
  assert.equal(r.leveUsate[1].kcal, 80);
  assert.ok(Math.abs(r.leveUsate[2].kcal - 70) < 1e-6);
  assert.equal(r.concessione, null);
});

test('le leve si fermano al loro massimo e passano alla successiva, non tornano mai indietro', () => {
  const leve = { pane: { kcal: 60 }, fruttaOYogurt: { kcal: 50 }, colazioneComponibile: { kcal: 40 }, pastoCompleto: { kcal: 1000 }, spuntino: { kcal: 100 } };
  // gap = 250: pane(60)+fruttaOYogurt(50)+colazioneComponibile(40) = 150, resta 100 -> pastoCompleto
  const r = porziona(giornoBase(), { kcal: 2200 }, { leve, numeroSpuntini: 0 });
  assert.deepEqual(r.leveUsate.map((l) => l.leva), ['pane', 'fruttaOYogurt', 'colazioneComponibile', 'pastoCompleto']);
  assert.equal(r.leveUsate[0].kcal, 60);
  assert.equal(r.leveUsate[3].kcal, 100);
});

test('mai un terzo spuntino automatico: con numeroSpuntini=2 la leva spuntino si usa al massimo 2 volte, qualunque sia il gap residuo', () => {
  const leve = { spuntino: { kcal: 50 } }; // nessun'altra leva disponibile
  const r = porziona(giornoBase(), { kcal: 3000 }, { leve, numeroSpuntini: 2 });
  const usiSpuntino = r.leveUsate.filter((l) => l.leva === 'spuntino');
  assert.equal(usiSpuntino.length, 2);
  assert.deepEqual(usiSpuntino.map((l) => l.occorrenza), [1, 2]);
  // il gap e' enorme (1050) e la sola leva disponibile ne chiude solo 100: deve restare una concessione
  assert.ok(r.concessione);
  assert.equal(r.concessione.tipo, 'fabbisogno_non_raggiunto');
});

test('numeroSpuntini=0: la leva spuntino non si usa mai, anche se disponibile', () => {
  const leve = { spuntino: { kcal: 50 } };
  const r = porziona(giornoBase(), { kcal: 2100 }, { leve, numeroSpuntini: 0 });
  assert.equal(r.leveUsate.filter((l) => l.leva === 'spuntino').length, 0);
  assert.equal(r.concessione.tipo, 'fabbisogno_non_raggiunto');
});

test('concessione fabbisogno_non_raggiunto: riporta le kcal mancanti esatte, il piano resta "raggiungibile" (si salva comunque)', () => {
  const r = porziona(giornoBase(), { kcal: 2500 }, { leve: { pane: { kcal: 60 } }, numeroSpuntini: 0 });
  assert.equal(r.raggiungibile, true); // si salva comunque, con la concessione
  assert.equal(r.concessione.tipo, 'fabbisogno_non_raggiunto');
  assert.ok(Math.abs(r.concessione.kcal_mancanti - (2500 - 1950 - 60)) < 1e-6);
});

test('leva assente (null/non passata) viene saltata senza errori, si passa alla successiva', () => {
  const r = porziona(giornoBase(), { kcal: 2100 }, { leve: { pane: null, fruttaOYogurt: { kcal: 200 } }, numeroSpuntini: 0 });
  assert.deepEqual(r.leveUsate.map((l) => l.leva), ['fruttaOYogurt']);
});

console.log(`\n${passati} test superati.`);
