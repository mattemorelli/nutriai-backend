'use strict';

// Dagli attrezzi salvati dell'utente (users.attrezzi) al profilo del generatore Python.
//
// Nel database (migrazione 20261126120000_attrezzi_cucina.sql, validazione in validazione-scelte.js):
//   NULL            = l'utente non ha risposto (utenti esistenti, app vecchie)
//   []              = ha risposto "solo il minimo": fornelli e pentole e nient'altro
//   ['forno', ...]  = i codici del passo "cosa hai in cucina" dell'app, mai 'piano cottura'
// Il piano cottura si da' per scontato: lo aggiunge questo modulo quando passa la lista a Python.
//
// Python scarta ogni piatto i cui attrezzi (colonna dishes.attrezzi) non sono tutti nella lista.
// Degli otto codici dell'app, oggi i piatti ne usano cinque (forno, piastra, frullatore, vaporiera,
// microonde). mixer, friggitrice e pressione NON sono richiesti da nessun piatto: passano a Python
// invariati (nessun attrezzo si perde) ma, per ora, non cambiano nulla. Vedi la nota in vault.

const PIANO_COTTURA = 'piano cottura';
const CODICI_APP = ['forno', 'frullatore', 'mixer', 'piastra', 'microonde', 'friggitrice', 'vaporiera', 'pressione'];
const PREDEFINITI = [PIANO_COTTURA, 'forno']; // il valore di prima, per chi non ha risposto (NULL)

// Ritorna { attrezzi } oppure { motivo }: un valore che non e' una lista di codici dell'app
// non si approssima (il confronto viene saltato e il motivo finisce nel file), come per gli altri campi.
function attrezziPerPython(valore) {
  if (valore === null || valore === undefined) return { attrezzi: [...PREDEFINITI] };
  if (!Array.isArray(valore) || valore.some(v => typeof v !== 'string')) return { motivo: 'attrezzi non leggibili' };
  const sconosciuti = [...new Set(valore.filter(v => !CODICI_APP.includes(v)))];
  if (sconosciuti.length) return { motivo: `attrezzo non riconosciuto: ${sconosciuti.join(', ')}` };
  return { attrezzi: [PIANO_COTTURA, ...CODICI_APP.filter(c => valore.includes(c))] };
}

module.exports = { PIANO_COTTURA, CODICI_APP, PREDEFINITI, attrezziPerPython };
