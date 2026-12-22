'use strict';

// Le rotte dell'app per un piano Python salvato in locale (SQLite). Montate
// solo con l'interruttore acceso. Supabase qui si legge e basta.
const { PREFISSO_PIANO_LOCALE } = require('./lettura-piano-python');
const { formattaIngredienti, listaSpesa } = require('./spesa');
const { chiaveRicetta } = require('./ricette-salvate');

const errore = (status, code, message) => Object.assign(new Error(message), { status, code });

// Il piano puo' essere avvolto (cambio di un pasto, sgarro): si lavora su quello interno.
const interno = salvato => salvato.piano ?? salvato;

function* portate(piano) {
  for (const giorno of piano.giorni ?? []) {
    for (const pasto of giorno.pasti ?? []) {
      for (const [posizione, piatto] of (pasto.piatti ?? []).entries()) yield { giorno, pasto, posizione, piatto };
    }
  }
}

// Il piano gratis vede solo il giorno in cui ha generato, come nel vecchio.
function soloGiornoGratis(vista, giornoGratis) {
  if (giornoGratis == null) return vista;
  const giorni = (vista.giorni ?? []).filter(g => g.giorno === giornoGratis);
  return {
    ...vista, dati: giorni, giorni, giorno_gratis: giornoGratis,
    giorni_bloccati: (vista.giorni ?? []).length - giorni.length,
    anteprima_bloccati: (vista.giorni ?? []).filter(g => g.giorno !== giornoGratis)
      .map(g => ({ day: g.giorno, voto: null, piatti: (g.pasti ?? []).length })),
  };
}

function montaRotteLocali(app, { locale, supabase, auth, isPro, rispondiServePro }) {
  // Trova la portata di questo utente; null se non e' di un piano locale.
  function cerca(utente, itemId) {
    const archivio = locale.archivio();
    const id = typeof itemId === 'string' ? archivio.pianoDellaPortata(utente, itemId) : null;
    if (!id) return null;
    const stato = archivio.statoPiano(utente, id);
    const piano = interno(stato.piano);
    const trovata = [...portate(piano)].find(x => x.piatto.plan_item_id === itemId);
    if (!trovata) throw errore(404, 'riga_non_trovata', 'This dish is no longer in the plan.');
    return { id, stato, piano, ...trovata };
  }

  async function giornoBloccato(utente, stato, ...giorni) {
    const gratis = stato.contesto?.giorno_gratis;
    if (gratis == null || giorni.every(g => g === gratis)) return false;
    return !(await isPro(utente));
  }

  // Una rotta locale: gli errori previsti hanno un codice, gli altri un 500 senza dettagli.
  const rotta = gestore => async (req, res, next) => {
    try {
      await gestore(req, res, next);
    } catch (e) {
      console.error('[piano locale]', e.message);
      if (!e.status) return res.status(500).json({ errore: 'piano_locale_non_disponibile' });
      return res.status(e.status).json({ errore: e.code, messaggio: e.message });
    }
  };

  // Nomi e reparti degli alimenti, in sola lettura. Un alimento assente resta col nome del piano.
  async function alimentiDi(ids) {
    const trovati = new Map();
    for (let da = 0; da < ids.length; da += 200) {
      const { data, error } = await supabase.from('foods')
        .select('id, name, name_en, name_it, unita, peso_pezzo_g, reparto, green_score, categoria_impatto')
        .in('id', ids.slice(da, da + 200)).order('id');
      if (error) throw new Error('lettura foods: ' + error.message);
      for (const f of data) trovati.set(f.id, f);
    }
    return trovati;
  }
  const righeIngredienti = (piatto, alimenti) => piatto.ingredienti.map(i => ({
    food_id: i.food_id, grams: i.grammi, foods: alimenti.get(i.food_id) ?? { name: i.nome },
  }));

  app.get('/piatto/:planItemId', auth, rotta(async (req, res, next) => {
    const x = cerca(req.utente.id, req.params.planItemId);
    if (!x) return next();
    if (await giornoBloccato(req.utente.id, x.stato, x.giorno.giorno)) return rispondiServePro(res, 'giorno_bloccato');
    const alimenti = await alimentiDi(x.piatto.ingredienti.map(i => i.food_id));
    res.json({ ingredienti: formattaIngredienti(righeIngredienti(x.piatto, alimenti)) });
  }));

  // Il piano chiesto, o l'ultimo se la richiesta non ne indica uno. null: non e' locale.
  function pianoChiesto(utente, planId) {
    if (planId && !String(planId).startsWith(PREFISSO_PIANO_LOCALE)) return null;
    const id = planId ? String(planId).slice(PREFISSO_PIANO_LOCALE.length) : locale.ultimoPianoLocale(utente);
    if (!id) return null;
    const stato = locale.statoPianoLocale(utente, id);
    if (!stato) throw errore(404, 'nessun_piano', 'Plan not found.');
    return { id, stato, piano: interno(stato.piano) };
  }

  app.get('/spesa', auth, rotta(async (req, res, next) => {
    const utente = req.utente.id;
    const x = pianoChiesto(utente, req.query.plan_id);
    if (!x) return next();
    const pro = await isPro(utente);
    if (!pro && locale.ultimoPianoLocale(utente) !== x.id) return rispondiServePro(res, 'storico');
    const tutte = [...portate(x.piano)];
    const alimenti = await alimentiDi([...new Set(tutte.flatMap(p => p.piatto.ingredienti.map(i => i.food_id)))]);
    // Ogni portata e' una ricetta a se', con i grammi esatti del piano.
    const ricette = new Map();
    const righe = tutte.map(({ giorno, piatto }) => {
      const riga = {
        id: piatto.plan_item_id, dish_id: piatto.dish_id, recipe_snapshot_id: piatto.plan_item_id,
        day_of_week: giorno.giorno, stato: piatto.stato ?? 'previsto', bloccato: piatto.bloccato === true,
        ingredient_grams: null, portion_g: piatto.ingredienti.reduce((s, i) => s + i.grammi, 0),
      };
      ricette.set(chiaveRicetta(riga), {
        piatto: { name: piatto.nome, name_en: piatto.nome_en ?? null }, ingredienti: righeIngredienti(piatto, alimenti),
      });
      return riga;
    });
    const risposta = await listaSpesa(supabase, utente, PREFISSO_PIANO_LOCALE + x.id,
      pro ? null : x.stato.contesto?.giorno_gratis ?? null, { weekStart: x.piano.inizio_settimana ?? null, righe, ricette });
    res.json(risposta);
  }));
}

module.exports = { montaRotteLocali, soloGiornoGratis, portate, interno, errore, PREFISSO_PIANO_LOCALE };
