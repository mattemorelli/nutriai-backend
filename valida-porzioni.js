// valida-porzioni.js — Fase 3 di "prima le porzioni, poi le calorie".
// ISOLATO: nessun percorso di salvataggio lo chiama ancora (sostituisci.js,
// modifiche-piano.js, salvataggio-generazione.js restano come sono - questa
// fase non li tocca).
//
// Rifiuta un piano/una modifica SOLO per questi motivi (correzione 5 del
// resoconto approvato, elenco chiuso - non aggiungere altro qui senza
// chiederlo): porzione di un ingrediente principale oltre il tetto o sotto
// il minimo del suo gruppo; olio oltre 37g nel GIORNO; frutta secca oltre
// 30g o in piu' di un'occasione nel giorno; una base secca non ammessa a
// colazione (Lavoro 4c, 31/10 - pane, pasta_riso o patate; ammessi invece
// cereali_colazione/fette_biscottate/biscotti_secchi, vedi
// BASI_SECCHE_COLAZIONE_AMMESSE sotto). Le fasce B.2
// dei pasti NON bloccano il salvataggio (restano un obiettivo della
// generazione, concessione se non raggiunto); saltare o spostare un pasto
// e' una scelta dell'utente e non si rifiuta mai per le kcal.
//
// Olio: CRESCE=false (gruppi-porzioni.js) - resta alla dose della ricetta,
// quindi non ha un controllo di tetto/minimo PER RIGA qui (quel limite,
// 15g/pasto, e' una guida per la RICERCA su quali piatti ammettere, non una
// regola del validatore - correzione 6 del resoconto). Qui si controlla
// solo il totale giornaliero di 37g, come rete di sicurezza.
//
// Input: un piano come array di righe {day_of_week, meal, dish_id,
// ingredientiServiti}, dove ingredientiServiti e' [{gruppo, grams,
// contesto?}] - i grammi EFFETTIVI che quella riga serve per ciascun
// gruppo tracciato (non un singolo fattore di scala sul piatto: con
// ingredienti che crescono indipendentemente l'uno dall'altro - principio
// di Fase 1/2 - un solo portion_g per riga non basta a descrivere lo stato
// del piatto. Chi scriverà il collegamento vero (Fase 4) decidera' come
// questi grammi arrivano qui - da plan_items con grammi per ingrediente,
// non piu' solo portion_g: e' un punto apertamente segnalato nel resoconto).
// contesto: 'piatto_unico' per pasta/riso quando serve (stesso distinguo di
// TETTO_PASTA_RISO in gruppi-porzioni.js).

const { MINIMO, TETTO, TETTO_PASTA_RISO, CRESCE } = require('./gruppi-porzioni');

const OLIO_GIORNO_MAX = 37;
const FRUTTA_SECCA_GIORNO_MAX = 30;

function tettoDiRiga(ing) {
  if (ing.gruppo === 'pasta_riso') {
    return ing.contesto === 'piatto_unico' ? TETTO_PASTA_RISO.piatto_unico : TETTO_PASTA_RISO.primo_con_secondo;
  }
  return TETTO[ing.gruppo];
}

function validaRigaPorzioni(riga, errori) {
  for (const ing of riga.ingredientiServiti || []) {
    if (ing.gruppo === 'olio' || ing.gruppo === 'frutta_secca') continue; // controllati a livello di giorno, non qui
    if (!CRESCE[ing.gruppo]) continue; // gruppo sconosciuto o esplicitamente fisso: nessun tetto/minimo da violare
    const minimo = MINIMO[ing.gruppo];
    const tetto = tettoDiRiga(ing);
    if (minimo != null && ing.grams < minimo - 1e-6) {
      errori.push({
        tipo: 'porzione_sotto_minimo', day_of_week: riga.day_of_week, meal: riga.meal, dish_id: riga.dish_id,
        gruppo: ing.gruppo, grams: ing.grams, minimo,
      });
    }
    if (tetto != null && ing.grams > tetto + 1e-6) {
      errori.push({
        tipo: 'porzione_oltre_tetto', day_of_week: riga.day_of_week, meal: riga.meal, dish_id: riga.dish_id,
        gruppo: ing.gruppo, grams: ing.grams, tetto,
      });
    }
  }
}

function validaOlioEFruttaSeccaGiorno(righeGiorno, giorno, errori) {
  let olioTot = 0, fruttaSeccaTot = 0;
  const occasioniFruttaSecca = new Set();
  for (const riga of righeGiorno) {
    for (const ing of riga.ingredientiServiti || []) {
      if (ing.gruppo === 'olio') olioTot += ing.grams;
      if (ing.gruppo === 'frutta_secca' && ing.grams > 1e-6) {
        fruttaSeccaTot += ing.grams;
        occasioniFruttaSecca.add(`${riga.meal}:${riga.dish_id}`);
      }
    }
  }
  if (olioTot > OLIO_GIORNO_MAX + 1e-6) {
    errori.push({ tipo: 'olio_oltre_il_giorno', day_of_week: giorno, grams: Number(olioTot.toFixed(1)), tetto: OLIO_GIORNO_MAX });
  }
  if (fruttaSeccaTot > FRUTTA_SECCA_GIORNO_MAX + 1e-6) {
    errori.push({ tipo: 'frutta_secca_oltre', day_of_week: giorno, grams: Number(fruttaSeccaTot.toFixed(1)), tetto: FRUTTA_SECCA_GIORNO_MAX });
  }
  if (occasioniFruttaSecca.size > 1) {
    errori.push({ tipo: 'frutta_secca_piu_occasioni', day_of_week: giorno, occasioni: occasioniFruttaSecca.size });
  }
}

// Lavoro 4c (31/10): basi secche ammesse a colazione - un elenco chiuso, non
// "tutto tranne il pane". Cereali da colazione/fiocchi d'avena, fette
// biscottate e biscotti secchi sono ammessi (colazione componibile); pane
// resta vietato come prima (qualunque quantita', tipo errore invariato per
// chi gia' lo controlla); pasta_riso e patate, non controllati finora a
// colazione per nessun motivo esplicito, sono chiusi dallo stesso principio
// - non sono basi da colazione, in nessuna fascia.
const BASI_SECCHE_COLAZIONE_AMMESSE = new Set(['cereali_colazione', 'fette_biscottate', 'biscotti_secchi']);
const BASI_SECCHE_COLAZIONE_VIETATE = ['pane', 'pasta_riso', 'patate'];

function validaBaseSeccaColazione(righeGiorno, giorno, errori) {
  for (const riga of righeGiorno) {
    if (riga.meal !== 'colazione') continue;
    for (const ing of riga.ingredientiServiti || []) {
      if (ing.grams <= 1e-6 || !BASI_SECCHE_COLAZIONE_VIETATE.includes(ing.gruppo)) continue;
      if (ing.gruppo === 'pane') {
        errori.push({ tipo: 'pane_a_colazione', day_of_week: giorno, dish_id: riga.dish_id, grams: ing.grams });
      } else {
        errori.push({ tipo: 'base_secca_non_ammessa_a_colazione', day_of_week: giorno, dish_id: riga.dish_id, gruppo: ing.gruppo, grams: ing.grams });
      }
    }
  }
}

// righePiano: tutte le righe di un piano (o della sola porzione di piano
// toccata da una modifica - Swap, cambio porzione, rigenerazione parziale).
// Ritorna {valido, errori}: errori vuoto quando valido e' true. Non lancia
// mai un'eccezione per un piano invalido - chi chiama decide cosa farne
// (rifiutare il salvataggio, come richiesto al punto 6 dell'architettura).
function validaPorzioni(righePiano) {
  const errori = [];
  if (!Array.isArray(righePiano)) throw new Error('righePiano deve essere un array');

  for (const riga of righePiano) validaRigaPorzioni(riga, errori);

  const perGiorno = new Map();
  for (const riga of righePiano) {
    if (!perGiorno.has(riga.day_of_week)) perGiorno.set(riga.day_of_week, []);
    perGiorno.get(riga.day_of_week).push(riga);
  }
  for (const [giorno, righeGiorno] of perGiorno) {
    validaOlioEFruttaSeccaGiorno(righeGiorno, giorno, errori);
    validaBaseSeccaColazione(righeGiorno, giorno, errori);
  }

  return { valido: errori.length === 0, errori };
}

module.exports = { validaPorzioni, OLIO_GIORNO_MAX, FRUTTA_SECCA_GIORNO_MAX, BASI_SECCHE_COLAZIONE_AMMESSE };
