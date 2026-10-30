const assert = require('node:assert/strict');
const { PORZIONE, TETTO, TETTO_PASTA_RISO, MINIMO, CRESCE, classificaGruppo, gruppoFormaggio, risolviGruppo } = require('./gruppi-porzioni');
let passati = 0;
function test(nome, fn) { fn(); passati++; console.log('OK ' + nome); }

// ---------- minimi = 0.7x la porzione, per ogni gruppo ----------
test('minimo e\' 0.7x la porzione standard per ogni gruppo', () => {
  for (const [g, p] of Object.entries(PORZIONE)) {
    assert.equal(MINIMO[g], Number((p.grammi * 0.7).toFixed(1)), g);
  }
});

// ---------- tetti noti (B.1 approvato) ----------
test('tetti B.1 dei gruppi esistenti sono quelli approvati', () => {
  assert.equal(TETTO.pane, 60);
  assert.equal(TETTO.patate, 250);
  assert.equal(TETTO.verdura, 300);
  assert.equal(TETTO.carne_rossa, 100);
  assert.equal(TETTO.carne_bianca, 150);
  assert.equal(TETTO.pesce_fresco, 180);
  assert.equal(TETTO.pesce_conservato, 80);
  assert.equal(TETTO.uova, 100);
  assert.equal(TETTO.legumi, 200);
  assert.equal(TETTO.formaggio_leggero, 100);
  assert.equal(TETTO.formaggio_grasso, 50);
  assert.equal(TETTO_PASTA_RISO.primo_con_secondo, 100);
  assert.equal(TETTO_PASTA_RISO.piatto_unico, 110);
});

test('i gruppi nuovi hanno un tetto 1.5x la porzione (nostra scelta)', () => {
  for (const g of ['frutta_fresca', 'yogurt', 'cereali_colazione', 'fette_biscottate', 'biscotti_secchi', 'polenta']) {
    assert.ok(Math.abs(TETTO[g] - Math.round(PORZIONE[g].grammi * 1.5)) <= 1, g);
  }
});

test('latte: tetto a mano 250g (una tazza grande, 31/10) - non segue il moltiplicatore 1.5x degli altri gruppi nuovi', () => {
  assert.equal(TETTO.latte, 250);
  assert.notEqual(TETTO.latte, Math.round(PORZIONE.latte.grammi * 1.5));
});

// ---------- olio e frutta secca non crescono mai ----------
test('olio e frutta secca sono gli unici due gruppi che non crescono', () => {
  assert.equal(CRESCE.olio, false);
  assert.equal(CRESCE.frutta_secca, false);
  const altri = Object.keys(CRESCE).filter((g) => g !== 'olio' && g !== 'frutta_secca');
  assert.ok(altri.every((g) => CRESCE[g] === true));
});

// ---------- classificazione: casi noti dal catalogo reale ----------
test('patate/pane/legumi/uova/carne arrivano da categorie_alimenti', () => {
  assert.equal(classificaGruppo('Patate bianche', null, new Set(['patate']), null), 'patate');
  assert.equal(classificaGruppo('Pane integrale', null, new Set(['glutine', 'pane']), null), 'pane');
  assert.equal(classificaGruppo('Lenticchie cotte', null, new Set(['legumi']), null), 'legumi');
  assert.equal(classificaGruppo('Uovo', null, new Set(['uova']), null), 'uova');
  assert.equal(classificaGruppo('Vitello magro', null, new Set(['carne_rossa']), null), 'carne_rossa');
  assert.equal(classificaGruppo('Petto di pollo', null, new Set(['carne_bianca']), null), 'carne_bianca');
});

test('crostacei e molluschi arrivano dalle categorie esistenti (nuovo in questa fase)', () => {
  assert.equal(classificaGruppo('Gamberetti', null, new Set(['crostacei']), null), 'crostacei_molluschi');
  assert.equal(classificaGruppo('Vongole', null, new Set(['molluschi']), null), 'crostacei_molluschi');
});

test('pesce fresco vs conservato per nome', () => {
  assert.equal(classificaGruppo('Salmone', null, new Set(['pesce']), null), 'pesce_fresco');
  assert.equal(classificaGruppo('Tonno in scatola', null, new Set(['pesce']), null), 'pesce_conservato');
});

test('frutta secca da categoria_impatto, non dall\'allergene frutta_guscio', () => {
  assert.equal(classificaGruppo('Mandorle', null, new Set(['frutta_guscio']), 'frutta_secca'), 'frutta_secca');
  // il latte di mandorla e' l'allergene (frutta_guscio) ma NON l'alimento vero (categoria_impatto nullo per il latte)
  assert.equal(classificaGruppo('Latte di mandorla', null, new Set(['frutta_guscio']), null), null);
});

test('pasta/riso per nome, con le esclusioni (paste non di grano/riso)', () => {
  assert.equal(classificaGruppo('Pasta secca', null, new Set(['glutine']), null), 'pasta_riso');
  assert.equal(classificaGruppo('Riso basmati', null, new Set(), null), 'pasta_riso');
  // "Pasta di curry rosso" (pasta di gamberetti, non pasta di grano) e'
  // tagga'ta crostacei/pesce per davvero (contiene pasta di gamberetti) -
  // il classificatore la risolve correttamente su quel gruppo, prima ancora
  // di arrivare al controllo pasta/riso (ordine delle categorie esistenti).
  assert.equal(classificaGruppo('Pasta di curry rosso', null, new Set(['glutine', 'pesce', 'crostacei']), null), 'crostacei_molluschi');
  assert.equal(classificaGruppo('Pasta di tamarindo', null, new Set(), null), null);
});

test('olio per nome, mai confuso con altro', () => {
  assert.equal(classificaGruppo('Olio di oliva', null, new Set(), null), 'olio');
  assert.equal(classificaGruppo('Olio di semi', null, new Set(), null), 'olio');
});

test('formaggio solo dentro latticini, risolto leggero/grasso dal fat_100g', () => {
  const grezzo = classificaGruppo('Parmigiano', 28.6, new Set(['latticini', 'lattosio']), null);
  assert.deepEqual(grezzo, { gruppo: 'formaggio', fat100g: 28.6 });
  assert.equal(risolviGruppo(grezzo), 'formaggio_grasso');
  const leggero = classificaGruppo('Formaggio cremoso magro', 15, new Set(['latticini', 'lattosio']), null);
  assert.equal(risolviGruppo(leggero), 'formaggio_leggero');
  assert.equal(gruppoFormaggio(25), 'formaggio_leggero');
  assert.equal(gruppoFormaggio(25.1), 'formaggio_grasso');
});

test('latte e yogurt (nuovo in questa fase), con le esclusioni dei derivati concentrati', () => {
  assert.equal(classificaGruppo('Latte parzialmente scremato', null, new Set(['latticini', 'lattosio']), null), 'latte');
  assert.equal(classificaGruppo('Yogurt greco', null, new Set(['latticini', 'lattosio']), null), 'yogurt');
  assert.equal(classificaGruppo('Latte condensato zuccherato', null, new Set(['latticini', 'lattosio']), null), null);
});

test('latte e yogurt di soia (Lavoro 1d, 31/10): associati per nome esplicito - servono alla colazione vegana', () => {
  assert.equal(classificaGruppo('Latte di soia non zuccherato', null, new Set(['soia']), null), 'latte');
  assert.equal(classificaGruppo('Yogurt di soia', null, new Set(['soia']), null), 'yogurt');
  // "Latte di soia zuccherato" non e' nell'elenco esplicito (non richiesto):
  // resta senza gruppo, a differenza della versione non zuccherata.
  assert.equal(classificaGruppo('Latte di soia zuccherato', null, new Set(['soia']), null), null);
  // altre alternative vegetali (mandorla, cocco) restano fuori apposta
  assert.equal(classificaGruppo('Latte di mandorla', null, new Set(['frutta_guscio']), null), null);
});

test('polenta cotta (Lavoro 2, caso A: errore di classificazione - era "pane")', () => {
  // "Polenta cotta" e' tagga'ta 'pane' nel catalogo, ma deve finire nel suo
  // gruppo dedicato (nome esatto), non in pane - il tag non deve vincere.
  assert.equal(classificaGruppo('Polenta cotta', null, new Set(['glutine', 'pane']), null), 'polenta');
  // "Polenta" (cruda, da preparare) resta pasta_riso, via RE_PASTA_RISO.
  assert.equal(classificaGruppo('Polenta', null, new Set(), null), 'pasta_riso');
  // "Farina di mais per polenta" (farina secca) e' gia' esclusa da
  // pasta_riso in ESCLUDI_PASTA_RISO (come le altre farine) - resta senza
  // gruppo, comportamento preesistente non toccato da questo lavoro.
  assert.equal(classificaGruppo('Farina di mais per polenta', null, new Set(), null), null);
});

test('cereali da colazione e fette biscottate (nuovo in questa fase)', () => {
  assert.equal(classificaGruppo('Cornflakes', null, new Set(['glutine']), null), 'cereali_colazione');
  assert.equal(classificaGruppo('Fiocchi di avena', null, new Set(['glutine']), null), 'cereali_colazione');
  assert.equal(classificaGruppo('Fette biscottate', null, new Set(['glutine']), null), 'fette_biscottate');
  assert.equal(classificaGruppo('Friselle', null, new Set(['glutine']), null), 'fette_biscottate');
});

test('biscotti secchi: nessun alimento del catalogo ci cade dentro oggi (solo il biscotto US e\' escluso apposta)', () => {
  assert.equal(classificaGruppo('Biscotto al latticello', null, new Set(['glutine', 'latticini', 'lattosio']), null), null);
});

test('tofu e tempeh (nuovo in questa fase)', () => {
  assert.equal(classificaGruppo('Tofu', null, new Set(['soia']), null), 'tofu_tempeh');
  assert.equal(classificaGruppo('Tofu sodo', null, new Set(['soia']), null), 'tofu_tempeh');
  assert.equal(classificaGruppo('Tempeh', null, new Set(['soia']), null), 'tofu_tempeh');
  // la salsa di soia non e' tofu/tempeh: resta senza gruppo
  assert.equal(classificaGruppo('Salsa di soia', null, new Set(['glutine', 'soia']), null), null);
});

test('frutta fresca (nuovo in questa fase), con le esclusioni delle varianti secche', () => {
  assert.equal(classificaGruppo('Mela', null, new Set(), null), 'frutta_fresca');
  assert.equal(classificaGruppo('Banana', null, new Set(), null), 'frutta_fresca');
  assert.equal(classificaGruppo('Kiwi', null, new Set(), null), 'frutta_fresca');
  assert.equal(classificaGruppo('Albicocche secche', null, new Set(), null), null);
  assert.equal(classificaGruppo('Fichi secchi', null, new Set(), null), null);
});

test('verdura per nome, come nella fotografia precedente', () => {
  assert.equal(classificaGruppo('Zucchina', null, new Set(), null), 'verdura');
  assert.equal(classificaGruppo('Radicchio', null, new Set(), null), 'verdura');
  assert.equal(classificaGruppo('Fagiolini', null, new Set(), null), 'verdura');
});

test('melanzane sono verdura, non frutta ("mela" senza confine di parola le intercettava)', () => {
  assert.equal(classificaGruppo('Melanzane', null, new Set(), null), 'verdura');
  assert.equal(classificaGruppo('Mela', null, new Set(), null), 'frutta_fresca');
  assert.equal(classificaGruppo('Mela Fuji', null, new Set(), null), 'frutta_fresca');
});

test('alimenti senza gruppo restano null (erbe, spezie, aceto, farine, pangrattato, zucchero, miele)', () => {
  for (const nome of ['Aglio', 'Basilico fresco', 'Pepe nero', 'Sale', 'Aceto di vino', 'Farina 00', 'Pangrattato', 'Zucchero', 'Miele', 'Vino bianco', 'Cacao in polvere']) {
    assert.equal(classificaGruppo(nome, null, new Set(), null), null, nome);
  }
});

console.log(`\n${passati} test superati.`);
