'use strict';

const { createHash, randomBytes, randomUUID } = require('node:crypto');
const { existsSync, readFileSync } = require('node:fs');
const { join } = require('node:path');
const { profiloPerPython, raccogliDatiUtente } = require('./ombra-python');
const { ServizioPythonLocale } = require('./servizio-python-locale');
const { creaArchivioLocale } = require('./archivio-generatore-locale');
const { dataLocale, finestraCalibrazione } = require('./date-locali');
const { interno, calendarioDi, blocchiDi, portate, storicoDa } = require('./piano-locale');
const { calcolaBMR, applicaObiettivo } = require('./fabbisogno');

const OBIETTIVI = new Map([
  ['dimagrire', 'dimagrimento'], ['dimagrimento', 'dimagrimento'],
  ['mantenere', 'mantenimento'], ['mantenimento', 'mantenimento'],
  ['aumentare', 'massa'], ['massa', 'massa'],
]);

const OPERAZIONI = ['genera', 'cambia_pasto', 'imposta_sgarro'];
const CAMPI_PROFILO = ['budget_fascia', 'budget_settimanale_eur', 'testo_other'];
const CAMPI_RICHIESTA = ['sostenibili', 'riuso_ingredienti', 'bloccati', 'storico_esiti'];
const CAMPI_CAMBIO = ['piano_corrente', 'oggi', 'giorno', 'giorni', 'pasto', 'nuovo_stato'];

const acceso = (env = process.env) => env.QUADRIO_GENERATORE_PYTHON === '1';

function fetchSolaLettura(fetch = globalThis.fetch) {
  return async (risorsa, opzioni) => {
    const metodo = (opzioni?.method ?? risorsa.method ?? 'GET').toUpperCase();
    if (metodo !== 'GET' && metodo !== 'HEAD') throw new Error('Supabase in sola lettura');
    return fetch(risorsa, opzioni);
  };
}

function campiPresenti(origine, campi) {
  return Object.fromEntries(campi.filter(k => Object.hasOwn(origine, k)).map(k => [k, origine[k]]));
}

// Ogni portata, anche la colazione composta, riceve un identificativo che resta
// lo stesso quando viene bloccata, saltata, spostata o sostituita.
function conIdentificativi(risultato) {
  const piano = risultato.piano ?? risultato;
  const conPasti = g => (g.pasti ? { ...g, pasti: g.pasti.map(m => (m.piatti ? {
    ...m, piatti: m.piatti.map(d => ({ ...d, plan_item_id: d.plan_item_id ?? randomUUID() })),
  } : m)) } : g);
  const copia = { ...piano, ...(piano.giorni ? { giorni: piano.giorni.map(conPasti) } : {}) };
  return risultato.piano ? { ...risultato, piano: copia } : copia;
}

const giornoCorrente = data => data.getDay() || 7;

function lunediDi(data) {
  const giorno = new Date(data);
  giorno.setDate(giorno.getDate() - (giornoCorrente(data) - 1));
  return dataLocale(giorno);
}

// Rigenerando la stessa settimana, i piatti tenuti restano dove sono.
function tenutiPrecedenti(memoria, utente, data) {
  const id = memoria.ultimoPiano(utente);
  const piano = id && interno(memoria.leggiPiano(utente, id));
  return piano?.inizio_settimana === lunediDi(data) ? piano : null;
}

// Riporta sul piano nuovo identificativo, blocco e salto dei piatti rimasti al loro
// posto: tutti dopo un cambio, solo quelli tenuti dopo una nuova generazione.
const SEGNI = ['plan_item_id', 'bloccato', 'stato', 'ripristino_salto', 'spostato_da_giorno', 'sostituito_da_dish_id'];
function riportaSegni(risultato, precedente, soloTenuti) {
  const chiave = x => [x.giorno.giorno, x.pasto.id, x.piatto.dish_id].join('|');
  const prima = new Map([...portate(precedente)].filter(x => !soloTenuti || x.piatto.bloccato === true)
    .map(x => [chiave(x), x.piatto]));
  for (const x of portate(interno(risultato))) {
    const vecchio = prima.get(chiave(x));
    if (vecchio) Object.assign(x.piatto, campiPresenti(vecchio, soloTenuti ? ['plan_item_id', 'bloccato'] : SEGNI));
  }
}

// Le scelte fatte alla generazione, da ripassare al generatore per ogni modifica.
const CAMPI_CONTESTO = ['budget_fascia', 'budget_settimanale_eur', 'testo_other', 'calendario', 'pasti_scelti',
  'attivita_ore_giorno', 'obiettivo', 'vincoli'];

function erroreInput(dettaglio) {
  return { esito: 'errore_input', motivo: {
    codice: 'INPUT_NON_VALIDO', dettaglio,
    frase: 'Controlla i dati inviati per il piano.',
    frase_en: 'Please check the data you sent for the meal plan.',
  } };
}

function statoRisposta(risultato) {
  if (risultato.esito === 'errore_input') return 400;
  if (risultato.esito !== 'nessun_piano') return 200;
  const { stato_ricerca } = risultato;
  const motivo = risultato.motivo ?? {};
  const codice = motivo.codice_app ?? motivo.codice;
  if (stato_ricerca === 'impossibilita_dimostrata' || motivo.minimo_dimostrato === true ||
      ['impossibilita_dimostrata', 'impossibile_capacita'].includes(motivo.chiusura) ||
      ['VINCOLI_INCOMPATIBILI', 'SOSTENIBILI_INCOMPATIBILI', 'BUDGET_TROPPO_BASSO',
        'CALORIE_NON_RAGGIUNGIBILI_PASTI_SCELTI', 'GRAVE_SOTTOPESO_MEDICO'].includes(codice)) return 422;
  return 503;
}

function rispondi(risultato) {
  if (risultato?.esito === 'errore_richiesta') {
    if (!['ValueError', 'TypeError', 'KeyError'].includes(risultato.tipo)) {
      throw new Error('Il servizio Python locale non ha completato la richiesta');
    }
    return { ...risultato, ...erroreInput(risultato.messaggio) };
  }
  if (['impossibile', 'nessun_piano'].includes(risultato?.esito)) {
    const esito = { ...risultato, esito: 'nessun_piano' };
    const certa = statoRisposta(esito) === 422;
    const motivo = risultato.motivo ?? {};
    esito.motivo = { ...motivo,
      codice: motivo.codice ?? (certa ? 'PIANO_IMPOSSIBILE' : 'ricerca_non_conclusa'),
      frase: motivo.frase ?? (certa ? 'Con queste scelte non possiamo preparare un piano.' : 'Non abbiamo potuto confermare un piano.'),
      frase_en: motivo.frase_en ?? (certa ? 'We cannot make a meal plan with these choices.' : 'We could not confirm a meal plan.'),
    };
    return esito;
  }
  if (['piano', 'errore_input', 'calibrazione', 'profilo_valido'].includes(risultato?.esito)) return risultato;
  throw new Error('Risposta del generatore locale non riconosciuta');
}

function preparaProfilo(dati, corpo, adesso) {
  const conversione = profiloPerPython({ ...dati, adesso }, { perApp: true });
  if (!conversione.profilo) return erroreInput(conversione.motivi);
  const { profilo } = conversione;
  const obiettivo = corpo.obiettivo ?? dati.utente.goal;
  const goal = OBIETTIVI.get(obiettivo);
  const attivita = Object.hasOwn(corpo, 'attivita_ore_giorno') ? corpo.attivita_ore_giorno : dati.attivita_ore_giorno ?? 0;
  if (!goal || typeof attivita !== 'number' || !Number.isFinite(attivita) || attivita < 0 ||
      (Object.hasOwn(corpo, 'vincoli') && !Array.isArray(corpo.vincoli))) {
    return erroreInput('obiettivo, attivita_ore_giorno o vincoli non validi');
  }
  if (Object.hasOwn(corpo, 'calendario')) {
    if (!corpo.calendario || typeof corpo.calendario !== 'object' || Array.isArray(corpo.calendario)) {
      return erroreInput('calendario non valido');
    }
    profilo.calendario = { ...corpo.calendario };
  }
  if (Object.hasOwn(corpo, 'pasti_scelti')) profilo.calendario.scelta = corpo.pasti_scelti;
  Object.assign(profilo, campiPresenti(corpo, CAMPI_PROFILO), {
    attivita_ore_giorno: attivita, obiettivo, household_size: Number(dati.utente.household_size) || 1,
    vincoli: [...profilo.vincoli, ...(corpo.vincoli ?? [])],
  });
  const { valore: basale } = calcolaBMR({
    peso: profilo.peso_kg, altezza: profilo.altezza_cm, eta: profilo.eta, sesso: profilo.sesso,
    bodyFatPct: Number(dati.body_fat_pct),
  });
  const tdee = Number(dati.target.tdee_predetto);
  if (goal !== OBIETTIVI.get(dati.utente.goal) && tdee > 0) {
    profilo.kcal = applicaObiettivo(tdee, basale, profilo.peso_kg, goal).kcal;
  }
  return { profilo, goal, basale, protein_g_min: conversione.protein_g_min };
}

function kcalDopoCalibrazione(preparato, target, calibrazione) {
  if (target.id && calibrazione?.target === target.id && calibrazione.obiettivo === preparato.goal &&
      calibrazione.kcal >= preparato.basale) return calibrazione.kcal;
  return preparato.profilo.kcal;
}

async function pesatePerPython(client, utente, adesso) {
  const { da, oggi } = finestraCalibrazione(adesso);
  const { data, error } = await client.from('body_measurements').select('measured_on, weight_kg')
    .eq('user_id', utente).gte('measured_on', da).lte('measured_on', oggi).order('measured_on').order('id');
  if (error) throw new Error('lettura pesate per la calibrazione: ' + error.message);
  return data.map(r => ({ data: r.measured_on, kg: r.weight_kg }));
}

function creaGeneratoreApp({
  client, env = process.env, servizio, fotografia, archivio, adesso = () => new Date(),
  leggiDati = id => raccogliDatiUtente(client, id, { perApp: true }),
  // I «non mi piace» dati finora con il generatore vecchio contano anche qui.
  leggiSaltati = async id => (client ? (await require('./genera').caricaEsiti(client, id)).saltati : {}),
  leggiPesate = (id, data) => pesatePerPython(client, id, data),
} = {}) {
  if (!acceso(env)) return null;
  const salvaLocale = env.QUADRIO_GENERATORE_SALVA_LOCALE === '1';
  const percorso = join(__dirname, 'dati', 'generatore-locale', 'archivio.sqlite');
  const memoria = () => archivio ??= creaArchivioLocale(percorso);
  const correzione = utente => (archivio || existsSync(percorso)) ? memoria().calibrazione(utente) : undefined;
  const invia = async richiesta => rispondi(await (servizio ??= new ServizioPythonLocale()).richiedi(richiesta));
  function catalogo() {
    if (!fotografia) {
      const file = require('./banco/catalogo-corrente').fotografiaCorrente();
      fotografia = { fotografia: file, fotografia_sha256: createHash('sha256').update(readFileSync(file)).digest('hex') };
    }
    return fotografia;
  }

  async function storico(utente) {
    const vecchi = Object.entries(await leggiSaltati(utente))
      .flatMap(([dish_id, n]) => Array(n).fill({ dish_id, esito: 'non_piaciuto' }));
    return [...vecchi, ...storicoDa(memoria().esitiUtente(utente))];
  }

  // In locale l'ingresso non arriva a Supabase: finche' la persona non lo rifa', valgono i dati dichiarati li'.
  // Le esclusioni si sommano: nel dubbio una in piu', mai una in meno.
  const conIngresso = (dati, ingresso) => (ingresso
    ? { ...ingresso, vincoli: [...ingresso.vincoli, ...(dati.vincoli ?? [])] } : dati);
  function ingressoSalvato(utente) {
    const id = salvaLocale ? memoria().ultimoPiano(utente) : null;
    return id ? memoria().statoPiano(utente, id).contesto?.dati_onboarding ?? null : null;
  }

  return {
    storico,
    async verificaProfilo(profilo) {
      return invia({ operazione: 'controlla_profilo', profilo });
    },
    async genera(utente, corpo = {}, datiOnboarding) {
      if (!corpo || typeof corpo !== 'object' || Array.isArray(corpo)) {
        return { ...erroreInput('Serve un oggetto JSON'), salvato: false };
      }
      const operazione = corpo.operazione ?? 'genera';
      if (!OPERAZIONI.includes(operazione) || (datiOnboarding && operazione !== 'genera')) {
        return { ...erroreInput('operazione non valida'), salvato: false };
      }
      if (operazione !== 'genera' && salvaLocale) {
        // Un cambio parte dalle scelte con cui la settimana e' nata.
        const id = memoria().ultimoPiano(utente);
        corpo = { ...(id ? memoria().statoPiano(utente, id).contesto?.corpo : {}), ...corpo };
      }
      const ingresso = datiOnboarding ?? ingressoSalvato(utente);
      const dati = datiOnboarding ?? conIngresso(await leggiDati(utente), ingresso);
      const preparato = preparaProfilo(dati, corpo, adesso());
      if (preparato.esito) return { ...preparato, salvato: false };
      const { profilo, protein_g_min } = preparato;
      const copertura = corpo.piano_corrente?.copertura;
      const kcal = operazione === 'genera'
        ? kcalDopoCalibrazione(preparato, dati.target, datiOnboarding ? undefined : correzione(utente))
        : (copertura?.D > 0 ? Math.round(copertura.target_coperto_kcal / copertura.D) : profilo.kcal);
      const richiesta = {
        operazione, ...catalogo(), profilo: { ...profilo, kcal }, kcal, protein_g_min,
        ...campiPresenti(corpo, CAMPI_RICHIESTA),
      };
      if (operazione === 'genera') {
        richiesta.seme = corpo.seme ?? randomBytes(4).readUInt32BE();
        richiesta.prepara_sostituzioni = false;
        if (corpo.mantieni_bloccati === false) delete richiesta.bloccati;
      }
      let precedente = null;
      if (salvaLocale && operazione !== 'genera') {
        precedente = Array.isArray(corpo.piano_corrente?.giorni) ? corpo.piano_corrente : null;
      }
      else if (salvaLocale && !datiOnboarding && corpo.mantieni_bloccati !== false) {
        precedente = tenutiPrecedenti(memoria(), utente, adesso());
      }
      if (precedente && !Object.hasOwn(richiesta, 'bloccati')) {
        const tenuti = blocchiDi(precedente);
        if (tenuti.length) richiesta.bloccati = tenuti;
      }
      if (salvaLocale && !Object.hasOwn(richiesta, 'storico_esiti')) {
        const esiti = await storico(utente);
        if (esiti.length) richiesta.storico_esiti = esiti;
      }
      if (operazione !== 'genera') {
        Object.assign(richiesta, campiPresenti(corpo, CAMPI_CAMBIO));
      }
      const risultato = await invia(richiesta);
      if (risultato.esito !== 'piano' || !salvaLocale) return { ...risultato, salvato: false };
      const data = adesso();
      const salvato = conIdentificativi(risultato);
      if (precedente) riportaSegni(salvato, precedente, operazione === 'genera');
      const id_locale = memoria().salvaPiano(utente, salvato, {
        corpo: campiPresenti(corpo, CAMPI_CONTESTO), kcal, protein_g_min, seme: richiesta.seme ?? null,
        sostenibili: richiesta.sostenibili ?? false, giorno_gratis: giornoCorrente(data),
        dati_onboarding: ingresso,
      });
      return { ...salvato, salvato: true, id_locale };
    },
    async calibra(utente, corpo = {}) {
      if (!corpo || typeof corpo !== 'object' || Array.isArray(corpo)) return erroreInput('Serve un oggetto JSON');
      const data = adesso();
      const dati = await leggiDati(utente);
      const preparato = preparaProfilo(dati, corpo, data);
      if (preparato.esito) return preparato;
      const pesate = await leggiPesate(utente, data);
      const db = memoria();
      const riserva = db.riservaCalibrazione(utente, data.getTime());
      if (!riserva) {
        return { esito: 'calibrazione', codice: 'NESSUNA_CORREZIONE_TROPPO_PRESTO', correzione: false,
          frase: 'La calibrazione può essere eseguita una volta ogni sette giorni.',
          frase_en: 'Calibration can run once every seven days.' };
      }
      try {
        const { id, precedente } = riserva;
        const kcal = kcalDopoCalibrazione(preparato, dati.target, precedente);
        const risultato = await invia({
          operazione: 'calibra', profilo: preparato.profilo, pesate, kcal, basale_kcal: preparato.basale,
          ultima_correzione: precedente.ultima_correzione,
        });
        if (risultato.codice === 'CALIBRAZIONE_APPLICATA' && !db.registraCorrezione(
          utente, id, data.getTime(), dataLocale(data), dati.target.id ?? null, preparato.goal, risultato.kcal,
        )) throw new Error('Calibrazione locale non confermata');
        return risultato;
      } finally {
        db.liberaCalibrazione(utente, riserva.id);
      }
    },
    archivio: memoria,
    // Sostituzioni: il servizio risponde con esiti suoi, che qui passano come sono.
    richiedi: richiesta => (servizio ??= new ServizioPythonLocale()).richiedi(richiesta),
    // La richiesta al generatore per controllare una modifica: dati e vincoli di
    // ADESSO, scelte e calorie di quando il piano e' nato.
    async richiestaModifica(utente, contesto, salvato) {
      const piano = interno(salvato);
      const dati = conIngresso(await leggiDati(utente), contesto.dati_onboarding);
      const preparato = preparaProfilo(dati, contesto.corpo, adesso());
      if (preparato.esito) return preparato;
      const profilo = { ...preparato.profilo, kcal: contesto.kcal };
      // Il calendario con cui la settimana e' nata: dice al giudice se un pasto e' stato tolto dopo.
      const calendario_origine = structuredClone(profilo.calendario);
      profilo.calendario = calendarioDi(profilo.calendario, piano.copertura);
      if (piano.diagnostica?.spuntini_aggiunti) profilo._spuntini_pasti_scelti = true;
      return { ...catalogo(), profilo, kcal: contesto.kcal, protein_g_min: contesto.protein_g_min,
        sostenibili: contesto.sostenibili, calendario_origine };
    },
    statoPianoLocale: (utente, id) => salvaLocale ? memoria().statoPiano(utente, id) : null,
    pianoLocale: (utente, id) => salvaLocale ? memoria().leggiPiano(utente, id) : null,
    ultimoPianoLocale: utente => salvaLocale ? memoria().ultimoPiano(utente) : null,
  };
}

module.exports = { acceso, creaArchivioLocale, creaGeneratoreApp, fetchSolaLettura, statoRisposta };
