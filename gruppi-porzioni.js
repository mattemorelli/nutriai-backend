// gruppi-porzioni.js — Fase 0 di "prima le porzioni, poi le calorie".
// Un solo posto che sa: a quale gruppo B.1 appartiene un alimento, qual e'
// il suo minimo/tetto di porzione, e se quel gruppo puo' crescere dentro
// una fascia o resta fisso alla dose della ricetta (olio, frutta secca: la
// prima non cresce MAI per decisione esplicita - "formaggio grattugiato,
// salse e condimenti restano alla dose della ricetta"; la seconda ha gia'
// tetto=porzione standard, zero spazio di crescita per costruzione, e la
// regola dei 30g/una volta al giorno e' comunque un limite DEL GIORNO, non
// del singolo piatto).
//
// Fonti: CREA 2018 "Linee Guida per una Sana Alimentazione", Tabella 9.1
// (progetto-modelli-pasto.md, sezione A.1) per la porzione standard dove
// esiste; B.1 dello stesso documento per i tetti dei gruppi gia' approvati.
// Dove CREA/B.1 non hanno un valore (gruppi nuovi di questa fase), la fonte
// e' dichiarata "nostra scelta" riga per riga, mai presentata come CREA.
//
// Minimo = 0.7x la porzione standard (proposta di questa fase, non nel
// documento). Tetto dei gruppi nuovi = 1.5x la porzione (nostra scelta,
// stesso ordine di grandezza dei multipli 1.2-1.6x che B.1 usa per i gruppi
// esistenti - mai i multipli 1.8x/2x di H.2, quelli restano esclusi).

const PORZIONE = {
  // ---------- Gruppi B.1 gia' approvati ----------
  pasta_riso:        { grammi: 80,  fonte: 'CREA Tabella 9.1 (Pasta, riso, farro, orzo)' },
  pane:              { grammi: 50,  fonte: 'CREA Tabella 9.1 (Pane)' },
  patate:            { grammi: 200, fonte: 'CREA Tabella 9.1 (Patate)' },
  verdura:           { grammi: 200, fonte: 'CREA Tabella 9.1 (Verdure fresche)' },
  carne_rossa:       { grammi: 100, fonte: 'CREA Tabella 9.1 (Carne rossa)' },
  carne_bianca:      { grammi: 100, fonte: 'CREA Tabella 9.1 (Carne bianca)' },
  pesce_fresco:      { grammi: 150, fonte: 'CREA Tabella 9.1 (Pesce)' },
  pesce_conservato:  { grammi: 50,  fonte: 'CREA Tabella 9.1 (Pesce conservato, sgocciolato)' },
  uova:              { grammi: 50,  fonte: 'CREA Tabella 9.1 (Uova, 1 uovo)' },
  legumi:            { grammi: 150, fonte: 'CREA Tabella 9.1 (Legumi freschi/surgelati/scatola)' },
  formaggio_leggero: { grammi: 100, fonte: 'CREA Tabella 9.1 (Formaggi <=25% grassi)' },
  formaggio_grasso:  { grammi: 50,  fonte: 'CREA Tabella 9.1 (Formaggi >25% grassi)' },
  olio:              { grammi: 9.2, fonte: 'CREA Tabella 9.1 (Olio d\'oliva, 1 cucchiaio = 10ml)' },
  frutta_secca:      { grammi: 30,  fonte: 'CREA Tabella 9.1 (Frutta secca a guscio/semi oleosi)' },

  // ---------- Gruppi nuovi (Fase 0, correzione 1) ----------
  frutta_fresca:      { grammi: 150, fonte: 'CREA Tabella 9.1 (Frutta fresca)' },
  latte:              { grammi: 125, fonte: 'CREA Tabella 9.1 (Latte, 125ml trattati come 125g)' },
  yogurt:             { grammi: 125, fonte: 'CREA Tabella 9.1 (Yogurt)' },
  cereali_colazione:  { grammi: 30,  fonte: 'nostra scelta (CREA non ha un valore usabile: A.1 segnala l\'estrazione del PDF ambigua proprio su "cereali per la prima colazione" - porzione commerciale tipica)' },
  fette_biscottate:   { grammi: 20,  fonte: 'nostra scelta (stessa ambiguita\' CREA dei "sostituti del pane" - circa 3-4 fette)' },
  biscotti_secchi:    { grammi: 25,  fonte: 'nostra scelta (CREA non tratta i prodotti da forno dolci in porzioni; nessun alimento "biscotti secchi" nel catalogo oggi - vedi nota sotto)' },
  tofu_tempeh:        { grammi: 150, fonte: 'nostra scelta, ancorata alla porzione legumi (CREA/LARN non trattano i sostituti della carne)' },
  crostacei_molluschi:{ grammi: 150, fonte: 'nostra scelta, ancorata alla porzione pesce (CREA ha solo "Pesce" generico, non distingue crostacei/molluschi)' },

  // ---------- Gruppo nuovo (Lavoro 2, revisione dei 101 sopra il tetto) ----------
  // "Polenta cotta" era tagga'ta 'pane' in categorie_alimenti (errore di
  // classificazione A dell'elenco): non e' pane, e' un contorno di farina
  // di mais gia' cotta/diluita in acqua, densita' molto piu' bassa del pane
  // (polenta_it: 70 kcal/100g, vs pane_integrale_it molto piu' denso) - il
  // tetto 60g del pane la faceva risultare "sopra" a ogni uso reale.
  // Fonte vera, non "nostra scelta" nel senso di una stima: SINU "Standard
  // Quantitativi delle Porzioni" (2020), Tabella 3 - conversione crudo/cotto
  // con metodo di cottura, riga "Farina di mais per polenta istantanea"
  // (bollitura): fattore di conversione 4,85, porzione standard a crudo 80g
  // (LARN) -> porzione standard cotta 388g. E' la stessa fonte/metodo che
  // la tabella usa per pasta/riso (fattori 1,88-3,00 sulla stessa porzione
  // crudo 80g) - qui il fattore e' solo molto piu' alto perche' la polenta
  // assorbe molta piu' acqua.
  polenta:            { grammi: 388, fonte: 'SINU "Standard Quantitativi delle Porzioni" (2020), Tabella 3 (bollitura, farina di mais per polenta istantanea, FC 4,85): porzione crudo 80g (LARN) -> cotto 388g' },
};

// Tetto: B.1 per i gruppi gia' approvati (pasta_riso ha due tetti distinti,
// vedi TETTO_PASTA_RISO sotto); 1.5x la porzione per i gruppi nuovi (nostra
// scelta, dichiarata, non CREA/B.1).
const TETTO = {
  pane: 60, patate: 250, verdura: 300, carne_rossa: 100, carne_bianca: 150,
  pesce_fresco: 180, pesce_conservato: 80, uova: 100, legumi: 200,
  formaggio_leggero: 100, formaggio_grasso: 50,
  olio: 15, frutta_secca: 30, // non scalati da porziona() - vedi CRESCE sotto
  frutta_fresca: 225,
  // Latte: 250g (una tazza grande - "nostra scelta", Matteo 31/10), non piu'
  // il moltiplicatore 1.5x standard dei gruppi nuovi (sarebbe 188g): qui e'
  // una scelta a mano dichiarata, non derivata dalla porzione.
  latte: 250,
  yogurt: 188, cereali_colazione: 45,
  fette_biscottate: 30, biscotti_secchi: 38, tofu_tempeh: 200, crostacei_molluschi: 180,
  polenta: 582, // 1.5x la porzione (nostra scelta, stesso criterio degli altri gruppi nuovi)
};
// Pasta/riso: B.1 distingue 110g (piatto unico, l'unico elemento amidaceo+
// proteico del pasto) da 100g (primo quando il pasto ha anche un secondo).
const TETTO_PASTA_RISO = { primo_con_secondo: 100, piatto_unico: 110 };

// Gruppi che porziona() NON scala mai, in nessuna direzione: restano alla
// dose della ricetta. Olio per decisione esplicita (corre il rischio di
// "formaggio grattugiato, salse, condimenti" - mai crescere); frutta secca
// perche' il suo tetto E' la porzione standard (zero spazio per costruzione)
// e la regola vera (30g, una volta al giorno) e' un limite di GIORNO, non
// di piatto - lo applica il validatore (Fase 3), non una fascia per piatto.
const CRESCE = Object.fromEntries(
  Object.keys(PORZIONE).map((g) => [g, g !== 'olio' && g !== 'frutta_secca'])
);

const MINIMO = Object.fromEntries(
  Object.entries(PORZIONE).map(([g, p]) => [g, Number((p.grammi * 0.7).toFixed(1))])
);

function minimoDi(gruppo) { return MINIMO[gruppo]; }
function tettoDi(gruppo, contesto) {
  if (gruppo === 'pasta_riso') return contesto === 'piatto_unico' ? TETTO_PASTA_RISO.piatto_unico : TETTO_PASTA_RISO.primo_con_secondo;
  if (gruppo === 'formaggio') return undefined; // vedi gruppoFormaggio: si risolve in formaggio_leggero/formaggio_grasso prima di qui
  return TETTO[gruppo];
}

// ================= Classificatore =================
// Priorita': categorie_alimenti dove il catalogo ha gia' un tag affidabile
// (patate/pane/legumi/uova/carne_rossa/carne_bianca/pesce/crostacei/
// molluschi/latticini), foods.categoria_impatto per frutta_secca (l'alimento
// vero, non l'allergene 'frutta_guscio' che e' volutamente inclusivo e tagga
// anche il latte di mandorla), poi regex sul nome per i gruppi senza una
// categoria dedicata nel catalogo (pasta/riso, olio, verdura, formaggio-
// dentro-latticini, frutta fresca, latte/yogurt-dentro-latticini, cereali da
// colazione, fette biscottate, tofu/tempeh).
const ESCLUDI_PASTA_RISO = new Set([
  'Pasta di curry rosso', 'Pasta di tamarindo', 'Pasta fillo',
  'Crema di riso, in polvere', 'Carta di riso', 'Farina di riso',
  'Farina di riso glutinoso', 'Farina di mais', 'Farina di mais bianca',
  'Farina di mais per polenta', 'Amido di mais', 'Semola di grano duro',
]);
const RE_PASTA_RISO = /\b(pasta|spaghett|penne|fusill|farfalle|tagliatelle|lasagn|gnocch|riso|risotto|orzo|farro|cuscus|couscous|quinoa|polenta|bulgur|soba|noodle)/i;
const RE_OLIO = /^olio\b/i;
const RE_FORMAGGIO = /formaggio|asiago|brie|caciocavallo|camembert|\bfeta\b|fontina|gorgonzola|gouda|gruyere|monterey|mozzarella|parmigian|pecorino|provola|provolone|queso|ricotta|robiola|scamorza|stracchino|taleggio|cheddar|colby|crescenza|caprino|muenster|mascarpone/i;
const RE_VERDURA = /\b(pomodor|zucchin|melanzan|peperon|carota|cipoll|scalogn|porr[oi]\b|fung(hi|o)|finocch|sedano|carciof|spinaci|lattuga|insalat|rucola|radicchio|scarola|indivia|valeriana|crescione|cavol|verza|kale|bok ?choy|broccol|asparagi|cetriol|ravanell|rap[ae]\b|barbabiet|zucca|topinambur|rabarbaro|crauti|daikon|okra|mais dolce|germogli|cicoria|gai ?lan|fagiolini|taccole)/i;

const ESCLUDI_FRUTTA_FRESCA = new Set(['Albicocche secche', 'Fichi secchi', 'Prugne secche', 'Mirtilli rossi secchi', 'Uvetta', 'Datteri', 'Datteri Medjool']);
// "mela" SENZA confine a destra intercettava "MELAnzane" (verdura, non
// frutta) - trovato misurando i piatti che superano gia' il tetto in
// ricetta base: 5 piatti di melanzane finivano giudicati come frutta
// fresca. Tutti i termini qui hanno ora il confine di parola su entrambi i
// lati dove la parola italiana e' breve abbastanza da rischiare un prefisso
// involontario.
const RE_FRUTTA_FRESCA = /\b(mela\b|mele\b|pera\b|pere\b|banana|arancia|arance|clementine|mandarino|kiwi|fragol|lampon|mirtill|more\b|ciliegi|pesche\b|pesca\b|prugn|susin|uva\b|melone|anguria|ananas|mango\b|papaya|guava|cachi|fich[io]|melagrana|melograno|pompelmo|frutti di bosco|albicocch)/i;

const ESCLUDI_LATTE = new Set(['Latte condensato zuccherato', 'Latte evaporato']);
const RE_LATTE = /\blatte\b/i;
const RE_YOGURT = /yogurt/i;
// Le alternative vegetali non sono taggate 'latticini' nel catalogo (giusto:
// non lo sono) - senza queste due eccezioni esplicite la colazione
// componibile non avrebbe un latte/yogurt per la dieta vegana. Elenco
// chiuso per nome esatto, non una regex: "Latte di mandorla"/"Latte di
// cocco" restano fuori apposta, non richiesti per questo lavoro.
const INCLUDI_LATTE_NOMINATIVO = new Set(['Latte di soia non zuccherato']);
const INCLUDI_YOGURT_NOMINATIVO = new Set(['Yogurt di soia']);

const RE_CEREALI_COLAZIONE = /cornflakes|fiocchi di (avena|mais)/i;
const RE_FETTE_BISCOTTATE = /fette biscottate|friselle/i;
const ESCLUDI_BISCOTTI = new Set(['Biscotto al latticello']); // dolce US salato, non "biscotto secco" italiano
const RE_BISCOTTI_SECCHI = /\bbiscott[oi]\b/i;
const RE_TOFU_TEMPEH = /\btofu\b|\btempeh\b/i;
// Solo la polenta gia' cotta (pronta da servire) va nel gruppo 'polenta':
// "Farina di mais per polenta" (secca) e "Polenta" (cruda/da preparare)
// restano in pasta_riso tramite RE_PASTA_RISO (che include 'polenta' per
// loro) - la porzione CREA 80g a crudo e' gia' corretta cosi'. Elenco per
// nome esatto, non una regex "polenta": deve intercettare PRIMA del tag
// 'pane' di categorie_alimenti (vedi classificaGruppo).
const POLENTA_COTTA_NOMINATIVO = new Set(['Polenta cotta']);

// categorieAlimenti: Set delle categorie dell'alimento (da categorie_alimenti).
// categoriaImpatto: foods.categoria_impatto (puo' essere null).
// Ritorna {gruppo, fat100g} per i due gruppi che hanno bisogno del %grassi
// (formaggio) per scegliere leggero/grasso, altrimenti solo il nome gruppo,
// altrimenti null (nessun gruppo - l'alimento resta alla dose di ricetta,
// mai scalato: stessa sorte di olio/erbe/spezie/aceto/miele/zucchero/farine).
function classificaGruppo(nomeIt, fat100g, categorieAlimenti, categoriaImpatto) {
  const cat = categorieAlimenti || new Set();
  if (POLENTA_COTTA_NOMINATIVO.has(nomeIt)) return 'polenta';
  if (cat.has('patate')) return 'patate';
  if (cat.has('pane')) return 'pane';
  if (cat.has('legumi')) return 'legumi';
  if (cat.has('uova')) return 'uova';
  if (cat.has('carne_rossa')) return 'carne_rossa';
  if (cat.has('carne_bianca')) return 'carne_bianca';
  if (cat.has('crostacei') || cat.has('molluschi')) return 'crostacei_molluschi';
  if (cat.has('pesce')) return /in scatola|sgocciolat/i.test(nomeIt) ? 'pesce_conservato' : 'pesce_fresco';
  if (categoriaImpatto === 'frutta_secca') return 'frutta_secca';
  if (RE_OLIO.test(nomeIt)) return 'olio';
  if (!ESCLUDI_PASTA_RISO.has(nomeIt) && RE_PASTA_RISO.test(nomeIt)) return 'pasta_riso';
  if (RE_TOFU_TEMPEH.test(nomeIt)) return 'tofu_tempeh';
  if (cat.has('latticini') && RE_FORMAGGIO.test(nomeIt)) return { gruppo: 'formaggio', fat100g };
  if (INCLUDI_LATTE_NOMINATIVO.has(nomeIt)) return 'latte';
  if (INCLUDI_YOGURT_NOMINATIVO.has(nomeIt)) return 'yogurt';
  if (cat.has('latticini') && !ESCLUDI_LATTE.has(nomeIt) && RE_LATTE.test(nomeIt)) return 'latte';
  if (cat.has('latticini') && RE_YOGURT.test(nomeIt)) return 'yogurt';
  if (RE_CEREALI_COLAZIONE.test(nomeIt)) return 'cereali_colazione';
  if (RE_FETTE_BISCOTTATE.test(nomeIt)) return 'fette_biscottate';
  if (!ESCLUDI_BISCOTTI.has(nomeIt) && RE_BISCOTTI_SECCHI.test(nomeIt)) return 'biscotti_secchi';
  if (!ESCLUDI_FRUTTA_FRESCA.has(nomeIt) && RE_FRUTTA_FRESCA.test(nomeIt)) return 'frutta_fresca';
  if (RE_VERDURA.test(nomeIt)) return 'verdura';
  return null;
}

// Formaggio: B.1 distingue <=25% grassi (tetto/porzione 100g) da >25%
// (tetto/porzione 50g) - usa fat_100g vero (e' gia' una %, essendo "per
// 100g") invece di indovinare dal nome.
function gruppoFormaggio(fat100g) {
  return (Number.isFinite(fat100g) && fat100g <= 25) ? 'formaggio_leggero' : 'formaggio_grasso';
}

// Risolve il "gruppo raw" di classificaGruppo (stringa o {gruppo,fat100g})
// nel nome di gruppo definitivo usato da PORZIONE/TETTO/MINIMO/CRESCE.
function risolviGruppo(gruppoRaw) {
  if (gruppoRaw && typeof gruppoRaw === 'object') return gruppoFormaggio(gruppoRaw.fat100g);
  return gruppoRaw;
}

module.exports = {
  PORZIONE, TETTO, TETTO_PASTA_RISO, MINIMO, CRESCE,
  minimoDi, tettoDi, classificaGruppo, gruppoFormaggio, risolviGruppo,
};
