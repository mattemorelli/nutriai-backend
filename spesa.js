const {chiaveRicetta,caricaRicetteSalvate,ingredientiPorzionati}=require('./ricette-salvate');
const { lettera, puntiCarbonio, motiviConfronto, haImballaggioRiciclabile } = require('./voto');
const { vociInStagione } = require('./stagionalita');
const { leggiRighePiano } = require('./modifiche-piano');
const { trovaProposte } = require('./sostituisci');

// PostgREST impone un tetto di righe per risposta (di default 1000)
// indipendente da .limit(): categorie come pane_pasta o formaggio hanno
// migliaia di prodotti per paese, quindi va paginato con .range().
async function paginaTutto(costruisciQuery) {
  const righe = [];
  const PAGINA = 1000;
  for (let offset = 0; ; offset += PAGINA) {
    const { data: blocco, error } = await costruisciQuery(offset, offset + PAGINA - 1);
    if (error) throw new Error(error.message);
    righe.push(...(blocco || []));
    if (!blocco || blocco.length < PAGINA) break;
  }
  return righe;
}

// Reparti riconosciuti dal nome dell'alimento (italiano e inglese USDA).
const REPARTI = [
  ['Produce',   /tomato|pomodor|onion|cipoll|scalogno|shallot|garlic|aglio|carrot|carot|zucchin|squash|zucca|pepper|peperon|pastinac|parsnip|mango|albicocc|apricot|rape\b|broccoli|spinach|spinaci|lettuce|insalat|rucola|arugula|cabbage|cavol|potato|patat|topinambur|eggplant|melanzan|mushroom|fungh|cauliflower|cavolfior|pumpkin|pea,|pisell|asparagus|asparag|artichoke|carciof|cetriol|cucumber|sedano|celery|porr|leek|radicchio|cicoria|fagiolini|biet|ravanell|radish|rapa|turnip|okra|gombo|zenzer|ginger|limon|lemon|lime|orange|arancia|apple|mela|pear|pera|banana|platano|berry|mirtill|more|fragol|pesche|peach|ciliegi|cherry|uva|grape|melograno|anguria|melone|melon|ananas|pineapple|kiwi|avocado|erbe|basil|basilico|prezzemol|parsley|rosmarin|timo|thyme|salvia|sage|menta|mint|maggiorana|coriandol|cilantro/i],
  ['Meat & fish', /beef|manzo|chicken|pollo|turkey|tacchino|pork|maiale|lamb|agnello|vitell|coniglio|rabbit|fish|pesce|salmon|salmone|tuna|tonno|cod,|merluzzo|trout|trota|sgombro|sardin|acciugh|branzino|orata|nasello|sogliola|rombo|halibut|baccal|anguilla|gamber|shrimp|vongol|cozze|seppia|polpo|astice|granchio|crab|prosciutt|speck|bresaola|lonza/i],
  ['Dairy & eggs', /milk|latte|yogurt|cheese|formagg|mozzarella|ricotta|pecorino|parmig|grana|gorgonzola|taleggio|provola|emmental|caprino|stracchino|cheddar|feta|burro\b|butter|panna|cream|kefir|\begg|uovo|uova/i],
  ['Pantry',    /rice|riso|pasta|spaghett|penne|farro|spelt|orzo|quinoa|couscous|cous|bulgur|polenta|mais|corn|grano|bread|pane|tortilla|flour|farina|oat|avena|fiocchi|cereal|lentil|lenticch|bean|fagiol|ceci|chickpea|hummus|lupini|soia|soy|tofu|tempeh|edamame|passata|pelati|oil|olio|vinegar|aceto|salt|sale|pepe|sugar|zucchero|honey|miele|datter|uvetta|spice|spezi|paprika|curcuma|cumin|curry|origan|peperoncin|noci|almond|mandorl|nut|arachid|anacard|cashew|acai|cacao|cocoa|seed|semi|oliv|caper|capper|broth|brodo|stock|salsa|sauce|senape|mustard|tahini|miso/i],
];

const ORDINE_REPARTI = ['Produce', 'Meat & fish', 'Dairy & eggs', 'Pantry', 'Other'];

function repartoDi(nome) {
  for (const [reparto, rx] of REPARTI) {
    if (rx.test(nome || '')) return reparto;
  }
  return 'Other';
}

// Alimenti da dispensa: quelli che restano buoni per mesi, quindi ha senso
// chiedere "ce l'hai gia'?" invece di rimetterli in lista ogni settimana.
// Piu' stretto del reparto "Pantry" sopra, che raggruppa anche pane e
// tofu per scaffale del supermercato - freschi, non hanno senso qui.
// Copre: olio, aceto, spezie ed erbe secche, cereali e legumi secchi o in
// scatola, conserve, farina, sale, zucchero, salse a lunga conservazione.
const DISPENSA_RX = /\boil\b|olio|vinegar|aceto|\bsalt\b|\bsale\b|\bsugar\b|zucchero|honey|miele|\bflour\b|farina|\brice\b|\briso\b|\bpasta\b|spaghett|penne|farro|spelt|\borzo\b|quinoa|couscous|\bcous\b|bulgur|polenta|\boat|avena|buckwheat|grano saraceno|semolino|lentil|lenticch|\bbean|fagiol|\bceci\b|chickpea|lupini|passata|pelati|canned|scatola|barattolo|spice|spezi|paprika|curcuma|\bcumin\b|\bcurry\b|origano|peperoncino|broth|brodo|\bstock\b|sauce|salsa|senape|mustard|tahini|miso/i;

function eDaDispensa(nome) {
  return DISPENSA_RX.test(nome || '');
}

// "circa" arrotondato: a 50 g sotto il chilo, a 0,5 kg sopra - mai un
// grammo esatto, e' sempre una stima di cosa finirai per comprare.
function circa(g) {
  if (g < 1000) {
    const r = Math.max(50, Math.round(g / 50) * 50);
    return `about ${r} g`;
  }
  const kg = Math.round(g / 500) * 0.5;
  const testo = kg % 1 === 0 ? kg.toFixed(0) : kg.toFixed(1);
  return `about ${testo} kg`;
}

// La taglia di una confezione/barattolo, cosi' com'e' scritta sull'etichetta
// (non "circa": e' la taglia reale del prodotto, non una stima).
function taglia(pezzo) {
  if (pezzo < 1000) return `${pezzo} g`;
  const kg = pezzo / 1000;
  return `${kg % 1 === 0 ? kg.toFixed(0) : kg.toFixed(1)} kg`;
}

// Trasforma i grammi in cosa comprare davvero al supermercato: un numero
// grande (quantita', es. "6", "2 packs", "1 bunch") e, quando aggiunge
// qualcosa, una nota piccola sotto (quantita_nota, es. "about 1 kg",
// "250 g each") - mai un peso esatto in grammi, mai una stringa unica (li'
// dentro l'app non saprebbe dove tagliarla fra numero e nota).
function quantitaLeggibile(v, g) {
  if (g < 15 && v.unita !== 'pezzi') return { quantita: 'a pinch', quantita_nota: '' };

  if (v.unita === 'pezzi' && v.pezzo) {
    const n = Math.max(1, Math.round(g / v.pezzo));
    return { quantita: `${n}`, quantita_nota: circa(n * v.pezzo) };
  }
  if (v.unita === 'mazzo') {
    const n = v.pezzo ? Math.max(1, Math.round(g / v.pezzo)) : 1;
    return {
      quantita: n === 1 ? '1 bunch' : `${n} bunches`,
      quantita_nota: v.pezzo ? circa(n * v.pezzo) : '',
    };
  }
  if (v.unita === 'barattolo' && v.pezzo) {
    const n = Math.max(1, Math.ceil(g / v.pezzo));
    const t = taglia(v.pezzo);
    return {
      quantita: n === 1 ? '1 can' : `${n} cans`,
      quantita_nota: n === 1 ? t : `${t} each`,
    };
  }
  if (v.unita === 'confezione' && v.pezzo) {
    // Al supermercato compri la confezione intera, non i grammi che ti servono.
    const n = Math.max(1, Math.ceil(g / v.pezzo));
    const t = taglia(v.pezzo);
    return {
      quantita: n === 1 ? '1 pack' : `${n} packs`,
      quantita_nota: n === 1 ? t : `${t} each`,
    };
  }
  // Ripiego (nessuna unita' dichiarata): mai grammi esatti, sempre arrotondato.
  return { quantita: circa(g), quantita_nota: '' };
}

const GIORNI_NOME = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

// Quanto finisci davvero per comprare (non quanto serve in ricetta): la
// confezione, il pezzo, il mazzo intero - stessa matematica di
// quantitaLeggibile() sopra, qui usata per scoprire quanto resta
// inutilizzato invece che per scriverlo in lista. Il ripiego (nessuna
// unita' dichiarata) non ha sprechi per definizione: senza un'unita' compri
// esattamente il peso che serve.
function grammiComprati(v, g) {
  if (v.unita === 'pezzi' && v.pezzo) return Math.max(1, Math.round(g / v.pezzo)) * v.pezzo;
  if (v.unita === 'mazzo' && v.pezzo) return Math.max(1, Math.round(g / v.pezzo)) * v.pezzo;
  if (v.unita === 'barattolo' && v.pezzo) return Math.max(1, Math.ceil(g / v.pezzo)) * v.pezzo;
  if (v.unita === 'confezione' && v.pezzo) return Math.max(1, Math.ceil(g / v.pezzo)) * v.pezzo;
  return g;
}

// "NOTHING THROWN AWAY": per ogni voce con un'unita' dichiarata, quanto di
// quello che compri finisce davvero nei piatti della settimana. Soglie
// dichiarate: scarto >= 60% "about half left over", >= 25% "some left
// over" (ambra in entrambi i casi), altrimenti e' considerata usata per
// intero - "finished on <giorno>" solo se finisce in un piatto solo un
// giorno solo (altrimenti "used in N dishes"). Il ripiego (nessuna unita')
// ritorna null: niente da raccontare, compri il peso esatto.
function spreco(v, g, giorni) {
  const comprato = grammiComprati(v, g);
  if (comprato <= g) return null;
  const scarto = (comprato - g) / comprato;
  if (scarto >= 0.6) return { stato: 'avanza', testo: 'about half left over' };
  if (scarto >= 0.25) return { stato: 'avanza', testo: 'some left over' };
  if (v.per.size === 1 && giorni.size === 1) {
    const [unico] = giorni;
    return { stato: 'finito', testo: `finished on ${GIORNI_NOME[unico - 1]}` };
  }
  return { stato: 'usato', testo: v.per.size === 1 ? 'used in 1 dish' : `used in ${v.per.size} dishes` };
}

// Quanta CO2 pesa un piatto candidato (una proposta di scambio), scalata
// sulla sua porzione - stessa logica di sommaPerAlimento()/costruisciReparti
// qui sotto, ma per un piatto preso da solo invece che per l'intera
// settimana (serve a confrontare "quanto pesa il piatto nuovo" prima di
// proporlo come scambio).
async function co2DiPiattoCandidato(supabase, impattoDi, dishId, portionG, numeroPersone) {
  const { data: ingC } = await supabase
    .from('dish_ingredients')
    .select('grams, foods (categoria_impatto)')
    .eq('dish_id', dishId);
  const baseC = (ingC || []).reduce((s, r) => s + Number(r.grams || 0), 0);
  const scala = (baseC > 0 ? portionG / baseC : 1) * numeroPersone;
  let co2 = 0;
  for (const r of (ingC || [])) {
    const cat = r.foods && r.foods.categoria_impatto;
    if (cat && impattoDi[cat]) co2 += impattoDi[cat].co2 * (Number(r.grams || 0) * scala / 1000);
  }
  return co2;
}

// Quanto peserebbe la stessa settimana con una dieta onnivora media italiana.
// Stessa struttura di pasti, stesse quantità, ma i gruppi proteici sostituiti
// con la ripartizione tipica: più carne rossa e bianca, meno legumi e pesce.
const SETTIMANA_TIPICA = {
  // quota dei secondi settimanali per categoria, dieta onnivora media
  manzo:           { quota: 0.20, co2: 60.0 },
  maiale:          { quota: 0.22, co2: 7.2 },
  pollame:         { quota: 0.28, co2: 6.1 },
  pesce_selvatico: { quota: 0.10, co2: 3.5 },
  pesce_allevato:  { quota: 0.06, co2: 5.1 },
  formaggio:       { quota: 0.08, co2: 21.2 },
  uova:            { quota: 0.04, co2: 4.7 },
  legumi:          { quota: 0.02, co2: 0.9 },
};

function settimanaTipica(grammiProteici) {
  let co2 = 0;
  for (const v of Object.values(SETTIMANA_TIPICA)) {
    co2 += (grammiProteici / 1000) * v.quota * v.co2;
  }
  return co2;
}

// giornoSolo: null per i Pro (nessun cambiamento). Per i non Pro, il numero
// del giorno gratis (1..7): la lista mostrata in 'reparti' si restringe a
// quel giorno solo. 'totale' invece resta SEMPRE della settimana intera, in
// ogni suo campo (lo legge anche la carta Impact, dove CO2 e costo stanno
// fianco a fianco ed entrambi sono settimanali - un costo di un giorno solo
// sotto quell'etichetta sarebbe un numero sbagliato, non solo diverso). I
// numeri del solo giorno, quando servono (la riga in cima alla lista della
// spesa), stanno in un oggetto separato 'filtrato', assente per i Pro: chi
// legge la risposta non deve indovinare a cosa si riferisce un numero.
// Per questo la funzione calcola l'aggregato due volte (sommaPerAlimento/
// costruisciReparti, fattorizzate sotto): una sulla settimana intera
// sempre, una sul giorno solo quando serve - invece di un solo calcolo con
// un if infilato dentro la logica di raggruppamento.
// locale: righe e ricette di un piano Python (SQLite), al posto di quelle di Supabase.
async function listaSpesa(supabase, userId, planId, giornoSolo = null, locale = null) {
  // il piano più recente se non ne viene chiesto uno preciso
  let id = planId;
  let weekStart = null;
  if (locale) {
    weekStart = locale.weekStart;
  } else if (!id) {
    const { data: p, error: ePiano } = await supabase
      .from('plans').select('id, week_start')
      .eq('user_id', userId)
      .order('generated_at', { ascending: false })
      .limit(1).maybeSingle();
    if (ePiano) throw new Error('lettura plans: '+ePiano.message);
    if (!p) throw new Error('Nessun piano trovato');
    id = p.id;
    weekStart = p.week_start || null;
  } else {
    const { data: p, error: ePiano } = await supabase
      .from('plans').select('id, user_id, week_start').eq('id', id).single();
    if (ePiano) throw new Error('lettura plans: '+ePiano.message);
    if (!p || p.user_id !== userId) throw new Error('Non autorizzato');
    weekStart = p.week_start || null;
  }

  // Le porzioni da mangiare comprendono anche gli avanzi: vanno preparate
  // in anticipo, ma i loro ingredienti devono comunque essere acquistati.
  const righe = locale ? locale.righe : await leggiRighePiano(supabase,id);
  const attive = righe.filter(r=>r.stato!=='saltato');
  if (!attive.length) return { plan_id: id, week_start: weekStart, reparti: [] };

  // portion_g è la porzione di UNA persona: chi cucina per la propria
  // famiglia ha bisogno degli ingredienti per tutti quelli che mangiano,
  // non solo per sé.
  const { data: utente, error: eUtente } = await supabase
    .from('users').select('household_size, region_zone').eq('id', userId).maybeSingle();
  if(eUtente)throw new Error('lettura users: '+eUtente.message);
  const numeroPersone = Math.max(1, Number(utente && utente.household_size) || 1);

  // ingredienti di tutti i piatti coinvolti (sempre l'intera settimana:
  // servono anche per il calcolo "settimana intera" che non si filtra mai)
  const salvate=locale ? locale.ricette : await caricaRicetteSalvate(supabase,attive);
  const dishIds = [...new Set(attive.filter(r=>!r.recipe_snapshot_id).map(r => r.dish_id))];
  const ing = dishIds.length ? await paginaTutto((da,a)=>supabase.from('dish_ingredients')
    .select('dish_id, food_id, grams, foods (name, name_en, name_it, unita, peso_pezzo_g, reparto, green_score, categoria_impatto)')
    .in('dish_id',dishIds).order('dish_id').order('food_id').range(da,a)) : [];
  if(dishIds.some(id=>!ing.some(r=>r.dish_id===id))||ing.some(r=>!r.foods||!(Number(r.grams)>0)))throw new Error('Ingredienti della spesa non verificabili');

  // nomi dei piatti, per sapere dove finisce ogni ingrediente
  const {data:piatti,error:eNomi}=dishIds.length ? await supabase.from('dishes').select('id,name,name_en').in('id',dishIds) : {data:[]};
  if(eNomi)throw new Error('lettura dishes: '+eNomi.message);
  const nomiPiatto = {};
  for (const p of (piatti || [])) {
    nomiPiatto[p.id] = p.name_en || p.name;
  }

  for(const r of ing)r.ricetta_key=r.dish_id;
  for(const [key,ricetta] of salvate){
    nomiPiatto[key]=ricetta.piatto.name_en || ricetta.piatto.name;
    ing.push(...ricetta.ingredienti.map(i=>({...i,ricetta_key:key})));
  }

  const ingredientiDiRiga = r => ingredientiPorzionati(r,
    ing.filter(i=>i.ricetta_key===chiaveRicetta(r)));

  // somma per alimento, dato un sottoinsieme di righe attive (tutta la
  // settimana, o solo il giorno gratis)
  function sommaPerAlimento(righeAttive) {
    const totali = {};
    for (const riga of righeAttive) {
      for (const r of ingredientiDiRiga(riga)) {
        if(r.grams===0)continue;
        const f = r.foods || {};
        if (!totali[r.food_id]) {
          totali[r.food_id] = {
            food_id: r.food_id,
            nome: f.name_en || f.name || r.food_id,
            unita: f.unita || 'peso',
            pezzo: f.peso_pezzo_g ? Number(f.peso_pezzo_g) : null,
            reparto: f.reparto || null,
            green: f.green_score || null,
            cat_impatto: f.categoria_impatto || null,
            grammi: 0,
            per: new Set(),
            giorni: new Set(),
          };
        }
        totali[r.food_id].grammi += r.grams * numeroPersone;
        if (nomiPiatto[chiaveRicetta(riga)]) totali[r.food_id].per.add(nomiPiatto[chiaveRicetta(riga)]);
        if (riga.day_of_week != null) totali[r.food_id].giorni.add(riga.day_of_week);
      }
    }
    return totali;
  }

  // Cosa l'utente ha già in casa: non entra nella lista. Due fonti diverse,
  // stesso Set - pantry_items e' per sempre (ogni settimana futura),
  // scorte_settimana vale solo per QUESTO piano (legata a plan_id, sparisce
  // da sola quando il piano cambia). Da qui in poi il resto della funzione
  // non sa e non deve sapere quale delle due un food_id viene: e' lo stesso
  // motivo per cui non entra nella lista, non importa per quanto tempo.
  const [inCasa, inCasaSettimana] = await Promise.all([
    paginaTutto((da,a)=>supabase.from('pantry_items').select('food_id').eq('user_id',userId).order('food_id').range(da,a)),
    locale ? [] : paginaTutto((da,a)=>supabase.from('scorte_settimana').select('food_id').eq('user_id',userId).eq('plan_id',id).order('food_id').range(da,a)),
  ]);
  const posseduti = new Set([
    ...(inCasa || []).map(r => r.food_id),
    ...(inCasaSettimana || []).map(r => r.food_id),
  ]);

  // Impatto assoluto per categoria: serve a dire quali voci pesano di più.
  const { data: categorie, error: eImpatto } = await supabase
    .from('impatto_categorie')
    .select('categoria, co2_kg_per_kg, nota');
  if(eImpatto)throw new Error('lettura impatto_categorie: '+eImpatto.message);

  const impattoDi = {};
  for (const c of categorie || []) {
    impattoDi[c.categoria] = {
      co2: Number(c.co2_kg_per_kg),
      voto: lettera(puntiCarbonio(Number(c.co2_kg_per_kg))),
      nota: c.nota,
    };
  }

  // raggruppa per reparto, dati i totali per alimento di sommaPerAlimento()
  function costruisciReparti(totali) {
    const perReparto = {};
    for (const v of Object.values(totali)) {
      if (posseduti.has(v.food_id)) continue;

      // Un reparto fuori dall'elenco farebbe sparire la voce (pane senza glutine, «Bakery»). Solo nel
      // piano locale: con l'interruttore spento la lista resta quella di sempre.
      const rep = v.reparto && (!locale || ORDINE_REPARTI.includes(v.reparto)) ? v.reparto : repartoDi(v.nome);
      const g = Math.round(v.grammi);
      const { quantita, quantita_nota } = quantitaLeggibile(v, g);
      (perReparto[rep] ||= []).push({
        food_id: v.food_id,
        nome: v.nome,
        grammi: g,
        quantita,
        quantita_nota,
        da_dispensa: eDaDispensa(v.nome),
        impatto: v.cat_impatto && impattoDi[v.cat_impatto]
          ? {
              voto: impattoDi[v.cat_impatto].voto,
              co2_kg: Math.round(impattoDi[v.cat_impatto].co2 * (g / 1000) * 100) / 100,
              categoria: v.cat_impatto,
            }
          : null,
        per: [...v.per].slice(0, 3),
        altri: Math.max(0, v.per.size - 3),
        spreco: spreco(v, g, v.giorni),
      });
    }

    const reparti = ORDINE_REPARTI
      .filter(r => perReparto[r])
      .map(r => ({
        reparto: r,
        voci: perReparto[r].sort((a, b) => b.grammi - a.grammi),
      }));

    return { reparti, tutte: reparti.flatMap(r => r.voci) };
  }

  // Settimana intera: SEMPRE calcolata, e' la fonte dei numeri d'impatto
  // (mai filtrati) e, quando non c'e' un giorno solo da isolare, anche la
  // fonte di reparti/costo mostrati (comportamento di oggi, invariato).
  const { reparti: repartiSettimana, tutte: tutteSettimana } =
    costruisciReparti(sommaPerAlimento(attive));

  const filtraGiorno = giornoSolo != null;
  const { reparti: repartiVisti, tutte: tutteViste } = filtraGiorno
    ? costruisciReparti(sommaPerAlimento(attive.filter(r => r.day_of_week === giornoSolo)))
    : { reparti: repartiSettimana, tutte: tutteSettimana };

  // I numeri di sintesi (co2_kg/co2_tipica_kg/differenza_perc, la bilancia
  // di Impact) restano SEMPRE sulla settimana intera, Pro o no: sono solo
  // numeri, mai un nome. peggiori/sprechi/stagione/scambio invece NOMINANO
  // ingredienti e piatti - per un non Pro con un giorno solo sbloccato
  // vanno calcolati SOLO su quel giorno (baseImpatto), mai sulla settimana
  // intera: altrimenti la scheda Impact rivelerebbe cosa c'e' nei giorni
  // bloccati, bypassando il filtro che 'reparti' applica gia' sopra (vedi
  // l'indagine del 2026-10-20 - prima di questo cambio la carta "what
  // weighs most"/"scambio"/"nothing thrown away" leggevano sempre
  // tutteSettimana, un giorno intero dietro la lista ma non dietro Impact).
  // Le percentuali dentro peggiori/scambio usano coerentemente la stessa
  // base (co2Base): confrontare contro il totale settimanale quando la
  // lista e' quella di un giorno solo darebbe una percentuale senza senso.
  // Se sul sottoinsieme filtrato non c'e' abbastanza per una di queste
  // carte, resta vuota/nulla com'era gia' previsto - MAI un ripiego sulla
  // settimana intera.
  const co2Totale = tutteSettimana.reduce((s, v) => s + (v.impatto?.co2_kg || 0), 0);
  const baseImpatto = filtraGiorno ? tutteViste : tutteSettimana;
  const co2Base = filtraGiorno ? baseImpatto.reduce((s, v) => s + (v.impatto?.co2_kg || 0), 0) : co2Totale;

  const peggiori = baseImpatto
    .filter(v => v.impatto)
    .sort((a, b) => b.impatto.co2_kg - a.impatto.co2_kg)
    .slice(0, 3)
    .map(v => ({
      nome: v.nome,
      co2_kg: v.impatto.co2_kg,
      voto: v.impatto.voto,
      quota: co2Base > 0 ? Math.round((v.impatto.co2_kg / co2Base) * 100) : 0,
    }));

  // "NOTHING THROWN AWAY": fino a 3 voci, priorita' a chi avanza.
  const sprechi = baseImpatto
    .filter(v => v.spreco)
    .sort((a, b) => (a.spreco.stato === 'avanza' ? 0 : 1) - (b.spreco.stato === 'avanza' ? 0 : 1))
    .slice(0, 3)
    .map(v => ({
      nome: v.nome,
      quantita: v.quantita,
      quantita_nota: v.quantita_nota,
      stato: v.spreco.stato,
      testo: v.spreco.testo,
    }));

  // "IN SEASON IN <MONTH>": mese corrente, zona dal profilo (se assente,
  // centro Italia dichiarato - vedi stagionalita.js).
  const stagione = vociInStagione(baseImpatto, new Date().getMonth() + 1, utente && utente.region_zone);

  // "WHAT WEIGHS MOST ON YOUR LIST": un solo scambio proposto, il piatto
  // che pesa di piu' sulla CO2 - della settimana per un Pro, del solo
  // giorno sbloccato per un non Pro (mai un piatto bloccato: non ha senso
  // proporre di cambiare un pasto che l'utente ha fissato, ne' mostrarne
  // uno che non puo' nemmeno vedere), confrontato con le alternative di
  // sostituisci.js (stesso slot, stessi vincoli di dieta/allergie/
  // preferenze dell'utente). Se non trova un'alternativa piu' leggera,
  // niente scambio: la carta non appare (si applica la stessa regola dei
  // dati insufficienti delle altre carte).
  let scambio = null;
  {
    const righeBase = filtraGiorno ? attive.filter(r => r.day_of_week === giornoSolo) : attive;
    const candidabili = righeBase.filter(r => !r.bloccato);
    let peggioreRiga = null, peggioreCo2 = 0;
    for (const r of candidabili) {
      let co2 = 0;
      for (const ri of ingredientiDiRiga(r)) {
        const cat = ri.foods && ri.foods.categoria_impatto;
        if (cat && impattoDi[cat]) co2 += impattoDi[cat].co2 * (ri.grams * numeroPersone / 1000);
      }
      if (co2 > peggioreCo2) { peggioreCo2 = co2; peggioreRiga = r; }
    }
    // Il cambio suggerito dalla spesa usa le righe di Supabase: per un piano locale non c'e'.
    if (!locale && peggioreRiga && peggioreCo2 > 0) {
      try {
        const risposta = await trovaProposte(supabase, userId, peggioreRiga.id);
        let migliore = null, migliorCo2 = peggioreCo2;
        for (const p of (risposta && risposta.proposte) || []) {
          const co2p = await co2DiPiattoCandidato(supabase, impattoDi, p.dish_id, p.portion_g, numeroPersone);
          if (co2p < migliorCo2) { migliorCo2 = co2p; migliore = { ...p, co2_kg: co2p }; }
        }
        if (migliore) {
          const nuovoTotale = co2Base - peggioreCo2 + migliore.co2_kg;
          const guadagno = co2Base > 0 ? Math.round((1 - nuovoTotale / co2Base) * 100) : 0;
          if (guadagno > 0) {
            scambio = {
              item_id: peggioreRiga.id,
              piatto: (risposta && risposta.originale) || nomiPiatto[chiaveRicetta(peggioreRiga)] || null,
              proposta: { dish_id: migliore.dish_id, nome: migliore.nome, portion_g: migliore.portion_g },
              guadagno_perc: guadagno,
            };
          }
        }
      } catch (e) {
        // trovaProposte puo' legittimamente non trovare nulla (profilo
        // incompleto, nessun piatto ammesso): niente scambio, non un errore
        // della lista della spesa.
      }
    }
  }

  return {
    plan_id: id,
    week_start: weekStart,
    reparti: repartiVisti,
    // 'totale' esiste sempre, Pro o no - ma non tutti i suoi campi hanno
    // la stessa regola: voci/co2_kg/co2_tipica_kg/differenza_perc restano
    // SEMPRE sulla settimana intera (sono numeri, non nominano niente).
    // peggiori/stagione/sprechi/scambio invece sono gia' ristretti al solo
    // giorno sbloccato per un non Pro (vedi baseImpatto/co2Base sopra) -
    // qui dentro arrivano cosi' come sono stati calcolati, non c'e' altro
    // da filtrare a questo punto. Il giorno filtrato, quando c'e', e'
    // comunque anche un oggetto a parte ('filtrato' sotto).
    totale: (() => {
      // grammi delle fonti proteiche, per costruire il confronto a parità di pasti
      const PROTEICHE = ['manzo','agnello','maiale','pollame','pesce_selvatico',
                         'pesce_allevato','gamberi','uova','formaggio','legumi','tofu'];
      const grammiProt = tutteSettimana
        .filter(v => PROTEICHE.includes(v.impatto?.categoria))
        .reduce((s, v) => s + v.grammi, 0);

      const co2Tipica = settimanaTipica(grammiProt) + (co2Totale - tutteSettimana
        .filter(v => PROTEICHE.includes(v.impatto?.categoria))
        .reduce((s, v) => s + (v.impatto?.co2_kg || 0), 0));

      const diff = co2Tipica > 0
        ? Math.round((1 - co2Totale / co2Tipica) * 100)
        : 0;

      return {
        voci: tutteSettimana.length,
        co2_kg: Math.round(co2Totale * 10) / 10,
        co2_tipica_kg: Math.round(co2Tipica * 10) / 10,
        differenza_perc: diff,
        peggiori,
        stagione,
        sprechi,
        scambio,
      };
    })(),
    // Solo per chi vede un giorno solo (non Pro con giorno_gratis
    // impostato): quante voci di 'reparti' sopra appartengono solo a quel
    // giorno - non compare affatto per un Pro.
    ...(filtraGiorno ? {
      filtrato: {
        voci: tutteViste.length,
        voci_bloccate: tutteSettimana.length - tutteViste.length,
      },
    } : {}),
  };
}

// Ingredienti di un piatto, scalati sulla porzione effettiva - stessa
// matematica di listaSpesa() (grammi base della ricetta -> fattore di
// scala sulla porzione), ma per un piatto solo, non per l'intera settimana.
async function ingredientiPiatto(supabase, dishId, portionG, riga=null) {
  if(riga && riga.dish_id!==dishId)throw new Error('Ricetta salvata non verificabile');
  const salvata=riga?.recipe_snapshot_id ? (await caricaRicetteSalvate(supabase,[riga])).get(chiaveRicetta(riga)) : null;
  const { data: ing, error } = salvata ? {data:salvata.ingredienti} : await supabase
    .from('dish_ingredients')
    .select('food_id, grams, foods (name, name_en)')
    .eq('dish_id', dishId);
  if (error) throw new Error(error.message);

  return formattaIngredienti(ingredientiPorzionati({...riga,portion_g:portionG},ing || []));
}

// La forma degli ingredienti di un piatto, a grammi gia' decisi.
function formattaIngredienti(righe) {
  return righe
    .filter(r=>r.grams>0)
    .slice()
    .sort((a, b) => Number(b.grams || 0) - Number(a.grams || 0))
    .map((r) => {
      const f = r.foods || {};
      const g = Math.round(r.grams);
      // A differenza della lista della spesa (quantitaLeggibile, "cosa
      // compri": confezioni, pezzi, mazzi), qui serve quanto di
      // quell'ingrediente finisce davvero in QUESTO piatto - il peso
      // scalato sulla porzione, non la taglia della confezione, e sempre
      // in grammi anche per chi in lista si compra a pezzi (mai "2
      // tomatoes", sempre "240 g"). Sotto i 2 g un numero esatto non
      // significa niente in cucina ("1 g" di timo non si pesa): resta "a
      // pinch". "taglia()" e' la stessa formattazione g/kg gia' usata per
      // le taglie delle confezioni, riusata qui per un peso esatto invece
      // che per una confezione intera.
      return {
        food_id: r.food_id,
        nome: f.name_en || f.name || r.food_id,
        grammi: g,
        quantita: g < 2 ? 'a pinch' : taglia(g),
      };
    });
}

async function dispensa(supabase, userId) {
  const { data, error } = await supabase
    .from('pantry_items')
    .select('food_id, foods (name)')
    .eq('user_id', userId);
  if (error) throw new Error(error.message);

  return (data || []).map(r => ({
    food_id: r.food_id,
    nome: r.foods?.name || r.food_id,
  }));
}

async function cambiaDispensa(supabase, userId, foodId, presente) {
  if (presente) {
    const { error } = await supabase
      .from('pantry_items')
      .upsert({ user_id: userId, food_id: foodId }, { onConflict: 'user_id,food_id' });
    if (error) throw new Error(error.message);
  } else {
    const { error } = await supabase
      .from('pantry_items')
      .delete()
      .eq('user_id', userId)
      .eq('food_id', foodId);
    if (error) throw new Error(error.message);
  }
  return { ok: true, food_id: foodId, presente };
}

// La versione "solo questa settimana" di cambiaDispensa: stesso pattern
// upsert/delete (delete e' quello che rende possibile l'Undo), ma legata a
// un plan_id invece che per sempre.
async function nascondiPerSettimana(supabase, userId, planId, foodId, nascosto) {
  if (nascosto) {
    const { error } = await supabase
      .from('scorte_settimana')
      .upsert({ user_id: userId, plan_id: planId, food_id: foodId }, { onConflict: 'user_id,plan_id,food_id' });
    if (error) throw new Error(error.message);
  } else {
    const { error } = await supabase
      .from('scorte_settimana')
      .delete()
      .eq('user_id', userId)
      .eq('plan_id', planId)
      .eq('food_id', foodId);
    if (error) throw new Error(error.message);
  }
  return { ok: true, food_id: foodId, plan_id: planId, nascosto };
}

// Le medie/quote della categoria: base per i motivi in motiviConfronto(),
// calcolate sugli stessi prodotti che poi verranno confrontati fra loro.
function calcolaStatisticheCategoria(prodotti) {
  const media = (estrai) => {
    const vals = prodotti.map(estrai).filter(v => v != null && !isNaN(v));
    return vals.length ? vals.reduce((a, b) => a + Number(b), 0) / vals.length : null;
  };
  const frazione = (test) => {
    const con = prodotti.filter(p => p != null);
    if (!con.length) return null;
    return con.filter(test).length / con.length;
  };
  return {
    n: prodotti.length,
    mediaAdditivi: media(p => p.additivi_n),
    mediaSale: media(p => p.voto_salute_json?.dati_grezzi?.salt_100g),
    mediaZuccheri: media(p => p.voto_salute_json?.dati_grezzi?.sugars_100g),
    mediaGrassiSaturi: media(p => p.voto_salute_json?.dati_grezzi?.saturated_fat_100g),
    fracCertificazioni: frazione(p => (p.certificazioni || []).length > 0),
    fracRiciclabile: frazione(p => haImballaggioRiciclabile(p.packaging_tags)),
  };
}

// Dalla riga grezza di 'prodotti' ai campi che motiviConfronto() sa leggere.
function prodottoPerConfronto(p) {
  return {
    additivi_n: p.additivi_n,
    sale: p.voto_salute_json?.dati_grezzi?.salt_100g ?? null,
    zuccheri: p.voto_salute_json?.dati_grezzi?.sugars_100g ?? null,
    grassiSaturi: p.voto_salute_json?.dati_grezzi?.saturated_fat_100g ?? null,
    nCertificazioni: (p.certificazioni || []).length,
    packagingRiciclabile: haImballaggioRiciclabile(p.packaging_tags),
  };
}

// Per un ingrediente della lista, trova i prodotti migliori in catalogo.
async function marchePer(supabase, foodId, paese = 'italy', quanti = 5) {
  const { data: alimento } = await supabase
    .from('foods')
    .select('id, name, name_en, name_it, sinonimi, categoria_impatto')
    .eq('id', foodId)
    .single();
  if (!alimento?.categoria_impatto) return { food_id: foodId, prodotti: [] };

  // termini da cercare: nome italiano più sinonimi, i più lunghi per primi
  const termini = [alimento.name_it, ...(alimento.sinonimi || [])]
    .filter(Boolean)
    .map(t => t.toLowerCase().trim())
    .filter(t => t.length >= 4)
    .sort((a, b) => b.length - a.length)
    .slice(0, 8);

  if (!termini.length) return { food_id: foodId, prodotti: [] };

  // prendo tutti i prodotti della categoria e filtro qui: su parola intera,
  // che in SQL costerebbe una ricerca testuale completa
  const tutti = await paginaTutto((da, a) => supabase
    .from('prodotti')
    .select(`barcode, nome, marca, voto_ambientale, punteggio_ambientale, voto_stimato,
             voto_salute, voto_salute_stimato, percentile, nutri_score, voto_json,
             additivi_n, certificazioni, packaging_tags`)
    .eq('paese', paese)
    .eq('categoria_riconosciuta', alimento.categoria_impatto)
    .order('punteggio_ambientale', { ascending: false, nullsFirst: false })
    .order('barcode')
    .range(da, a));

  // Statistiche della categoria: la base per dire "meno sale della media" invece
  // di ripetere l'etichetta interna del modificatore che ha mosso il voto.
  const statisticheCategoria = calcolaStatisticheCategoria(tutti || []);

  // Le insegne della grande distribuzione non sono marche di prodotto:
  // l'utente vuole sapere quale marca comprare, non in quale supermercato andare.
  const { data: insegne } = await supabase
    .from('marche').select('nome').eq('tipo', 'insegna');
  const eInsegna = new Set((insegne || []).map(m => m.nome.toLowerCase()));

  const combacia = (nome) => {
    const n = ' ' + nome.toLowerCase().replace(/[^a-zàèéìòù0-9]+/g, ' ') + ' ';
    return termini.some(t => {
      if (n.includes(' ' + t + ' ')) return true;
      // plurali e varianti italiane: uovo/uova, mela/mele, pomodoro/pomodori
      const radice = t.replace(/[oaei]$/, '');
      if (radice.length < 4) return false;
      return new RegExp('\\s' + radice + '[oaei]\\s').test(n);
    });
  };

  // "Cozze al pomodoro" non è pomodoro: è un piatto che lo contiene.
  const PREPARATO = /\b(al|alla|allo|ai|agli|alle|con|in)\s|gratinat|ripien|farcit|impanat|panat|surgelat.*pront|piatto pronto|sugo di|salsa di|zuppa|minestr|insalata di|polpett|burger|crocchett|bastoncin/i;
  const eIngrediente = (nome) => {
    // se il termine cercato compare all'inizio, è probabilmente l'ingrediente
    const n = nome.toLowerCase();
    const primo = termini.find(t => n.startsWith(t));
    if (primo) return true;
    return !PREPARATO.test(n);
  };

  const visti = new Set();
  const tutti_validi = [];
  for (const p of tutti || []) {
    if (!combacia(p.nome)) continue;
    if (!eIngrediente(p.nome)) continue;
    if (p.marca && eInsegna.has(p.marca.toLowerCase())) continue;
    const chiave = (p.marca || p.nome).toLowerCase();
    if (visti.has(chiave)) continue;
    visti.add(chiave);
    tutti_validi.push({
      barcode: p.barcode,
      nome: p.nome,
      marca: p.marca,
      impatto: p.voto_ambientale,
      // campi nuovi (vedi CLAUDE.md / voto.js): voto_salute e voto_ambientale
      // calcolati sul prodotto specifico, non sulla categoria, ciascuno con il
      // proprio flag "stimato" quando i dati alla fonte non bastavano.
      voto_ambientale: p.voto_ambientale,
      punteggio_ambientale: p.punteggio_ambientale != null ? Number(p.punteggio_ambientale) : null,
      voto_stimato: p.voto_stimato ?? null,
      voto_salute: p.voto_salute != null ? Number(p.voto_salute) : null,
      voto_salute_stimato: p.voto_salute_stimato ?? null,
      percentile: p.percentile != null ? Number(p.percentile) : null,
      nutrizione: p.nutri_score ? p.nutri_score.toUpperCase() : null,
      ...motiviConfronto({
        prodotto: prodottoPerConfronto(p),
        statistiche: statisticheCategoria,
      }),
    });
  }

  // La seconda marca serve solo se ha un voto diverso dalla prima:
  // due alternative con lo stesso voto non aiutano a scegliere.
  const conVoto = tutti_validi.filter(p => p.impatto);
  const scelti = [];
  if (conVoto.length) {
    scelti.push(conVoto[0]);
    const diversa = conVoto.find(p => p.impatto !== conVoto[0].impatto);
    if (diversa) scelti.push(diversa);
  }
  // se non c'è niente con voto, mostro comunque cosa esiste
  if (!scelti.length) scelti.push(...tutti_validi.slice(0, quanti));

  // Ordine finale: prima chi ha dati reali su entrambi gli assi (non stimati),
  // poi per punteggio composito (media di ambientale e salute normalizzati
  // 0-1, così un prodotto forte solo su un asse non scavalca chi è solido
  // su entrambi). Chi non ha alcun voto va in coda.
  const punteggioComposito = (p) => {
    const amb = p.punteggio_ambientale != null ? p.punteggio_ambientale / 100 : null;
    const sal = p.voto_salute != null ? p.voto_salute / 10 : null;
    const componenti = [amb, sal].filter(v => v != null);
    return componenti.length ? componenti.reduce((s, v) => s + v, 0) / componenti.length : -1;
  };
  const datiReali = (p) => (p.voto_stimato === false && p.voto_salute_stimato === false) ? 1 : 0;
  // Il punteggio viene prima: "best first" deve voler dire davvero il voto piu'
  // alto. I dati stimati valgono un po' meno (sconto del 5%) e restano solo il
  // criterio di spareggio, altrimenti un prodotto mediocre con dati completi
  // scavalcava uno chiaramente migliore stimato.
  const punteggioOrdinamento = (p) => {
    const base = punteggioComposito(p);
    if (base < 0) return base;
    return datiReali(p) ? base : base * 0.95;
  };

  scelti.sort((a, b) => {
    const d = punteggioOrdinamento(b) - punteggioOrdinamento(a);
    if (Math.abs(d) > 0.0001) return d;
    return datiReali(b) - datiReali(a);
  });

  return {
    food_id: foodId,
    ingrediente: alimento.name_it || alimento.name_en,
    prodotti: scelti,
  };
}

// Per ogni voce della lista, le due marche migliori. Il lavoro lo fa il database.
async function sceltePer(supabase, userId, paese = 'italy') {
  const CON_MARCA = ['formaggio','latte','yogurt','burro','uova','maiale','pollame',
    'manzo','agnello','pesce_selvatico','pesce_allevato','gamberi','legumi',
    'pane_pasta','riso','cereali','olio','cioccolato','caffe','frutta_secca','tofu'];

  const PREPARATO = /\b(al|alla|allo|ai|agli|alle|con|in)\s|passata|frullat|pure\b|purè|omogeneizzat|gratinat|ripien|farcit|impanat|panat|sugo di|salsa di|zuppa|minestr|insalata di|polpett|burger|crocchett|bastoncin|snack|merendin|budino|dessert|fiori di|croccant|dorat|cordon|nugget|straccetti|spiedin|involtin|rustic|sfizi|delizi|mousse|pat[eè]\b|terrina|vellutat|crema di|risotto|pronto|preparato|condit|marinat|aromatizzat|affumicat.*erb|piatto|pancake|waffle|biscott|pasta\b|maccheron|penne|fusill|spaghett|gnocch|farina di|farina per|gusto|aromatizz/i;

  const lista = await listaSpesa(supabase, userId);
  const voci = lista.reparti.flatMap(r => r.voci);
  if (!voci.length) return { voci: [] };

  const { data: alimenti } = await supabase
    .from('foods')
    .select('id, name_it, name_en, sinonimi, categoria_impatto')
    .in('id', voci.map(v => v.food_id));

  // Chiamate separate, ma a gruppi di 6: tutte insieme finiscono in coda.
  const richieste = [];
  for (const v of voci) {
    const a = (alimenti || []).find(x => x.id === v.food_id);
    if (!a?.categoria_impatto || !CON_MARCA.includes(a.categoria_impatto)) continue;

    const termini = [a.name_it, ...(a.sinonimi || [])]
      .filter(Boolean)
      .map(t => t.toLowerCase().trim().replace(/[^a-zà-ù ]/g, ''))
      .filter(t => t.length >= 4)
      .slice(0, 6);
    if (!termini.length) continue;

    richieste.push({
      food_id: v.food_id,
      ingrediente: a.name_it || a.name_en,
      categoria: a.categoria_impatto,
      termini,
    });
  }

  const risultati = [];
  const GRUPPO = 6;

  for (let i = 0; i < richieste.length; i += GRUPPO) {
    const gruppo = richieste.slice(i, i + GRUPPO);
    const esiti = await Promise.all(gruppo.map(async (r) => {
      const { data } = await supabase.rpc('marche_migliori', {
        p_paese: paese,
        p_categoria: r.categoria,
        p_termini: r.termini,
        p_quante: 2,
      });
      return { r, data: data || [] };
    }));

    for (const { r, data } of esiti) {
      const due = [];
      for (const p of data) {
        const nl = p.nome.toLowerCase();
        const iniziaCon = r.termini.some(t => nl.startsWith(t));
        if (!iniziaCon && PREPARATO.test(nl)) continue;

        const mods = (p.voto_json?.dettaglio || []).flatMap(d => d.modificatori);
        due.push({
          barcode: p.barcode,
          marca: p.marca,
          nome: p.nome,
          impatto: p.voto_ambientale,
          perche: (p.voto_json?.marca_bonus ? [p.voto_json.marca_bonus] : [])
            .concat(mods.filter(m => m.punti > 0))
            .map(m => ({ testo: m.descrizione, fonte: m.fonte })),
          contro: mods.filter(m => m.punti < 0)
            .map(m => ({ testo: m.descrizione, fonte: m.fonte })),
        });
        if (due.length === 2) break;
      }
      if (due.length) {
        risultati.push({ food_id: r.food_id, ingrediente: r.ingrediente, marche: due });
      }
    }
  }

  return { voci: risultati };
}

// La classifica delle insegne per il paese dell'utente.
async function classificaInsegne(supabase, paese = 'italy') {
  const { data: voti } = await supabase
    .from('voti_marche')
    .select('*')
    .eq('paese', paese)
    .gt('criteri_valutati', 0)
    .order('complessivo', { ascending: false, nullsFirst: false });

  if (!voti?.length) return { valutate: [], insufficienti: [] };

  // il dettaglio dei criteri per tutte insieme
  const { data: dettagli } = await supabase
    .from('punteggi_marca')
    .select('marca_id, criterio, punti, motivazione, fonte, anno_dato, criteri_voto(nome, asse)')
    .in('marca_id', voti.map(v => v.id));

  // La fascia di prezzo vive su marche (mai su voti_marche, che e' la vista
  // del voto): un'informazione passeggera, letta qui e basta - non entra in
  // nessuna somma/ordinamento del voto qui sotto.
  const { data: fasce } = await supabase
    .from('marche')
    .select('id, fascia_prezzo, fascia_indice, fascia_metodo, fascia_nota, fascia_fonte, fascia_anno')
    .in('id', voti.map(v => v.id));
  const fasciaDi = {};
  for (const f of fasce || []) fasciaDi[f.id] = f;

    // I criteri hanno pesi diversi: quelli sul cibo contano di più
  const { data: criteri } = await supabase
    .from('criteri_voto').select('codice, peso');
  const pesoDi = {};
  for (const c of criteri || []) pesoDi[c.codice] = Number(c.peso);

  const perMarca = {};
  for (const d of dettagli || []) {
    (perMarca[d.marca_id] ||= []).push({
      codice: d.criterio,
      criterio: d.criteri_voto?.nome || d.criterio,
      asse: d.criteri_voto?.asse,
      punti: Number(d.punti),
      pesato: Number(d.punti) / 2 * (pesoDi[d.criterio] || 2),
      motivazione: d.motivazione,
      fonte: d.fonte,
      anno: d.anno_dato,
    });
  }

  // Le due cose che pesano di più in positivo, più il difetto principale
  const treMotivi = (lista) => {
    if (!lista?.length) return [];
    const ordinati = [...lista].sort((a, b) => b.pesato - a.pesato);
    const forti = ordinati.filter(c => c.punti >= 1).slice(0, 2);
    const debole = [...lista]
      .sort((a, b) => a.punti - b.punti || b.pesato - a.pesato)
      .find(c => c.punti < 2 && !forti.includes(c));

    return [
      ...forti.map(c => ({ segno: '+', testo: c.motivazione, fonte: c.fonte, anno: c.anno })),
      ...(debole ? [{ segno: '–', testo: debole.motivazione, fonte: debole.fonte, anno: debole.anno }] : []),
    ];
  };

  const componi = (v, i) => {
    const f = fasciaDi[v.id];
    const fasciaPrezzo = f?.fascia_prezzo ?? null;

    return {
      posizione: i + 1,
      nome: v.nome,
      voto: v.complessivo != null ? Number(v.complessivo) : null,
      lettera: v.lettera,
      assi: v.valutabile ? {
        ambiente: Number(v.ambiente),
        umano: Number(v.umano),
        trasparenza: Number(v.trasparenza),
      } : null,
      copertura: {
        valutati: Number(v.criteri_valutati),
        totali: Number(v.criteri_possibili),
      },
      motivi: treMotivi(perMarca[v.id]),
      criteri: (perMarca[v.id] || []).sort((a, b) => b.pesato - a.pesato),
      // Fascia di prezzo (1-3, € a €€€): mai un fattore del voto qui sopra,
      // solo un'informazione in piu'. fascia_dettaglio c'e' solo quando la
      // fascia e' nota - niente indice/metodo/nota/fonte/anno a vuoto.
      fascia_prezzo: fasciaPrezzo,
      ...(fasciaPrezzo != null ? {
        fascia_dettaglio: {
          indice: Number(f.fascia_indice),
          metodo: f.fascia_metodo,
          nota: f.fascia_nota,
          fonte: f.fascia_fonte,
          anno: f.fascia_anno,
        },
      } : {}),
    };
  };

  return {
    valutate: voti.filter(v => v.valutabile).map(componi),
    insufficienti: voti
      .filter(v => !v.valutabile)
      .sort((a, b) => b.criteri_valutati - a.criteri_valutati)
      .map(componi),
  };
}

module.exports = { listaSpesa, repartoDi, ingredientiPiatto, formattaIngredienti, dispensa, cambiaDispensa, nascondiPerSettimana, marchePer, sceltePer, classificaInsegne };
