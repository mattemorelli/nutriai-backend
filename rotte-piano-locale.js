'use strict';

// Le rotte dell'app per un piano Python salvato in locale (SQLite). Montate
// solo con l'interruttore acceso. Supabase qui si legge e basta.
const { PREFISSO_PIANO_LOCALE } = require('./lettura-piano-python');
const { formattaIngredienti, listaSpesa } = require('./spesa');
const { chiaveRicetta } = require('./ricette-salvate');
const { interno, riavvolgi, portate, blocchiDi } = require('./piano-locale');

const errore = (status, code, message) => Object.assign(new Error(message), { status, code });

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

  // ---------- modifiche ----------

  // La portata da modificare. Le POST non passano mai alle rotte di Supabase.
  async function daModificare(req, itemId) {
    if (!itemId) throw errore(400, 'item_id_mancante', 'Choose a dish first.');
    const x = cerca(req.utente.id, itemId);
    if (!x) throw errore(405, 'modalita_locale_sola_lettura', 'This plan cannot be changed here.');
    return x;
  }

  // Un piatto legato a degli avanzi non si cambia da solo.
  const legatoAdAvanzi = x => x.piatto.avanzo === true || [...portate(x.piano)].some(y =>
    y.piatto.avanzo === true && y.piatto.dish_id === x.piatto.dish_id && y.giorno.giorno > x.giorno.giorno);

  function modificabile(x, { salto = false } = {}) {
    if (x.piatto.bloccato) throw errore(422, 'piatto_bloccato', 'Unlock this dish before changing it.');
    if (!salto && x.piatto.stato === 'saltato') {
      throw errore(422, 'piatto_saltato', 'Put this dish back in the plan before changing it.');
    }
  }

  function scrivi(utente, x, piano) {
    if (!locale.archivio().aggiornaPiano(utente, x.id, x.stato.versione, riavvolgi(x.stato.piano, piano))) {
      throw errore(409, 'piano_modificato', 'The plan changed while you were editing. Refresh it and try again.');
    }
  }

  // Il giudice: il modello Python ricontrolla l'intera settimana con i vincoli di adesso.
  const CALCIO = 'CALCIO_BASSO_DOPO_CAMBIO';
  const senzaAvvisoCalcio = avvisi => (avvisi ?? []).filter(a => a?.codice !== CALCIO);
  const haAvvisoCalcio = piano => (piano.avvisi ?? []).some(a => a?.codice === CALCIO);

  // Il calcio della settimana senza i piatti saltati. Si ricontrolla dopo ogni modifica se ci sono piatti saltati
  // o se c'era già l'avviso: togliendolo senza controllare, la settimana resterebbe bassa senza dirlo.
  async function avvisoCalcio(utente, x, piano) {
    const prima = (x.piano.avvisi ?? []).find(a => a?.codice === CALCIO) ?? null;
    if (!prima && (!x.stato.contesto || ![...portate(piano)].some(y => y.piatto.stato === 'saltato'))) return null;
    try {
      const richiesta = await locale.richiestaModifica(utente, x.stato.contesto, piano);
      if (richiesta.esito) return prima;
      const risposta = await locale.richiedi({ ...richiesta, operazione: 'controlla_calcio', piano });
      return risposta.esito === 'calcio' ? risposta.avviso ?? null : prima;
    } catch {
      return prima;
    }
  }

  async function aggiornaAvvisoCalcio(utente, x, piano) {
    const avviso = await avvisoCalcio(utente, x, piano);
    piano.avvisi = [...(avviso ? [avviso] : []), ...senzaAvvisoCalcio(piano.avvisi)];
    return avviso ? { avviso } : {};
  }

  // `giorniModificabili`: i due giorni di uno spostamento in cui le porzioni possono cambiare.
  async function conferma(utente, x, piano, { giorniModificabili = null, calcioAvvisato = false } = {}) {
    if (!x.stato.contesto) throw NON_VERIFICABILE(); // piano salvato prima che il contesto esistesse
    const richiesta = await locale.richiestaModifica(utente, x.stato.contesto, piano);
    if (richiesta.esito) throw errore(422, 'piano_non_verificabile', 'Your profile changed. Build a new week.');
    const storico_esiti = await locale.storico(utente);
    const risposta = await locale.richiedi({
      ...richiesta, operazione: 'prepara_sostituzioni', piano, bloccati: blocchiDi(piano), storico_esiti,
      ...(calcioAvvisato ? { calcio_avvisato: true } : {}),
      ...(giorniModificabili ? { giorni_modificabili: giorniModificabili } : {}),
    });
    return risposta.esito === 'piano_preparato' ? risposta : null;
  }

  // Riporta identificativi, blocchi e salti sul piano ricostruito dal generatore.
  function conSegni(nuovo, vecchio, sostituita = null) {
    const segni = new Map([...portate(vecchio)].map(y => [[y.giorno.giorno, y.pasto.id, y.piatto.dish_id].join('|'), y.piatto]));
    return {
      ...vecchio, ...nuovo, sessione_sostituzioni: undefined,
      avvisi: nuovo.avvisi?.length ? nuovo.avvisi : senzaAvvisoCalcio(vecchio.avvisi),
      diagnostica: { ...vecchio.diagnostica, ...nuovo.diagnostica },
      giorni: nuovo.giorni.map(g => ({ ...g, pasti: g.pasti.map(m => ({ ...m, piatti: m.piatti.map(d => {
        const prima = segni.get([g.giorno, m.id, d.dish_id].join('|'));
        if (prima) {
          const { plan_item_id, bloccato, stato, ripristino_salto, spostato_da_giorno, sostituito_da_dish_id } = prima;
          return { ...d, plan_item_id, bloccato, stato, ripristino_salto, spostato_da_giorno, sostituito_da_dish_id };
        }
        return { ...d, plan_item_id: sostituita.piatto.plan_item_id, stato: 'sostituito',
          sostituito_da_dish_id: sostituita.piatto.dish_id };
      }) })) })),
    };
  }

  const NON_VERIFICABILE = () => errore(422, 'piano_non_verificabile',
    'We could not check this week against your current choices. Build a new week and try again.');

  app.post('/blocca', auth, rotta(async (req, res) => {
    const utente = req.utente.id;
    if (!(await isPro(utente))) return rispondiServePro(res, 'piatto_tenuto');
    const { plan_item_id, bloccato, day_of_week } = req.body || {};
    const perGiorno = day_of_week !== undefined;
    if (typeof bloccato !== 'boolean' || (perGiorno && plan_item_id !== undefined) ||
        (!perGiorno && typeof plan_item_id !== 'string') ||
        (perGiorno && !(Number.isInteger(day_of_week) && day_of_week >= 1 && day_of_week <= 7))) {
      throw errore(400, 'blocco_non_valido', 'Choose a dish or day and try again.');
    }
    let x;
    if (perGiorno) {
      x = pianoChiesto(utente, null);
      if (!x) throw errore(404, 'piano_non_trovato', 'Build a week before keeping a day.');
      x = { ...x, stato: locale.statoPianoLocale(utente, x.id) };
    } else {
      x = await daModificare(req, plan_item_id);
    }
    const piano = structuredClone(x.piano);
    const scelte = [...portate(piano)].filter(y => (perGiorno ? y.giorno.giorno === day_of_week
      : y.piatto.plan_item_id === plan_item_id));
    if (!scelte.length) throw errore(404, 'riga_non_trovata', 'This dish or day is no longer in the plan.');
    const daCambiare = scelte.filter(y => Boolean(y.piatto.bloccato) !== bloccato);
    for (const y of daCambiare) y.piatto.bloccato = bloccato;
    // La diagnostica del generatore elenca i piatti tenuti: segue la scelta della persona.
    if (!bloccato && piano.diagnostica?.blocchi) {
      piano.diagnostica.blocchi = piano.diagnostica.blocchi.filter(b => !daCambiare.some(y =>
        y.giorno.giorno === b.giorno && y.pasto.id === b.pasto && y.piatto.dish_id === b.dish_id));
    }
    if (daCambiare.length) scrivi(utente, x, piano);
    res.json({ ok: true });
  }));

  app.post('/salta', auth, rotta(async (req, res) => {
    const utente = req.utente.id;
    const annulla = req.body?.annulla === true;
    const x = await daModificare(req, req.body?.item_id);
    if (await giornoBloccato(utente, x.stato, x.giorno.giorno)) return rispondiServePro(res, 'giorno_bloccato');
    const piano = structuredClone(x.piano);
    const tutte = [...portate(piano)];
    const { piatto, giorno } = tutte.find(y => y.piatto.plan_item_id === x.piatto.plan_item_id);
    const attuale = piatto.stato ?? 'previsto';
    if (annulla ? attuale !== 'saltato' : attuale === 'saltato') {
      return res.json({ ok: true, item_id: piatto.plan_item_id, stato: attuale });
    }
    modificabile(x, { salto: true });
    const stessa = tutte.filter(y => y.piatto.dish_id === piatto.dish_id);
    if (!annulla) {
      // Saltando la preparazione mancherebbero gli avanzi dei giorni dopo.
      if (stessa.some(y => y.piatto.avanzo === true && y.giorno.giorno > giorno.giorno && y.piatto.stato !== 'saltato')) {
        throw errore(422, 'avanzi_collegati', 'This dish is linked to leftovers. Change those meals first.');
      }
      piatto.ripristino_salto = attuale;
      piatto.stato = 'saltato';
    } else {
      const origine = stessa.filter(y => y.piatto.avanzo !== true && y.giorno.giorno < giorno.giorno).at(-1);
      if (piatto.avanzo === true && (!origine || origine.piatto.stato === 'saltato')) {
        throw errore(422, 'avanzi_collegati', 'Put the original preparation back before restoring these leftovers.');
      }
      // La settimana con il piatto rimesso deve ancora rispettare le scelte di adesso.
      piatto.stato = piatto.ripristino_salto ?? 'previsto';
      delete piatto.ripristino_salto;
      if (!await conferma(utente, x, piano, { calcioAvvisato: haAvvisoCalcio(x.piano) })) throw NON_VERIFICABILE();
    }
    const avviso = await aggiornaAvvisoCalcio(utente, x, piano);
    scrivi(utente, x, piano);
    res.json({ ok: true, item_id: piatto.plan_item_id, stato: piatto.stato, ...avviso });
  }));

  app.post('/sposta', auth, rotta(async (req, res) => {
    const utente = req.utente.id;
    const { item_id, giorno } = req.body || {};
    if (!Number.isInteger(giorno) || giorno < 1 || giorno > 7) {
      throw errore(400, 'giorno_non_valido', 'Choose a day from Monday to Sunday.');
    }
    const x = await daModificare(req, item_id);
    if (await giornoBloccato(utente, x.stato, x.giorno.giorno, giorno)) return rispondiServePro(res, 'giorno_bloccato');
    if (giorno === x.giorno.giorno) throw errore(400, 'stesso_giorno', 'This dish is already on that day.');
    modificabile(x);
    if (legatoAdAvanzi(x)) throw errore(422, 'avanzi_collegati', 'This dish is linked to leftovers. Change those meals first.');
    // Si prova lo scambio con ogni piatto dello stesso posto nel giorno scelto.
    const candidati = [...portate(x.piano)].filter(y => y.giorno.giorno === giorno && y.pasto.id === x.pasto.id &&
      y.piatto.slot === x.piatto.slot && y.piatto.dish_id !== x.piatto.dish_id && !y.piatto.bloccato &&
      y.piatto.stato !== 'saltato' && !legatoAdAvanzi({ ...y, piano: x.piano }));
    const scambiato = y => {
      const piano = structuredClone(x.piano);
      const tutte = [...portate(piano)];
      const a = tutte.find(z => z.piatto.plan_item_id === item_id);
      const b = tutte.find(z => z.piatto.plan_item_id === y.piatto.plan_item_id);
      const uno = { ...a.piatto, stato: 'spostato', spostato_da_giorno: a.giorno.giorno };
      const due = { ...b.piatto, stato: 'spostato', spostato_da_giorno: b.giorno.giorno };
      a.pasto.piatti[a.posizione] = due;
      b.pasto.piatti[b.posizione] = uno;
      return { y, piano };
    };
    const scambi = candidati.map(scambiato);
    let scelto = null;
    // Prima a grammi fermi; poi con le porzioni dei due giorni, scegliendo lo scambio che le cambia meno.
    for (const s of scambi) {
      const confermato = await conferma(utente, x, s.piano);
      if (confermato) { scelto = { ...s, confermato }; break; }
    }
    if (!scelto) {
      for (const s of scambi) {
        const confermato = await conferma(utente, x, s.piano, { giorniModificabili: [x.giorno.giorno, giorno] });
        if (!confermato) continue;
        const variazione = confermato.porzioni_cambiate.reduce((t, p) => t + p.variazione_grammi, 0);
        if (!scelto || variazione < scelto.variazione) scelto = { ...s, confermato, variazione };
      }
    }
    if (scelto) {
      const nuovo = conSegni(scelto.confermato.piano, scelto.piano);
      const prima = new Map([...portate(x.piano)].map(z => [z.piatto.plan_item_id, z.piatto]));
      const porzioni_cambiate = [...portate(nuovo)].flatMap(z => {
        const vecchi = new Map(prima.get(z.piatto.plan_item_id).ingredienti.map(i => [i.food_id, i.grammi]));
        const ingredienti = z.piatto.ingredienti.map(i => ({ food_id: i.food_id, nome: i.nome,
          grammi_prima: vecchi.get(i.food_id) ?? 0, grammi_dopo: i.grammi }));
        return ingredienti.some(i => Math.abs(i.grammi_dopo - i.grammi_prima) > 1e-6)
          ? [{ item_id: z.piatto.plan_item_id, giorno: z.giorno.giorno, pasto: z.pasto.id, nome: z.piatto.nome, ingredienti }] : [];
      });
      const avviso = await aggiornaAvvisoCalcio(utente, x, nuovo);
      scrivi(utente, x, nuovo);
      return res.json({ ok: true, scambiato: true, con_item: scelto.y.piatto.plan_item_id, porzioni_cambiate, ...avviso });
    }
    throw errore(422, 'spostamento_non_compatibile',
      'No compatible swap was found for that day. Your plan has not changed.');
  }));

  // Quante volte la persona ha saltato questo piatto perche' non le piace.
  // Contano anche i rifiuti dati con il generatore vecchio, come nella generazione.
  const rifiuti = (storico, dishId) => storico.filter(e => e.dish_id === dishId && e.esito === 'non_piaciuto').length;

  app.post('/esito', auth, rotta(async (req, res) => {
    const utente = req.utente.id;
    const b = req.body || {};
    if (!b.plan_item_id) throw errore(400, 'plan_item_id_mancante', 'Choose a dish first.');
    if (!['cucinato', 'modificato', 'saltato'].includes(b.status)) throw errore(400, 'stato_non_valido', 'Invalid status.');
    if (b.skip_reason && !['tempo', 'gusto', 'ingredienti', 'fuori_casa', 'altro'].includes(b.skip_reason)) {
      throw errore(400, 'motivo_non_valido', 'Invalid reason.');
    }
    const x = await daModificare(req, b.plan_item_id);
    locale.archivio().segnaEsito(utente, x.piatto.plan_item_id, x.id, x.piatto.dish_id, b.status,
      b.status === 'saltato' ? (b.skip_reason || 'altro') : null, b.liked ? Number(b.liked) : null,
      new Date().toISOString());
    const gusto = b.status === 'saltato' && b.skip_reason === 'gusto';
    res.json({ ok: true, rifiuti_gusto: gusto ? rifiuti(await locale.storico(utente), x.piatto.dish_id) : 0 });
  }));

  app.get('/esiti', auth, rotta(async (req, res, next) => {
    const utente = req.utente.id;
    if (!req.query.plan_id) return next();
    const x = pianoChiesto(utente, req.query.plan_id);
    if (!x) return next();
    // Solo gli esiti dei piatti che ci sono adesso: quello di un piatto sostituito non passa al nuovo.
    const presenti = new Set([...portate(x.piano)].map(y => y.piatto.plan_item_id + '|' + y.piatto.dish_id));
    const storico = await locale.storico(utente);
    res.json({ ok: true, esiti: locale.archivio().esitiPiano(utente, x.id).filter(e => presenti.has(e.portata + '|' + e.dish_id)).map(e => ({
      plan_item_id: e.portata, status: e.status, skip_reason: e.skip_reason, rifiuti_gusto: rifiuti(storico, e.dish_id),
    })) });
  }));

  app.post('/sostituisci', auth, rotta(async (req, res) => {
    const utente = req.utente.id;
    const x = await daModificare(req, req.body?.item_id);
    if (await giornoBloccato(utente, x.stato, x.giorno.giorno)) return rispondiServePro(res, 'giorno_bloccato');
    modificabile(x);
    if (legatoAdAvanzi(x)) throw errore(422, 'avanzi_collegati', 'This dish is linked to leftovers. Change those meals first.');
    const preparato = await conferma(utente, x, x.piano, { calcioAvvisato: haAvvisoCalcio(x.piano) });
    if (!preparato) throw NON_VERIFICABILE();
    const pasto = preparato.piano.giorni.find(g => g.giorno === x.giorno.giorno).pasti.find(m => m.id === x.pasto.id);
    const risposta = await locale.richiedi({
      operazione: 'sostituisci', sessione_sostituzioni: preparato.sessione_sostituzioni, piano: preparato.piano,
      casella: { giorno: x.giorno.giorno, pasto: x.pasto.id,
        posizione: pasto.piatti.findIndex(d => d.dish_id === x.piatto.dish_id) },
    });
    if (risposta.esito !== 'alternative') {
      throw errore(503, 'sostituzione_non_disponibile', 'We could not look for other dishes. Try again.');
    }
    const { proposte } = risposta;
    locale.archivio().salvaProposte(x.id, x.piatto.plan_item_id, x.stato.versione,
      proposte.map(p => [p.piatto.dish_id, conSegni(p.piano, x.piano, x)]));
    res.json({
      item_id: x.piatto.plan_item_id,
      originale: x.piatto.nome,
      proposte: proposte.map(p => ({
        dish_id: p.piatto.dish_id, nome: p.piatto.nome, minuti: p.piatto.minuti, voto: null,
        gruppo: p.piatto.gruppo_proteico, portion_g: p.piatto.porzione_g,
      })),
      allargato: false,
      poche: proposte.length < 3,
    });
  }));

  app.post('/sostituisci/applica', auth, rotta(async (req, res) => {
    const utente = req.utente.id;
    const { item_id, dish_id, portion_g } = req.body || {};
    if (!dish_id) throw errore(400, 'dish_id_mancante', 'Choose a dish first.');
    const x = await daModificare(req, item_id);
    if (await giornoBloccato(utente, x.stato, x.giorno.giorno)) return rispondiServePro(res, 'giorno_bloccato');
    modificabile(x);
    const proposta = locale.archivio().proposta(x.id, item_id, dish_id);
    if (!proposta || proposta.versione !== x.stato.versione) {
      throw errore(409, 'piano_modificato', 'The plan changed while you were editing. Refresh it and try again.');
    }
    const scelta = [...portate(proposta.piano)].find(y => y.piatto.plan_item_id === item_id);
    if (portion_g != null && Math.abs(Number(portion_g) - scelta.piatto.porzione_g) > 0.5) {
      throw errore(422, 'porzione_non_valida', 'This portion does not match the suggestion.');
    }
    if (!await conferma(utente, x, proposta.piano)) throw NON_VERIFICABILE();
    const avviso = await aggiornaAvvisoCalcio(utente, x, proposta.piano);
    scrivi(utente, x, proposta.piano);
    res.json({ ok: true, item_id, nuovo_dish_id: dish_id, ...avviso });
  }));
}

module.exports = { montaRotteLocali, soloGiornoGratis };
