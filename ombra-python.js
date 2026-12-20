'use strict';

// Blocco 5, passo 1: confronto "in ombra" con il generatore Python.
//
// Con QUADRIO_GENERATORE_OMBRA=1, dopo che l'utente ha ricevuto il piano del
// generatore vecchio, il backend chiede lo stesso piano al servizio Python
// locale e scrive un confronto in un file locale (una riga JSON per piano).
//   - Il piano Python NON viene salvato e NON entra nella risposta.
//   - Nessuna scrittura su Supabase: il modulo fa solo letture, dopo la risposta.
//   - Se Python e' lento, spento o in errore, l'app non lo nota: l'errore va nel file.
// Spento di default: senza la variabile questo modulo non fa nulla.

const { createHash } = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const { proteineTarget } = require('./fabbisogno');

const VARIABILE = 'QUADRIO_GENERATORE_OMBRA';
const CARTELLA_PREDEFINITA = path.join(__dirname, 'dati', 'ombra'); // `dati/` e' ignorata da git
const NOME_FILE = 'confronti.jsonl';
const LIMITE_MS = 75000; // oltre il timeout del servizio (65 s) e del coordinatore (60 s)
const { attrezziPerPython } = require('./attrezzi');
const DIETE = ['onnivoro', 'vegetariano', 'pescetariano', 'vegano'];

function ombraAcceso(env = process.env) {
  return ['1', 'true'].includes(String(env[VARIABILE] ?? '').trim().toLowerCase());
}

const arrotonda = (x, cifre = 1) => (Number.isFinite(x) ? Number(x.toFixed(cifre)) : null);

// ---------- dal database al profilo del generatore Python ----------

const GIORNI = [1, 2, 3, 4, 5, 6, 7];

// Come calendario.da_dati_vecchi(..., scelta="tutti") e campi_profilo().
function calendarioPerPython({ pasti_casa: casa, cook_days, lunch_away }) {
  const cucina = cook_days ?? GIORNI;
  if (!Array.isArray(cucina) || cucina.some(g => !GIORNI.includes(g)) || new Set(cucina).size !== cucina.length)
    return { motivo: 'cook_days non valido' };
  const dizionario = v => v != null && typeof v === 'object' && !Array.isArray(v);
  if (casa == null) {
    if (lunch_away != null && typeof lunch_away !== 'boolean') return { motivo: 'lunch_away non valido' };
  } else if (!dizionario(casa) || Object.keys(casa).length !== 7 || GIORNI.some(g => {
    const r = casa[g];
    return !dizionario(r) || Object.keys(r).length !== 2 || typeof r.pranzo !== 'boolean' || typeof r.cena !== 'boolean';
  })) return { motivo: 'pasti_casa incompleto o non valido' };

  const giorni_cucina = (cucina.length ? cucina : GIORNI).filter(g => !casa || casa[g].cena);
  const pranzo_fuori_giorni = GIORNI.filter(g => casa ? !casa[g].pranzo : lunch_away);
  const stati = Object.fromEntries(GIORNI.map(g => [g, {
    colazione: 'a_casa', pranzo: pranzo_fuori_giorni.includes(g) ? 'da_portare' : 'a_casa', cena: 'a_casa',
  }]));
  return { calendario: { scelta: 'tutti', stati, giorni_cucina },
    pranzo_fuori_giorni, pranzo_fuori: pranzo_fuori_giorni.length > 0, giorni_cucina };
}

function confrontoCalendario(utente, { calendario }) {
  if (!calendario) return { calendario: null, equivalenza: null };
  const { stati, giorni_cucina } = calendario;
  const pranzi = GIORNI.filter(g => stati[g].pranzo === 'da_portare');
  // genera.js 1654-1665 e cucinaOggi: Node ignora il flag della cena.
  const cucinaNode = utente.cook_days?.length ? utente.cook_days : GIORNI;
  const pranziNode = GIORNI.filter(g => utente.pasti_casa
    ? utente.pasti_casa[g].pranzo === false : Boolean(utente.lunch_away));
  const motivi = [];
  if (pranzi.length !== pranziNode.length || pranzi.some(g => !pranziNode.includes(g)))
    motivi.push('I giorni dei pranzi da portare differiscono tra Node e Python.');
  if (!giorni_cucina.length) motivi.push('Le cene fuori non lasciano giorni di cucina a Python.');
  else if (cucinaNode.some(g => !giorni_cucina.includes(g)))
    motivi.push('Le cene fuori riducono i giorni di cucina solo in Python.');
  return {
    calendario: { pranzi_da_portare: pranzi.length, cene_con_cucina: giorni_cucina.length, giorni_cucina },
    equivalenza: {
      node: { pranzi_da_portare: pranziNode.length, cene_con_cucina: cucinaNode.length, giorni_cucina: cucinaNode },
      confronto_equivalente: !motivi.length, motivo_non_equivalente: motivi,
    },
  };
}

function vincoliPerPython(righe, perApp) {
  const vincoli = [];
  const motivi = [];
  for (const r of righe || []) {
    const tipo = perApp && !['allergia', 'intolleranza', 'non_gradito'].includes(r.kind) ? 'altro' : r.kind;
    const severita = perApp && !(r.kind === 'non_gradito' && r.severity === 'preferibile') ? 'assoluto' : r.severity;
    const riferimento = r.food_id ? { alimento: r.food_id } : r.categoria ? { categoria: r.categoria } : null;
    if (perApp && !riferimento && severita === 'preferibile') continue;
    if (!['allergia', 'intolleranza', 'non_gradito', ...(perApp ? ['altro'] : [])].includes(tipo) ||
        !['assoluto', 'preferibile'].includes(severita) || !riferimento || (perApp && r.food_id && r.categoria)) {
      motivi.push(`vincolo non rappresentabile: ${r.subject ?? '(vuoto)'}`);
      continue;
    }
    vincoli.push({ tipo, severita, ...riferimento });
  }
  return { vincoli, motivi };
}

// dati = { utente, peso_kg, minuti_forza, vincoli (righe user_constraints), target ({kcal}), adesso }
function profiloPerPython(dati, { perApp = false } = {}) {
  const { utente, peso_kg, minuti_forza = 0, target, adesso = new Date() } = dati;
  const motivi = [];
  if (!utente) return { motivi: ['utente non letto'] };
  if (!Number.isFinite(Number(peso_kg)) || !(Number(peso_kg) > 0)) motivi.push('peso non letto');
  if (!target || !(Number(target.kcal) > 0)) motivi.push('target calorico non letto');
  if (!DIETE.includes(utente.diet)) motivi.push(`dieta non rappresentabile: ${utente.diet}`);
  if (!['M', 'F'].includes(utente.sex)) motivi.push('sesso non letto');
  const eta = adesso.getFullYear() - Number(utente.birth_year);
  if (!Number.isFinite(eta) || eta <= 0) motivi.push('anno di nascita non letto');
  const perimetro = [['eta', eta, 18, 100], ['peso_kg', Number(peso_kg), 40, 220], ['altezza_cm', Number(utente.height_cm), 140, 210], ['kcal', Number(target?.kcal), 1200, 5000]];
  for (const [nome, valore, minimo, massimo] of perApp ? [] : perimetro) {
    if (Number.isFinite(valore) && (valore < minimo || valore > massimo)) motivi.push(`${nome} fuori dal perimetro di Python (${minimo}-${massimo}): ${valore}`);
  }
  const attrezzi = attrezziPerPython(utente.attrezzi);
  if (attrezzi.motivo) motivi.push(attrezzi.motivo);
  const campi = calendarioPerPython(utente);
  if (campi.motivo) motivi.push(campi.motivo);
  const { vincoli, motivi: motiviVincoli } = vincoliPerPython(dati.vincoli, perApp);
  motivi.push(...motiviVincoli);
  const confronto = confrontoCalendario(utente, campi);
  if (motivi.length) return { motivi, confronto };
  const kcal = Number(target.kcal);
  const profilo = {
    sesso: utente.sex, eta, altezza_cm: Number(utente.height_cm), peso_kg: Number(peso_kg), kcal,
    forza_min_settimana: Number(minuti_forza) || 0, dieta: utente.diet, vincoli,
    cena_min: Number(utente.evening_minutes) || 45, ...campi,
    attrezzi: attrezzi.attrezzi, // NULL = non ha risposto: piano cottura e forno, come prima
  };
  const protein_g_min = proteineTarget({ peso: profilo.peso_kg, altezzaCm: profilo.altezza_cm, minutiForza: profilo.forza_min_settimana });
  return { profilo, kcal, protein_g_min, motivi: [], confronto };
}

// Liste ordinate con chiave unica, anche oltre il limite di PostgREST.
async function tutteLeRighe(query) {
  const data = [];
  const dimensione = 500;
  for (;;) {
    const pagina = await query().range(data.length, data.length + dimensione - 1);
    if (pagina.error) return pagina;
    data.push(...pagina.data);
    if (pagina.data.length < dimensione) return { data };
  }
}

// Solo letture. Stesse tabelle e stesse regole di ordinamento del generatore vecchio.
async function raccogliDatiUtente(client, userId, { perApp = false } = {}) {
  const campiUtente = 'sex, birth_year, height_cm, cook_days, lunch_away, pasti_casa, evening_minutes, household_size, diet, attrezzi';
  const letture = await Promise.all([
    client.from('users').select(perApp ? campiUtente + ', goal' : campiUtente).eq('id', userId).maybeSingle(),
    client.from('body_measurements').select(perApp ? 'weight_kg, body_fat_pct' : 'weight_kg').eq('user_id', userId).order('measured_on', { ascending: false }).order('id', { ascending: false }).limit(1).maybeSingle(),
    tutteLeRighe(() => client.from('training_sessions').select('activity, minutes_per_week').eq('user_id', userId).order('id')),
    tutteLeRighe(() => client.from('user_constraints').select('kind, subject, severity, food_id, categoria').eq('user_id', userId).order('declared_at').order('id')),
    client.from('energy_targets').select(perApp ? 'id, kcal, protein_g_min, tdee_predetto' : 'id, kcal, protein_g_min').eq('user_id', userId).order('computed_at', { ascending: false }).order('id', { ascending: false }).limit(1).maybeSingle(),
  ]);
  for (const { error } of letture) if (error) throw new Error(error.message);
  const [utente, misura, allenamenti, vincoli, target] = letture.map(l => l.data);
  return {
    utente, peso_kg: misura?.weight_kg, target, vincoli: vincoli || [],
    minuti_forza: (allenamenti || []).filter(s => s.activity === 'pesi').reduce((t, s) => t + Number(s.minutes_per_week || 0), 0),
    ...(perApp ? {
      body_fat_pct: misura?.body_fat_pct,
      attivita_ore_giorno: (allenamenti || []).reduce((t, s) => t + Number(s.minutes_per_week || 0), 0) / 420,
    } : {}),
  };
}

// ---------- il confronto ----------

function riepilogoPython(risposta) {
  const giorni = Array.isArray(risposta?.giorni) ? risposta.giorni : [];
  const media = campo => {
    const valori = giorni.map(g => Number(g.totali?.[campo])).filter(Number.isFinite);
    return valori.length === giorni.length && valori.length ? arrotonda(valori.reduce((a, b) => a + b, 0) / valori.length) : null;
  };
  const piatti = new Set();
  for (const g of giorni) for (const p of g.pasti || []) for (const d of p.piatti || []) if (d.dish_id) piatti.add(d.dish_id);
  const trovato = risposta?.esito === 'piano' && giorni.length === 7;
  const avvisi = (risposta?.avvisi || []).map(a => (typeof a === 'string' ? a : a.frase || a.campo || '?'));
  return {
    trovato, esito: risposta?.esito ?? null, ricerca_esaurita: risposta?.ricerca_esaurita ?? null,
    gradino: risposta?.gradino?.id ?? null, tempo_ms: arrotonda(risposta?.tempo_ms),
    avvisi: [...new Set(avvisi)], avvisi_n: avvisi.length, // le frasi uguali si ripetono: elenco senza doppioni e totale
    concessioni: risposta?.concessioni?.length ?? null,
    kcal_media_giorno: trovato ? media('kcal') : null,
    proteine_media_giorno: trovato ? media('proteine_g') : null,
    piatti_distinti: trovato ? piatti.size : null,
  };
}

// `vecchio` e' il risultato di generaESalva; `dettaglio` (facoltativo) porta calorie e proteine
// quando il chiamante le ha (nel banco, non in produzione: il risultato salvato non le include).
// Le concessioni del vecchio generatore sono di due tipi: gli allentamenti veri (hanno un gradino:
// ripetizione del piatto, tempi, voto salute...) e le segnalazioni (gradino null: la cena non ha il
// gruppo proteico pianificato, un gruppo supera la quota massima, giornata senza un ruolo), che
// `genera.js` registra sempre, a qualsiasi gradino. Contarle insieme fa sembrare che il vecchio abbia
// ceduto su regole che non ha allentato. `concessioni` resta il totale, col nome di sempre.
function contaConcessioni(concessioni) {
  if (!Array.isArray(concessioni)) {
    return { concessioni: null, allentamenti_veri: null, segnalazioni: null, deviazione_sequenza: null, sforamento_tetto: null, violazioni_massimi: null, altre_segnalazioni: null };
  }
  const segnalazioni = concessioni.filter(c => c?.gradino === null || c?.gradino === undefined);
  const quante = tipo => segnalazioni.filter(c => c.tipo === tipo).length;
  const deviazione_sequenza = quante('deviazione_sequenza');
  const sforamento_tetto = quante('sforamento_tetto');
  return {
    concessioni: concessioni.length,
    allentamenti_veri: concessioni.length - segnalazioni.length,
    segnalazioni: segnalazioni.length,
    deviazione_sequenza, sforamento_tetto,
    violazioni_massimi: sforamento_tetto, // regola rotta, non avviso: nel vecchio generatore i massimi delle quote non sono un vincolo duro (genera.js ~3023)
    altre_segnalazioni: segnalazioni.length - deviazione_sequenza - sforamento_tetto,
  };
}

function riepilogoVecchio(vecchio, dettaglio) {
  const ids = Array.isArray(vecchio?.dish_ids) ? vecchio.dish_ids : null;
  return {
    gradino: vecchio?.gradino ?? null, ...contaConcessioni(vecchio?.concessioni),
    giorni_conformi: vecchio?.giorni_conformi ?? null,
    piatti_distinti: ids ? new Set(ids).size : (dettaglio?.piatti_distinti ?? null),
    kcal_media_giorno: dettaglio?.kcal_media_giorno ?? null,
    proteine_media_giorno: dettaglio?.proteine_media_giorno ?? null,
    tempo_ms: dettaglio?.tempo_ms ?? null,
  };
}

function impronta(userId) {
  return createHash('sha256').update(String(userId)).digest('hex').slice(0, 12); // mai l'id vero nel file
}

// ---------- la pianificazione, che non deve mai disturbare ----------

async function richiediPiano({ servizio, seme, kcal, protein_g_min, profilo, fotografia, fotografia_sha256, limiteMs = LIMITE_MS }) {
  const richiesta = { operazione: 'genera', seme, kcal, protein_g_min, profilo, fotografia, fotografia_sha256, prepara_sostituzioni: false };
  let scaduto;
  try {
    return await Promise.race([
      servizio().richiedi(richiesta),
      new Promise((_, rifiuta) => { scaduto = setTimeout(() => rifiuta(new Error('Python oltre il limite di tempo del confronto')), limiteMs); }),
    ]);
  } finally {
    clearTimeout(scaduto);
  }
}

function creaOmbra({
  servizio, leggiDati, fotografia, fotografia_sha256, cartella = CARTELLA_PREDEFINITA,
  adesso = () => new Date(), limiteMs = LIMITE_MS, maxInAttesa = 1,
}) {
  const file = path.join(cartella, NOME_FILE);
  let attivi = 0;
  let catena = Promise.resolve(); // un confronto alla volta: il limite di tempo parte quando tocca a lui, non in coda

  async function scrivi(riga) {
    try {
      await fs.promises.mkdir(cartella, { recursive: true });
      // Anche un errore SQL o un motivo di salto può riportare l'id in chiaro.
      const uuid = /[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}/gi;
      const testo = JSON.stringify(riga).replace(uuid, id => impronta(id.toLowerCase()));
      await fs.promises.appendFile(file, testo + '\n');
    } catch (e) {
      console.warn('[ombra] confronto non scritto:', e.message);
    }
  }

  async function lavora({ userId, vecchio, dettaglioVecchio, sorgente, seme }) {
    const inizio = Date.now();
    const base = { ts: adesso().toISOString(), utente: impronta(userId), sorgente, seme,
      catalogo: { file: path.basename(String(fotografia)), sha256: fotografia_sha256 },
      vecchio: riepilogoVecchio(vecchio, dettaglioVecchio) };

    try {
      const dati = await leggiDati(userId);
      const { profilo, kcal, protein_g_min, motivi, confronto } = profiloPerPython({ ...dati, adesso: adesso() });
      Object.assign(base, confronto);
      if (motivi.length) return await scrivi({ ...base, saltato: motivi });
      const risposta = await richiediPiano({ servizio, seme, kcal, protein_g_min, profilo, fotografia, fotografia_sha256, limiteMs });
      await scrivi({ ...base, kcal, protein_g_min, attrezzi: profilo.attrezzi, python: riepilogoPython(risposta), attesa_ms: Date.now() - inizio, errore: null });
    } catch (e) {
      await scrivi({ ...base, attesa_ms: Date.now() - inizio, errore: { tipo: e.name || 'Error', messaggio: String(e.message).slice(0, 160) } });
    }
  }

  // Ritorna subito (la ricerca parte dopo la risposta all'utente). La promessa restituita
  // non fallisce mai e serve solo ai test.
  function pianifica(contesto) {
    try {
      if (!Number.isInteger(contesto?.seme) || contesto.seme < 0 || contesto.seme > 0xffffffff) return Promise.resolve();
      if (attivi > maxInAttesa) { // un confronto in corso e uno in coda: gli altri non si accodano
        return scrivi({ ts: adesso().toISOString(), utente: impronta(contesto.userId), sorgente: contesto.sorgente, seme: contesto.seme, saltato: ['coda del confronto piena'] });
      }
      attivi += 1;
      const lavoro = catena.then(() => new Promise(resolve => setImmediate(resolve))).then(() => lavora(contesto)).catch(() => {}).finally(() => { attivi -= 1; });
      catena = lavoro;
      return lavoro;
    } catch {
      return Promise.resolve();
    }
  }
  return { pianifica, file };
}

// Python parte con priorita' bassa (`nice -n 10`): il confronto non deve rubare processore al backend.
function avviaConPrioritaBassa(spawn = require('node:child_process').spawn) {
  return (comando, argomenti, opzioni) => spawn('nice', ['-n', '10', comando, ...argomenti], opzioni);
}

const SPENTA = { pianifica: () => Promise.resolve(), file: null, acceso: false };

// Spenta: nessun processo, nessuna lettura, nessun file. Accesa: il servizio Python parte alla
// prima richiesta, con priorita' bassa (`nice`) per non rubare processore al backend.
function creaOmbraDaAmbiente({ client, env = process.env, creaServizio } = {}) {
  if (!ombraAcceso(env)) return SPENTA;
  const { createHash: hash } = require('node:crypto');
  let fotografia;
  let sha;
  let servizio;
  try {
    fotografia = require('./banco/catalogo-corrente').fotografiaCorrente();
    sha = hash('sha256').update(fs.readFileSync(fotografia)).digest('hex');
  } catch (e) {
    console.warn('[ombra] disattivata, fotografia non leggibile:', e.message);
    return SPENTA;
  }
  const ottieni = () => servizio ??= (creaServizio ? creaServizio() : (() => {
    const { ServizioPythonLocale } = require('./servizio-python-locale');
    return new ServizioPythonLocale({ avvia: avviaConPrioritaBassa() });
  })());
  const ombra = creaOmbra({ servizio: ottieni, leggiDati: id => raccogliDatiUtente(client, id), fotografia, fotografia_sha256: sha,
    cartella: env.QUADRIO_OMBRA_CARTELLA || CARTELLA_PREDEFINITA });
  return { ...ombra, acceso: true };
}

module.exports = {
  richiediPiano, VARIABILE, ombraAcceso, profiloPerPython, raccogliDatiUtente, riepilogoPython, riepilogoVecchio,
  impronta, contaConcessioni, creaOmbra, creaOmbraDaAmbiente, avviaConPrioritaBassa, SPENTA,
};
