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

// giorno: array di pasti {meal, slot, piatto} - piatto.kcalFascia richiesta
// (Fase 1). target: {kcal, ...} - solo target.kcal e' usato in questa fase
// (proteine/sale/saturi/fibra: vedi nota in fondo al file, non ancora
// implementate qui). opzioni.leve: vedi ORDINE_LEVE sopra, ciascuna
// {kcal:Number} o assente/null se quella leva non e' disponibile oggi.
// opzioni.numeroSpuntini: scelta dell'utente (0,1,2...), mai superata.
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
    return {
      raggiungibile: true, motivo: 'dentro_la_fascia',
      pasti: distribuisciDentroFascia(giorno, target.kcal),
      concessione: null,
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

module.exports = { porziona, sommaFasce, distribuisciDentroFascia, applicaLeve, ORDINE_LEVE };

// NOTA: proteine minime/sale-saturi-max/fibra minima (punto 3 del piano,
// "come tiene insieme... proteine, sale/saturi, fibra") non sono ancora
// implementate in questa fase isolata - richiedono uno scambio a coppie fra
// piatti dentro le loro fasce (stesso principio di bilanciaProteine/
// bilanciaGrassi di oggi, genera.js), che ha senso scrivere e testare
// insieme al collegamento vero (Fase 4), quando si sapra' come i pasti del
// giorno espongono densita' di proteine/sale/saturi/fibra per kcal. Qui
// kcal e' l'unico asse implementato e testato, dichiarato esplicitamente
// come limite di questa fase.
