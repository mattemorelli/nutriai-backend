// Il campo "Other" dei vincoli alimentari: trasforma un testo libero
// ("noccioline", "frutti di bosco", "piccante") in alimenti e categorie che
// esistono davvero nel catalogo, cosi' il generatore e lo Swap li escludono.
//
// Tre passi, in quest'ordine:
//   1. catalogo - nomi e sinonimi dei 580 alimenti, categorie e loro alias,
//      singolare/plurale (it/en) e un solo errore di battitura;
//   2. AI      - solo se il passo 1 non trova niente: un modello Claude
//      riceve l'elenco del catalogo e puo' scegliere SOLO id che ci sono
//      (il backend ricontrolla ogni id: uno inventato si scarta);
//   3. altrimenti "non_riconosciuto": l'app lo dice e non salva niente.
// Ogni testo e il suo esito finiscono in vincoli_interpretazioni.
const Anthropic = require('@anthropic-ai/sdk').default;
const { betaJSONSchemaOutputFormat } = require('@anthropic-ai/sdk/helpers/beta/json-schema');
const { normalizza, CONTENUTE_IN } = require('./genera');

const MODELLO = 'claude-opus-5-5';
const DURATA_CACHE_MS = 10 * 60 * 1000;
// Le richieste all'AI costano: al massimo tante per persona in un'ora. Oltre,
// il testo risulta "non riconosciuto" (si puo' sempre scegliere dalla lista).
const MAX_AI_PER_ORA = 30;

let cache = null;

async function paginaTutto(query) {
  const tutte = [];
  for (let da = 0; ; da += 1000) {
    const { data, error } = await query(da, da + 999);
    if (error) throw new Error('lettura catalogo: ' + error.message);
    tutte.push(...(data || []));
    if (!data || data.length < 1000) return tutte;
  }
}

// Il testo come lo confrontiamo: minuscole, senza accenti e punteggiatura.
function pulisci(s) {
  return normalizza(s).replace(/['’`"().,;:!?/\\-]+/g, ' ').replace(/\s+/g, ' ').trim();
}

async function caricaCatalogo(supabase) {
  if (cache && Date.now() - cache.letto < DURATA_CACHE_MS) return cache;
  const [foods, categorie, alias, legami] = await Promise.all([
    paginaTutto((da, a) => supabase.from('foods').select('id, name, name_it, sinonimi').order('id').range(da, a)),
    paginaTutto((da, a) => supabase.from('categorie').select('codice, nome_it, nome_en, tipo, sinonimi').order('codice').range(da, a)),
    paginaTutto((da, a) => supabase.from('alias_categoria').select('alias, codice').order('alias').range(da, a)),
    paginaTutto((da, a) => supabase.from('categorie_alimenti').select('categoria, food_id').order('categoria').order('food_id').range(da, a)),
  ]);
  const conAlimenti = new Set(legami.map((r) => r.categoria));
  const cat = categorie.filter((c) => conAlimenti.has(c.codice));
  const catPerCodice = new Map(cat.map((c) => [c.codice, c]));
  const foodPerId = new Map(foods.map((f) => [f.id, f]));

  // nome pulito -> categoria; nome pulito -> insieme di food_id
  // Due livelli per le categorie: il nome della categoria stessa vince su un alimento con lo stesso nome ("arachidi" e' tutta
  // la categoria); gli alias di alias_categoria invece contano DOPO gli
  // alimenti ("cozze" sono le cozze, non tutti i molluschi).
  const creaAggiungi = (mappa) => (nome, codice) => {
    const k = pulisci(nome);
    if (k && catPerCodice.has(codice) && !mappa.has(k)) mappa.set(k, codice);
  };
  const nomiCategoria = new Map();
  const aliasCategoria = new Map();
  const aggiungiCat = creaAggiungi(nomiCategoria);
  for (const c of cat) {
    aggiungiCat(c.codice, c.codice);
    aggiungiCat(c.nome_it, c.codice);
    aggiungiCat(c.nome_en, c.codice);
  }
  // I sinonimi delle categorie valgono come alias: "nocciole" e' fra i
  // sinonimi di frutta_guscio, ma chi scrive "nocciole" intende le nocciole.
  const aggiungiAlias = creaAggiungi(aliasCategoria);
  for (const c of cat) for (const s of c.sinonimi || []) aggiungiAlias(s, c.codice);
  for (const a of alias) aggiungiAlias(a.alias, a.codice);
  const legamiPerCategoria = new Map();
  const categoriePerFood = new Map();
  for (const r of legami) {
    if (!legamiPerCategoria.has(r.categoria)) legamiPerCategoria.set(r.categoria, []);
    legamiPerCategoria.get(r.categoria).push(r.food_id);
    if (!categoriePerFood.has(r.food_id)) categoriePerFood.set(r.food_id, new Set());
    categoriePerFood.get(r.food_id).add(r.categoria);
  }

  const nomiAlimento = new Map();
  const aggiungiFood = (nome, id) => {
    const k = pulisci(nome);
    if (!k) return;
    if (!nomiAlimento.has(k)) nomiAlimento.set(k, new Set());
    nomiAlimento.get(k).add(id);
  };
  for (const f of foods) {
    aggiungiFood(f.name_it, f.id);
    aggiungiFood(f.name, f.id);
    for (const s of f.sinonimi || []) aggiungiFood(s, f.id);
  }

  cache = { letto: Date.now(), foods, cat, catPerCodice, foodPerId, nomiCategoria, aliasCategoria, nomiAlimento, legamiPerCategoria, categoriePerFood, testoPerAi: null };
  return cache;
}

// Singolare/plurale in italiano e inglese, parola per parola (solo l'ultima
// lettera o due): "cozza" <-> "cozze", "fungo" -> "funghi", "berries".
function varianti(parola) {
  const v = new Set([parola]);
  const p = parola;
  if (p.length < 3) return [...v];
  const radice = p.slice(0, -1);
  const fine = p.slice(-1);
  const cambi = { a: ['e', 'i'], e: ['a', 'i'], o: ['i'], i: ['o', 'e', 'a'] };
  for (const f of cambi[fine] || []) v.add(radice + f);
  if (/(c|g)a$/.test(p)) v.add(p.slice(0, -1) + 'he');
  if (/(c|g)o$/.test(p)) v.add(p.slice(0, -1) + 'hi');
  if (/(c|g)he$/.test(p)) v.add(p.slice(0, -2) + 'a');
  if (/(c|g)hi$/.test(p)) v.add(p.slice(0, -2) + 'o');
  if (/cia$|gia$/.test(p)) v.add(p.slice(0, -2) + 'e');
  // inglese
  if (p.endsWith('ies')) v.add(p.slice(0, -3) + 'y');
  else if (p.endsWith('es')) { v.add(p.slice(0, -2)); v.add(p.slice(0, -1)); }
  else if (p.endsWith('s')) v.add(p.slice(0, -1));
  else { v.add(p + 's'); if (p.endsWith('y')) v.add(p.slice(0, -1) + 'ies'); }
  return [...v];
}

function variantiFrase(testo) {
  const parole = testo.split(' ');
  // Si cambia una parola alla volta (o tutte insieme): "frutto di bosco"
  // <-> "frutti di bosco", "cozza" <-> "cozze".
  const risultato = new Set([testo]);
  parole.forEach((w, i) => {
    for (const alt of varianti(w)) risultato.add([...parole.slice(0, i), alt, ...parole.slice(i + 1)].join(' '));
  });
  const tutte = parole.map((w) => varianti(w));
  for (let k = 1; k < 4; k += 1) risultato.add(tutte.map((alts) => alts[Math.min(k, alts.length - 1)]).join(' '));
  return [...risultato];
}

function distanza(a, b) {
  if (Math.abs(a.length - b.length) > 1) return 2;
  const riga = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i += 1) {
    let diag = riga[0];
    riga[0] = i;
    for (let j = 1; j <= b.length; j += 1) {
      const sopra = riga[j];
      riga[j] = Math.min(riga[j] + 1, riga[j - 1] + 1, diag + (a[i - 1] === b[j - 1] ? 0 : 1));
      diag = sopra;
    }
  }
  return riga[b.length];
}

// Un nome trovato porta con se' i suoi "fratelli": "funghi" prende anche
// "Funghi champignon" e "Funghi porcini" (il nome comincia con quelle parole),
// "vino" prende "Vino bianco" e "Vino rosso" - ma non "Aceto di vino", e
// nemmeno "Latte di mandorla" per "latte": "X di Y" e' un'altra cosa.
// E un fratello deve essere della stessa natura: se "yogurt" e' lo yogurt di
// latte (categorie latticini, proteine del latte...), "yogurt soia" - che sta
// solo nella soia - non e' suo fratello.
function categorieDi(id, catalogo) {
  return catalogo.categoriePerFood.get(id) || new Set();
}

function conFratelli(chiave, ids, catalogo) {
  const tutti = new Set(ids);
  let comuni = null;
  for (const id of ids) {
    const c = categorieDi(id, catalogo);
    comuni = comuni === null ? new Set(c) : new Set([...comuni].filter((x) => c.has(x)));
  }
  for (const [nome, altri] of catalogo.nomiAlimento) {
    if (!nome.startsWith(chiave + ' ')) continue;
    const resto = nome.slice(chiave.length + 1);
    if (/^(di|d|del|della|dei|delle|al|alla|allo|ai|alle|con|in|e|ed)\b/.test(resto)) continue;
    for (const id of altri) {
      if (comuni && comuni.size && ![...categorieDi(id, catalogo)].some((x) => comuni.has(x))) continue;
      tutti.add(id);
    }
  }
  return tutti;
}

// Alimenti "della stessa natura": tutti senza categorie, oppure con almeno
// una categoria in comune. "formaggio" -> 20 formaggi, tutti latticini: si'.
// "latte" -> latte vaccino, latte di soia, latte d'avena: no, sono mischiati.
function coerenti(ids, catalogo) {
  const insiemi = [...ids].map((id) => categorieDi(id, catalogo));
  if (insiemi.every((c) => c.size === 0)) return true;
  const [primo, ...altri] = insiemi;
  return [...primo].some((x) => altri.every((c) => c.has(x)));
}

// I livelli, in ordine:
//   categoria - il nome di una categoria ("sesamo");
//   alimento  - il nome esatto di un alimento o un suo sinonimo ("kiwi");
//   inizio    - i nomi che cominciano cosi' ("funghi" -> "Funghi porcini"),
//               ma solo se sono tutti della stessa natura;
//   alias     - un alias di categoria ("latte" -> latte animale e derivati);
//   misto     - di nuovo i nomi che cominciano cosi', anche mischiati.
// Cosi' "latte" non diventa anche "latte soia" e "latte avena", e
// "formaggio" resta i formaggi invece di tutti i latticini.
const LIVELLI = ['categoria', 'alimento', 'inizio', 'alias', 'misto'];

function cercaEsatto(chiave, catalogo, livello) {
  if (livello === 'categoria' || livello === 'alias') {
    const codice = (livello === 'categoria' ? catalogo.nomiCategoria : catalogo.aliasCategoria).get(chiave);
    return codice ? { categorie: [codice], foodIds: [] } : null;
  }
  if (livello === 'inizio' || livello === 'misto') {
    if (chiave.length < 3) return null;
    const fratelli = conFratelli(chiave, [], catalogo);
    if (!fratelli.size) return null;
    if (livello === 'inizio' && !coerenti(fratelli, catalogo)) return null;
    return { categorie: [], foodIds: [...fratelli] };
  }
  const ids = catalogo.nomiAlimento.get(chiave);
  if (!ids) return null;
  // Un alimento che si chiama come una categoria porta alla categoria:
  // "noccioline" e' un sinonimo dell'alimento "Arachidi", ma chi lo scrive
  // vuole fuori anche il burro e l'olio di arachidi.
  const categorie = new Set();
  for (const id of ids) {
    const f = catalogo.foodPerId.get(id);
    for (const nome of [f.name_it, f.name]) {
      const codice = catalogo.nomiCategoria.get(pulisci(nome));
      if (codice) categorie.add(codice);
    }
  }
  return { categorie: [...categorie], foodIds: [...conFratelli(chiave, ids, catalogo)] };
}

function cercaOvunque(chiave, catalogo) {
  for (const livello of LIVELLI) {
    const r = cercaEsatto(chiave, catalogo, livello);
    if (r) return r;
  }
  return null;
}

// Parole col significato deciso a mano (richiesta 2026-11-27). Valgono
// prima di ogni altra ricerca.
//   "latte" / "milk": il latte animale e i suoi derivati, mai i latti
//     vegetali (la categoria proteine_latte non ne contiene).
//   "frutti di bosco": il mix e le singole bacche. Prima stava come
//     sinonimo sugli alimenti, ma la Spesa legge i sinonimi e per le fragole
//     proponeva una composta di frutti di bosco: ora sta solo qui.
const FRUTTI_DI_BOSCO = { alimenti: ['frutti_bosco_it', 'fragole_it', '167762', 'lamponi_it', '167755', 'mirtilli_it', 'more_it', '171723'] };
const SIGNIFICATI_FISSI = {
  latte: { categorie: ['proteine_latte'] },
  milk: { categorie: ['proteine_latte'] },
  'frutti di bosco': FRUTTI_DI_BOSCO,
  'frutto di bosco': FRUTTI_DI_BOSCO,
  berries: FRUTTI_DI_BOSCO,
  'mixed berries': FRUTTI_DI_BOSCO,
};

function cercaNelCatalogo(testo, catalogo) {
  const base = pulisci(testo);
  if (!base) return null;
  const fisso = SIGNIFICATI_FISSI[base];
  if (fisso) {
    // Solo cio' che esiste ancora nel catalogo.
    const categorie = (fisso.categorie || []).filter((c) => catalogo.catPerCodice.has(c));
    const foodIds = (fisso.alimenti || []).filter((id) => catalogo.foodPerId.has(id));
    if (categorie.length || foodIds.length) return { categorie, foodIds };
  }
  const tutte = variantiFrase(base);
  for (const livello of LIVELLI) {
    if (livello === 'alimento') {
      // Qui si uniscono tutte le varianti: "cipolla" trova "Cipolle" (il
      // plurale) e anche "Cipolla rossa" (comincia con "cipolla").
      // Il nome esatto viene dalla prima variante che lo trova (prima il
      // testo com'e'): "olive" resta le olive, non "oliva" dell'olio di
      // oliva. I fratelli invece si cercano con tutte le varianti.
      let r = null;
      for (const chiave of tutte) { r = cercaEsatto(chiave, catalogo, livello); if (r) break; }
      if (!r) continue;
      const foodIds = new Set(r.foodIds);
      for (const chiave of tutte) for (const id of conFratelli(chiave, r.foodIds, catalogo)) foodIds.add(id);
      return { categorie: r.categorie, foodIds: [...foodIds] };
    }
    for (const chiave of tutte) {
      const r = cercaEsatto(chiave, catalogo, livello);
      if (r) return r;
    }
  }
  // Un solo errore di battitura, solo su parole lunghe (da 5 lettere) e solo
  // se il nome piu' vicino e' uno solo: "nocciole" e "noccioline" (arachidi)
  // restano due cose diverse perche' distano 2.
  if (base.length >= 5) {
    const vicini = new Set();
    for (const nome of [...catalogo.nomiCategoria.keys(), ...catalogo.nomiAlimento.keys(), ...catalogo.aliasCategoria.keys()]) {
      if (nome.length >= 5 && nome[0] === base[0] && distanza(base, nome) === 1) vicini.add(nome);
    }
    if (vicini.size === 1) return cercaOvunque([...vicini][0], catalogo);
  }
  return null;
}

// ---------------------------------------------------------------- AI ------

let cliente = null;
function clienteAi() {
  if (!process.env.ANTHROPIC_API_KEY) return null;
  if (!cliente) cliente = new Anthropic({ timeout: 25000, maxRetries: 1 });
  return cliente;
}

function testoCatalogoPerAi(catalogo) {
  if (catalogo.testoPerAi) return catalogo.testoPerAi;
  const righeCat = catalogo.cat
    .map((c) => `${c.codice}\t${c.nome_it || ''} / ${c.nome_en || ''}`)
    .join('\n');
  const righeFood = catalogo.foods
    .map((f) => `${f.id}\t${f.name_it || f.name}${f.name && f.name !== f.name_it ? ' / ' + f.name : ''}`)
    .join('\n');
  catalogo.testoPerAi = `CATEGORIE (codice, nome italiano / inglese):\n${righeCat}\n\nALIMENTI (id, nome italiano / inglese):\n${righeFood}`;
  return catalogo.testoPerAi;
}

const ISTRUZIONI = `Sei il traduttore dei vincoli alimentari dell'app Quadrio, che prepara piani di pasti. Una persona ha scritto, nel campo "altro" della lista di cio' che non vuole o non puo' mangiare, un breve testo (italiano o inglese, a volte con errori). Devi tradurlo negli alimenti e nelle categorie del catalogo qui sotto che quella persona vorrebbe tenere fuori dai suoi pasti.

Regole:
- Puoi scegliere SOLO codici di categoria e id di alimenti presenti nel catalogo, copiati esattamente.
- Se una categoria copre tutto quello che il testo indica, scegli la categoria invece dei singoli alimenti.
- Se il testo indica un gruppo (es. "frutti di bosco", "frutta col nocciolo", "piccante"), elenca tutti gli alimenti del catalogo che ne fanno parte, anche quelli secchi o trasformati.
- Se il testo e' un ingrediente che nel catalogo esiste solo dentro altri alimenti, scegli quelli.
- "Latte" (o "milk") vuol dire latte animale e i suoi derivati: i latti e gli yogurt vegetali (soia, avena, riso, mandorla, cocco) solo se il testo li nomina.
- Se il testo non e' un cibo, e' senza senso, o nel catalogo non c'e' niente di corrispondente, restituisci due elenchi vuoti. Non indovinare.

${'{CATALOGO}'}`;

const SCHEMA = {
  type: 'object',
  properties: {
    categorie: { type: 'array', items: { type: 'string' } },
    alimenti: { type: 'array', items: { type: 'string' } },
  },
  required: ['categorie', 'alimenti'],
  additionalProperties: false,
};

async function chiediAllAi(testo, catalogo) {
  const ai = clienteAi();
  if (!ai) return null;
  const risposta = await ai.beta.messages.parse({
    model: MODELLO,
    max_tokens: 4000,
    betas: ['server-side-fallback-2026-07-01'],
    fallbacks: 'default',
    output_config: { effort: 'low', format: betaJSONSchemaOutputFormat(SCHEMA) },
    // Il catalogo e' lungo e uguale per tutti: sta nel prompt di sistema con
    // la cache, cosi' dalla seconda richiesta costa circa un decimo.
    system: [{
      type: 'text',
      text: ISTRUZIONI.replace('{CATALOGO}', testoCatalogoPerAi(catalogo)),
      cache_control: { type: 'ephemeral' },
    }],
    messages: [{ role: 'user', content: `Testo scritto dalla persona: ${JSON.stringify(testo)}` }],
  });
  if (risposta.stop_reason === 'refusal' || !risposta.parsed_output) return { categorie: [], foodIds: [], modello: risposta.model };
  const out = risposta.parsed_output;
  // Ogni id si ricontrolla: un modello puo' sbagliare, il catalogo no.
  const categorie = [...new Set(out.categorie || [])].filter((c) => catalogo.catPerCodice.has(c));
  const foodIds = [...new Set(out.alimenti || [])].filter((id) => catalogo.foodPerId.has(id));
  return { categorie, foodIds, modello: risposta.model };
}

async function richiesteAiRecenti(supabase, userId) {
  if (!userId) return 0;
  const { count, error } = await supabase
    .from('vincoli_interpretazioni')
    .select('id', { count: 'exact', head: true })
    .eq('user_id', userId).eq('esito', 'ai')
    .gte('created_at', new Date(Date.now() - 3600 * 1000).toISOString());
  if (error) throw new Error('lettura interpretazioni: ' + error.message);
  return count || 0;
}

// --------------------------------------------------------- risultato ------

// Un alimento gia' coperto da una categoria scelta non si ripete.
function semplifica(r, legami) {
  const coperti = new Set();
  for (const c of r.categorie) {
    for (const id of legami.get(c) || []) coperti.add(id);
    for (const dentro of CONTENUTE_IN[c] || []) for (const id of legami.get(dentro) || []) coperti.add(id);
  }
  return { categorie: r.categorie, foodIds: r.foodIds.filter((id) => !coperti.has(id)) };
}

function descrivi(r, catalogo) {
  const categorie = r.categorie.map((c) => {
    const x = catalogo.catPerCodice.get(c);
    return { codice: c, nome_it: x.nome_it || c, nome_en: x.nome_en || x.nome_it || c };
  });
  const alimenti = r.foodIds.map((id) => {
    const f = catalogo.foodPerId.get(id);
    return { id, nome_it: f.name_it || f.name, nome_en: f.name || f.name_it };
  }).sort((a, b) => a.nome_it.localeCompare(b.nome_it, 'it'));
  return { categorie, alimenti };
}

async function interpretaVincolo(supabase, userId, testoGrezzo, { usaAi = true } = {}) {
  const testo = String(testoGrezzo || '').trim().slice(0, 80);
  if (!testo) throw Object.assign(new Error('Write what to avoid.'), { status: 400, code: 'testo_mancante' });
  const catalogo = await caricaCatalogo(supabase);

  let esito = 'non_riconosciuto';
  let modello = null;
  let trovato = cercaNelCatalogo(testo, catalogo);
  if (trovato) esito = 'catalogo';
  else if (usaAi && clienteAi() && (await richiesteAiRecenti(supabase, userId)) < MAX_AI_PER_ORA) {
    try {
      const ai = await chiediAllAi(testo, catalogo);
      modello = ai?.modello || MODELLO;
      if (ai && (ai.categorie.length || ai.foodIds.length)) { trovato = ai; esito = 'ai'; }
    } catch (e) {
      // L'AI non risponde (rete, limite, chiave): il testo risulta non
      // riconosciuto invece di bloccare l'onboarding.
      console.log('interpreta-vincolo: AI non disponibile -', e.status || '', e.message);
    }
  }
  const pulito = trovato ? semplifica(trovato, catalogo.legamiPerCategoria) : { categorie: [], foodIds: [] };
  if (esito === 'ai' && !pulito.categorie.length && !pulito.foodIds.length) esito = 'non_riconosciuto';

  const { error } = await supabase.from('vincoli_interpretazioni').insert({
    user_id: userId || null, testo, esito,
    food_ids: pulito.foodIds, categorie: pulito.categorie,
    modello: esito === 'ai' || modello ? modello : null,
  });
  if (error) console.log('interpreta-vincolo: registro non scritto -', error.message);

  return { testo, esito, ...descrivi(pulito, catalogo) };
}

module.exports = { interpretaVincolo, cercaNelCatalogo, caricaCatalogo, pulisci };
