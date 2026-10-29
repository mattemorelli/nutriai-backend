// analisi-tetti-fabbisogno.js — SOLA ANALISI. Nessuna modifica a genera.js,
// modelli-pasto.js, sostituisci.js o fabbisogno.js, nessuna scrittura su
// Supabase. Risponde a una domanda prima di disegnare qualunque codice:
// esiste un insieme di regole (porzioni realistiche + struttura) che eviti
// porzioni abnormi E copra tutti i fabbisogni reali? Vedi
// ~/Progetti/progetto-modelli-pasto.md sezioni A.1/A.2, B.1, B.2, H.
//
// Non e' il generatore: e' una stima diretta sul catalogo vero (piatti
// reali, non alimenti sciolti), scalando ogni piatto ai tetti/minimi per
// gruppo di alimento e sommando per struttura (vedi metodo nel resoconto).
require('dotenv').config({ quiet: true });
const { Client } = require('pg');
const { createClient } = require('@supabase/supabase-js');
const { caricaVincoli, CATEGORIE_DIETA } = require('../genera');
const { proteineTarget, calcolaBMR } = require('../fabbisogno');
const { massaGrassa } = require('../validazione-fabbisogno');

const DIETE = ['onnivoro', 'vegetariano', 'pescetariano', 'vegano'];

// ---------- Livello 1: minimo e tetto per porzione ----------
// Tetti: progetto-modelli-pasto.md B.1 (quelli "base", non la crescita 1.8x/
//2x di H.2 - esplicitamente esclusa dalla richiesta).
// Minimi: proposti qui, 0.7x la porzione standard CREA (A.1) - dichiarati,
// non nel documento.
const PORZIONE_CREA = {
  pasta_riso: 80, pane: 50, patate: 200, verdura: 200, carne_rossa: 100,
  carne_bianca: 100, pesce_fresco: 150, pesce_conservato: 50, uova: 50,
  legumi: 150, olio: 9.2, frutta_secca: 30,
};
const TETTO_B1 = {
  pane: 60, patate: 250, verdura: 300, carne_rossa: 100, carne_bianca: 150,
  pesce_fresco: 180, pesce_conservato: 80, uova: 100, legumi: 200, olio: 15, frutta_secca: 30,
};
const MINIMO_L1 = Object.fromEntries(
  Object.entries(PORZIONE_CREA).map(([g, p]) => [g, Number((p * 0.7).toFixed(1))])
);
function tettoPastaRiso(perCompleto) { return perCompleto ? 100 : 110; } // completo: primo con secondo -> 100g; piatto unico (non usato qui) -> 110g
function tettoFormaggio(fat100g) { return (Number.isFinite(fat100g) && fat100g <= 25) ? 100 : 50; }
function minimoFormaggio(fat100g) { return (Number.isFinite(fat100g) && fat100g <= 25) ? 70 : 35; }

// ---------- Livello 2 ----------
const BANDA_B2 = { colazione: [0.12, 0.20], spuntino: [0.04, 0.08], pranzo: [0.28, 0.42], cena: [0.25, 0.38] };
const OLIO_GIORNO_MAX = 37;
const FRUTTA_SECCA_GIORNO = 30; // una sola occasione

// ================= Classificatore gruppo-alimento =================
// Stessa metodologia (e stessa correzione frutta_secca via categoria_impatto)
// di scripts/fotografia-strutture.js - duplicato qui apposta: sono due script
// di analisi indipendenti, non codice di prodotto condiviso.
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

function classificaGruppo(nomeIt, fat100g, categorie, categoriaImpatto) {
  const cat = categorie;
  if (cat.has('patate')) return 'patate';
  if (cat.has('pane')) return 'pane';
  if (cat.has('legumi')) return 'legumi';
  if (cat.has('uova')) return 'uova';
  if (cat.has('carne_rossa')) return 'carne_rossa';
  if (cat.has('carne_bianca')) return 'carne_bianca';
  if (cat.has('pesce')) return /in scatola|sgocciolat/i.test(nomeIt) ? 'pesce_conservato' : 'pesce_fresco';
  if (categoriaImpatto === 'frutta_secca') return 'frutta_secca';
  if (RE_OLIO.test(nomeIt)) return 'olio';
  if (!ESCLUDI_PASTA_RISO.has(nomeIt) && RE_PASTA_RISO.test(nomeIt)) return 'pasta_riso';
  if (cat.has('latticini') && RE_FORMAGGIO.test(nomeIt)) return { gruppo: 'formaggio', fat100g };
  if (RE_VERDURA.test(nomeIt)) return 'verdura';
  return null;
}

// ================= Caricamento catalogo =================
async function caricaCatalogo(db) {
  const { rows: dishesRaw } = await db.query(
    `select id, name, meal_slot, ruoli_coperti from dishes
     where health_score >= 6 and profilo is not null
       and occasione in ('quotidiano','lungo') and mercati @> array['it']`
  );
  const { rows: ingredienti } = await db.query(
    `select di.dish_id, di.food_id, di.grams, f.name_it, f.fat_100g, f.kcal_100g, f.categoria_impatto
     from dish_ingredients di join foods f on f.id = di.food_id
     where di.dish_id = any($1::uuid[])`,
    [dishesRaw.map((d) => d.id)]
  );
  const { rows: catRighe } = await db.query(`select food_id, categoria from categorie_alimenti`);
  const categorieDi = new Map();
  for (const r of catRighe) {
    if (!categorieDi.has(r.food_id)) categorieDi.set(r.food_id, new Set());
    categorieDi.get(r.food_id).add(r.categoria);
  }

  const ingredientiPerDish = new Map();
  for (const r of ingredienti) {
    if (!ingredientiPerDish.has(r.dish_id)) ingredientiPerDish.set(r.dish_id, []);
    const cat = categorieDi.get(r.food_id) || new Set();
    const gruppoRaw = classificaGruppo(r.name_it, Number(r.fat_100g), cat, r.categoria_impatto);
    const gruppo = (gruppoRaw && typeof gruppoRaw === 'object') ? gruppoRaw.gruppo : gruppoRaw;
    const fat100g = (gruppoRaw && typeof gruppoRaw === 'object') ? gruppoRaw.fat100g : null;
    ingredientiPerDish.get(r.dish_id).push({
      food_id: r.food_id, nome_it: r.name_it, grams: Number(r.grams),
      kcal: Number(r.kcal_100g || 0) * Number(r.grams) / 100, gruppo, fat100g,
    });
  }

  const piatti = dishesRaw.map((d) => {
    const ing = ingredientiPerDish.get(d.id) || [];
    return {
      id: d.id, nome: d.name, mealSlot: d.meal_slot,
      ruoliCoperti: new Set(d.ruoli_coperti || []),
      ingredienti: ing,
      kcalBase: ing.reduce((s, i) => s + i.kcal, 0),
      foodIds: new Set(ing.map((i) => i.food_id)),
    };
  }).filter((p) => p.ingredienti.length);

  return piatti;
}

// Ingrediente dominante di un gruppo dentro un piatto (il piu' pesante, se
// piu' ingredienti dello stesso gruppo compaiono nello stesso piatto).
function ingredienteDominante(piatto, gruppo) {
  const candidati = piatto.ingredienti.filter((i) => i.gruppo === gruppo);
  if (!candidati.length) return null;
  return candidati.reduce((a, b) => (b.grams > a.grams ? b : a));
}

// Kcal del piatto dopo aver scalato l'ingrediente dominante del gruppo al
// fattore indicato (stesso principio di adattaGiornata: un solo fattore
// applicato a TUTTO il piatto, non solo all'ingrediente).
function kcalScalato(piatto, gruppo, grammiTarget) {
  const dom = ingredienteDominante(piatto, gruppo);
  if (!dom || !dom.grams) return piatto.kcalBase;
  const fattore = grammiTarget / dom.grams;
  return piatto.kcalBase * fattore;
}

function haGruppo(piatto, gruppo) { return piatto.ingredienti.some((i) => i.gruppo === gruppo); }
function grammiFruttaSecca(piatto) {
  const dom = ingredienteDominante(piatto, 'frutta_secca');
  return dom ? dom.grams : 0;
}

(async () => {
  const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_KEY);
  const db = new Client({ connectionString: process.env.DATABASE_URL, connectionTimeoutMillis: 15000 });
  await db.connect();
  console.log('Caricamento catalogo attivo (it)...');
  const piatti = await caricaCatalogo(db);
  console.log(`${piatti.length} piatti caricati.`);

  // --- Esclusioni per dieta: riusa caricaVincoli (esportata, non copiata)
  // con un client finto senza vincoli personali, cosi' il risultato e' SOLO
  // l'esclusione di dieta (CATEGORIE_DIETA + CONTENUTE_IN + i food_id fissi
  // tofu/tempeh per onnivoro/pescetariano), identica a quella vera.
  function clienteVuotoVincoli() {
    return { from(tabella) {
      if (tabella === 'user_constraints') {
        const r = { data: [], error: null };
        const o = { select(){return o;}, eq(){return o;}, order(){return o;}, range(){return o;}, limit(){return o;}, maybeSingle: async()=>r, then(res,rej){return Promise.resolve(r).then(res,rej);} };
        return o;
      }
      return supabase.from(tabella);
    }, rpc(...a){ return supabase.rpc(...a); } };
  }
  const vietatiPerDieta = {};
  for (const dieta of DIETE) {
    const { foodIdVietati } = await caricaVincoli(clienteVuotoVincoli(), require('crypto').randomUUID(), dieta);
    vietatiPerDieta[dieta] = foodIdVietati;
    console.log(`  ${dieta}: ${foodIdVietati.size} food_id esclusi`);
  }

  function piattiAmmessi(dieta) {
    const vietati = vietatiPerDieta[dieta];
    return piatti.filter((p) => ![...p.foodIds].some((fid) => vietati.has(fid)));
  }

  // ================= MASSIMO: struttura COMPLETO (primo+secondo+verdura)
  // per pranzo e cena, ciascun ruolo al proprio tetto; colazione piu' ricca
  // SENZA pane; spuntini (quando presenti) i 2 piu' calorici ammessi.
  // Frutta secca: UNA sola occasione al giorno a 30g (budget L2), le altre
  // occasioni che la conterrebbero vengono scartate a favore del prossimo
  // candidato senza frutta secca (se esiste), altrimenti il loro contributo
  // di frutta secca e' azzerato (ingrediente non scalato = portato a 0 nel
  // calcolo, semplificazione dichiarata).
  const GRUPPI_PROTEICI = ['carne_rossa', 'carne_bianca', 'pesce_fresco', 'pesce_conservato', 'legumi', 'uova', 'formaggio'];

  // BUG trovato ed evitato qui: scegliere, per un piatto, il gruppo che DA'
  // IL RISULTATO MIGLIORE fra quelli presenti premia un ingrediente minore
  // (es. 10g di parmigiano su una frittata di patate) scalato al tetto -
  // fattore 5-10x su TUTTO il piatto, un "secondo" da 2700+ kcal che non
  // esiste nella vita reale. Si usa SEMPRE e SOLO il gruppo DOMINANTE (il
  // piu' pesante fra quelli tracciati presenti nel piatto) - lo stesso
  // principio di "ingrediente principale"/ancora proteica di genera.js.
  // SECONDO bug imparentato: "Melanzane ripiene al forno" ha solo 20g di
  // parmigiano come guarnizione, nessun'altra categoria proteica - diventava
  // "il secondo piu' ricco" scalando quei 20g al tetto formaggio (50g, 2.5x
  // tutto il piatto). Un ingrediente conta come gruppo dominante SOLO se il
  // piatto lo serve gia' almeno al proprio minimo (MINIMO_L1/minimoFormaggio):
  // sotto quella soglia e' una guarnizione, non la base del piatto - non si
  // scala MAI un piatto partendo da una guarnizione.
  function minimoDelGruppo(gruppo, fat100g) {
    return gruppo === 'formaggio' ? minimoFormaggio(fat100g) : MINIMO_L1[gruppo];
  }
  function gruppoDominante(piatto, gruppiCandidati) {
    let scelto = null, grammiMax = 0;
    for (const gruppo of gruppiCandidati) {
      const dom = ingredienteDominante(piatto, gruppo);
      if (!dom) continue;
      if (dom.grams < minimoDelGruppo(gruppo, dom.fat100g)) continue; // guarnizione, non base
      if (dom.grams > grammiMax) { grammiMax = dom.grams; scelto = gruppo; }
    }
    return scelto;
  }

  function megliorSecondo(ammessi) {
    let migliore = null;
    for (const p of ammessi.filter((p) => p.mealSlot === 'secondo')) {
      const gruppo = gruppoDominante(p, GRUPPI_PROTEICI);
      if (!gruppo) continue;
      const dom = ingredienteDominante(p, gruppo);
      const tetto = gruppo === 'formaggio' ? tettoFormaggio(dom.fat100g) : TETTO_B1[gruppo];
      const kcal = kcalScalato(p, gruppo, tetto);
      if (!migliore || kcal > migliore.kcal) migliore = { piatto: p.nome, gruppo, kcal, tetto };
    }
    return migliore;
  }
  function migliorPrimo(ammessi) {
    let migliore = null;
    for (const p of ammessi.filter((p) => p.mealSlot === 'primo')) {
      const gruppo = gruppoDominante(p, ['pasta_riso', 'pane', 'patate']);
      if (!gruppo) continue;
      const tetto = gruppo === 'pasta_riso' ? tettoPastaRiso(true) : TETTO_B1[gruppo];
      const kcal = kcalScalato(p, gruppo, tetto);
      if (!migliore || kcal > migliore.kcal) migliore = { piatto: p.nome, gruppo, kcal, tetto };
    }
    return migliore;
  }
  function migliorContornoVerdura(ammessi) {
    let migliore = null;
    for (const p of ammessi.filter((p) => p.mealSlot === 'contorno' && haGruppo(p, 'verdura') && !haGruppo(p, 'pane') && !haGruppo(p, 'patate'))) {
      const kcal = kcalScalato(p, 'verdura', TETTO_B1.verdura);
      if (!migliore || kcal > migliore.kcal) migliore = { piatto: p.nome, kcal, tetto: TETTO_B1.verdura };
    }
    return migliore;
  }
  function migliorColazioneSenzaPane(ammessi, fruttaSeccaDisponibile) {
    let migliore = null;
    for (const p of ammessi.filter((p) => p.mealSlot === 'colazione' && !haGruppo(p, 'pane'))) {
      let kcal = p.kcalBase;
      const nocciole = grammiFruttaSecca(p);
      if (nocciole > 0) {
        if (!fruttaSeccaDisponibile) continue; // budget giornaliero gia' usato altrove
        if (nocciole > FRUTTA_SECCA_GIORNO) kcal = kcalScalato(p, 'frutta_secca', FRUTTA_SECCA_GIORNO);
      }
      if (!migliore || kcal > migliore.kcal) migliore = { piatto: p.nome, kcal, usaFruttaSecca: nocciole > 0 };
    }
    return migliore;
  }
  function migliori2Spuntini(ammessi, fruttaSeccaDisponibile) {
    const candidati = ammessi.filter((p) => p.mealSlot === 'spuntino').map((p) => {
      const nocciole = grammiFruttaSecca(p);
      let kcal = p.kcalBase;
      let usaFruttaSecca = false;
      if (nocciole > FRUTTA_SECCA_GIORNO) kcal = kcalScalato(p, 'frutta_secca', FRUTTA_SECCA_GIORNO);
      if (nocciole > 0) usaFruttaSecca = true;
      return { piatto: p.nome, kcal, usaFruttaSecca };
    }).sort((a, b) => b.kcal - a.kcal);
    const scelti = [];
    let fsUsata = !fruttaSeccaDisponibile;
    for (const c of candidati) {
      if (c.usaFruttaSecca) { if (fsUsata) continue; fsUsata = true; }
      scelti.push(c);
      if (scelti.length === 2) break;
    }
    return scelti;
  }

  // Applica le bande B.2 con un punto fisso: ogni pasto e' min(assoluto, frazione_max*D);
  // ripete finche' D non si stabilizza. Lo stesso procedimento, con le
  // frazioni MINIME, serve per il calcolo del minimo piu' sotto.
  function applicaBande(valoriAssoluti, usaSpuntini, direzione) {
    // valoriAssoluti: {colazione, pranzo, cena, spuntino1?, spuntino2?}
    let D = Object.values(valoriAssoluti).reduce((s, v) => s + v, 0);
    for (let iter = 0; iter < 50; iter++) {
      const nuovi = {};
      for (const [chiave, assoluto] of Object.entries(valoriAssoluti)) {
        const mealType = chiave.startsWith('spuntino') ? 'spuntino' : chiave;
        const [min, max] = BANDA_B2[mealType];
        const frazione = direzione === 'max' ? max : min;
        nuovi[chiave] = direzione === 'max' ? Math.min(assoluto, frazione * D) : Math.max(assoluto, frazione * D);
      }
      const Dnuovo = Object.values(nuovi).reduce((s, v) => s + v, 0);
      if (Math.abs(Dnuovo - D) < 0.5) { valoriAssoluti = nuovi; D = Dnuovo; break; }
      valoriAssoluti = nuovi; D = Dnuovo;
    }
    return { D, dettaglio: valoriAssoluti };
  }

  const risultatiMassimo = {};
  const risultatiMinimo = {};
  for (const dieta of DIETE) {
    const ammessi = piattiAmmessi(dieta);
    if (!ammessi.filter((p) => p.mealSlot === 'secondo').length && dieta !== 'vegano') {
      console.log(`  ATTENZIONE: nessun secondo ammesso per ${dieta}`);
    }

    // --- MASSIMO ---
    const secondo = megliorSecondo(ammessi);
    const primo = migliorPrimo(ammessi);
    const contorno = migliorContornoVerdura(ammessi);
    if (!secondo || !primo || !contorno) {
      risultatiMassimo[dieta] = { errore: 'catalogo insufficiente per la struttura completo', secondo, primo, contorno };
      continue;
    }
    const pastoCompleto = secondo.kcal + primo.kcal + contorno.kcal;
    const colazione = migliorColazioneSenzaPane(ammessi, true);
    const spuntiniUsaFS = !colazione?.usaFruttaSecca;
    const spuntini = migliori2Spuntini(ammessi, spuntiniUsaFS);

    const sennzaSpuntini = applicaBande({ colazione: colazione.kcal, pranzo: pastoCompleto, cena: pastoCompleto }, false, 'max');
    const conSpuntini = applicaBande({
      colazione: colazione.kcal, pranzo: pastoCompleto, cena: pastoCompleto,
      spuntino1: spuntini[0]?.kcal || 0, spuntino2: spuntini[1]?.kcal || 0,
    }, true, 'max');

    risultatiMassimo[dieta] = {
      componenti: { secondo, primo, contorno, colazione, spuntini },
      pastoCompletoKcal: Math.round(pastoCompleto),
      senzaSpuntini: { D: Math.round(sennzaSpuntini.D), dettaglio: mapRound(sennzaSpuntini.dettaglio) },
      conSpuntini: { D: Math.round(conSpuntini.D), dettaglio: mapRound(conSpuntini.dettaglio) },
    };

    // --- MINIMO (0 spuntini) ---
    function kcalMinimoRuolo(dishes, gruppi) {
      let migliore = null;
      for (const p of dishes) {
        const gruppo = gruppoDominante(p, gruppi);
        if (!gruppo) continue;
        const dom = ingredienteDominante(p, gruppo);
        const minimo = gruppo === 'formaggio' ? minimoFormaggio(dom.fat100g) : MINIMO_L1[gruppo];
        const scala = dom.grams > minimo ? minimo / dom.grams : 1; // non si scala MAI sotto il minimo; sopra, si lascia com'e'
        const kcal = p.kcalBase * scala;
        if (!migliore || kcal < migliore.kcal) migliore = { piatto: p.nome, gruppo, kcal };
      }
      return migliore;
    }
    const secondoMin = kcalMinimoRuolo(ammessi.filter((p) => p.mealSlot === 'secondo'), GRUPPI_PROTEICI);
    const contornoMin = kcalMinimoRuolo(ammessi.filter((p) => p.mealSlot === 'contorno' && haGruppo(p, 'verdura') && !haGruppo(p, 'pane') && !haGruppo(p, 'patate')), ['verdura']);
    let colazioneMin = null;
    for (const p of ammessi.filter((p) => p.mealSlot === 'colazione' && !haGruppo(p, 'pane'))) {
      if (!colazioneMin || p.kcalBase < colazioneMin.kcal) colazioneMin = { piatto: p.nome, kcal: p.kcalBase };
    }
    if (!secondoMin || !contornoMin || !colazioneMin) {
      risultatiMinimo[dieta] = { errore: 'catalogo insufficiente per secondo+contorno minimo', secondoMin, contornoMin, colazioneMin };
      continue;
    }
    const pastoMinimo = secondoMin.kcal + contornoMin.kcal;
    const minimoBande = applicaBande({ colazione: colazioneMin.kcal, pranzo: pastoMinimo, cena: pastoMinimo }, false, 'min');
    risultatiMinimo[dieta] = {
      componenti: { secondoMin, contornoMin, colazioneMin },
      pastoMinimoKcal: Math.round(pastoMinimo),
      D: Math.round(minimoBande.D), dettaglio: mapRound(minimoBande.dettaglio),
    };
  }

  function mapRound(obj) { return Object.fromEntries(Object.entries(obj).map(([k, v]) => [k, Math.round(v)])); }

  console.log('\n=== MASSIMO per dieta ===');
  for (const dieta of DIETE) {
    const r = risultatiMassimo[dieta];
    if (r.errore) { console.log(`${dieta}: ERRORE - ${r.errore}`); continue; }
    console.log(`${dieta}: senza spuntini ${r.senzaSpuntini.D} kcal, con 2 spuntini ${r.conSpuntini.D} kcal`);
    console.log(`  pasto completo (primo+secondo+verdura) = ${r.pastoCompletoKcal} kcal (${r.componenti.primo.piatto}, ${r.componenti.secondo.piatto}, ${r.componenti.contorno.piatto})`);
    console.log(`  colazione ricca senza pane = ${Math.round(r.componenti.colazione.kcal)} kcal (${r.componenti.colazione.piatto})`);
  }
  console.log('\n=== MINIMO per dieta (0 spuntini) ===');
  for (const dieta of DIETE) {
    const r = risultatiMinimo[dieta];
    if (r.errore) { console.log(`${dieta}: ERRORE - ${r.errore}`); continue; }
    console.log(`${dieta}: ${r.D} kcal (pasto minimo ${r.pastoMinimoKcal} kcal: ${r.componenti.secondoMin.piatto} + ${r.componenti.contornoMin.piatto}; colazione ${Math.round(r.componenti.colazioneMin.kcal)}: ${r.componenti.colazioneMin.piatto})`);
  }

  // ================= Distribuzione fabbisogni reali =================
  console.log('\n=== Distribuzione fabbisogni reali (energy_targets, piu recente per utente) ===');
  const { rows: targets } = await db.query(`
    select distinct on (user_id) user_id, kcal, tdee_predetto
    from energy_targets order by user_id, computed_at desc, id desc
  `);
  const SOGLIE = [1400, 2000, 2400, 2800, 3200, 3600];
  function distribuisci(valori) {
    const fasce = new Array(SOGLIE.length + 1).fill(0);
    for (const v of valori) {
      if (v == null || !Number.isFinite(v)) continue;
      let i = SOGLIE.findIndex((s) => v < s);
      if (i === -1) i = SOGLIE.length;
      fasce[i]++;
    }
    return fasce;
  }
  const kcalReali = targets.map((t) => Number(t.kcal));
  const fasceReali = distribuisci(kcalReali);

  // Senza /0.90: tdee_senza = tdee_predetto*0.9, poi la STESSA applicaObiettivo
  // di fabbisogno.js (righe 51-63, letta - non esportata, replicata qui per
  // il solo scopo di questo calcolo ipotetico: la formula non esiste altrove
  // da importare, fabbisogno.js resta non toccato). Serve peso/bmr/goal reali
  // per utente - letti da users/body_measurements, sola lettura.
  const { rows: utentiConTarget } = await db.query(`
    select distinct on (u.id) u.id, u.sex, u.birth_year, u.height_cm, u.goal,
      bm.weight_kg, bm.body_fat_pct
    from users u
    join energy_targets et on et.user_id = u.id
    left join body_measurements bm on bm.user_id = u.id
    order by u.id, bm.measured_on desc, bm.id desc
  `);
  const tdeePerUtente = new Map(targets.map((t) => [t.user_id, { kcal: Number(t.kcal), tdee: t.tdee_predetto != null ? Number(t.tdee_predetto) : null }]));
  const KCAL_PER_KG_GRASSO = 7700; // fabbisogno.js riga 21, letta
  function applicaObiettivoReplica(tdee, bmr, peso, goal) {
    const ritmo = { dimagrimento: -0.006, mantenimento: 0, massa: 0.0025 }[goal] ?? 0;
    const scarto = (peso * ritmo * KCAL_PER_KG_GRASSO) / 7;
    let target = tdee + scarto;
    if (target < tdee * 0.80) target = tdee * 0.80;
    if (target < bmr) target = bmr;
    if (target < 1200) target = 1200;
    return Math.round(target);
  }
  const kcalSenza090 = [];
  let utentiConfrontabili = 0, utentiSenzaTdee = 0, utentiSenzaPeso = 0;
  for (const u of utentiConTarget) {
    const t = tdeePerUtente.get(u.id);
    if (!t) continue;
    if (t.tdee == null) { utentiSenzaTdee++; continue; }
    if (!u.weight_kg || !u.height_cm || !u.birth_year || !u.sex) { utentiSenzaPeso++; continue; }
    const dati = {
      peso: Number(u.weight_kg), altezza: Number(u.height_cm),
      eta: new Date().getFullYear() - u.birth_year, sesso: u.sex,
      bodyFatPct: massaGrassa(u.body_fat_pct),
    };
    const { valore: bmr } = calcolaBMR(dati);
    const tdeeSenza090 = t.tdee * 0.9;
    const kcalCorretto = applicaObiettivoReplica(tdeeSenza090, bmr, dati.peso, u.goal);
    kcalSenza090.push(kcalCorretto);
    utentiConfrontabili++;
  }
  const fasceSenza090 = distribuisci(kcalSenza090);

  const etichetteFasce = ['<1400', '1400-2000', '2000-2400', '2400-2800', '2800-3200', '3200-3600', '>3600'];
  console.log('Con /0.90 (valore salvato oggi), su', kcalReali.length, 'utenti con un target:');
  etichetteFasce.forEach((e, i) => console.log(`  ${e}: ${fasceReali[i]}`));
  console.log(`\nSenza /0.90 (ricalcolo SOLO qui, non salvato), su ${utentiConfrontabili} utenti confrontabili (${utentiSenzaTdee} senza tdee_predetto, ${utentiSenzaPeso} senza peso/dati):`);
  etichetteFasce.forEach((e, i) => console.log(`  ${e}: ${fasceSenza090[i]}`));

  // ================= Chi cade fuori dalla fascia minimo-massimo =================
  // Usa il profilo onnivoro (il piu' permissivo) come riferimento unico per
  // questo confronto aggregato - una verifica per-dieta per-utente
  // richiederebbe conoscere la dieta di ciascuno, fuori scopo qui (la
  // distribuzione sopra non e' per dieta).
  const maxOnnivoroConSpuntini = risultatiMassimo.onnivoro.conSpuntini.D;
  const minOnnivoro = risultatiMinimo.onnivoro.D;
  function contaFuoriFascia(valori) {
    let sotto = 0, sopra = 0;
    const sommaSotto = [], sommaSopra = [];
    for (const v of valori) {
      if (v < minOnnivoro) { sotto++; sommaSotto.push(minOnnivoro - v); }
      if (v > maxOnnivoroConSpuntini) { sopra++; sommaSopra.push(v - maxOnnivoroConSpuntini); }
    }
    const media = (arr) => arr.length ? arr.reduce((s, x) => s + x, 0) / arr.length : 0;
    return { sotto, sopra, mediaSotto: Math.round(media(sommaSotto)), mediaSopra: Math.round(media(sommaSopra)), maxSopra: sommaSopra.length ? Math.round(Math.max(...sommaSopra)) : 0 };
  }
  const fuoriConOriginale = contaFuoriFascia(kcalReali);
  const fuoriSenza090 = contaFuoriFascia(kcalSenza090);
  console.log(`\n=== Fuori dalla fascia [${minOnnivoro}, ${maxOnnivoroConSpuntini}] kcal (onnivoro, con 2 spuntini) ===`);
  console.log(`Con /0.90: ${fuoriConOriginale.sotto} sotto (media ${fuoriConOriginale.mediaSotto} kcal), ${fuoriConOriginale.sopra} sopra (media ${fuoriConOriginale.mediaSopra} kcal, massimo ${fuoriConOriginale.maxSopra} kcal) - su ${kcalReali.length}`);
  console.log(`Senza /0.90: ${fuoriSenza090.sotto} sotto (media ${fuoriSenza090.mediaSotto} kcal), ${fuoriSenza090.sopra} sopra (media ${fuoriSenza090.mediaSopra} kcal, massimo ${fuoriSenza090.maxSopra} kcal) - su ${utentiConfrontabili}`);

  await db.end();

  const path = require('path'), os = require('os');
  const cartella = path.join(os.homedir(), 'Progetti', 'fotografie-generatore');
  require('fs').mkdirSync(cartella, { recursive: true });
  const fileOutput = path.join(cartella, 'analisi-tetti-fabbisogno-2026-10-30.json');
  require('fs').writeFileSync(
    fileOutput,
    JSON.stringify({ risultatiMassimo, risultatiMinimo, fasceReali, fasceSenza090, etichetteFasce, fuoriConOriginale, fuoriSenza090, utentiConfrontabili, utentiSenzaTdee, utentiSenzaPeso }, null, 2)
  );
  console.log(`\nSalvato: ${fileOutput}`);
})().catch((e) => { console.error('ERRORE:', e); process.exitCode = 1; });
