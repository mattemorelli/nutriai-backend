const {caricaContestoGenerazione}=require('./salvataggio-generazione');
const {salvaVincoli}=require('./salvataggio-vincoli');
const {validaScelte}=require('./validazione-scelte');
const {salvaDatiOnboarding}=require('./onboarding');
const {cambiaBlocco}=require('./blocca-piano');
const {preferenzaFacoltativa,erroreVincoliNonVerificabili,verificaVincoli,leggiVincoliDichiarati}=require('./vincoli-verificabili');
const { riepilogoIngredienti } = require('./ingredienti-piano');
console.log('[server] avviato', new Date().toISOString());
const { preparaTarget, salvaTarget, salvaAggiornamentoFabbisogno } = require('./fabbisogno');
const { allenamenti, massaGrassa } = require('./validazione-fabbisogno');
const { risolviSubject, caricaCatalogoPerRisoluzione } = require('./genera');
const { interpretaVincolo, caricaCatalogo: caricaCatalogoInterpretazione } = require('./interpreta-vincolo');
const {generaESalvaSeparato:generaESalva}=require('./generazione-coda');
const { calibra } = require('./calibra');
const { riepilogoNutrizionale } = require('./modifiche-piano');
const { trovaProposte, applicaSostituzione, spostaGiorno, saltaPasto } = require('./sostituisci');
const { listaSpesa, ingredientiPiatto, dispensa, cambiaDispensa, nascondiPerSettimana, marchePer, sceltePer, classificaInsegne } = require('./spesa');
const { votoBarcode } = require('./voto');
const { ritratto, carbonioSettimanale, mappaPaesi } = require('./tu');
const { annoNascitaValido, altezzaValida, pesoValido, calcolaBMI, obiettivoAdattoAlBMI } = require('./validazione-profilo');
require('dotenv').config({ quiet: true });
const express = require('express');
const cors = require('cors');
const { createClient } = require('@supabase/supabase-js');
const crypto = require('crypto');
const { creaRichiedeAuth, verificaProprieta } = require('./auth-middleware');
const pontePython = require('./generatore-app');
const { vistaPianoPython, PREFISSO_PIANO_LOCALE } = require('./lettura-piano-python');
const rottePianoLocale = require('./rotte-piano-locale');

// Il backend deve usare la service_role: con RLS attivo la chiave anon
// non puo' leggere le tabelle personali (users, plans, ...).
const CHIAVE = process.env.SUPABASE_SERVICE_KEY || process.env.SUPABASE_KEY;
const supabase = pontePython.acceso()
  ? createClient(process.env.SUPABASE_URL, CHIAVE, { global: { fetch: pontePython.fetchSolaLettura() } })
  : createClient(process.env.SUPABASE_URL, CHIAVE);
const generatoreLocale = pontePython.creaGeneratoreApp({ client: supabase });
// Confronto in ombra con Python (blocco 5): spento salvo QUADRIO_GENERATORE_OMBRA=1; non salva nulla.
const ombra = require('./ombra-python').creaOmbraDaAmbiente({
  client: supabase, ...(generatoreLocale ? { env: {} } : {}),
});

// La risposta di una generazione non deve mostrare al piano gratis i giorni bloccati.
async function soloVisibile(utente, esito) {
  const piano = esito.piano ?? esito;
  if (esito.esito !== 'piano' || !piano.giorni?.length || await isPro(utente)) return esito;
  const oggi = new Date().getDay() || 7;
  const giorni = piano.giorni.filter(g => g.giorno === oggi);
  return esito.piano ? { ...esito, piano: { ...piano, giorni } } : { ...esito, giorni };
}

function rispondiPython(res, esito) {
  return res.status(pontePython.statoRisposta(esito)).json(esito);
}

// Serve solo per sapere SE esiste almeno un piano, non quanti sono: un
// limit(1) via PostgREST non soffre del troncamento a 1000 righe della
// regola 11 (quella riguarda i conteggi su insiemi grandi) e passa dallo
// stesso canale PostgREST di isPro() piu' sotto, provatamente raggiungibile
// - a differenza della connessione Postgres diretta che questa funzione
// usava prima (pgPool su porta 5432), andata in ETIMEDOUT il 2026-10-01:
// /genera-piano rispondeva 500 con un corpo vuoto invece del 403 serve_pro
// atteso, e un utente free vedeva "Could not build the week" invece
// dell'avviso.
async function haPianoEsistente(userId) {
  const { data, error } = await supabase
    .from('plans').select('id').eq('user_id', userId).limit(1).maybeSingle();
  if (error) throw new Error('lettura plans: ' + error.message);
  return Boolean(data);
}

// "AAAA-MM-GG" di oggi in ora LOCALE, mai da toISOString() (che converte in
// UTC): un peso registrato tra mezzanotte e l'alba italiana finirebbe
// datato al giorno prima - stesso bug, stessa correzione di lunediCorrente
// in genera.js. Usata per measured_on, sia il primo peso dell'onboarding
// sia ogni upsert di POST /peso.
function oggiLocale() {
  const d = new Date();
  const anno = d.getFullYear();
  const mese = String(d.getMonth() + 1).padStart(2, '0');
  const giorno = String(d.getDate()).padStart(2, '0');
  return `${anno}-${mese}-${giorno}`;
}

// Avviso all'avvio se stiamo girando con la chiave sbagliata. Le chiavi
// Supabase sono passate dal vecchio formato JWT (eyJ..., a tre parti) al
// nuovo sb_secret_/sb_publishable_ (ruotate il 2026-09-25) - qui si
// riconosce solo il FORMATO, mai il contenuto: la chiave non va mai
// stampata, nemmeno parziale.
if (CHIAVE.startsWith('sb_secret_')) {
  // chiave segreta nel formato nuovo: va bene, nessun avviso
} else if (CHIAVE.startsWith('sb_publishable_')) {
  console.warn('\n[ATTENZIONE] Il backend sta usando una chiave pubblica (sb_publishable_...).');
  console.warn('Non potra\' leggere le tabelle protette da RLS: serve la chiave segreta (sb_secret_...).\n');
} else if (CHIAVE.startsWith('eyJ')) {
  console.warn('\n[ATTENZIONE] Il backend sta usando una chiave nel vecchio formato JWT.');
  console.warn('Quel formato e\' dismesso: va sostituita con la nuova chiave segreta (sb_secret_...).\n');
} else {
  console.warn('\n[ATTENZIONE] Formato della chiave Supabase non riconosciuto.\n');
}

const app = express();

// In produzione accetta solo il frontend pubblicato; in locale accetta tutto.
const ORIGINI = (process.env.FRONTEND_URL || '')
  .split(',')
  .map(s => s.trim().replace(/\/$/, ''))
  .filter(Boolean);

app.use(cors({
  origin(origine, callback) {
    if (!origine) return callback(null, true);              // curl, server-to-server
    if (ORIGINI.length === 0) return callback(null, true);  // sviluppo locale
    if (ORIGINI.includes(origine.replace(/\/$/, ''))) return callback(null, true);
    callback(new Error('Origine non consentita'));
  },
}));

if (generatoreLocale) {
  const postLocali = new Set(['/genera-piano', '/onboarding', '/calibra', '/sostituisci', '/sostituisci/applica', '/blocca', '/salta', '/sposta', '/esito']);
  app.use((req, res, next) => {
    if (['GET', 'HEAD', 'OPTIONS'].includes(req.method) || (req.method === 'POST' && postLocali.has(req.path))) {
      return next();
    }
    return res.status(405).json({ errore: 'modalita_locale_sola_lettura' });
  });
  app.use(express.json({ limit: '4mb' }));
} else {
  app.use(express.json());
}

const PORT = process.env.PORT || 3000;

// Guardiano: verifica il token e mette l'utente in req.utente
const richiedeAuth = creaRichiedeAuth(supabase);

const LIMITI = {
  satMaxGiorno: 29,
  saleMaxGiorno: 5,
  fibraMinGiorno: 25,
};

// Il "perche'" di un vincolo, non il "quanto rigido" (quello e' severity,
// un asse diverso): allergia/intolleranza sono dati sanitari e richiedono
// il consenso esplicito prima di essere salvati; non_gradito/preferenza sono
// gusto, passano sempre. kind e' NOT NULL solo per le scritture nuove (vedi
// POST /vincoli e /onboarding); una riga vecchia con kind NULL viene trattata
// come sanitaria per prudenza - se non sappiamo perche' e' esclusa, meglio
// presumere il caso piu' delicato.
const KIND_VALIDI = ['allergia', 'intolleranza', 'non_gradito', 'preferenza'];
const eSanitario = (kind) => kind == null || kind === 'allergia' || kind === 'intolleranza';
const TIPO_CONSENSO = 'dati_sanitari';

// Risolve subito i vincoli dichiarati (bollini con un codice preciso, o
// testo libero di "+altro") a food_id/categoria, con la stessa logica del
// migra-vincoli.js lanciato a mano - cosi' il piano generato in fondo a
// /onboarding vede gia' tutto, senza aspettare un passaggio manuale. Una
// dichiarazione che matcha piu' alimenti (es. "funghi") diventa piu' righe,
// una per alimento, come fa gia' migra-vincoli.js.
// { categorie: ['sesamo'], food_ids: ['kiwi_it'] } -> righe di vincolo.
// Ogni codice e ogni id devono esistere davvero: niente si salva "a fiducia"
// da cio' che manda l'app.
function righeDaRiferimenti(rif, catalogo, nomi) {
  const categorie = Array.isArray(rif?.categorie) ? [...new Set(rif.categorie)] : [];
  const foodIds = Array.isArray(rif?.food_ids) ? [...new Set(rif.food_ids)] : [];
  const nonValido = () => Object.assign(new Error('Check your food exclusions and try again.'), { status: 400, code: 'vincoli_non_validi' });
  if (!categorie.length && !foodIds.length) throw nonValido();
  if (categorie.length + foodIds.length > 80) throw nonValido();
  const righe = [];
  for (const codice of categorie) {
    if (typeof codice !== 'string' || !(catalogo.foodIdPerCategoria.get(codice) || []).length) throw nonValido();
    const cat = nomi.catPerCodice.get(codice);
    righe.push({ subject: String(cat?.nome_it || codice).slice(0, 80), food_id: null, categoria: codice });
  }
  for (const id of foodIds) {
    const f = typeof id === 'string' ? nomi.foodPerId.get(id) : null;
    if (!f) throw nonValido();
    righe.push({ subject: String(f.name_it || f.name).slice(0, 80), food_id: id, categoria: null });
  }
  return righe;
}

async function risolviERighe(dichiarati, utenteId, supabase) {
  const catalogo = await caricaCatalogoPerRisoluzione(supabase);
  const oraDichiarato = new Date().toISOString();
  const righe = [];
  for (const c of dichiarati) {
    const base = {
      user_id: utenteId,
      kind: c.kind,
      subject: String(c.subject).trim().slice(0, 80),
      severity: c.severity || 'preferibile',
      declared_at: oraDichiarato,
    };
    // Testo del campo "Other" gia' interpretato (POST /vincoli/interpreta):
    // si salvano gli alimenti e le categorie capiti, uno per riga, col loro
    // nome come subject - non il testo scritto.
    if (c.riferimenti) {
      for (const r of righeDaRiferimenti(c.riferimenti, catalogo, await caricaCatalogoInterpretazione(supabase))) {
        righe.push({ ...base, ...r });
      }
      continue;
    }
    const risolto = risolviSubject(base.subject, catalogo);
    if (risolto.tipo === 'alimenti' && risolto.foodIds.length) {
      for (const foodId of risolto.foodIds) righe.push({ ...base, food_id: foodId, categoria: null });
    } else if (risolto.tipo === 'categoria') {
      righe.push({ ...base, food_id: null, categoria: risolto.codice });
    } else {
      if(!preferenzaFacoltativa(base))throw erroreVincoliNonVerificabili();
      righe.push({ ...base, food_id: null, categoria: null });
    }
  }
  verificaVincoli(righe,new Set(catalogo.foods.map(f=>f.id)),Object.fromEntries([...catalogo.foodIdPerCategoria].map(([k,ids])=>[k,new Set(ids)])));
  return righe;
}

async function ultimoConsenso(userId) {
  const { data, error } = await supabase
    .from('consensi')
    .select('stato, versione_testo, lingua, registrato_at')
    .eq('user_id', userId)
    .eq('tipo', TIPO_CONSENSO)
    .order('registrato_at', { ascending: false }).order('stato', { ascending: false }).order('id', { ascending: false })
    .limit(1)
    .maybeSingle();
  if (error) throw new Error('lettura consensi: ' + error.message);
  return data || null;
}

async function consensoAttivo(userId) {
  const ultimo = await ultimoConsenso(userId);
  return ultimo?.stato === 'accettato';
}

// pasti_casa: {"1":{"pranzo":bool,"cena":bool}, ..., "7":{...}} - esattamente
// i sette giorni, nient'altro. Deriva anche i due campi vecchi (cook_days,
// lunch_away) cosi' un client che non guarda ancora pasti_casa continua a
// vedere un profilo coerente. Ritorna null se la forma non e' valida.
function derivaPastiCasa(valore) {
  if (!valore || typeof valore !== 'object' || Array.isArray(valore)) return null;
  const chiavi = Object.keys(valore);
  if (chiavi.length !== 7 || !['1','2','3','4','5','6','7'].every(g => chiavi.includes(g))) return null;

  const cookDays = [];
  let lunchAway = false;
  for (const g of ['1','2','3','4','5','6','7']) {
    const giorno = valore[g];
    if (!giorno || typeof giorno !== 'object' ||
        typeof giorno.pranzo !== 'boolean' || typeof giorno.cena !== 'boolean') {
      return null;
    }
    if (giorno.cena) cookDays.push(Number(g));
    if (!giorno.pranzo) lunchAway = true;
  }

  return { pasti_casa: valore, cook_days: cookDays, lunch_away: lunchAway };
}

// "Questo utente e' Pro?" - un solo punto che lo decide, letto da ogni rotta
// che deve bloccare i non paganti: niente copie della stessa select sparse
// nel file. Quando arriveranno gli acquisti veri (RevenueCat o altro) cambia
// solo CHI scrive users.is_pro - questa funzione e le rotte sotto restano
// identiche.
async function isPro(userId) {
  const { data, error } = await supabase
    .from('users').select('is_pro').eq('id', userId).maybeSingle();
  if (error) throw new Error('lettura users (is_pro): ' + error.message);
  return Boolean(data?.is_pro);
}

// Stesso schema di 'consenso_mancante': 403, codice stabile in snake_case
// che l'app riconosce, dettaglio che dice COSA ha bloccato (l'app lo usa per
// scegliere quale schermata di upgrade mostrare).
const ERRORE_SERVE_PRO = 'serve_pro';
function rispondiServePro(res, dettaglio) {
  return res.status(403).json({ errore: ERRORE_SERVE_PRO, dettaglio });
}

// Le rotte del piano Python locale vengono prima di quelle di Supabase.
if (generatoreLocale) {
  rottePianoLocale.montaRotteLocali(app, { locale: generatoreLocale, supabase, auth: richiedeAuth, isPro, rispondiServePro });
}

// Vero se, per un non Pro, QUESTO plan_item appartiene a un giorno diverso
// dal giorno_gratis del suo piano - va controllato PRIMA di restituire
// qualunque dato di un piatto preso singolarmente (ingredienti, nome,
// proposte di scambio): /piano/:planId filtra gia' i giorni dell'intera
// settimana, ma le rotte che leggono UN piatto alla volta (per id) non
// avevano lo stesso controllo (indagine sui contenuti bloccati, 2026-10-20
// - un id di un giorno bloccato, se un client lo possedesse ancora - es.
// da quando l'account era Pro - otteneva comunque ingredienti e nomi).
// Non e' questa la funzione che decide "non trovato" o "non suo": se
// l'item non esiste o non e' dell'utente, torna false e lascia che la
// query vera, subito dopo in ogni rotta, lo scopra e risponda lei - stesso
// principio del resto del file, un solo punto che decide ogni cosa.
async function giornoBloccatoPerNonPro(supabase, userId, planItemId, destinazione = null) {
  const { data: item, error: erroreItem } = await supabase
    .from('plan_items').select('day_of_week, plan_id').eq('id', planItemId).maybeSingle();
  if (erroreItem) throw new Error('lettura plan_items: '+erroreItem.message);
  if (!item) return false;
  const { data: piano, error: errorePiano } = await supabase
    .from('plans').select('user_id, giorno_gratis').eq('id', item.plan_id).maybeSingle();
  if (errorePiano) throw new Error('lettura plans: '+errorePiano.message);
  if (!piano || piano.user_id !== userId || piano.giorno_gratis == null) return false;
  if (await isPro(userId)) return false;
  return item.day_of_week !== piano.giorno_gratis || (destinazione != null && destinazione !== piano.giorno_gratis);
}

// PostgREST impone un tetto di righe per risposta (di default 1000)
// indipendente da .limit(): con piu' di 1000 piatti in tabella le righe oltre
// la millesima spariscono in silenzio (visto anche in genera.js e tu.js).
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

const {chiaveRicetta,caricaRicetteSalvate,calcolaIngredienti,valoriIngredientiRiga,improntaQuantita} = require('./ricette-salvate');

async function calcolaPiatto(dishId) {
  const { data: ingredienti, error } = await supabase
    .from('dish_ingredients')
    .select('food_id, grams, foods (id, name, name_it, stato, categoria_impatto, kcal_100g, protein_100g, carb_100g, sugar_100g, fat_100g, sat_fat_100g, fibre_100g, salt_100g)')
    .eq('dish_id', dishId);

  if (error) throw error;

  return calcolaIngredienti(ingredienti);
}

// ---------- CATALOGO PIATTI (pubblico) ----------

app.get('/dishes', async (req, res) => {
  try {
    const piatti = await paginaTutto((da, a) => supabase
      .from('dishes')
      .select('id, name, meal_slot')
      .order('name').order('id')
      .range(da, a));

    const risultato = [];
    for (const piatto of piatti) {
      const vals = await calcolaPiatto(piatto.id);
      risultato.push({
        id: piatto.id,
        nome: piatto.name,
        slot: piatto.meal_slot,
        kcal: Math.round(vals.kcal),
        proteine_g: Number(vals.protein.toFixed(1)),
        grassi_g: Number(vals.fat.toFixed(1)),
        saturi_g: Number(vals.satFat.toFixed(1)),
        fibra_g: Number(vals.fibre.toFixed(1)),
        sale_g: Number(vals.salt.toFixed(2)),
      });
    }
    res.json(risultato);
  } catch (err) {
    res.status(500).json({ errore: err.message });
  }
});

app.get('/dishes/:id', async (req, res) => {
  try {
    const { data: piatto, error: err1 } = await supabase
      .from('dishes')
      .select('id, name, meal_slot, prep_min, steps')
      .eq('id', req.params.id)
      .single();

    if (err1) throw err1;

    const { data: ingredienti, error: err2 } = await supabase
      .from('dish_ingredients')
      .select('grams, foods (id, name)')
      .eq('dish_id', req.params.id);

    if (err2) throw err2;

    const vals = await calcolaPiatto(req.params.id);

    res.json({
      piatto: piatto.name,
      slot: piatto.meal_slot,
      prep_min: piatto.prep_min,
      passaggi: piatto.steps,
      ingredienti: ingredienti.map(i => ({ nome: i.foods.name, grammi: i.grams })),
      valori: {
        kcal: Math.round(vals.kcal),
        saturi_g: Number(vals.satFat.toFixed(1)),
        fibra_g: Number(vals.fibre.toFixed(1)),
        sale_g: Number(vals.salt.toFixed(2)),
      },
      verifica: {
        saturi_ok: vals.satFat <= LIMITI.satMaxGiorno,
        sale_ok: vals.salt <= LIMITI.saleMaxGiorno,
      },
    });
  } catch (err) {
    res.status(500).json({ errore: err.message });
  }
});

// ---------- PIANI (protetti) ----------

app.get('/piano-corrente', richiedeAuth, async (req, res) => {
  const idLocale = generatoreLocale?.ultimoPianoLocale(req.utente.id);
  if (idLocale) return res.json({ plan_id: PREFISSO_PIANO_LOCALE + idLocale });
  const { data, error } = await supabase
    .from('plans')
    .select('id')
    .eq('user_id', req.utente.id)
    .order('generated_at', { ascending: false })
    .limit(1)
    .maybeSingle();

  if (error) {
    console.error('ERRORE /piano-corrente:', error);
    return res.status(500).json({ errore: error.message });
  }
  if (!data) return res.status(404).json({ errore: 'Nessun piano per questo utente' });

  res.json({ plan_id: data.id });
});

app.get('/piano/:planId', richiedeAuth, async (req, res) => {
  try {
    const { planId } = req.params;

    if (generatoreLocale && planId.startsWith(PREFISSO_PIANO_LOCALE)) {
      const id = planId.slice(PREFISSO_PIANO_LOCALE.length);
      const stato = generatoreLocale.statoPianoLocale(req.utente.id, id);
      const vista = stato && vistaPianoPython(stato.piano, planId);
      if (!vista) return res.status(404).json({ errore: 'Piano non trovato' });
      if (await isPro(req.utente.id)) return res.json(vista);
      // Come nel vecchio: senza Pro niente storico e un solo giorno.
      if (generatoreLocale.ultimoPianoLocale(req.utente.id) !== id) return rispondiServePro(res, 'storico');
      return res.json(rottePianoLocale.soloGiornoGratis(vista, stato.contesto?.giorno_gratis));
    }

    const { data: piano, error: errPiano } = await supabase
      .from('plans')
      .select('id, user_id, week_start, generated_at, corpus_version, giorno_gratis, energy_target_id, catalogo_origine')
      .eq('id', planId)
      .single();

    // 1. Proprieta': invariato.
    if (errPiano || !piano) return res.status(404).json({ errore: 'Piano non trovato' });
    if (piano.user_id !== req.utente.id) return res.status(403).json({ errore: 'Non autorizzato' });

    const pro = await isPro(req.utente.id);

    // 2. Non Pro e non e' il piano corrente (quello che /piano-corrente
    // restituirebbe): niente storico per chi non paga.
    if (!pro) {
      const { data: corrente, error: errCorrente } = await supabase
        .from('plans')
        .select('id')
        .eq('user_id', req.utente.id)
        .order('generated_at', { ascending: false })
        .limit(1)
        .maybeSingle();
      if (errCorrente) return res.status(500).json({ errore: 'lettura plans: ' + errCorrente.message });
      if (!corrente || corrente.id !== piano.id) return rispondiServePro(res, 'storico');
    }

    const { data: righe, error: errItems } = await supabase
      .from('plan_items')
      .select(`
        id, day_of_week, meal, slot, dish_id, recipe_snapshot_id, ingredient_grams, portion_g, avanzi, bloccato, stato,
        kcal, protein_g, sat_fat_g, fibre_g, salt_g,
        dishes ( name, name_en, prep_min, steps, steps_en, health_score )
      `)
      .eq('plan_id', planId)
      .order('day_of_week');

    if (errItems) return res.status(500).json({ errore: errItems.message });

    const ordinePasto = { colazione: 1, pranzo: 2, spuntino: 3, cena: 4 };
    const ordineSlot = { colazione: 1, primo: 2, secondo: 3, contorno: 4, spuntino: 5, dolce: 6 };

    // carboidrati_g/zuccheri_g/grassi_g non sono (ancora) colonne di
    // plan_items: si calcolano al volo da dish_ingredients x foods, con lo
    // stesso fattore di scala (portion_g/grams della ricetta base) che
    // genera.js/sostituisci.js usano gia' per protein_g, sat_fat_g, ecc. Una
    // cache per dish_id evita di ricalcolare lo stesso piatto piu' volte -
    // gli avanzi ricompaiono spesso nella stessa settimana.
    const ricetteSalvate = await caricaRicetteSalvate(supabase,righe);
    const cachePiatti = new Map();
    async function valoriPiatto(riga) {
      const key=chiaveRicetta(riga), salvata=ricetteSalvate.get(key);
      if (!cachePiatti.has(key)) cachePiatti.set(key,salvata ? calcolaIngredienti(salvata.ingredienti) : await calcolaPiatto(riga.dish_id));
      return cachePiatti.get(key);
    }

    const perGiorno = {};
    for (const r of righe) {
      const salvata=ricetteSalvate.get(chiaveRicetta(r));
      const d = salvata?.piatto || r.dishes || {};
      const base = await valoriPiatto(r);
      const vals = r.ingredient_grams == null ? base : valoriIngredientiRiga(r,base);
      // null (non 0) quando il piatto non ha ingredienti calcolabili - un
      // dish_ingredients vuoto per quel dish_id. 0.0 g finto per "dato
      // mancante" sarebbe indistinguibile da un valore vero basso.
      const fattoreScala = vals.grams > 0 ? (r.ingredient_grams == null ? (Number(r.portion_g) || 0) / vals.grams : 1) : null;

      if (!perGiorno[r.day_of_week]) perGiorno[r.day_of_week] = [];
      perGiorno[r.day_of_week].push({
        plan_item_id: r.id,
        stato: r.stato,
        pasto: r.meal,
        slot: r.slot,
        piatto: d.name,
        piatto_en: d.name_en,
        passaggi: d.steps || [],
        passaggi_en: d.steps_en || null,
        origine_ricetta: salvata ? 'salvata' : 'catalogo_attuale',
        origine_quantita: r.ingredient_grams == null ? 'portion_g' : 'ingredient_grams',
        versione_quantita: improntaQuantita(r),
        passaggi_strutturati: salvata?.passi || null,
        preparazione_anticipo: salvata?.info || null,
        prep_min: d.prep_min,
        // I valori arrivano da plan_items: sono gia' scalati sul fabbisogno.
        porzione_g: r.portion_g,
        kcal: Math.round(Number(r.kcal) || 0),
        proteine_g: Number(r.protein_g) || 0,
        saturi_g: Number(r.sat_fat_g) || 0,
        fibra_g: Number(r.fibre_g) || 0,
        sale_g: Number(r.salt_g) || 0,
        // Calcolati al volo (vedi sopra), non letti da plan_items.
        carboidrati_g: fattoreScala != null ? Number((vals.carb * fattoreScala).toFixed(1)) : null,
        zuccheri_g: fattoreScala != null ? Number((vals.sugar * fattoreScala).toFixed(1)) : null,
        grassi_g: fattoreScala != null ? Number((vals.fat * fattoreScala).toFixed(1)) : null,
        health_score: d.health_score,
        avanzi: r.avanzi,
        bloccato: r.bloccato,
      });
    }

    const giorni = Object.keys(perGiorno)
      .map(Number)
      .sort((a, b) => a - b)
      .map((g) => ({
        giorno: g,
        pasti: perGiorno[g].sort((a, b) =>
          (ordinePasto[a.pasto] || 9) - (ordinePasto[b.pasto] || 9) ||
          (ordineSlot[a.slot] || 9) - (ordineSlot[b.slot] || 9)
        ),
      }));

    let queryObiettivi = supabase
      .from('energy_targets')
      .select('id, kcal, protein_g_min, fibre_g_min, sat_fat_g_max, salt_g_max')
      .eq('user_id', piano.user_id);
    queryObiettivi = piano.energy_target_id ? queryObiettivi.eq('id',piano.energy_target_id)
      : queryObiettivi.order('computed_at',{ascending:false}).limit(1);
    const { data: obiettivi, error: eObiettivi } = await queryObiettivi.maybeSingle();
    if(eObiettivi)throw new Error('lettura energy_targets: '+eObiettivi.message);
    const riepilogo = riepilogoNutrizionale(righe,obiettivi);

    // 3. Non Pro e il piano ha gia' un giorno gratis assegnato: filtra sia
    // "dati" che "giorni" (oggi duplicati - devono restare identici anche
    // filtrati). NULL (piano generato prima di questa colonna) = nessun
    // limite, resta aperto come oggi. Per un Pro questi campi extra non
    // compaiono affatto nella risposta, non solo a zero.
    let giorniRisposta = giorni;
    let campiExtra = {};
    if (!pro && piano.giorno_gratis != null) {
      const totaliPrima = giorni.length;
      // Anteprima dei giorni bloccati per "Already built for you": il voto
      // medio del giorno (stessa formula di transformDay in lib/nutrition.js,
      // media di health_score sui piatti che ne hanno uno) e il numero di
      // piatti - MAI il nome di un piatto, quello resta solo dietro Pro.
      const anteprimaBloccati = giorni
        .filter((g) => g.giorno !== piano.giorno_gratis)
        .map((g) => {
          const conVoto = g.pasti.filter((p) => p.health_score != null);
          const voto = conVoto.length
            ? conVoto.reduce((s, p) => s + Number(p.health_score), 0) / conVoto.length
            : null;
          return { day: g.giorno, voto: voto != null ? Math.round(voto * 10) / 10 : null, piatti: g.pasti.length };
        });
      giorniRisposta = giorni.filter((g) => g.giorno === piano.giorno_gratis);
      campiExtra = {
        giorno_gratis: piano.giorno_gratis,
        giorni_bloccati: totaliPrima - giorniRisposta.length,
        anteprima_bloccati: anteprimaBloccati,
      };
    }

    res.json({
      plan_id: piano.id,
      week_start: piano.week_start,
      generated_at: piano.generated_at,
      corpus_version: piano.corpus_version,
      catalogo_origine: piano.catalogo_origine || null,
      dati: giorniRisposta,
      giorni: giorniRisposta,
      obiettivi: obiettivi || null,
      riepilogo_ingredienti: riepilogoIngredienti(righe.filter(r=>giorniRisposta.some(d=>d.giorno===r.day_of_week)),cachePiatti,Number(obiettivi?.kcal)),
      riepilogo_nutrizionale: riepilogo.filter(g=>giorniRisposta.some(d=>d.giorno===g.giorno)),
      ...campiExtra,
    });
  } catch (e) {
    res.status(500).json({ errore: e.message });
  }
});

// ---------- PREFERENZE CUCINA (protette) ----------

app.get('/preferenze', richiedeAuth, async (req, res) => {
  const { data, error } = await supabase
    .from('user_cuisine_preferences')
    .select('cucina, rank')
    .eq('user_id', req.utente.id);

  if (error) {
    console.error('ERRORE /preferenze:', error);
    return res.status(500).json({ errore: error.message });
  }
  res.json(data);
});

app.post('/preferenze', richiedeAuth, async (req, res) => {
  const preferenze = req.body;

  if (!Array.isArray(preferenze) || preferenze.length === 0) {
    return res.status(400).json({ errore: 'Il corpo della richiesta deve essere un array di preferenze non vuoto.' });
  }

  const CUCINE_VALIDE = ['europea', 'usa', 'asiatica', 'sud_americana', 'australiana'];

  for (const p of preferenze) {
    if (!CUCINE_VALIDE.includes(p.cucina)) {
      return res.status(400).json({ errore: `Cucina non valida: ${p.cucina}` });
    }
    if (!Number.isInteger(p.rank) || p.rank < 1 || p.rank > 5) {
      return res.status(400).json({ errore: `Rank non valido per ${p.cucina}: deve essere un intero tra 1 e 5.` });
    }
  }

  const righe = preferenze.map(p => ({
    user_id: req.utente.id,
    cucina: p.cucina,
    rank: p.rank,
  }));

  const { data, error } = await supabase
    .from('user_cuisine_preferences')
    .upsert(righe, { onConflict: 'user_id,cucina' })
    .select();

  if (error) {
    console.error('ERRORE POST /preferenze:', error);
    return res.status(500).json({ errore: error.message });
  }
  res.json({ messaggio: 'Preferenze salvate.', preferenze: data });
});

// ---------- RADICE ----------

app.get('/', (req, res) => {
  // Identifica la revisione effettivamente in esecuzione su Render,
  // senza esporre configurazione o credenziali. Permette di distinguere
  // un push riuscito da una distribuzione realmente completata.
  res.set('X-Quadrio-Revision', process.env.RENDER_GIT_COMMIT || 'local');
  res.send('NutriAI backend attivo.');
});

// ---------- ONBOARDING ----------

// Dice al frontend se il profilo e' completo
app.get('/profilo', richiedeAuth, async (req, res) => {
  const { data, error } = await supabase
    .from('users')
    .select('sex, birth_year, height_cm, city, region_zone, goal, cook_days, lunch_away, pasti_casa, household_size, evening_minutes, paesi, attrezzi, is_pro, avatar_path, display_name, calendario_regola')
    .eq('id', req.utente.id)
    .maybeSingle();

  if (error) {
    console.error('ERRORE /profilo:', error);
    return res.status(500).json({ errore: error.message });
  }

  const completo = Boolean(
    data && data.sex && data.birth_year && data.height_cm && data.goal
  );

  // Fonte unica per lo stato Pro: oggi il flag si alza a mano sul DB
  // (in attesa degli acquisti veri), ma chi legge da qui non deve cambiare
  // quando si collega un pagamento reale - cambia solo chi scrive is_pro.
  res.json({ completo, pro: Boolean(data?.is_pro), profilo: data || null });
});

// Dati per la schermata "You": ritratto sempre, carbonio e mappa solo Pro
// (restano null per chi non lo e', cosi' l'app puo' mostrare la sezione
// comunque, coperta da un invito ad abbonarsi, invece di nasconderla).
app.get('/tu', richiedeAuth, async (req, res) => {
  try {
    const { data: utente, error } = await supabase
      .from('users').select('is_pro').eq('id', req.utente.id).maybeSingle();
    if (error) return res.status(500).json({ errore: error.message });

    const isPro = Boolean(utente?.is_pro);
    const [r, carbonio, mappa] = await Promise.all([
      ritratto(supabase, req.utente.id, isPro),
      isPro ? carbonioSettimanale(supabase, req.utente.id) : Promise.resolve(null),
      isPro ? mappaPaesi(supabase, req.utente.id) : Promise.resolve(null),
    ]);

    res.json({ pro: isPro, ritratto: r, carbonio, mappa });
  } catch (e) {
    console.error('[tu]', e.message);
    res.status(500).json({ errore: e.message });
  }
});

// Salva le risposte, calcola il fabbisogno, genera il primo piano
app.post('/onboarding', richiedeAuth, async (req, res) => {
  const utenteId = req.utente.id;
  let b = req.body || {};
  try {b={...b,...validaScelte(b)};}catch(e){return res.status(400).json({errore:e.code,messaggio:e.message});}
  if('cook_days' in b && !('pasti_casa' in b) && (!Array.isArray(b.cook_days)||!b.cook_days.length||!b.cook_days.every(d=>Number.isInteger(d)&&d>=1&&d<=7)))return res.status(400).json({errore:'scelte_non_valide',messaggio:'Choose valid cooking days.'});

  if (generatoreLocale) {
    try {
      const esito = await generatoreLocale.verificaProfilo({
        eta: new Date().getFullYear() - Number(b.birth_year), peso_kg: Number(b.weight_kg),
        altezza_cm: Number(b.height_cm), attivita_ore_giorno: b.attivita_ore_giorno,
        obiettivo: b.obiettivo ?? b.goal,
      });
      if (esito.esito !== 'profilo_valido') return rispondiPython(res, esito);
    } catch (err) {
      console.error('ERRORE profilo locale /onboarding:', err);
      return res.status(503).json({ errore: 'generatore_locale_non_disponibile' });
    }
  }

  // --- validazione ---
  const errori = [];

  if (!['M', 'F'].includes(b.sex)) errori.push('sesso non valido');
  if (!annoNascitaValido(b.birth_year)) errori.push('anno di nascita non valido');
  if (!altezzaValida(b.height_cm)) errori.push('altezza non valida');
  if (!pesoValido(b.weight_kg)) errori.push('peso non valido');
  if (!['dimagrimento', 'mantenimento', 'massa'].includes(b.goal)) {
    errori.push(`obiettivo non valido: ricevuto "${b.goal}"`);
  }
  const LAVORI_VALIDI = ['sedentario', 'in_piedi', 'fisico', 'molto_fisico'];
  const lavoroValido = LAVORI_VALIDI.includes(b.occupation_level);
  if (!lavoroValido) errori.push('livello di attività non valido');
  if (!Array.isArray(b.cuisines) || b.cuisines.length === 0) errori.push('preferenze cucina mancanti');

  if (errori.length) return res.status(400).json({ errore: errori.join('; ') });

  let sessioniValide, massaGrassaValida;
  try {
    sessioniValide = allenamenti(b.training_sessions);
    const minutiSettimanali = sessioniValide.reduce((totale, sessione) => totale + sessione.minutes_per_week, 0);
    if (minutiSettimanali > 840) throw new Error('Il totale degli allenamenti può essere al massimo di 14 ore a settimana');
    massaGrassaValida = massaGrassa(b.body_fat_pct);
  } catch (e) { return res.status(400).json({ errore: e.message }); }

  // Un deficit calorico a chi e' gia' sotto il range di normopeso non ha
  // base clinica in un'app senza supervisione medica (soglia OMS, 18.5) -
  // controllato DOPO che peso/altezza/obiettivo sono gia' validi uno per
  // uno, cosi' il messaggio distingue "dato non valido" da "dato valido ma
  // obiettivo non adatto a questa persona".
  if (!obiettivoAdattoAlBMI(b.goal, calcolaBMI(b.weight_kg, b.height_cm))) {
    return res.status(400).json({ errore: 'obiettivo_non_adatto', motivo: 'bmi_basso' });
  }

  const CUCINE_VALIDE = ['europea', 'usa', 'asiatica', 'sud_americana', 'australiana'];
  if (b.cuisines.some(c => !CUCINE_VALIDE.includes(c)) || new Set(b.cuisines).size!==b.cuisines.length)
    return res.status(400).json({ errore: 'Cucina non riconosciuta' });

  // pasti_casa, se arriva, sostituisce cook_days/lunch_away derivandoli -
  // validato PRIMA di scrivere qualunque cosa, stesso principio dei vincoli
  // sotto.
  let pastiCasaDerivati = null;
  if ('pasti_casa' in b) {
    pastiCasaDerivati = derivaPastiCasa(b.pasti_casa);
    if (!pastiCasaDerivati) return res.status(400).json({ errore: 'pasti_casa_non_valido' });
  }

  if ('constraints' in b && (!Array.isArray(b.constraints) || b.constraints.length>40 || b.constraints.some(c=>!c||typeof c!=='object'||typeof c.subject!=='string'||!c.subject.trim()||c.subject.trim().length>80))) {
    return res.status(400).json({errore:'vincoli_non_validi'});
  }

  // I vincoli, se ci sono, si validano PRIMA di scrivere qualunque cosa:
  // kind obbligatorio, e se anche uno solo e' sanitario senza consenso,
  // l'intero onboarding si ferma qui - non parte nessuna scrittura.
  if (Array.isArray(b.constraints) && b.constraints.length) {
    const dichiarati = b.constraints.filter(c => c && c.subject);
    if (dichiarati.some(c => !KIND_VALIDI.includes(c.kind))) {
      return res.status(400).json({ errore: 'kind_mancante' });
    }
    const bloccati = dichiarati.filter(c => eSanitario(c.kind));
    if (bloccati.length) {
      try {
        if (!(await consensoAttivo(utenteId))) {
          return res.status(403).json({
            errore: 'consenso_mancante',
            vincoli_bloccati: bloccati.map(c => c.subject),
          });
        }
      } catch (e) {
        return res.status(500).json({ errore: e.message });
      }
    }
  }

  let vincoliDaSalvare=[],contestoIngresso;
  try {
    if (!generatoreLocale) contestoIngresso=await caricaContestoGenerazione(supabase,utenteId);
    if(b.constraints?.length)vincoliDaSalvare=await risolviERighe(b.constraints,utenteId,supabase);
  }catch(e){return res.status(e.status||500).json({errore:e.code||e.message,messaggio:e.message});}

  const oggi = oggiLocale();

  try {
    const profilo = {
        sex: b.sex,
        birth_year: b.birth_year,
        height_cm: b.height_cm,
        city: b.city || null,
        region_zone: b.region_zone || null,
        goal: b.goal,
        pasti_casa: pastiCasaDerivati ? pastiCasaDerivati.pasti_casa : null,
        cook_days: pastiCasaDerivati ? pastiCasaDerivati.cook_days
          : (Array.isArray(b.cook_days) && b.cook_days.length ? b.cook_days : [1,2,3,4,5,6,7]),
        lunch_away: pastiCasaDerivati ? pastiCasaDerivati.lunch_away : Boolean(b.lunch_away),
        household_size: Number(b.household_size) || 1,
        evening_minutes: Number(b.evening_minutes) || 45,
        diet: ['onnivoro','vegetariano','vegano','pescetariano'].includes(b.diet) ? b.diet : 'onnivoro',
        paesi: Array.isArray(b.paesi) ? b.paesi : [],
        occupation_level: b.occupation_level,
        // Solo se l'app li manda (gia' validati e senza doppioni da
        // validaScelte): un'app vecchia che non li manda lascia il valore
        // com'e' (NULL = non ha risposto).
        ...(Array.isArray(b.attrezzi) ? { attrezzi: b.attrezzi } : {}),
      };
    if (generatoreLocale) {
      const misura = { weight_kg: Number(b.weight_kg), body_fat_pct: massaGrassaValida };
      const target = await preparaTarget(supabase, utenteId, { profilo, misura, sessioni: sessioniValide });
      const minuti_forza = sessioniValide.filter(s => s.activity === 'pesi').reduce((n, s) => n + s.minutes_per_week, 0);
      const attivita_ore_giorno = sessioniValide.reduce((n, s) => n + s.minutes_per_week, 0) / 420;
      const esito = await generatoreLocale.genera(utenteId, b, {
        utente: profilo, target, peso_kg: misura.weight_kg, body_fat_pct: misura.body_fat_pct,
        minuti_forza, attivita_ore_giorno, vincoli: vincoliDaSalvare,
      });
      return rispondiPython(res, { kcal: target.kcal, tdee: target.tdee_predetto, ...await soloVisibile(utenteId, esito) });
    }
    const target = await salvaDatiOnboarding(supabase,utenteId,{
      profilo,
      misura:{measured_on:oggi,weight_kg:Number(b.weight_kg),source:'utente',body_fat_pct:massaGrassaValida},
      sessioni:sessioniValide,vincoli:vincoliDaSalvare,preferenze:b.cuisines,contesto:contestoIngresso,
    });

    // 7. primo piano - salta se questo dispositivo ha gia' usato il suo
    // giorno gratis su un altro account (impedisce di rifare l'onboarding
    // con un'altra email dallo stesso telefono solo per riaverlo). Il campo
    // e' facoltativo: se manca (versioni dell'app che non lo mandano ancora)
    // il comportamento resta esattamente quello di oggi, sempre genera.
    let piano = null;
    let giornoGratisGiaUsato = false;
    if (typeof b.impronta_dispositivo === 'string' && b.impronta_dispositivo.trim()) {
      // Mai l'identificatore del telefono in chiaro nel database: solo il
      // suo hash. Lo stesso telefono produce sempre lo stesso hash, quindi
      // il confronto funziona identico - cambia solo cosa resta scritto su
      // dispositivi.impronta se qualcuno leggesse la tabella.
      const impronta = crypto.createHash('sha256').update(b.impronta_dispositivo.trim()).digest('hex');
      const { data: dispositivoEsistente, error: eDisp } = await supabase
        .from('dispositivi').select('user_id').eq('impronta', impronta).maybeSingle();
      if (eDisp) throw new Error('lettura dispositivi: ' + eDisp.message);

      if (dispositivoEsistente && dispositivoEsistente.user_id !== utenteId) {
        giornoGratisGiaUsato = true;
      } else {
        const { error: eInsDisp } = await supabase
          .from('dispositivi')
          .upsert({ impronta, user_id: utenteId }, { onConflict: 'impronta', ignoreDuplicates: true });
        if (eInsDisp) throw new Error('scrittura dispositivi: ' + eInsDisp.message);
      }
    }
    if (!giornoGratisGiaUsato) {
      piano = await generaESalva(supabase, utenteId);
    }

    // piano_impossibile (25 ottobre 2026, principio inviolabile): stesso
    // trattamento di /genera-piano - una risposta riconoscibile (422), il
    // profilo resta comunque salvato (kcal/tdee), solo il piano manca.
    if (piano?.errore === 'piano_impossibile') {
      return res.status(422).json({ kcal: target.kcal, tdee: target.tdee_predetto, ...piano });
    }

    res.json(giornoGratisGiaUsato
      ? { ok: true, kcal: target.kcal, tdee: target.tdee_predetto, piano: null, giorno_gratis_gia_usato: true }
      : { ok: true, kcal: target.kcal, tdee: target.tdee_predetto, ...piano });
    // Dopo la risposta: il confronto con Python non tocca ne' rallenta l'utente.
    if (!giornoGratisGiaUsato && piano?.plan_id) ombra.pianifica({ userId: utenteId, vecchio: piano, seme: piano.seed, sorgente: 'onboarding' });
  } catch (err) {
    console.error('ERRORE /onboarding:', err);
    res.status(err.status||500).json({errore:err.code||err.message,...(err.code?{messaggio:err.message}:{})});
  }
});

// ---------- SCHERMATA "YOU": modifiche puntuali dopo l'onboarding ----------

const GOAL_VALIDI = ['dimagrimento', 'mantenimento', 'massa'];
const DIET_VALIDI = ['onnivoro', 'vegetariano', 'vegano', 'pescetariano'];

// A differenza di /onboarding (scrive tutto insieme la prima volta), qui si
// cambia un campo alla volta: si aggiornano solo le chiavi presenti nel corpo.
app.post('/profilo', richiedeAuth, async (req, res) => {
  const b = req.body || {};
  let aggiornamento;
  try {aggiornamento=validaScelte(b);}catch(e){return res.status(400).json({errore:e.code,messaggio:e.message});}

  if ('goal' in b) {
    if (!GOAL_VALIDI.includes(b.goal)) return res.status(400).json({ errore: 'obiettivo non valido' });
    aggiornamento.goal = b.goal;
  }
  if ('diet' in b) {
    if (!DIET_VALIDI.includes(b.diet)) return res.status(400).json({ errore: 'dieta non valida' });
    aggiornamento.diet = b.diet;
  }
  if ('cook_days' in b) {
    if (!Array.isArray(b.cook_days) || !b.cook_days.length
        || !b.cook_days.every(d => Number.isInteger(d) && d >= 1 && d <= 7)) {
      return res.status(400).json({ errore: 'giorni di cucina non validi' });
    }
    aggiornamento.cook_days = b.cook_days;
  }
  if ('evening_minutes' in b) {
    const m = Number(b.evening_minutes);
    if (!(m >= 10 && m <= 180)) return res.status(400).json({ errore: 'minuti serali non validi' });
    aggiornamento.evening_minutes = m;
  }
  if ('paesi' in b) {
    if (!Array.isArray(b.paesi) || !b.paesi.every(p => typeof p === 'string')) {
      return res.status(400).json({ errore: 'paesi non validi' });
    }
    aggiornamento.paesi = b.paesi;
  }
  if ('height_cm' in b) {
    const h = Number(b.height_cm);
    if (!altezzaValida(h)) return res.status(400).json({ errore: 'altezza non valida' });
    aggiornamento.height_cm = h;
  }
  if ('birth_year' in b) {
    const y = Number(b.birth_year);
    if (!annoNascitaValido(y)) {
      return res.status(400).json({ errore: 'anno di nascita non valido' });
    }
    aggiornamento.birth_year = y;
  }
  if ('household_size' in b) {
    const n = Number(b.household_size);
    if (!(Number.isInteger(n) && n >= 1 && n <= 12)) return res.status(400).json({ errore: 'numero di persone non valido' });
    aggiornamento.household_size = n;
  }
  // Se arriva, sostituisce cook_days/lunch_away (anche quelli passati sopra
  // nella stessa richiesta): e' la fonte piu' precisa, ha sempre l'ultima parola.
  if ('pasti_casa' in b) {
    const derivati = derivaPastiCasa(b.pasti_casa);
    if (!derivati) return res.status(400).json({ errore: 'pasti_casa_non_valido' });
    aggiornamento.pasti_casa = derivati.pasti_casa;
    aggiornamento.cook_days = derivati.cook_days;
    aggiornamento.lunch_away = derivati.lunch_away;
  } else if ('cook_days' in b || 'lunch_away' in b) {
    // cook_days/lunch_away sono derivati dalla griglia: modificarli a mano
    // senza toccare pasti_casa la renderebbe una bugia. Si torna al vecchio
    // comportamento (pasti_casa NULL), non a una griglia incoerente con
    // quello che l'utente ha appena impostato altrove.
    aggiornamento.pasti_casa = null;
  }

  if ('display_name' in b) {
    const nome = typeof b.display_name === 'string' ? b.display_name.trim().slice(0, 60) : '';
    if (!nome) return res.status(400).json({ errore: 'nome non valido' });
    aggiornamento.display_name = nome;
  }
  // avatar_path lo scrive l'app stessa dopo l'upload su Supabase Storage
  // (bucket 'avatars', file <user_id>.jpg - RLS impedisce di scrivere il
  // percorso di qualcun altro); null per togliere la foto.
  if ('avatar_path' in b) {
    if (b.avatar_path !== null && typeof b.avatar_path !== 'string') {
      return res.status(400).json({ errore: 'avatar_path non valido' });
    }
    aggiornamento.avatar_path = b.avatar_path;
  }

  // La regola "ogni settimana, stessi orari" del foglio calendario (vedi
  // app, FoglioCalendario/sincronizzaRegola): null la disattiva del tutto.
  // Sul Supabase (non solo sul telefono) perche' deve sopravvivere a un
  // cambio di telefono o a una reinstallazione.
  if ('calendario_regola' in b) {
    const regola = b.calendario_regola;
    if (regola !== null) {
      if (typeof regola !== 'object' || Array.isArray(regola)) {
        return res.status(400).json({ errore: 'calendario_regola non valida' });
      }
      const orario = (v) => typeof v === 'string' && /^\d{2}:\d{2}$/.test(v);
      const giorni = (v) => Array.isArray(v) && v.length > 0 && v.every((g) => Number.isInteger(g) && g >= 1 && g <= 7);
      for (const meal of ['cena', 'pranzo']) {
        const m = regola[meal];
        if (m != null && (typeof m !== 'object' || !giorni(m.giorni) || !orario(m.pronto))) {
          return res.status(400).json({ errore: `calendario_regola.${meal} non valido` });
        }
      }
      if (regola.spesa != null) {
        const sp = regola.spesa;
        if (typeof sp !== 'object' || !Number.isInteger(sp.giorno) || sp.giorno < 1 || sp.giorno > 7 || !orario(sp.ora)) {
          return res.status(400).json({ errore: 'calendario_regola.spesa non valido' });
        }
      }
    }
    aggiornamento.calendario_regola = regola;
  }

  if (!Object.keys(aggiornamento).length) return res.status(400).json({ errore: 'nessun campo da aggiornare' });

  try {
    // Anche una modifica della sola altezza puo' rendere inadatto il goal
    // gia' salvato. Letture fallite o dati incompleti non superano il controllo.
    const cambiaTarget = ['goal', 'height_cm', 'birth_year'].some(k => k in aggiornamento);
    // attrezzi (validati da validaScelte) non riguardano il fabbisogno: se
    // arrivano insieme a goal/altezza/anno si scrivono a parte, perche'
    // quadrio_salva_fabbisogno_v1 non li conosce.
    let attrezziAParte;
    if (cambiaTarget && 'attrezzi' in aggiornamento) {
      attrezziAParte = aggiornamento.attrezzi;
      delete aggiornamento.attrezzi;
    }
    const preparato = cambiaTarget ? await preparaTarget(supabase, req.utente.id, { profilo: aggiornamento, conSnapshot:true }) : null;
    let target=null;
    if(preparato)target=await salvaAggiornamentoFabbisogno(supabase,req.utente.id,preparato,{profilo:aggiornamento});
    else {
      const {error}=await supabase.from('users').update(aggiornamento).eq('id',req.utente.id);
      if(error)throw new Error(error.message);
    }
    if (attrezziAParte !== undefined) {
      const {error}=await supabase.from('users').update({ attrezzi: attrezziAParte }).eq('id',req.utente.id);
      if(error)throw new Error(error.message);
    }
    res.json({ ok: true, ...(target ? { target } : {}) });
  } catch (e) {
    res.status(e.status || 500).json({ errore: e.message, ...(e.motivo ? { motivo: e.motivo } : {}) });
  }
});

// ---------- VINCOLI ALIMENTARI (allergie, cibi esclusi) ----------

app.get('/vincoli', richiedeAuth, async (req, res) => {
  try{
    const righe=await leggiVincoliDichiarati(supabase,req.utente.id);
    res.json(righe.map(({id,kind,subject,severity})=>({id,kind,subject,severity})));
  }catch(e){res.status(500).json({errore:e.message});}
});

app.post('/vincoli', richiedeAuth, async (req, res) => {
  const { kind, subject, severity, riferimenti } = req.body || {};
  const testo = String(subject || '').trim().slice(0, 80);
  if (!testo) return res.status(400).json({ errore: 'manca cosa evitare' });
  if (!KIND_VALIDI.includes(kind)) return res.status(400).json({ errore: 'kind_mancante' });

  if (eSanitario(kind)) {
    try {
      if (!(await consensoAttivo(req.utente.id))) {
        return res.status(403).json({ errore: 'consenso_mancante' });
      }
    } catch (e) {
      return res.status(500).json({ errore: e.message });
    }
  }

  const s = ['assoluto', 'preferibile'].includes(severity) ? severity : (eSanitario(kind) ? 'assoluto' : 'preferibile');

  // Un subject puo' risolvere a piu' alimenti (es. "olive" -> 2 righe): il
  // client riceve l'elenco completo, non una riga sola, e lo sa gestire
  // (vedi aggiungiVincolo in Profilo.js).
  try{
    const contesto=await caricaContestoGenerazione(supabase,req.utente.id);
    const righe=await risolviERighe([{kind,subject:testo,severity:s,...(riferimenti?{riferimenti}:{})}],req.utente.id,supabase);
    res.json(await salvaVincoli(supabase,req.utente.id,contesto,righe));
  }catch(e){res.status(e.status||500).json({errore:e.code||e.message,...(e.code?{messaggio:e.message}:{})});}

});

// Il campo "Other": un testo libero -> alimenti e categorie del catalogo
// (vedi interpreta-vincolo.js). Non salva nessun vincolo: l'app mostra cosa
// ha capito e lo salva poi con POST /vincoli o /onboarding (riferimenti).
app.post('/vincoli/interpreta', richiedeAuth, async (req, res) => {
  const testo = String(req.body?.testo || '').trim();
  if (!testo || testo.length > 80) return res.status(400).json({ errore: 'testo_non_valido', messaggio: 'Write what to avoid (up to 80 characters).' });
  try {
    res.json(await interpretaVincolo(supabase, req.utente.id, testo));
  } catch (e) {
    res.status(e.status || 500).json({ errore: e.code || e.message, ...(e.code ? { messaggio: e.message } : {}) });
  }
});

app.delete('/vincoli/:id', richiedeAuth, async (req, res) => {
  const ok = await verificaProprieta(supabase, res, 'user_constraints', req.params.id, req.utente.id);
  if (!ok) return;
  const { error } = await supabase.from('user_constraints').delete().eq('id', req.params.id);
  if (error) return res.status(500).json({ errore: error.message });
  res.json({ ok: true });
});

// ---------- CONSENSO AI DATI SANITARI ----------

app.get('/consenso', richiedeAuth, async (req, res) => {
  try {
    const ultimo = await ultimoConsenso(req.utente.id);
    res.json(ultimo
      ? { stato: ultimo.stato, versione_testo: ultimo.versione_testo, lingua: ultimo.lingua, registrato_at: ultimo.registrato_at }
      : { stato: null, versione_testo: null, lingua: null, registrato_at: null });
  } catch (e) {
    res.status(500).json({ errore: e.message });
  }
});

app.post('/consenso', richiedeAuth, async (req, res) => {
  try {
    const { versione_testo, lingua } = req.body || {};
    const testo = String(versione_testo || '').trim();
    if (!testo) return res.status(400).json({ errore: 'versione_testo mancante' });
    if (!['it', 'en'].includes(lingua)) return res.status(400).json({ errore: 'lingua non valida' });

    const { error } = await supabase.from('consensi').insert({
      user_id: req.utente.id,
      tipo: TIPO_CONSENSO,
      versione_testo: testo,
      lingua,
      stato: 'accettato',
    });
    if (error) return res.status(500).json({ errore: error.message });

    const ultimo = await ultimoConsenso(req.utente.id);
    res.json({ stato: ultimo.stato, versione_testo: ultimo.versione_testo, lingua: ultimo.lingua, registrato_at: ultimo.registrato_at });
  } catch (e) {
    res.status(500).json({ errore: e.message });
  }
});

// Revoca: una riga 'revocato' (mai un update), poi toglie dal piano i
// vincoli che avevano bisogno di quel consenso - allergia/intolleranza e le
// righe vecchie senza kind (stesso criterio prudente di eSanitario sopra).
// I non_gradito/preferenza restano.
app.post('/consenso/revoca', richiedeAuth, async (req, res) => {
  try {
    const precedente = await ultimoConsenso(req.utente.id);
    if (!precedente) {
      return res.status(400).json({ errore: 'nessun_consenso_da_revocare' });
    }

    const { error: eIns } = await supabase.from('consensi').insert({
      user_id: req.utente.id,
      tipo: TIPO_CONSENSO,
      versione_testo: precedente.versione_testo,
      lingua: precedente.lingua,
      stato: 'revocato',
    });
    if (eIns) return res.status(500).json({ errore: eIns.message });

    const { data: cancellati, error: eDel } = await supabase
      .from('user_constraints')
      .delete()
      .eq('user_id', req.utente.id)
      .or('kind.eq.allergia,kind.eq.intolleranza,kind.is.null')
      .select('id');
    if (eDel) return res.status(500).json({ errore: eDel.message });

    res.json({ revocato: true, vincoli_cancellati: (cancellati || []).length });
  } catch (e) {
    res.status(500).json({ errore: e.message });
  }
});

// Rigenera il piano per chi ha gia' un profilo
app.post('/genera-piano', richiedeAuth, async (req, res) => {
  try {
    if (generatoreLocale) {
      const utente = req.utente.id;
      if (!(await isPro(utente)) && (generatoreLocale.ultimoPianoLocale(utente) || await haPianoEsistente(utente))) {
        return rispondiServePro(res, 'rigenerazione');
      }
      return rispondiPython(res, await soloVisibile(utente, await generatoreLocale.genera(utente, req.body)));
    }
    if (!(await isPro(req.utente.id))) {
      if (await haPianoEsistente(req.utente.id)) return rispondiServePro(res, 'rigenerazione');
    }
    // mantieni_bloccati: facoltativo, true se assente (comportamento di
    // sempre). Il foglio "nuova settimana" lo manda false quando l'utente
    // spegne "Keep the dishes you locked".
    const mantieniBloccati = req.body?.mantieni_bloccati !== false;
    const piano = await generaESalva(supabase, req.utente.id, undefined, { mantieniBloccati, numeroSpuntini: req.body?.numero_spuntini });
    // piano_impossibile (25 ottobre 2026, principio inviolabile): nessun
    // piano trovato senza violare una scelta dell'utente - una risposta
    // riconoscibile (422), non un 500 generico ne' un piano scorretto.
    if (piano.errore === 'piano_impossibile') return res.status(422).json(piano);
    res.json({ ok: true, ...piano });
    // Dopo la risposta: il confronto con Python non tocca ne' rallenta l'utente.
    if (piano.plan_id) ombra.pianifica({ userId: req.utente.id, vecchio: piano, seme: piano.seed, sorgente: 'genera-piano' });
  } catch (err) {
    console.error('ERRORE /genera-piano:', err);
    if (generatoreLocale) return res.status(503).json({ errore: 'generatore_locale_non_disponibile' });
    res.status(err.status || 500).json({ errore: err.code||err.message,...(err.code?{messaggio:err.message}:{}) });
  }
});

if (generatoreLocale) {
  app.get('/piano-locale/:id', richiedeAuth, async (req, res) => {
    if (!(await isPro(req.utente.id))) return rispondiServePro(res, 'storico');
    const piano = generatoreLocale.pianoLocale(req.utente.id, req.params.id);
    if (!piano) return res.status(404).json({ errore: 'piano_locale_non_trovato' });
    return res.json({ ...piano, salvato: true, id_locale: req.params.id });
  });
}

// Registra cosa e' successo davvero a un piatto del piano.
// E' il dato piu' prezioso che raccogliamo: dice se il piano regge la vita vera.
app.post('/esito', richiedeAuth, async (req, res) => {
  try {
    const b = req.body || {};
    const stati = ['cucinato', 'modificato', 'saltato'];
    const motivi = ['tempo', 'gusto', 'ingredienti', 'fuori_casa', 'altro'];

    if (!b.plan_item_id) return res.status(400).json({ errore: 'plan_item_id mancante' });
    if (!stati.includes(b.status)) return res.status(400).json({ errore: 'stato non valido' });
    if (b.skip_reason && !motivi.includes(b.skip_reason)) {
      return res.status(400).json({ errore: 'motivo non valido' });
    }

    // Verifica che la riga appartenga davvero a questo utente
    const { data: riga, error: eRiga } = await supabase
      .from('plan_items')
      .select('id, dish_id, plans!inner(user_id)')
      .eq('id', b.plan_item_id)
      .maybeSingle();

    if (eRiga) return res.status(500).json({ errore: 'lettura plan_items: ' + eRiga.message });
    if (!riga || riga.plans.user_id !== req.utente.id) {
      return res.status(403).json({ errore: 'Non autorizzato' });
    }

    const { error } = await supabase.from('meal_outcomes').upsert({
      user_id: req.utente.id,
      plan_item_id: b.plan_item_id,
      dish_id: riga.dish_id,
      status: b.status,
      skip_reason: b.status === 'saltato' ? (b.skip_reason || 'altro') : null,
      liked: b.liked ? Number(b.liked) : null,
      reported_at: new Date().toISOString(),
    }, { onConflict: 'plan_item_id' });

    if (error) return res.status(500).json({ errore: error.message });

    let rifiutiGusto = 0;
    if (b.status === 'saltato' && b.skip_reason === 'gusto') {
      const { count } = await supabase
        .from('meal_outcomes')
        .select('plan_item_id', { count: 'exact', head: true })
        .eq('user_id', req.utente.id)
        .eq('dish_id', riga.dish_id)
        .eq('status', 'saltato')
        .eq('skip_reason', 'gusto');
      rifiutiGusto = count || 0;
    }
    res.json({ ok: true, rifiuti_gusto: rifiutiGusto });
  } catch (e) {
    res.status(500).json({ errore: e.message });
  }
});

// Gli esiti gia' registrati per un piano: l'app li richiama all'apertura
// cosi' motivo/rifiuti sopravvivono a un riavvio dell'app, non solo alla
// sessione. rifiuti_gusto per ogni riga e' lo stesso conteggio di /esito
// (per utente+piatto, non per riga), cosi' l'app puo' popolare lo stato
// esattamente come farebbe segnaEsito.
app.get('/esiti', richiedeAuth, async (req, res) => {
  try {
    const planId = req.query.plan_id;
    if (!planId) return res.status(400).json({ errore: 'plan_id mancante' });

    const { data: piano, error: ePiano } = await supabase
      .from('plans').select('id, user_id').eq('id', planId).maybeSingle();
    if (ePiano) return res.status(500).json({ errore: 'lettura plans: ' + ePiano.message });
    if (!piano) return res.status(404).json({ errore: 'Piano non trovato' });
    if (piano.user_id !== req.utente.id) return res.status(403).json({ errore: 'Non autorizzato' });

    const { data: righe, error: eRighe } = await supabase
      .from('plan_items').select('id, dish_id').eq('plan_id', planId);
    if (eRighe) return res.status(500).json({ errore: 'lettura plan_items: ' + eRighe.message });

    const itemIds = (righe || []).map((r) => r.id);
    const dishIds = [...new Set((righe || []).map((r) => r.dish_id))];
    const segnaposto = '00000000-0000-0000-0000-000000000000';

    const { data: esitiRighe, error: eEsiti } = await supabase
      .from('meal_outcomes')
      .select('plan_item_id, status, skip_reason')
      .in('plan_item_id', itemIds.length ? itemIds : [segnaposto]);
    if (eEsiti) return res.status(500).json({ errore: 'lettura meal_outcomes: ' + eEsiti.message });

    const { data: rifiutiRighe, error: eRifiuti } = await supabase
      .from('meal_outcomes')
      .select('dish_id')
      .eq('user_id', req.utente.id)
      .eq('status', 'saltato')
      .eq('skip_reason', 'gusto')
      .in('dish_id', dishIds.length ? dishIds : [segnaposto]);
    if (eRifiuti) return res.status(500).json({ errore: 'lettura meal_outcomes (rifiuti): ' + eRifiuti.message });

    const rifiutiGustoPerPiatto = {};
    for (const r of (rifiutiRighe || [])) {
      rifiutiGustoPerPiatto[r.dish_id] = (rifiutiGustoPerPiatto[r.dish_id] || 0) + 1;
    }
    const dishIdDiRiga = {};
    for (const r of righe) dishIdDiRiga[r.id] = r.dish_id;

    const esiti = (esitiRighe || []).map((e) => ({
      plan_item_id: e.plan_item_id,
      status: e.status,
      skip_reason: e.skip_reason,
      rifiuti_gusto: rifiutiGustoPerPiatto[dishIdDiRiga[e.plan_item_id]] || 0,
    }));

    res.json({ ok: true, esiti });
  } catch (e) {
    res.status(500).json({ errore: e.message });
  }
});

app.post('/sostituisci', richiedeAuth, async (req, res) => {
  try {
    const { item_id } = req.body;
    if (!item_id) return res.status(400).json({ errore: 'item_id mancante' });

    if (await giornoBloccatoPerNonPro(supabase, req.utente.id, item_id)) {
      return rispondiServePro(res, 'giorno_bloccato');
    }

    const r = await trovaProposte(supabase, req.utente.id, item_id);
    res.json(r);
  } catch (e) {
    console.error('[sostituisci]', e.message);
    const codice = e.status || (e.message === 'Non autorizzato' ? 403 : 500);
    res.status(codice).json({ errore: e.code || e.message, ...(e.code ? { messaggio: e.message } : {}) });
  }
});

app.post('/sostituisci/applica', richiedeAuth, async (req, res) => {
  try {
    const { item_id, dish_id, portion_g } = req.body;
    if (!item_id || !dish_id) {
      return res.status(400).json({ errore: 'item_id o dish_id mancante' });
    }

    if (await giornoBloccatoPerNonPro(supabase, req.utente.id, item_id)) {
      return rispondiServePro(res, 'giorno_bloccato');
    }

    const r = await applicaSostituzione(
      supabase, req.utente.id, item_id, dish_id, portion_g
    );
    res.json(r);
  } catch (e) {
    console.error('[sostituisci/applica]', e.message);
    const codice = e.status || (e.message === 'Non autorizzato' ? 403 : 500);
    res.status(codice).json({ errore: e.code || e.message, ...(e.code ? { messaggio: e.message } : {}) });
  }
});

app.post('/sposta', richiedeAuth, async (req, res) => {
  try {
    const { item_id, giorno } = req.body;
    if (!item_id || giorno === undefined) {
      return res.status(400).json({ errore: 'item_id o giorno mancante' });
    }

    if (await giornoBloccatoPerNonPro(supabase,req.utente.id,item_id,giorno)) return rispondiServePro(res,'giorno_bloccato');
    const r = await spostaGiorno(supabase, req.utente.id, item_id, giorno);
    res.json(r);
  } catch (e) {
    console.error('[sposta]', e.message);
    const codice = e.status || (e.message === 'Non autorizzato' ? 403 : 500);
    res.status(codice).json({ errore: e.code || e.message, ...(e.code ? { messaggio: e.message } : {}) });
  }
});

app.post('/salta', richiedeAuth, async (req, res) => {
  try {
    const { item_id, annulla } = req.body;
    if (!item_id) return res.status(400).json({ errore: 'item_id mancante' });

    if (await giornoBloccatoPerNonPro(supabase,req.utente.id,item_id)) return rispondiServePro(res,'giorno_bloccato');
    const r = await saltaPasto(supabase, req.utente.id, item_id, annulla === true);
    res.json(r);
  } catch (e) {
    console.error('[salta]', e.message);
    const codice = e.status || (e.message === 'Non autorizzato' ? 403 : 500);
    res.status(codice).json({ errore: e.code || e.message, ...(e.code ? { messaggio: e.message } : {}) });
  }
});

app.get('/piatto/:planItemId', richiedeAuth, async (req, res) => {
  try {
    const { planItemId } = req.params;
    const { data: item, error: errItem } = await supabase
      .from('plan_items')
      .select('id, plan_id, dish_id, portion_g, recipe_snapshot_id, ingredient_grams')
      .eq('id', planItemId)
      .single();
    if (errItem || !item) return res.status(404).json({ errore: 'Piatto non trovato' });

    const { data: piano, error: errPiano } = await supabase
      .from('plans').select('user_id').eq('id', item.plan_id).single();
    if (errPiano || !piano) return res.status(404).json({ errore: 'Piano non trovato' });
    if (piano.user_id !== req.utente.id) return res.status(403).json({ errore: 'Non autorizzato' });

    if (await giornoBloccatoPerNonPro(supabase, req.utente.id, planItemId)) {
      return rispondiServePro(res, 'giorno_bloccato');
    }

    const ingredienti = await ingredientiPiatto(supabase, item.dish_id, item.portion_g, item);
    res.json({ ingredienti });
  } catch (e) {
    console.error('[piatto]', e.message);
    res.status(500).json({ errore: e.message });
  }
});

app.get('/spesa', richiedeAuth, async (req, res) => {
  try {
    const pro = await isPro(req.utente.id);

    // Il giorno gratis e' una proprieta' del piano (scritto al momento
    // della generazione), non dell'utente: va letto dal piano che
    // listaSpesa userebbe - quello indicato in query, o il piu' recente
    // dell'utente se non specificato. Se il plan_id non e' suo, giornoSolo
    // resta null: listaSpesa stessa rifiuta con 'Non autorizzato' piu' sotto.
    let giornoSolo = null;
    if (!pro) {
      const { data: piano, error: errPiano } = req.query.plan_id
        ? await supabase.from('plans').select('id, user_id, giorno_gratis').eq('id', req.query.plan_id).maybeSingle()
        : await supabase.from('plans').select('id, user_id, giorno_gratis')
            .eq('user_id', req.utente.id).order('generated_at', { ascending: false }).limit(1).maybeSingle();
      if (errPiano) throw new Error('lettura plans: ' + errPiano.message);
      if (piano && piano.user_id === req.utente.id) giornoSolo = piano.giorno_gratis;
    }

    const r = await listaSpesa(supabase, req.utente.id, req.query.plan_id, giornoSolo);
    res.json(r);
  } catch (e) {
    console.error('[spesa]', e.message);
    // "Nessun piano trovato" non e' un errore di rete: l'app deve poter
    // distinguerlo (schermata vuota) da un vero problema di connessione
    // (messaggio d'errore) invece di mostrare lo stesso 500 per entrambi.
    const codice = e.message === 'Non autorizzato' ? 403 : e.message === 'Nessun piano trovato' ? 404 : 500;
    const corpo = e.message === 'Nessun piano trovato' ? { errore: 'nessun_piano' } : { errore: e.message };
    res.status(codice).json(corpo);
  }
});

app.get('/dispensa', richiedeAuth, async (req, res) => {
  try {
    res.json({ voci: await dispensa(supabase, req.utente.id) });
  } catch (e) {
    console.error('[dispensa]', e.message);
    res.status(500).json({ errore: e.message });
  }
});

app.post('/dispensa', richiedeAuth, async (req, res) => {
  try {
    const { food_id, presente } = req.body;
    if (!food_id) return res.status(400).json({ errore: 'food_id mancante' });
    res.json(await cambiaDispensa(supabase, req.utente.id, food_id, presente === true));
  } catch (e) {
    console.error('[dispensa]', e.message);
    res.status(500).json({ errore: e.message });
  }
});

// Versione "solo questa settimana" di /dispensa: un food_id fuori dalla
// lista solo per il piano indicato. plan_id lo manda il client (lo ha gia',
// viene dalla stessa GET /spesa) - qui si verifica solo che il piano sia
// davvero suo, stesso controllo di proprieta' usato altrove.
app.post('/spesa/nascondi', richiedeAuth, async (req, res) => {
  try {
    const { food_id, plan_id, nascosto } = req.body || {};
    if (!food_id || !plan_id) return res.status(400).json({ errore: 'food_id o plan_id mancante' });

    const { data: piano, error: errPiano } = await supabase
      .from('plans').select('user_id').eq('id', plan_id).maybeSingle();
    if (errPiano) return res.status(500).json({ errore: 'lettura plans: ' + errPiano.message });
    if (!piano || piano.user_id !== req.utente.id) return res.status(403).json({ errore: 'Non autorizzato' });

    res.json(await nascondiPerSettimana(supabase, req.utente.id, plan_id, food_id, nascosto === true));
  } catch (e) {
    console.error('[spesa/nascondi]', e.message);
    res.status(500).json({ errore: e.message });
  }
});

app.get('/prodotto/:barcode', richiedeAuth, async (req, res) => {
  try {
    const { barcode } = req.params;
    if (!/^\d{8,14}$/.test(barcode)) {
      return res.status(400).json({ errore: 'Codice a barre non valido' });
    }
    const r = await votoBarcode(supabase, barcode, req.query.paese || 'it');
    res.json(r);
  } catch (e) {
    console.error('[prodotto]', e.message);
    res.status(500).json({ errore: e.message });
  }
});

app.get('/marche/:foodId', richiedeAuth, async (req, res) => {
  try {
    const r = await marchePer(
      supabase,
      req.params.foodId,
      req.query.paese || 'italy',
      Number(req.query.quanti) || 5
    );
    res.json(r);
  } catch (e) {
    console.error('[marche]', e.message);
    res.status(500).json({ errore: e.message });
  }
});

app.get('/scelte', richiedeAuth, async (req, res) => {
  try {
    res.json(await sceltePer(supabase, req.utente.id, req.query.paese || 'italy'));
  } catch (e) {
    console.error('[scelte]', e.message);
    res.status(500).json({ errore: e.message });
  }
});

// Hash deterministico di una stringa in un intero a 32 bit non negativo -
// non deve essere crittograficamente robusto, deve solo distribuire bene e
// dare sempre lo stesso numero per lo stesso testo (sha256 troncato, non un
// hash scritto a mano: la qualita' della distribuzione qui conta, altrimenti
// certi user_id finirebbero sempre sulle stesse posizioni).
function hashStabile(testo) {
  return crypto.createHash('sha256').update(testo).digest().readUInt32BE(0);
}

// QUALI DUE INSEGNE RESTANO APERTE per un utente non Pro - decisione
// commerciale, non tecnica, quindi va spiegata qui e non lasciata
// indovinare fra sei mesi. Mai la prima posizione: aprirla regalerebbe la
// risposta ("qual e' la migliore") e toglierebbe ogni motivo di pagare. Mai
// l'ultima: e' scontata ("comunque la peggiore"), non incuriosisce. Le due
// aperte non devono essere adiacenti, altrimenti sembrano un unico blocco
// invece di un assaggio sparso su tutta la classifica. Devono restare LE
// STESSE per la stessa persona ad ogni ricarica - un utente che vede due
// insegne diverse ogni volta pensa a un difetto, non a un limite dichiarato
// - quindi la scelta e' una funzione pura dell'user_id (mai Math.random,
// mai l'ora): stesso utente, stesso numero di insegne valutate, sempre le
// stesse due posizioni.
function posizioniAperte(userId, totale) {
  const candidate = [];
  for (let p = 2; p <= totale - 1; p++) candidate.push(p); // esclude prima e ultima

  if (candidate.length === 0) return [];
  const prima = candidate[hashStabile(`${userId}:1`) % candidate.length];

  const nonAdiacenti = candidate.filter((p) => Math.abs(p - prima) >= 2);
  if (nonAdiacenti.length === 0) return [prima];
  const seconda = nonAdiacenti[hashStabile(`${userId}:2`) % nonAdiacenti.length];

  return [prima, seconda].sort((a, b) => a - b);
}

app.get('/insegne', richiedeAuth, async (req, res) => {
  try {
    const r = await classificaInsegne(supabase, req.query.paese || 'italy');

    // Per i Pro la risposta resta esattamente questa, senza toccarla. Per i
    // non Pro: si vedono TUTTE le insegne, nello stesso ordine - solo il
    // dettaglio sparisce da tutte tranne due, scelte da posizioniAperte().
    // Su una bloccata sparisce anche 'nome', non solo voto/lettera/assi/
    // motivi/criteri: lasciarlo leggibile direbbe comunque chi e' al primo
    // posto - la cosa che vendiamo - e nasconderlo solo nell'app non
    // basterebbe, un curl con lo stesso token lo leggerebbe lo stesso.
    // "Sparisce" vuol dire il campo non c'e' proprio nell'oggetto, non che
    // vale null o stringa vuota - la differenza conta per chi consuma
    // questa risposta. fascia_prezzo/fascia_dettaglio fanno eccezione e
    // restano anche sulle bloccate: e' un'informazione sul prezzo, non sul
    // voto, non c'entra con quello che il Pro sblocca.
    if (!(await isPro(req.utente.id))) {
      const aperte = new Set(posizioniAperte(req.utente.id, r.valutate.length));
      const valutate = r.valutate.map((v) => {
        if (aperte.has(v.posizione)) return { ...v, bloccata: false };
        const { posizione, copertura, fascia_prezzo, fascia_dettaglio } = v;
        return {
          posizione, copertura, bloccata: true,
          fascia_prezzo: fascia_prezzo ?? null,
          ...(fascia_dettaglio ? { fascia_dettaglio } : {}),
        };
      });
      return res.json({
        valutate,
        insufficienti: [],
        insegne_bloccate: valutate.filter((v) => v.bloccata).length,
      });
    }

    res.json(r);
  } catch (e) {
    console.error('[insegne]', e.message);
    res.status(500).json({ errore: e.message });
  }
});

// Blocca o sblocca un piatto: alla prossima generazione resterà dov'è.
app.post('/blocca', richiedeAuth, async (req, res) => {
  try {
    if (!(await isPro(req.utente.id))) return rispondiServePro(res, 'piatto_tenuto');
    res.json(await cambiaBlocco(supabase,req.utente.id,req.body||{}));
  }catch(e){res.status(e.status||500).json({errore:e.code||e.message,messaggio:e.message});}
});

// Peso attuale e andamento delle ultime settimane, per la carta compatta
// nella schermata "You" (il flusso di inserimento resta in Peso.js).
app.get('/peso', richiedeAuth, async (req, res) => {
  try {
    const da = new Date(Date.now() - 42 * 86400000).toISOString().slice(0, 10); // 6 settimane
    const { data, error } = await supabase
      .from('body_measurements')
      .select('measured_on, weight_kg')
      .eq('user_id', req.utente.id)
      .gte('measured_on', da)
      .order('measured_on', { ascending: true });
    if (error) return res.status(500).json({ errore: error.message });

    const misure = data || [];
    if (!misure.length) return res.json({ attuale: null, trend_kg: null, giorni: 0, storico: [] });

    const attuale = Number(misure[misure.length - 1].weight_kg);
    const trend_kg = misure.length >= 2
      ? Math.round((attuale - Number(misure[0].weight_kg)) * 10) / 10
      : null;
    const giorni = misure.length >= 2
      ? Math.round((new Date(misure[misure.length - 1].measured_on) - new Date(misure[0].measured_on)) / 86400000)
      : 0;

    res.json({
      attuale,
      trend_kg,
      giorni,
      storico: misure.map(m => ({ data: m.measured_on, kg: Number(m.weight_kg) })),
    });
  } catch (e) {
    res.status(500).json({ errore: e.message });
  }
});

app.post('/peso', richiedeAuth, async (req, res) => {
  try {
    const kg = Number(req.body && req.body.weight_kg);
    if (!pesoValido(kg)) {
      return res.status(400).json({ errore: 'Peso non valido' });
    }

    const bodyFat = massaGrassa(req.body.body_fat_pct);
    const misura={measured_on:oggiLocale(),weight_kg:kg,body_fat_pct:bodyFat,source:'utente'};
    const preparato=await preparaTarget(supabase,req.utente.id,{misura:{weight_kg:kg,body_fat_pct:bodyFat},conSnapshot:true});
    // Misura e target appartengono alla stessa transazione; una richiesta
    // concorrente viene riconosciuta prima di salvare qualunque modifica.
    const target=await salvaAggiornamentoFabbisogno(supabase,req.utente.id,preparato,{misura});
    res.json({ ok: true, target });
  } catch (e) {
    res.status(e.status || 500).json({ errore: e.message, ...(e.motivo ? { motivo: e.motivo } : {}) });
  }
});

app.post('/calibra', richiedeAuth, async (req, res) => {
  try {
    if (generatoreLocale) return rispondiPython(res, await generatoreLocale.calibra(req.utente.id, req.body));
    const esito = await calibra(supabase, req.utente.id);
    res.json(esito);
  } catch (e) {
    if (generatoreLocale) return res.status(503).json({ errore: 'generatore_locale_non_disponibile' });
    res.status(e.status||500).json({ errore: e.code||e.message, ...(e.code?{messaggio:e.message}:{}) });
  }
});

console.log('[server] file:', __filename);
console.log('[server] avviato', new Date().toLocaleTimeString('it-IT'));

// Di norma il generatore locale risponde solo al Mac. Il telefono sul Wi-Fi si apre con una richiesta esplicita.
const reteLocale = process.env.QUADRIO_GENERATORE_RETE_LOCALE === '1';
const ascolta = generatoreLocale ? [Number(PORT), reteLocale ? '0.0.0.0' : '127.0.0.1'] : [PORT];
app.listen(...ascolta, () => {
  console.log(`\nServer avviato sulla porta ${PORT}`);
});
