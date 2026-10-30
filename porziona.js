// porziona.js — Fase 2 di "prima le porzioni, poi le calorie". ISOLATA:
// nessun chiamante esistente la usa ancora, non importa e non e' importata
// da genera.js/modelli-pasto.js/sostituisci.js/fabbisogno.js.
//
// Riceve un giorno (pasti con la loro kcalFascia, calcolata in Fase 1) e un
// target, e decide le quantita' SENZA mai uscire dalla fascia di nessun
// piatto. Se il target e' piu' alto di quanto i piatti scelti permettano,
// AGGIUNGE una porzione (leve, in ordine fisso) invece di ingrandire quelle
// esistenti. Se il target e' piu' basso del minimo possibile, lo dichiara:
// la scelta di piatti piu' leggeri spetta al chiamante (la ricerca), non a
// questa funzione - porziona() non sceglie mai un piatto diverso.
//
// Le leve (pane/frutta o yogurt/colazione componibile/pasto completo/
// spuntini) sono passate dal chiamante come kcal disponibili per ciascuna,
// non ricalcolate qui dal catalogo - questo e' cio' che rende la funzione
// testabile in isolamento, prima di collegarla a genera.js (Fase 4).

const ORDINE_LEVE = ['pane', 'fruttaOYogurt', 'colazioneComponibile', 'pastoCompleto', 'spuntino'];

function sommaFasce(pasti) {
  return pasti.reduce((s, p) => ({
    min: s.min + p.piatto.kcalFascia.kcalMin,
    max: s.max + p.piatto.kcalFascia.kcalMax,
  }), { min: 0, max: 0 });
}

// Dentro la fascia: un solo fattore 0..1 per piatto (quanto e' lontano dal
// minimo verso il tetto), uguale per tutti - non e' un ciclo iterativo come
// l'adattaGiornata di oggi: con fasce FISSE per piatto (non piu' rapporti
// che dipendono gli uni dagli altri) la distribuzione proporzionale si
// calcola in un solo passo.
function distribuisciDentroFascia(pasti, target) {
  const { min, max } = sommaFasce(pasti);
  const spazio = max - min;
  const t = spazio > 1e-9 ? Math.max(0, Math.min(1, (target - min) / spazio)) : 0;
  return pasti.map((p) => {
    const { kcalMin, kcalMax } = p.piatto.kcalFascia;
    return { ...p, fattoreFascia: t, kcal: kcalMin + t * (kcalMax - kcalMin) };
  });
}

// Applica le leve in ordine, accumulando kcal fino al target o fino ad
// esaurirle. Non tocca mai i piatti esistenti (restano al loro kcalMax,
// visto che si arriva qui solo quando il target supera anche quello).
function applicaLeve(leve, gapIniziale, numeroSpuntini) {
  let gap = gapIniziale;
  const usate = [];
  for (const nome of ORDINE_LEVE) {
    if (gap <= 1e-9) break;
    const leva = leve && leve[nome];
    if (!leva) continue;
    if (nome === 'spuntino') {
      // Mai un terzo spuntino automatico: al massimo numeroSpuntini usi di
      // questa leva, qualunque sia il gap residuo.
      const maxUsi = Number.isInteger(numeroSpuntini) ? numeroSpuntini : 0;
      for (let i = 0; i < maxUsi && gap > 1e-9; i++) {
        const kcalLeva = Math.min(gap, leva.kcal);
        if (kcalLeva <= 1e-9) break;
        usate.push({ leva: nome, kcal: kcalLeva, occorrenza: i + 1 });
        gap -= kcalLeva;
      }
      continue;
    }
    const kcalLeva = Math.min(gap, leva.kcal);
    if (kcalLeva <= 1e-9) continue;
    usate.push({ leva: nome, kcal: kcalLeva });
    gap -= kcalLeva;
  }
  return { usate, gapResiduo: Math.max(0, gap) };
}

// Estremi di un piatto ai due capi della sua fascia (kcal e nutrienti),
// dai dati REALI dei suoi ingredienti (Lavoro 3, 31/10): fisso e' la somma
// dei condimenti/guarnizioni (mai scalati), principali sono gli ingredienti
// che vanno dal loro minimo (capo 0) al loro tetto (capo 1) - stessa coppia
// di estremi che genera.js usa per kcalMin/kcalMax (Fase 1), qui estesa a
// proteine/sale/saturi/fibra. kcalFascia senza 'fisso'/senza nutrienti sui
// principali (fascia sintetica, es. nei test di Fase 2) ritorna tutto a
// zero fuorche' kcal: bilanciaNutrienti la esclude da sola (spazio kcal
// positivo ma densita' ovunque zero, nessuno scambio migliora nulla).
function estremiNutrientiDi(kcalFascia) {
  const fisso = kcalFascia.fisso || { kcal: 0, protein: 0, satFat: 0, fibre: 0, salt: 0 };
  const somma = (chiave100g, chiaveGrammi) => (kcalFascia.principali || [])
    .reduce((s, p) => s + (p[chiave100g] || 0) * p[chiaveGrammi] / 100, 0);
  return {
    kcal0: kcalFascia.kcalMin, kcal1: kcalFascia.kcalMax,
    protein0: fisso.protein + somma('protein100g', 'minimo'), protein1: fisso.protein + somma('protein100g', 'tetto'),
    satFat0: fisso.satFat + somma('satFat100g', 'minimo'), satFat1: fisso.satFat + somma('satFat100g', 'tetto'),
    fibre0: fisso.fibre + somma('fibre100g', 'minimo'), fibre1: fisso.fibre + somma('fibre100g', 'tetto'),
    salt0: fisso.salt + somma('salt100g', 'minimo'), salt1: fisso.salt + somma('salt100g', 'tetto'),
  };
}

// Scambia kcal a coppie fra i piatti del giorno, DENTRO le fasce gia'
// assegnate da distribuisciDentroFascia (ogni p.kcal resta fra il suo
// kcalMin e kcalMax) - stessa logica di ricerca locale di bilanciaProteine/
// bilanciaGrassi (genera.js) ma con le densita' calcolate sugli estremi
// REALI del piatto (protein1-protein0)/(kcal1-kcal0), non sulla densita'
// media kcal/100g dell'intero piatto: e' quello che rende corretto lo
// scambio quando i condimenti fissi non scalano insieme al resto.
// limiti: stessa forma di limitiProporzionali(kcal) in genera.js
// ({saleMaxGiorno, satMaxGiorno, fibraMinGiorno}). Ritorna {proteina, sale,
// saturi, fibra} raggiunti e proteinaRaggiunta:bool (false se le fasce non
// bastano - il chiamante dovra' cambiare piatto, poi concedere).
function bilanciaNutrienti(pasti, proteinaMinima, limiti) {
  const esito = { proteinaRaggiunta: true, proteina_mancante: 0 };
  if (!Number.isFinite(proteinaMinima) || proteinaMinima <= 0 || pasti.length < 2 || !limiti) return esito;
  const EPS = 1e-9;
  const righe = pasti.map((p) => {
    const e = estremiNutrientiDi(p.piatto.kcalFascia);
    const spazio = e.kcal1 - e.kcal0;
    return {
      x: p, kcal0: e.kcal0, kcal1: e.kcal1,
      protein0: e.protein0, salt0: e.salt0, satFat0: e.satFat0, fibre0: e.fibre0,
      proteine: spazio > EPS ? (e.protein1 - e.protein0) / spazio : 0,
      sale:     spazio > EPS ? (e.salt1    - e.salt0)    / spazio : 0,
      saturi:   spazio > EPS ? (e.satFat1  - e.satFat0)  / spazio : 0,
      fibra:    spazio > EPS ? (e.fibre1   - e.fibre0)   / spazio : 0,
    };
  }).filter((r) => r.kcal1 - r.kcal0 > EPS);
  if (righe.length < 2) return esito;

  const proteinaDi = (r) => r.protein0 + (r.x.kcal - r.kcal0) * r.proteine;
  const saleDi = (r) => r.salt0 + (r.x.kcal - r.kcal0) * r.sale;
  const saturiDi = (r) => r.satFat0 + (r.x.kcal - r.kcal0) * r.saturi;
  const fibraDi = (r) => r.fibre0 + (r.x.kcal - r.kcal0) * r.fibra;
  const totale = (fn) => righe.reduce((s, r) => s + fn(r), 0);

  let proteina = totale(proteinaDi);
  if (proteina >= proteinaMinima - EPS) return esito;

  const saleMax = Math.max(totale(saleDi), limiti.saleMaxGiorno);
  const saturiMax = Math.max(totale(saturiDi), limiti.satMaxGiorno);
  const fibraMin = Math.min(totale(fibraDi), limiti.fibraMinGiorno);

  for (let i = 0; i < 2 * righe.length * righe.length; i++) {
    const sale = totale(saleDi), saturi = totale(saturiDi), fibra = totale(fibraDi);
    let migliore = null;
    for (const riceve of righe) for (const cede of righe) {
      const guadagno = riceve.proteine - cede.proteine;
      if (riceve === cede || guadagno <= EPS) continue;
      let kcal = Math.min(
        riceve.kcal1 - riceve.x.kcal,
        cede.x.kcal - cede.kcal0,
        (proteinaMinima - proteina) / guadagno,
      );
      const deltaSale = riceve.sale - cede.sale;
      const deltaSaturi = riceve.saturi - cede.saturi;
      const deltaFibra = riceve.fibra - cede.fibra;
      if (deltaSale > 0) kcal = Math.min(kcal, Math.max(0, saleMax - sale - EPS) / deltaSale);
      if (deltaSaturi > 0) kcal = Math.min(kcal, Math.max(0, saturiMax - saturi - EPS) / deltaSaturi);
      if (deltaFibra < 0) kcal = Math.min(kcal, Math.max(0, fibra - fibraMin - EPS) / -deltaFibra);
      const proteinaInPiu = kcal * guadagno;
      if (kcal > EPS && proteinaInPiu > EPS && (!migliore || proteinaInPiu > migliore.proteinaInPiu + EPS)) {
        migliore = { riceve, cede, kcal, proteinaInPiu };
      }
    }
    if (!migliore) break;
    const { riceve, cede, kcal } = migliore;
    riceve.x.kcal = Math.min(riceve.kcal1, riceve.x.kcal + kcal);
    cede.x.kcal = Math.max(cede.kcal0, cede.x.kcal - kcal);
    riceve.x.fattoreFascia = (riceve.x.kcal - riceve.kcal0) / (riceve.kcal1 - riceve.kcal0);
    cede.x.fattoreFascia = (cede.x.kcal - cede.kcal0) / (cede.kcal1 - cede.kcal0);
    proteina = totale(proteinaDi);
    if (proteina >= proteinaMinima - EPS) break;
  }
  if (proteina < proteinaMinima - EPS) {
    esito.proteinaRaggiunta = false;
    esito.proteina_mancante = Number((proteinaMinima - proteina).toFixed(2));
  }
  return esito;
}

// giorno: array di pasti {meal, slot, piatto} - piatto.kcalFascia richiesta
// (Fase 1). target: {kcal, proteinaMinima?} - target.kcal decide quante kcal
// nel giorno; target.proteinaMinima (opzionale, serve anche opzioni.limiti)
// attiva lo scambio a coppie DENTRO le fasce gia' assegnate, per chiudere le
// proteine senza mai uscire da nessuna fascia (Lavoro 3). Senza l'uno o
// l'altro, il comportamento e' quello di Fase 2 (solo kcal). opzioni.leve:
// vedi ORDINE_LEVE sopra, ciascuna {kcal:Number} o assente/null se quella
// leva non e' disponibile oggi. opzioni.numeroSpuntini: scelta dell'utente
// (0,1,2...), mai superata. opzioni.limiti: {saleMaxGiorno, satMaxGiorno,
// fibraMinGiorno} (stessa forma di limitiProporzionali in genera.js).
function porziona(giorno, target, opzioni = {}) {
  if (!Array.isArray(giorno) || !giorno.length) throw new Error('giorno vuoto');
  if (!(Number.isFinite(target?.kcal) && target.kcal > 0)) throw new Error('target.kcal non valido');
  if (giorno.some((p) => !p.piatto?.kcalFascia)) throw new Error('ogni piatto deve avere kcalFascia (Fase 1)');

  const { min, max } = sommaFasce(giorno);

  if (target.kcal < min - 1e-9) {
    return {
      raggiungibile: false, motivo: 'sotto_il_minimo_giorno',
      mancante_g: null, kcal_oltre_minimo: Number((min - target.kcal).toFixed(1)),
      pasti: giorno.map((p) => ({ ...p, fattoreFascia: 0, kcal: p.piatto.kcalFascia.kcalMin })),
      concessione: null,
    };
  }

  if (target.kcal <= max + 1e-9) {
    const pasti = distribuisciDentroFascia(giorno, target.kcal);
    // Nutrienti (Lavoro 3): solo qui ha senso scambiare kcal fra piatti -
    // sopra il massimo o sotto il minimo i piatti sono gia' tutti pinnati a
    // un capo della loro fascia, zero spazio per uno scambio a coppie.
    const nutrienti = bilanciaNutrienti(pasti, target.proteinaMinima, opzioni.limiti);
    return {
      raggiungibile: true, motivo: 'dentro_la_fascia',
      pasti,
      concessione: null,
      proteinaRaggiunta: nutrienti.proteinaRaggiunta,
      proteina_mancante: nutrienti.proteina_mancante,
    };
  }

  // Sopra il massimo: i piatti restano al loro kcalMax, si aggiungono leve
  // in ordine fino al target o fino a esaurirle.
  const gap = target.kcal - max;
  const { usate, gapResiduo } = applicaLeve(opzioni.leve, gap, opzioni.numeroSpuntini);
  const pastiAlMassimo = giorno.map((p) => ({ ...p, fattoreFascia: 1, kcal: p.piatto.kcalFascia.kcalMax }));

  if (gapResiduo <= 1e-9) {
    return { raggiungibile: true, motivo: 'leve_aggiunte', pasti: pastiAlMassimo, leveUsate: usate, concessione: null };
  }
  // Mai una porzione oltre il tetto per chiudere il gap: si dichiara la
  // concessione con le kcal mancanti, il piano si salva comunque (punto 5
  // dell'architettura approvata).
  return {
    raggiungibile: true, motivo: 'fabbisogno_non_raggiunto_concessione', pasti: pastiAlMassimo, leveUsate: usate,
    concessione: { tipo: 'fabbisogno_non_raggiunto', kcal_mancanti: Number(gapResiduo.toFixed(1)) },
  };
}

module.exports = {
  porziona, sommaFasce, distribuisciDentroFascia, applicaLeve, ORDINE_LEVE,
  bilanciaNutrienti, estremiNutrientiDi,
};

// NOTA (Lavoro 3, 31/10): proteine minime/sale-saturi-max/fibra minima sono
// ora implementate (bilanciaNutrienti sopra), ma solo nel ramo
// 'dentro_la_fascia' - sopra il massimo e sotto il minimo ogni piatto e'
// gia' pinnato a un capo della sua fascia (kcalMax o kcalMin per tutti),
// zero spazio per uno scambio a coppie: li' la leva e' cambiare piatto
// (ricerca) o concedere, non qualcosa che porziona() possa fare da sola -
// invariato dal commento originale di Fase 2. Se le fasce di oggi non
// bastano a chiudere le proteine (proteinaRaggiunta:false), il chiamante
// (la ricerca, Fase 4) dovra' provare piatti diversi prima di accettare la
// concessione finale.
