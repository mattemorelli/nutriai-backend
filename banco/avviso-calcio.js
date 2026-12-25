'use strict';

// Decisione di Matteo del 25/12: se è la persona a togliere dei pasti e il calcio scende sotto il minimo,
// la modifica si accetta con un avviso. Si conta a parte. Un piano creato dall'app non può mai averlo.
const CODICE = 'CALCIO_BASSO_DOPO_CAMBIO';

/** Confronta il calcio ricalcolato con l'avviso. `errore` è una frase, oppure null. */
function giudicaCalcio(piano, mg, minimo) {
  const avvisi = (piano.avvisi || []).filter(a => a?.codice === CODICE);
  const sotto = mg < minimo - 1e-6;
  if (!avvisi.length) return {avviso: false, errore: sotto ? 'Calcio sotto il minimo senza avviso' : null};
  const [a] = avvisi;
  const completo = avvisi.length === 1 && [a.frase, a.frase_en].every(x => typeof x === 'string' && x.trim())
    && Math.abs(a.calcio_previsto_mg - mg) <= .1 && Math.abs(a.calcio_minimo_mg - minimo) <= .1;
  if (!sotto) return {avviso: true, errore: 'Avviso sul calcio con il minimo raggiunto'};
  return {avviso: true, errore: completo ? null : 'Avviso sul calcio incompleto o diverso dal ricalcolo'};
}

module.exports = {CODICE, giudicaCalcio};
