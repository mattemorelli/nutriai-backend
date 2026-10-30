const assert = require('node:assert/strict');
const { validaPorzioni } = require('./valida-porzioni');
let passati = 0;
function test(nome, fn) { fn(); passati++; console.log('OK ' + nome); }

function riga(giorno, meal, dishId, ingredientiServiti) {
  return { day_of_week: giorno, meal, dish_id: dishId, ingredientiServiti };
}

test('piano pulito: nessun errore', () => {
  const piano = [
    riga(1, 'colazione', 'd1', [{ gruppo: 'yogurt', grams: 125 }, { gruppo: 'frutta_fresca', grams: 150 }]),
    riga(1, 'pranzo', 'd2', [{ gruppo: 'pasta_riso', grams: 90, contesto: 'piatto_unico' }, { gruppo: 'legumi', grams: 150 }, { gruppo: 'olio', grams: 10 }]),
    riga(1, 'cena', 'd3', [{ gruppo: 'carne_bianca', grams: 130 }, { gruppo: 'verdura', grams: 200 }, { gruppo: 'olio', grams: 10 }]),
  ];
  const r = validaPorzioni(piano);
  assert.equal(r.valido, true);
  assert.deepEqual(r.errori, []);
});

test('porzione oltre il tetto del suo gruppo: rifiutato', () => {
  const piano = [riga(1, 'cena', 'd3', [{ gruppo: 'carne_rossa', grams: 150 }])]; // tetto 100
  const r = validaPorzioni(piano);
  assert.equal(r.valido, false);
  assert.equal(r.errori[0].tipo, 'porzione_oltre_tetto');
  assert.equal(r.errori[0].gruppo, 'carne_rossa');
});

test('porzione sotto il minimo del suo gruppo: rifiutato', () => {
  const piano = [riga(1, 'pranzo', 'd2', [{ gruppo: 'legumi', grams: 50 }])]; // minimo 105
  const r = validaPorzioni(piano);
  assert.equal(r.valido, false);
  assert.equal(r.errori[0].tipo, 'porzione_sotto_minimo');
});

test('pasta/riso: tetto diverso per piatto unico (110g) e primo con secondo (100g)', () => {
  const okPiattoUnico = validaPorzioni([riga(1, 'pranzo', 'd', [{ gruppo: 'pasta_riso', grams: 108, contesto: 'piatto_unico' }])]);
  assert.equal(okPiattoUnico.valido, true);
  const noPrimoConSecondo = validaPorzioni([riga(1, 'pranzo', 'd', [{ gruppo: 'pasta_riso', grams: 108 }])]);
  assert.equal(noPrimoConSecondo.valido, false);
  assert.equal(noPrimoConSecondo.errori[0].tetto, 100);
});

test('olio oltre 37g nel giorno (somma di tutte le righe), anche se ogni singola riga e\' sotto il tetto per pasto', () => {
  const piano = [
    riga(1, 'pranzo', 'd1', [{ gruppo: 'olio', grams: 15 }]),
    riga(1, 'cena', 'd2', [{ gruppo: 'olio', grams: 15 }]),
    riga(1, 'spuntino', 'd3', [{ gruppo: 'olio', grams: 10 }]),
  ];
  const r = validaPorzioni(piano);
  assert.equal(r.valido, false);
  assert.equal(r.errori[0].tipo, 'olio_oltre_il_giorno');
  assert.equal(r.errori[0].grams, 40);
});

test('olio entro 37g nel giorno: nessun errore', () => {
  const piano = [riga(1, 'pranzo', 'd1', [{ gruppo: 'olio', grams: 15 }]), riga(1, 'cena', 'd2', [{ gruppo: 'olio', grams: 15 }])];
  assert.equal(validaPorzioni(piano).valido, true);
});

test('frutta secca oltre 30g nel giorno: rifiutato anche se in una sola occasione', () => {
  const piano = [riga(1, 'colazione', 'd1', [{ gruppo: 'frutta_secca', grams: 40 }])];
  const r = validaPorzioni(piano);
  assert.equal(r.valido, false);
  assert.equal(r.errori[0].tipo, 'frutta_secca_oltre');
});

test('frutta secca in piu di un\'occasione nello stesso giorno: rifiutato anche se il totale e\' sotto 30g', () => {
  const piano = [
    riga(1, 'colazione', 'd1', [{ gruppo: 'frutta_secca', grams: 15 }]),
    riga(1, 'spuntino', 'd2', [{ gruppo: 'frutta_secca', grams: 10 }]),
  ];
  const r = validaPorzioni(piano);
  assert.equal(r.valido, false);
  assert.ok(r.errori.some((e) => e.tipo === 'frutta_secca_piu_occasioni'));
});

test('frutta secca una sola occasione, entro 30g: nessun errore', () => {
  const piano = [riga(1, 'colazione', 'd1', [{ gruppo: 'frutta_secca', grams: 30 }])];
  assert.equal(validaPorzioni(piano).valido, true);
});

test('pane a colazione: sempre rifiutato, qualunque quantita\' (anche dentro la fascia normale del pane)', () => {
  const piano = [riga(1, 'colazione', 'd1', [{ gruppo: 'pane', grams: 40 }])]; // 40g e' dentro [35,60]: qui l'unico problema e' la colazione
  const r = validaPorzioni(piano);
  assert.equal(r.valido, false);
  assert.equal(r.errori.length, 1);
  assert.equal(r.errori[0].tipo, 'pane_a_colazione');
});

test('pane a pranzo o cena: ammesso (la regola vieta solo la colazione)', () => {
  const piano = [riga(1, 'pranzo', 'd1', [{ gruppo: 'pane', grams: 60 }])];
  assert.equal(validaPorzioni(piano).valido, true);
});

test('Lavoro 4c: cereali da colazione, fiocchi d\'avena, fette biscottate e biscotti secchi sono ammessi a colazione', () => {
  for (const gruppo of ['cereali_colazione', 'fette_biscottate', 'biscotti_secchi']) {
    const piano = [riga(1, 'colazione', 'd1', [{ gruppo, grams: 30 }])];
    assert.equal(validaPorzioni(piano).valido, true, gruppo);
  }
});

test('Lavoro 4c: pasta/riso e patate sono vietati a colazione come il pane (nessuna base amidacea fuori dall\'elenco ammesso)', () => {
  for (const [gruppo, grams] of [['pasta_riso', 90], ['patate', 200]]) {
    const piano = [riga(1, 'colazione', 'd1', [{ gruppo, grams }])];
    const r = validaPorzioni(piano);
    assert.equal(r.valido, false, gruppo);
    assert.equal(r.errori.length, 1, gruppo);
    assert.equal(r.errori[0].tipo, 'base_secca_non_ammessa_a_colazione', gruppo);
    assert.equal(r.errori[0].gruppo, gruppo);
  }
});

test('Lavoro 4c: pasta/riso e patate restano ammessi a pranzo o cena (la regola vieta solo la colazione, come il pane)', () => {
  const piano = [riga(1, 'pranzo', 'd1', [{ gruppo: 'patate', grams: 200 }, { gruppo: 'pasta_riso', grams: 90, contesto: 'piatto_unico' }])];
  assert.equal(validaPorzioni(piano).valido, true);
});

test('le fasce B.2 dei pasti non sono controllate qui: nessun campo kcal in ingresso, nessun errore possibile su quello', () => {
  // Il validatore non riceve nemmeno le kcal per pasto: non puo' rifiutare
  // per quello, per costruzione dell'interfaccia (correzione 5).
  const piano = [riga(1, 'colazione', 'd1', [{ gruppo: 'yogurt', grams: 125 }])];
  assert.equal(validaPorzioni(piano).valido, true);
});

test('saltare o spostare un pasto (nessuna riga per quel giorno/pasto) non e\' mai un errore', () => {
  const piano = [riga(1, 'pranzo', 'd1', [{ gruppo: 'verdura', grams: 150 }])]; // niente colazione, niente cena quel giorno
  assert.equal(validaPorzioni(piano).valido, true);
});

test('gruppi che non crescono (olio, frutta_secca) non hanno un controllo di tetto/minimo per riga', () => {
  // 5g di olio (sotto qualunque minimo ragionevole) non deve generare
  // 'porzione_sotto_minimo': olio e' CRESCE=false, controllato solo a
  // livello di giorno (37g), mai riga per riga.
  const piano = [riga(1, 'pranzo', 'd1', [{ gruppo: 'olio', grams: 5 }])];
  assert.equal(validaPorzioni(piano).valido, true);
});

test('un gruppo non riconosciuto (es. erbe/spezie, mai classificate) non genera errori', () => {
  const piano = [riga(1, 'pranzo', 'd1', [{ gruppo: null, grams: 2 }])];
  assert.equal(validaPorzioni(piano).valido, true);
});

test('piu errori insieme vengono riportati tutti, non solo il primo', () => {
  const piano = [
    riga(2, 'colazione', 'd1', [{ gruppo: 'pane', grams: 40 }, { gruppo: 'frutta_secca', grams: 40 }]),
    riga(2, 'cena', 'd2', [{ gruppo: 'carne_rossa', grams: 200 }]),
  ];
  const r = validaPorzioni(piano);
  assert.equal(r.valido, false);
  const tipi = r.errori.map((e) => e.tipo).sort();
  assert.deepEqual(tipi, ['frutta_secca_oltre', 'pane_a_colazione', 'porzione_oltre_tetto']);
});

test('giorni diversi sono indipendenti: un errore nel giorno 1 non si propaga al giorno 2', () => {
  const piano = [
    riga(1, 'pranzo', 'd1', [{ gruppo: 'olio', grams: 40 }]), // sopra 37g, solo giorno 1
    riga(2, 'pranzo', 'd2', [{ gruppo: 'olio', grams: 15 }]),
  ];
  const r = validaPorzioni(piano);
  assert.equal(r.errori.length, 1);
  assert.equal(r.errori[0].day_of_week, 1);
});

console.log(`\n${passati} test superati.`);
