'use strict';

// Attrezzi di cucina dell'utente (passo 8 dell'onboarding, "cosa hai in cucina").
//
// Il frontend manda i codici qui sotto; i piatti del catalogo usano gli stessi codici nella
// loro colonna `attrezzi` (forno, piastra, frullatore, vaporiera, microonde...), e il generatore
// Python scarta ogni piatto i cui attrezzi non sono tutti posseduti. Quindi la lista salvata
// in users.attrezzi e' esattamente quella che va a Python: 'piano cottura' (dato per scontato,
// nessun piatto lo richiede) piu' i codici scelti.
//
// Finche' la migrazione 20261214120000_utenti_attrezzi.sql non e' applicata la colonna non c'e':
// ogni funzione qui sotto, in quel caso, ricade sul valore di prima senza dare errore.

const PIANO_COTTURA = 'piano cottura';
const CODICI_SCELTI = ['forno', 'frullatore', 'mixer', 'piastra', 'microonde', 'friggitrice', 'vaporiera', 'pressione'];
const PREDEFINITI = [PIANO_COTTURA, 'forno']; // quello che il confronto dava per scontato finora, e il default della colonna
const MASSIMO_ELEMENTI = 30;

// Dalla risposta dell'onboarding alla lista da salvare.
//   campo assente (app vecchie)        -> { assente: true }, non si scrive nulla
//   non e' una lista di stringhe        -> { errore }, 400
//   codici sconosciuti (app piu' nuova) -> scartati: si possiede meno, mai di piu'
function attrezziDaOnboarding(valore) {
  if (valore === undefined) return { assente: true };
  if (!Array.isArray(valore) || valore.length > MASSIMO_ELEMENTI || valore.some(v => typeof v !== 'string')) {
    return { errore: 'attrezzi_non_validi' };
  }
  const scelti = CODICI_SCELTI.filter(c => valore.includes(c));
  return { valore: [PIANO_COTTURA, ...scelti] };
}

// Dal valore letto nel database al profilo Python. Colonna assente, nulla o storta: il default di prima.
function attrezziPerPython(valore) {
  if (!Array.isArray(valore) || valore.some(v => typeof v !== 'string')) return [...PREDEFINITI];
  const scelti = CODICI_SCELTI.filter(c => valore.includes(c));
  return [PIANO_COTTURA, ...scelti];
}

// Scrittura dopo il salvataggio atomico dell'onboarding. Non lancia mai: gli attrezzi non
// servono al generatore vecchio, e un errore qui (colonna non ancora creata, rete) non deve
// far fallire l'onboarding dell'utente.
async function salvaAttrezzi(supabase, userId, valore) {
  try {
    const { error } = await supabase.from('users').update({ attrezzi: valore }).eq('id', userId);
    if (error) return { salvato: false, motivo: error.message };
    return { salvato: true };
  } catch (e) {
    return { salvato: false, motivo: e.message };
  }
}

// Lettura per il confronto in ombra. Non lancia mai: colonna assente o errore = nessun valore,
// e il chiamante usa il default (attrezziPerPython(undefined)).
async function leggiAttrezzi(client, userId) {
  try {
    const { data, error } = await client.from('users').select('attrezzi').eq('id', userId).maybeSingle();
    if (error) return undefined;
    return data?.attrezzi ?? undefined;
  } catch {
    return undefined;
  }
}

module.exports = { PIANO_COTTURA, CODICI_SCELTI, PREDEFINITI, attrezziDaOnboarding, attrezziPerPython, salvaAttrezzi, leggiAttrezzi };
