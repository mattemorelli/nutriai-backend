'use strict';

const PREFISSO_PIANO_LOCALE = 'locale:';

function vistaPianoPython(risultato, planId) {
  if (risultato?.esito !== 'piano') return null;
  const piano = risultato.piano ?? risultato;
  if (piano.esito !== 'piano') return null;

  const giorni = (piano.giorni ?? []).map(giorno => ({
    ...giorno,
    pasti: (giorno.pasti ?? []).flatMap(pasto => (pasto.piatti ?? []).map(piatto => {
      const { totali = {} } = piatto;
      return {
        ...piatto,
        plan_item_id: piatto.plan_item_id ?? null,
        stato: piatto.stato ?? 'previsto',
        pasto: pasto.id?.startsWith('spuntino_') ? 'spuntino' : pasto.id,
        piatto: piatto.nome,
        piatto_en: piatto.nome_en ?? null,
        passaggi: piatto.passaggi ?? [],
        passaggi_en: piatto.passaggi_en ?? null,
        prep_min: piatto.minuti ?? null,
        kcal: totali.kcal ?? null,
        proteine_g: totali.proteine_g ?? null,
        saturi_g: totali.saturi_g ?? null,
        fibra_g: totali.fibra_g ?? null,
        sale_g: totali.sale_g ?? null,
        avanzi: piatto.avanzo ?? false,
        bloccato: piatto.bloccato ?? false,
      };
    })),
  }));
  return {
    ...piano,
    plan_id: planId,
    week_start: piano.inizio_settimana ?? null,
    dati: giorni,
    giorni,
    obiettivi: piano.obiettivi ?? null,
    riepilogo_ingredienti: piano.riepilogo_ingredienti ?? [],
    riepilogo_nutrizionale: piano.riepilogo_nutrizionale ?? [],
  };
}

module.exports = { vistaPianoPython, PREFISSO_PIANO_LOCALE };
