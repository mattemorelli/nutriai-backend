const assert = require('node:assert/strict');
const { porziona, bilanciaNutrienti } = require('./porziona');
let passati = 0;
function test(nome, fn) { fn(); passati++; console.log('OK ' + nome); }

function piatto(id, kcalMin, kcalMax) {
  return { piatto: { id, kcalFascia: { kcalMin, kcalMax, principali: [] } } };
}

// Piatto con nutrienti reali (Lavoro 3): un principale che va dal suo
// minimo al suo tetto, piu' un fisso (condimento) che non scala mai -
// stessa forma che genera.js produce davvero (fasciaKcalDi, Fase 1+3).
function piattoNutrienti(id, { fisso, principale }) {
  const kcalMin = fisso.kcal + principale.kcal100g * principale.minimo / 100;
  const kcalMax = fisso.kcal + principale.kcal100g * principale.tetto / 100;
  return { piatto: { id, kcalFascia: { kcalMin, kcalMax, principali: [principale], fisso } } };
}
const limitiAmpi = { saleMaxGiorno: 999, satMaxGiorno: 999, fibraMinGiorno: 0 };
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

// ---------- Lavoro 3 (31/10): nutrienti dentro le fasce ----------
// Due piatti con nutrienti REALI (non una densita' media inventata): un
// secondo di carne bianca, proteico, e un primo di pasta, povero di
// proteine ma piu' ricco di fibra - esattamente il tipo di scambio che
// bilanciaProteine/bilanciaGrassi fanno oggi in genera.js, qui con le
// densita' calcolate sugli estremi reali del piatto.
function pollo() {
  return piattoNutrienti('pollo', {
    fisso: { kcal: 50, protein: 1, satFat: 0.5, fibre: 1, salt: 0.05 },
    principale: { gruppo: 'carne_bianca', grams: 100, minimo: 70, tetto: 150, kcal100g: 120, protein100g: 22, satFat100g: 1, fibre100g: 0, salt100g: 0.1 },
  });
}
function pasta() {
  return piattoNutrienti('pasta', {
    fisso: { kcal: 30, protein: 0, satFat: 3, fibre: 0, salt: 0.5 },
    principale: { gruppo: 'pasta_riso', grams: 80, minimo: 56, tetto: 100, kcal100g: 360, protein100g: 12, satFat100g: 0.1, fibre100g: 3, salt100g: 0.01 },
  });
}
function proteinaTotale(pasti) {
  return pasti.reduce((s, p) => {
    const e = { kcalMin: p.piatto.kcalFascia.kcalMin, kcalMax: p.piatto.kcalFascia.kcalMax };
    const estremi = require('./porziona').estremiNutrientiDi(p.piatto.kcalFascia);
    const densita = (estremi.protein1 - estremi.protein0) / (e.kcalMax - e.kcalMin);
    return s + estremi.protein0 + (p.kcal - e.kcalMin) * densita;
  }, 0);
}

test('bilanciaNutrienti: sposta kcal dal piatto meno proteico al piu\' proteico, dentro le fasce, senza cambiare il totale del giorno', () => {
  const { distribuisciDentroFascia, bilanciaNutrienti } = require('./porziona');
  const giorno = [pollo(), pasta()];
  const pasti = distribuisciDentroFascia(giorno, 450);
  const totaleIniziale = pasti.reduce((s, p) => s + p.kcal, 0);
  const esito = bilanciaNutrienti(pasti, 34, limitiAmpi);
  assert.equal(esito.proteinaRaggiunta, true);
  assert.equal(esito.proteina_mancante, 0);
  assert.ok(Math.abs(proteinaTotale(pasti) - 34) < 1e-6);
  assert.ok(Math.abs(pasti.reduce((s, p) => s + p.kcal, 0) - totaleIniziale) < 1e-6, 'il totale kcal del giorno non deve cambiare');
  for (const p of pasti) {
    assert.ok(p.kcal >= p.piatto.kcalFascia.kcalMin - 1e-6, p.piatto.id);
    assert.ok(p.kcal <= p.piatto.kcalFascia.kcalMax + 1e-6, p.piatto.id);
  }
  // il pollo ha preso kcal, la pasta ne ha cedute - mai il contrario.
  assert.ok(pasti.find((p) => p.piatto.id === 'pollo').fattoreFascia > 0.331761);
  assert.ok(pasti.find((p) => p.piatto.id === 'pasta').fattoreFascia < 0.331761);
});

test('bilanciaNutrienti: se le fasce di oggi non bastano, lo dichiara (proteinaRaggiunta:false) e resta comunque dentro le fasce', () => {
  const { distribuisciDentroFascia, bilanciaNutrienti } = require('./porziona');
  const giorno = [pollo(), pasta()];
  const pasti = distribuisciDentroFascia(giorno, 450);
  const totaleIniziale = pasti.reduce((s, p) => s + p.kcal, 0);
  const esito = bilanciaNutrienti(pasti, 45, limitiAmpi); // irraggiungibile: il massimo coi due piatti e' ~38.6
  assert.equal(esito.proteinaRaggiunta, false);
  assert.ok(esito.proteina_mancante > 0);
  assert.ok(Math.abs(pasti.reduce((s, p) => s + p.kcal, 0) - totaleIniziale) < 1e-6);
  for (const p of pasti) {
    assert.ok(p.kcal >= p.piatto.kcalFascia.kcalMin - 1e-6, p.piatto.id);
    assert.ok(p.kcal <= p.piatto.kcalFascia.kcalMax + 1e-6, p.piatto.id);
  }
});

test('bilanciaNutrienti: il tetto di sale del giorno frena lo scambio anche se la fascia avrebbe ancora spazio', () => {
  const { distribuisciDentroFascia, bilanciaNutrienti } = require('./porziona');
  const polloSalato = pollo();
  polloSalato.piatto.kcalFascia.principali[0].salt100g = 0.3; // il pollo, qui, e' il piatto che RICEVE kcal
  const giorno = [polloSalato, pasta()];
  const pasti = distribuisciDentroFascia(giorno, 450);
  const limiti = { ...limitiAmpi, saleMaxGiorno: 0.9 }; // appena sopra il sale iniziale del giorno
  const esito = bilanciaNutrienti(pasti, 34, limiti); // la stessa proteina minima del primo test, qui raggiungibile solo per fascia
  assert.equal(esito.proteinaRaggiunta, false, 'il sale deve fermare lo scambio prima che le proteine chiudano');
  const saleFinale = pasti.reduce((s, p) => {
    const e = require('./porziona').estremiNutrientiDi(p.piatto.kcalFascia);
    const densita = (e.salt1 - e.salt0) / (p.piatto.kcalFascia.kcalMax - p.piatto.kcalFascia.kcalMin);
    return s + e.salt0 + (p.kcal - p.piatto.kcalFascia.kcalMin) * densita;
  }, 0);
  assert.ok(saleFinale <= limiti.saleMaxGiorno + 1e-6, `sale finale ${saleFinale} oltre il tetto ${limiti.saleMaxGiorno}`);
});

test('bilanciaNutrienti: il pavimento di fibra del giorno frena lo scambio quando a cedere kcal e\' il piatto piu\' fibroso', () => {
  const { distribuisciDentroFascia, bilanciaNutrienti } = require('./porziona');
  const giorno = [pollo(), pasta()]; // la pasta (che cede kcal) e' l'unica fonte di fibra qui
  const pasti = distribuisciDentroFascia(giorno, 450);
  const limiti = { ...limitiAmpi, fibraMinGiorno: 3.0 }; // appena sotto la fibra iniziale del giorno
  const esito = bilanciaNutrienti(pasti, 34, limiti);
  assert.equal(esito.proteinaRaggiunta, false, 'la fibra deve fermare lo scambio prima che le proteine chiudano');
  const fibraFinale = pasti.reduce((s, p) => {
    const e = require('./porziona').estremiNutrientiDi(p.piatto.kcalFascia);
    const densita = (e.fibre1 - e.fibre0) / (p.piatto.kcalFascia.kcalMax - p.piatto.kcalFascia.kcalMin);
    return s + e.fibre0 + (p.kcal - p.piatto.kcalFascia.kcalMin) * densita;
  }, 0);
  assert.ok(fibraFinale >= limiti.fibraMinGiorno - 1e-6, `fibra finale ${fibraFinale} sotto il pavimento ${limiti.fibraMinGiorno}`);
});

test('porziona(): dentro la fascia, con target.proteinaMinima e opzioni.limiti, chiude le proteine senza uscire da nessuna fascia', () => {
  const giorno = [pollo(), pasta()];
  const r = porziona(giorno, { kcal: 450, proteinaMinima: 34 }, { limiti: limitiAmpi });
  assert.equal(r.motivo, 'dentro_la_fascia');
  assert.equal(r.proteinaRaggiunta, true);
  for (const p of r.pasti) {
    assert.ok(p.kcal >= p.piatto.kcalFascia.kcalMin - 1e-6, p.piatto.id);
    assert.ok(p.kcal <= p.piatto.kcalFascia.kcalMax + 1e-6, p.piatto.id);
  }
  assert.ok(Math.abs(r.pasti.reduce((s, p) => s + p.kcal, 0) - 450) < 1e-6);
});

test('porziona(): senza target.proteinaMinima/opzioni.limiti il comportamento resta quello di Fase 2 (solo kcal)', () => {
  const r = porziona(giornoBase(), { kcal: 1600 });
  assert.equal(r.motivo, 'dentro_la_fascia');
  assert.equal(r.proteinaRaggiunta, true); // nessun bilanciamento richiesto: nulla da segnalare
  assert.equal(r.proteina_mancante, 0);
});

console.log(`\n${passati} test superati.`);
