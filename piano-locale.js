'use strict';

// Lettura della struttura di un piano Python salvato in locale.

// Il piano puo' essere avvolto (cambio di un pasto, sgarro): si lavora su quello interno.
const interno = salvato => salvato.piano ?? salvato;
const riavvolgi = (salvato, piano) => (salvato.piano ? { ...salvato, piano } : piano);

function* portate(piano) {
  for (const giorno of piano.giorni ?? []) {
    for (const pasto of giorno.pasti ?? []) {
      for (const [posizione, piatto] of (pasto.piatti ?? []).entries()) yield { giorno, pasto, posizione, piatto };
    }
  }
}

// I piatti tenuti, nella forma che il generatore vincola: stesso posto, stessi grammi.
function blocchiDi(piano) {
  return [...portate(piano)].filter(x => x.piatto.bloccato === true).map(x => {
    const { plan_item_id, bloccato, stato, ripristino_salto, ...piatto } = x.piatto;
    return { giorno: x.giorno.giorno, pasto: x.pasto.id, posizione: x.posizione, piatto };
  });
}

// Il calendario cosi' com'e' nel piano (pasti fuori, liberi o non richiesti compresi).
function calendarioDi(calendario, copertura) {
  if (!calendario?.stati || !copertura?.giorni) return calendario;
  const stati = {};
  for (const [giorno, pasti] of Object.entries(calendario.stati)) stati[giorno] = { ...pasti };
  for (const riga of copertura.giorni) {
    const pasti = stati[riga.giorno];
    if (!pasti) continue;
    for (const pasto of Object.keys(pasti)) pasti[pasto] = 'a_casa';
    for (const stato of ['fuori', 'libero', 'non_richiesto', 'da_portare']) {
      for (const pasto of riga[stato] ?? []) pasti[pasto] = stato;
    }
  }
  return { ...calendario, scelta: copertura.scelta ?? calendario.scelta, stati };
}

// Come nel generatore vecchio, contro un piatto conta solo «non mi piace»:
// tempo, ingredienti, «ero fuori» e altri motivi non dicono niente sul piatto.
const storicoDa = esiti => esiti.flatMap(e => {
  if (e.status === 'cucinato') return [{ dish_id: e.dish_id, esito: 'cucinato' }];
  return e.status === 'saltato' && e.skip_reason === 'gusto' ? [{ dish_id: e.dish_id, esito: 'non_piaciuto' }] : [];
});

module.exports = { interno, riavvolgi, portate, blocchiDi, calendarioDi, storicoDa };
