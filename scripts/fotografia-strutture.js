// fotografia-strutture.js — SOLA MISURA. Fotografia del generatore ATTUALE
// (prima di ridisegnare la struttura dei pasti, G2) contro i riferimenti di
// ~/Progetti/progetto-modelli-pasto.md: B.1 (tetti per gruppo di alimento,
// per pasto), B.2 (kcal min/max per pasto come % del giorno), C (regole di
// scelta del modello), E.3 (frequenze desiderate: piatto unico ~4/sett,
// secondo e contorno ~5, freddo e veloce ~4, completo ~1, su 14 pranzi+cene)
// e il punto 4 (fotografia prima di riscrivere).
//
// NESSUNA scrittura su Supabase, NESSUNA modifica a genera.js/modelli-pasto.js.
// Le 36 generazioni sono in simulazione (salva:false, dettagli:true, stesso
// principio di misura-matrice-allargata.js): generaESalva non scrive
// plans/plan_items, solo calcola e ritorna.
//
// 36 profili = 3 fabbisogni (1600/2200/2800 kcal) x 3 diete (onnivoro/
// vegetariano/pescetariano) x 2 tempi cena (20/40 min) x 2 semi.
// Il fabbisogno (kcal) e' iniettato direttamente in una riga energy_targets
// finta: generaESalva legge SOLO kcal/protein_g_min da quella tabella (vedi
// genera.js riga ~1510), non li calcola da peso/altezza - iniettarli a mano
// e' il modo gia' esistente per controllare il fabbisogno senza un utente
// vero. users/user_constraints sono finti (nessun vincolo/allergia); le
// altre tabelle (plans, meal_outcomes, user_cuisine_preferences) restano sul
// client reale con uno userId finto: nessuna riga esiste per quell'id,
// quindi tornano vuote senza errore (nessun piatto bloccato, nessuna
// preferenza di cucina, nessun esito pregresso - esattamente "primo piano,
// mai usato prima").
//
// VERSIONE 2 (29/10, dopo la correzione di Matteo): il protein_g_min della
// v1 (round(kcal*0.06)) non e' quello dell'app - a 2800 kcal dava 168g,
// il 24% delle calorie, che il commento sopra proteineTarget() in
// fabbisogno.js chiama esplicitamente irraggiungibile (e' il motivo per cui
// quella funzione e' stata riscritta il 9 ottobre). Qui si usa la VERA
// proteineTarget() di fabbisogno.js (importata, non copiata - unica modifica
// fuori da questo script: proteineTarget aggiunta a module.exports di
// fabbisogno.js, un nome in piu' nell'export, zero cambi di logica/valori
// per chi la chiama gia'), su tre persone rappresentative (peso/altezza/
// allenamento di forza veri, non piu' una percentuale fissa delle kcal).
require('dotenv').config({ quiet: true });
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const os = require('os');
const { Client } = require('pg');
const { createClient } = require('@supabase/supabase-js');
const { proteineTarget } = require('../fabbisogno');

const CARTELLA_OUTPUT = path.join(os.homedir(), 'Progetti', 'fotografie-generatore');
const FILE_OUTPUT = path.join(CARTELLA_OUTPUT, 'fotografia-2026-10-29-v2.json');

const KCAL_TARGETS = [1600, 2200, 2800];
const DIETE = ['onnivoro', 'vegetariano', 'pescetariano'];
const TEMPI_CENA = [20, 40];
const SEMI = [2001, 2002];

// Tre persone rappresentative (richieste da Matteo), una per fabbisogno -
// minutiForza=0 per le prime due (nessun allenamento di forza), 120 per la
// terza (>=90 min/sett. in proteineTarget() vale 1.6 g/kg invece di 1.2).
const PERSONE_RAPPRESENTATIVE = {
  1600: { peso: 60, altezzaCm: 165, minutiForza: 0 },  // donna
  2200: { peso: 75, altezzaCm: 178, minutiForza: 0 },  // uomo
  2800: { peso: 85, altezzaCm: 182, minutiForza: 120 }, // uomo, forza
};

// ---------- H.2: olio come budget GIORNALIERO, non per pasto ----------
// progetto-modelli-pasto.md, H.2: "3-4 cucchiai al giorno in totale... circa
// 27-37g/die, 9,2g per cucchiaio" - un solo numero, non scalato per
// fabbisogno nel documento (gli esempi lavorati a 2800/3000 kcal restano
// entrambi dentro questo stesso range, non lo ridefiniscono). Usato identico
// per tutti e tre i fabbisogni di questa misura - dichiarato qui perche' il
// resoconto deve riportare il numero usato.
const OLIO_GIORNALIERO_MIN = 27;
const OLIO_GIORNALIERO_MAX = 37;

// ---------- B.1: tetto realistico per pasto, per gruppo di alimento ----------
// (progetto-modelli-pasto.md, sezione B.1 - i numeri "base", non la crescita
// per fabbisogno di H.2, non citata nella richiesta di questa fotografia).
const TETTO_B1 = {
  pane: 60,
  patate: 250,
  verdura: 300,
  carne_rossa: 100,
  carne_bianca: 150,
  pesce_fresco: 180,
  pesce_conservato: 80,
  uova: 100,
  legumi: 200,
  olio: 15,
  frutta_secca: 30,
  // pasta_riso e formaggio hanno un tetto che dipende dal contesto (vedi
  // tettoPastaRiso/tettoFormaggio sotto) - non una costante fissa qui.
};
// Pasta/riso: B.1 distingue 110g (piatto unico, a secco) da 100g (primo con
// secondo+contorno) - unica distinzione dipendente dalla struttura del pasto.
function tettoPastaRiso(classificazione) {
  return classificazione === 'piatto_unico' ? 110 : 100;
}
// Formaggio: B.1 distingue <=25% grassi (tetto 100g) da >25% grassi (tetto
// 50g) - usa fat_100g vero di ogni alimento (e' gia' una %, essendo "per
// 100g") invece di indovinare dal nome: piu' preciso di una lista fissa.
function tettoFormaggio(fat100g) {
  return (Number.isFinite(fat100g) && fat100g <= 25) ? 100 : 50;
}

// ---------- B.2: kcal min/max per pasto, come % del giorno ----------
const BANDA_B2 = {
  colazione: [0.12, 0.20],
  spuntino: [0.04, 0.08],
  pranzo: [0.28, 0.42],
  cena: [0.25, 0.38],
};

// ================= Classificatore gruppo-alimento =================
// Priorita': categorie_alimenti dove affidabile (patate/pane/legumi/uova/
// carne_rossa/carne_bianca/pesce), foods.categoria_impatto per frutta_secca
// (l'alimento vero, non l'allergene inclusivo - vedi sotto), poi regex sul
// nome per i gruppi senza categoria dedicata nel catalogo (pasta/riso, olio,
// verdura, formaggio-dentro-latticini). Metodologia best-effort, dichiarata
// nel resoconto: non e' un audit nutrizionale, e' una fotografia di struttura.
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

function classificaGruppo(foodId, nomeIt, fat100g, categorie, categoriaImpatto) {
  const cat = categorie.get(foodId) || new Set();
  if (cat.has('patate')) return 'patate';
  if (cat.has('pane')) return 'pane';
  if (cat.has('legumi')) return 'legumi';
  if (cat.has('uova')) return 'uova';
  if (cat.has('carne_rossa')) return 'carne_rossa';
  if (cat.has('carne_bianca')) return 'carne_bianca';
  if (cat.has('pesce')) return /in scatola|sgocciolat/i.test(nomeIt) ? 'pesce_conservato' : 'pesce_fresco';
  // frutta_secca: categoria_impatto, non categorie_alimenti 'frutta_guscio' -
  // stessa distinzione di grammiFruttaSeccaDi in genera.js (regola 9,
  // CLAUDE.md): 'frutta_guscio' e' l'allergene, volutamente inclusivo (tagga
  // anche il latte di mandorla), 'frutta_secca' su categoria_impatto e'
  // l'alimento vero. Con 'frutta_guscio' il tetto 30g/pasto di B.1 veniva
  // applicato a 150-325g di latte di mandorla, risultato senza senso.
  if (categoriaImpatto === 'frutta_secca') return 'frutta_secca';
  if (RE_OLIO.test(nomeIt)) return 'olio';
  if (!ESCLUDI_PASTA_RISO.has(nomeIt) && RE_PASTA_RISO.test(nomeIt)) return 'pasta_riso';
  if (cat.has('latticini') && RE_FORMAGGIO.test(nomeIt)) return { gruppo: 'formaggio', fat100g };
  if (RE_VERDURA.test(nomeIt)) return 'verdura';
  return null;
}

// ================= Caricamento catalogo (una volta) =================
async function caricaCatalogo(db) {
  const { rows: dishesRaw } = await db.query(
    `select id, name, meal_slot, ruoli_coperti from dishes`
  );
  const { rows: ingredienti } = await db.query(
    `select di.dish_id, di.food_id, di.grams, f.name_it, f.fat_100g, f.categoria_impatto
     from dish_ingredients di join foods f on f.id = di.food_id`
  );
  const { rows: catRighe } = await db.query(`select food_id, categoria from categorie_alimenti`);

  const categorieDi = new Map();
  for (const r of catRighe) {
    if (!categorieDi.has(r.food_id)) categorieDi.set(r.food_id, new Set());
    categorieDi.get(r.food_id).add(r.categoria);
  }

  const ingredientiPerDish = new Map();
  const grammiBasePerDish = new Map();
  for (const r of ingredienti) {
    if (!ingredientiPerDish.has(r.dish_id)) ingredientiPerDish.set(r.dish_id, []);
    const gruppoRaw = classificaGruppo(r.food_id, r.name_it, Number(r.fat_100g), categorieDi, r.categoria_impatto);
    const gruppo = (gruppoRaw && typeof gruppoRaw === 'object') ? gruppoRaw.gruppo : gruppoRaw;
    const fat100g = (gruppoRaw && typeof gruppoRaw === 'object') ? gruppoRaw.fat100g : null;
    ingredientiPerDish.get(r.dish_id).push({
      food_id: r.food_id, nome_it: r.name_it, grams: Number(r.grams), gruppo, fat100g,
    });
    grammiBasePerDish.set(r.dish_id, (grammiBasePerDish.get(r.dish_id) || 0) + Number(r.grams));
  }

  const dishMeta = new Map();
  for (const d of dishesRaw) {
    dishMeta.set(d.id, {
      nome: d.name,
      mealSlot: d.meal_slot,
      ruoliCoperti: new Set(d.ruoli_coperti || []),
    });
  }

  return { dishMeta, ingredientiPerDish, grammiBasePerDish };
}

// Builder finto: ogni metodo di query torna se stesso (chainable) e
// l'oggetto e' anche "thenable" (await diretto, come fa leggiVincoliDichiarati
// che pagina con .range() senza chiamare .maybeSingle()) - serve perche' le
// catene vere hanno lunghezze diverse per tabella (alcune chiudono con
// .maybeSingle(), altre con .range() atteso direttamente).
function vuotoChainable(risultato = { data: [], error: null }) {
  const obj = {
    select() { return obj; }, eq() { return obj; }, order() { return obj; },
    range() { return obj; }, limit() { return obj; },
    maybeSingle: async () => risultato,
    then(risolvi, rifiuta) { return Promise.resolve(risultato).then(risolvi, rifiuta); },
  };
  return obj;
}

// ================= Client Supabase finto (stesso schema di misura-matrice-allargata.js) =================
function clienteFinto(reale, profiloSintetico, kcalTarget, proteinMin) {
  return {
    // Passata al client reale: la versione del catalogo (RPC
    // quadrio_contesto_catalogo_v1, vedi contesto-catalogo.js) non dipende
    // dall'utente, e' lo stesso catalogo vero per chiunque.
    rpc(...args) { return reale.rpc(...args); },
    from(tabella) {
      if (tabella === 'users') {
        return { select() { return this; }, eq() { return this; }, maybeSingle: async () => ({ data: profiloSintetico, error: null }) };
      }
      if (tabella === 'user_constraints') {
        return vuotoChainable({ data: [], error: null });
      }
      if (tabella === 'energy_targets') {
        return vuotoChainable({ data: { id: 'finto', kcal: kcalTarget, protein_g_min: proteinMin }, error: null });
      }
      return reale.from(tabella);
    },
  };
}

function profiloPer(dieta, minutiSera) {
  return {
    diet: dieta, cook_days: [1, 2, 3, 4, 5, 6, 7], lunch_away: false,
    pasti_casa: null, evening_minutes: minutiSera, household_size: 1, paesi: ['italia'],
  };
}

// ================= Classificazione struttura pranzo/cena =================
// Dalle righe vere del piano (slot: 'primo'|'secondo'|'contorno'), non dal
// solo elenco modelli_pasti - quello segnala SOLO i (giorno,meal) dove
// miglioraModelliPasto ha trovato un'alternativa migliore della struttura
// base; qui si classifica OGNI pasto, base compresa, leggendo le righe.
function classificaStruttura(righeMeal, dishMeta, ingredientiPerDish) {
  const primo = righeMeal.filter((r) => r.slot === 'primo');
  const secondo = righeMeal.filter((r) => r.slot === 'secondo');
  const contorno = righeMeal.filter((r) => r.slot === 'contorno');
  const haContornoAmido = contorno.some((r) => {
    const ing = ingredientiPerDish.get(r.dish_id) || [];
    return ing.some((i) => i.gruppo === 'pane' || i.gruppo === 'patate');
  });
  const principali = primo.length + secondo.length;

  if (principali === 0) return 'altro';
  if (primo.length >= 1 && secondo.length >= 1) return 'completo';

  const principale = primo[0] || secondo[0];
  const meta = dishMeta.get(principale.dish_id);
  const ruoli = meta ? meta.ruoliCoperti : new Set();
  const pattoUnico = ruoli.has('proteina_principale') && ruoli.has('base_amidacea');
  if (pattoUnico) return 'piatto_unico';
  if (primo.length === 1) return 'primo_contorno';
  if (haContornoAmido) return 'secondo_contorno_amido';
  return 'secondo_con_verdure';
}

// ================= Misura di una settimana generata =================
function misuraSettimana(righe, concessioni, kcalTarget, dishMeta, ingredientiPerDish, grammiBasePerDish) {
  const perGiorno = new Map();
  for (const r of righe) {
    if (!perGiorno.has(r.day_of_week)) perGiorno.set(r.day_of_week, []);
    perGiorno.get(r.day_of_week).push(r);
  }

  const strutture = {};
  const violazioniB1 = [];
  const violazioniB2 = [];
  let spuntiniGiorni3 = 0;
  const spuntiniPerGiorno = [];
  let paneColazione = 0;
  const kcalGiornoVsTarget = [];
  const olioGiornoPerGiorno = [];

  for (const [giorno, righeGiorno] of perGiorno) {
    let olioPerGiorno = 0;
    const kcalGiorno = righeGiorno.reduce((s, r) => s + r.kcal, 0);
    kcalGiornoVsTarget.push({ giorno, kcal: kcalGiorno, target: kcalTarget, differenza: kcalGiorno - kcalTarget });

    const spuntiniN = righeGiorno.filter((r) => r.meal === 'spuntino').length;
    spuntiniPerGiorno.push(spuntiniN);
    if (spuntiniN >= 3) spuntiniGiorni3++;

    // Pane a colazione (punto 6): deve essere zero.
    for (const r of righeGiorno.filter((r) => r.meal === 'colazione')) {
      const ing = ingredientiPerDish.get(r.dish_id) || [];
      if (ing.some((i) => i.gruppo === 'pane')) paneColazione++;
    }

    for (const meal of ['pranzo', 'cena']) {
      const righeMeal = righeGiorno.filter((r) => r.meal === meal);
      if (!righeMeal.length) continue;
      const tipo = classificaStruttura(righeMeal, dishMeta, ingredientiPerDish);
      strutture[tipo] = (strutture[tipo] || 0) + 1;
    }

    // B.2: kcal per pasto come % della giornata (target fisso, non il kcal
    // effettivo della giornata - cosi' un giorno gia' fuori target non
    // "nasconde" un pasto sproporzionato dentro la propria somma).
    for (const meal of ['colazione', 'pranzo', 'cena']) {
      const righeMeal = righeGiorno.filter((r) => r.meal === meal);
      if (!righeMeal.length) continue;
      const kcalMeal = righeMeal.reduce((s, r) => s + r.kcal, 0);
      const pct = kcalMeal / kcalTarget;
      const [min, max] = BANDA_B2[meal];
      if (pct < min || pct > max) {
        violazioniB2.push({ giorno, meal, kcal: Math.round(kcalMeal), pct: Number((pct * 100).toFixed(1)), banda: [min * 100, max * 100] });
      }
    }
    for (const r of righeGiorno.filter((r) => r.meal === 'spuntino')) {
      const pct = r.kcal / kcalTarget;
      const [min, max] = BANDA_B2.spuntino;
      if (pct < min || pct > max) {
        violazioniB2.push({ giorno, meal: 'spuntino', dish_id: r.dish_id, kcal: r.kcal, pct: Number((pct * 100).toFixed(1)), banda: [min * 100, max * 100] });
      }
    }

    // B.1: porzioni per gruppo di alimento, per riga del piano.
    for (const r of righeGiorno) {
      const meta = dishMeta.get(r.dish_id);
      const ing = ingredientiPerDish.get(r.dish_id) || [];
      const grammiBase = grammiBasePerDish.get(r.dish_id) || 0;
      if (!grammiBase) continue;
      const f = r.portion_g / grammiBase;
      // La classificazione di struttura serve SOLO al tetto pasta/riso
      // (100g se e' il primo di un primo+contorno, 110g se e' dentro un
      // piatto unico) - per tutti gli altri gruppi il tetto non dipende
      // dalla struttura del pasto.
      const righeMealDiQuestaRiga = righeGiorno.filter((x) => x.meal === r.meal);
      const strutturaMeal = (r.meal === 'pranzo' || r.meal === 'cena')
        ? classificaStruttura(righeMealDiQuestaRiga, dishMeta, ingredientiPerDish) : null;

      for (const i of ing) {
        if (!i.gruppo) continue;
        const grammiScalati = i.grams * f;
        // Olio: solo accumulo giornaliero (punto 2) - il tetto per pasto di
        // B.1 (15g) non entra piu' nelle violazioni elencate (punto 3, da
        // escludere dalla classifica dei casi peggiori).
        if (i.gruppo === 'olio') {
          olioPerGiorno += grammiScalati;
          continue;
        }
        let tetto;
        if (i.gruppo === 'pasta_riso') tetto = tettoPastaRiso(strutturaMeal);
        else if (i.gruppo === 'formaggio') tetto = tettoFormaggio(i.fat100g);
        else tetto = TETTO_B1[i.gruppo];
        if (tetto == null) continue;
        if (grammiScalati > tetto + 1e-6) {
          violazioniB1.push({
            giorno, meal: r.meal, slot: r.slot, piatto: meta ? meta.nome : r.dish_id,
            ingrediente: i.nome_it, gruppo: i.gruppo, grammi: Number(grammiScalati.toFixed(1)),
            tetto, eccesso: Number((grammiScalati - tetto).toFixed(1)),
            percentualeOltre: Number((((grammiScalati - tetto) / tetto) * 100).toFixed(1)),
            struttura: strutturaMeal || r.meal, fabbisogno: kcalTarget,
          });
        }
      }
    }
    olioGiornoPerGiorno.push({ giorno, grammi: Number(olioPerGiorno.toFixed(1)) });
  }

  const deficitProteico = new Set(
    concessioni.filter((c) => c.vincolo === 'proteine_minime').map((c) => c.giorno)
  );

  return {
    strutture, violazioniB1, violazioniB2,
    spuntiniPerGiorno, spuntiniGiorni3, paneColazione,
    kcalGiornoVsTarget, giorniDeficitProteico: deficitProteico.size,
    olioGiornoPerGiorno,
  };
}

// ================= Main =================
(async () => {
  const db = new Client({ connectionString: process.env.DATABASE_URL, connectionTimeoutMillis: 15000 });
  await db.connect();
  console.log('Caricamento catalogo (dishes, dish_ingredients, foods, categorie_alimenti)...');
  const { dishMeta, ingredientiPerDish, grammiBasePerDish } = await caricaCatalogo(db);
  await db.end();
  console.log(`Catalogo caricato: ${dishMeta.size} piatti, ${ingredientiPerDish.size} con ingredienti.`);

  const supabaseReale = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_KEY);

  const risultati = [];
  for (const kcal of KCAL_TARGETS) {
    const proteinMin = proteineTarget(PERSONE_RAPPRESENTATIVE[kcal]);
    console.log(`Fabbisogno ${kcal}kcal -> protein_g_min = ${proteinMin}g (persona: ${JSON.stringify(PERSONE_RAPPRESENTATIVE[kcal])})`);
    for (const dieta of DIETE) {
      for (const minutiSera of TEMPI_CENA) {
        for (const seme of SEMI) {
          // Modulo pulito per ogni combinazione (stesso principio di
          // misura-matrice-allargata.js): la cache di caricaRiferimento in
          // genera.js e' per processo, e il fabbisogno/dieta cambiano ogni
          // volta qui - ricaricare evita che una combinazione precedente
          // lasci residui nella cache condivisa.
          delete require.cache[require.resolve('../genera.js')];
          const { generaESalva } = require('../genera.js');

          const profilo = profiloPer(dieta, minutiSera);
          const finto = clienteFinto(supabaseReale, profilo, kcal, proteinMin);
          const etichetta = `${kcal}kcal | ${dieta} | cena<=${minutiSera}min | seme ${seme}`;
          const inizio = Date.now();
          try {
            const r = await generaESalva(finto, crypto.randomUUID(), seme, { salva: false, dettagli: true });
            if (r.errore === 'piano_impossibile') {
              risultati.push({ kcal, dieta, minutiSera, seme, ok: false, impossibile: true, dettaglio: r.dettaglio, etichetta, secondi: (Date.now() - inizio) / 1000 });
              console.log(`XX ${etichetta} - piano_impossibile: ${r.dettaglio}`);
              continue;
            }
            const misura = misuraSettimana(r.righe, r.concessioni || [], kcal, dishMeta, ingredientiPerDish, grammiBasePerDish);
            risultati.push({ kcal, dieta, minutiSera, seme, ok: true, gradino: r.gradino, etichetta, secondi: (Date.now() - inizio) / 1000, misura });
            console.log(`OK ${etichetta} - gradino ${r.gradino} - ${(Date.now() - inizio) / 1000}s`);
          } catch (e) {
            risultati.push({ kcal, dieta, minutiSera, seme, ok: false, impossibile: false, errore: e.message, etichetta, secondi: (Date.now() - inizio) / 1000 });
            console.log(`XX ${etichetta} - ERRORE: ${e.message}`);
          }
        }
      }
    }
  }

  // ---------- Aggregazione ----------
  const riuscite = risultati.filter((r) => r.ok);
  console.log(`\n${riuscite.length}/${risultati.length} generazioni riuscite.\n`);

  function aggrega(lista) {
    const strutture = {};
    let totB1 = 0, totB2 = 0, spuntiniGiorni3 = 0, giorniTotali = 0, paneColazione = 0, deficitProteico = 0;
    const violazioniB1Tutte = [];
    const olioGiorni = [];
    for (const r of lista) {
      const m = r.misura;
      for (const [k, v] of Object.entries(m.strutture)) strutture[k] = (strutture[k] || 0) + v;
      totB1 += m.violazioniB1.length;
      totB2 += m.violazioniB2.length;
      spuntiniGiorni3 += m.spuntiniGiorni3;
      giorniTotali += m.kcalGiornoVsTarget.length;
      paneColazione += m.paneColazione;
      deficitProteico += m.giorniDeficitProteico;
      violazioniB1Tutte.push(...m.violazioniB1);
      olioGiorni.push(...m.olioGiornoPerGiorno.map((o) => o.grammi));
    }
    violazioniB1Tutte.sort((a, b) => b.eccesso - a.eccesso);
    const olioSotto = olioGiorni.filter((g) => g < OLIO_GIORNALIERO_MIN).length;
    const olioDentro = olioGiorni.filter((g) => g >= OLIO_GIORNALIERO_MIN && g <= OLIO_GIORNALIERO_MAX).length;
    const olioSopra = olioGiorni.filter((g) => g > OLIO_GIORNALIERO_MAX).length;
    const olioMedia = olioGiorni.length ? olioGiorni.reduce((s, g) => s + g, 0) / olioGiorni.length : null;
    return {
      strutture, violazioniB1Conteggio: totB1, violazioniB2Conteggio: totB2,
      spuntiniGiorni3, giorniTotali, paneColazione, deficitProteico,
      peggiori10: violazioniB1Tutte.slice(0, 10),
      olioGiornaliero: {
        budget: [OLIO_GIORNALIERO_MIN, OLIO_GIORNALIERO_MAX],
        mediaGrammiGiorno: olioMedia != null ? Number(olioMedia.toFixed(1)) : null,
        giorniSottoBudget: olioSotto, giorniDentroBudget: olioDentro, giorniSopraBudget: olioSopra,
        giorniTotali: olioGiorni.length,
      },
    };
  }

  const totale = aggrega(riuscite);
  const perFabbisogno = {};
  for (const kcal of KCAL_TARGETS) perFabbisogno[kcal] = aggrega(riuscite.filter((r) => r.kcal === kcal));

  const report = {
    generato_il: new Date().toISOString(),
    nota: 'SOLA MISURA - fotografia del generatore attuale prima di G2 (progetto-modelli-pasto.md). Nessuna modifica a genera.js/modelli-pasto.js, nessuna scrittura su Supabase.',
    profili: { kcal: KCAL_TARGETS, diete: DIETE, tempiCena: TEMPI_CENA, semi: SEMI, totale: risultati.length },
    riuscite: riuscite.length, falliti: risultati.length - riuscite.length,
    totale, perFabbisogno,
    dettaglioPerGenerazione: risultati.map((r) => ({ ...r, misura: undefined })),
  };

  fs.mkdirSync(CARTELLA_OUTPUT, { recursive: true });
  fs.writeFileSync(FILE_OUTPUT, JSON.stringify(report, (k, v) => (k === 'misura' && v === undefined ? undefined : v), 2));

  // Il file completo (con misura per-settimana, serve per il confronto
  // "prima/dopo" quando G2 sara' implementato) in un secondo file, piu'
  // pesante, separato dal riepilogo sopra.
  fs.writeFileSync(
    FILE_OUTPUT.replace('.json', '-completo.json'),
    JSON.stringify({ ...report, dettaglioPerGenerazione: risultati }, null, 2)
  );

  console.log(`\nSalvato: ${FILE_OUTPUT}`);
  console.log(`Salvato (con dettaglio per settimana): ${FILE_OUTPUT.replace('.json', '-completo.json')}`);

  console.log('\n=== STRUTTURE (totale) ===');
  console.log(totale.strutture);
  console.log('\n=== Violazioni B.1 (porzioni, olio escluso), totale:', totale.violazioniB1Conteggio, '===');
  console.log('\n=== Violazioni B.2 (kcal/pasto), totale:', totale.violazioniB2Conteggio, '===');
  console.log('\n=== Giorni con 3 spuntini:', totale.spuntiniGiorni3, '/', totale.giorniTotali, '===');
  console.log('\n=== Pane a colazione (deve essere 0):', totale.paneColazione, '===');
  console.log('\n=== Giorni con deficit proteico dichiarato (proteineTarget vera):', totale.deficitProteico, '/', totale.giorniTotali, '===');
  console.log(`\n=== Olio giornaliero (budget H.2: ${OLIO_GIORNALIERO_MIN}-${OLIO_GIORNALIERO_MAX}g/die) ===`);
  console.log(`  media ${totale.olioGiornaliero.mediaGrammiGiorno}g/giorno - sotto: ${totale.olioGiornaliero.giorniSottoBudget}, dentro: ${totale.olioGiornaliero.giorniDentroBudget}, sopra: ${totale.olioGiornaliero.giorniSopraBudget} (su ${totale.olioGiornaliero.giorniTotali})`);
  console.log('\n=== 10 casi peggiori (B.1, olio escluso) ===');
  for (const v of totale.peggiori10) {
    console.log(` ${v.piatto} | ${v.ingrediente} (${v.gruppo}): ${v.grammi}g, tetto ${v.tetto}g, +${v.eccesso}g (+${v.percentualeOltre}%) [struttura ${v.struttura}, ${v.fabbisogno}kcal, giorno ${v.giorno} ${v.meal}]`);
  }

  console.log('\n=== Per fabbisogno: protein_g_min usato e olio giornaliero ===');
  for (const kcal of KCAL_TARGETS) {
    const p = perFabbisogno[kcal];
    console.log(`  ${kcal}kcal: deficit proteico ${p.deficitProteico}/${p.giorniTotali} - olio medio ${p.olioGiornaliero.mediaGrammiGiorno}g/giorno (sotto ${p.olioGiornaliero.giorniSottoBudget}, dentro ${p.olioGiornaliero.giorniDentroBudget}, sopra ${p.olioGiornaliero.giorniSopraBudget})`);
  }
})().catch((e) => { console.error('ERRORE nello script:', e); process.exitCode = 1; });
