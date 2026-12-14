'use strict';
// Prova a mano del confronto in ombra, tutta in locale e senza database:
//   QUADRIO_GENERATORE_OMBRA=1 node strumenti/prova-ombra-locale.js [P01,P08,...] [seme]
// Per ogni profilo di prova del banco: (1) il generatore vecchio costruisce il piano in memoria
// (stessa strada del banco, rete vietata); (2) il confronto in ombra chiama il servizio Python locale
// e scrive una riga in dati/ombra/confronti.jsonl (o in QUADRIO_OMBRA_CARTELLA). Niente Supabase, niente utenti veri.
const fs = require('node:fs');
const path = require('node:path');
const { ombraAcceso, creaOmbra, riepilogoPython, avviaConPrioritaBassa } = require('../ombra-python');
const { datiUtenteDaProfiloBanco } = require('./ombra-banco');
const { fotografiaCorrente } = require('../banco/catalogo-corrente');
const { genera } = require('../banco/adattatori/vecchio');
const { ServizioPythonLocale } = require('../servizio-python-locale');

(async () => {
  if (!ombraAcceso()) { console.error('Interruttore spento: imposta QUADRIO_GENERATORE_OMBRA=1'); process.exit(2); }
  const lista = require('../banco/profili.json');
  const profili = Array.isArray(lista) ? lista : lista.profili;
  const ids = (process.argv[2] || 'P01,P08,P12,P28,P30').split(',');
  const seme = Number(process.argv[3] ?? 101);
  const fotografia = fotografiaCorrente();
  const sha = require('node:crypto').createHash('sha256').update(fs.readFileSync(fotografia)).digest('hex');
  const servizio = new ServizioPythonLocale({ avvia: avviaConPrioritaBassa() });
  const cartella = process.env.QUADRIO_OMBRA_CARTELLA || path.join(__dirname, '..', 'dati', 'ombra');
  try {
    for (const id of ids) {
      const profilo = profili.find(p => p.id === id);
      if (!profilo) throw new Error('Profilo sconosciuto: ' + id);
      const inizio = Date.now();
      const piano = await genera({ profilo, seme, fotografia });
      const vecchioMs = Date.now() - inizio;
      if (piano.esito !== 'piano') { console.log(`${id}: il generatore vecchio non ha trovato un piano, nessun confronto`); continue; }
      const r = riepilogoPython(piano); // il banco traduce il piano vecchio nello stesso formato
      const vecchio = { plan_id: null, seed: seme, gradino: piano.gradino?.originale ?? null, concessioni: piano.concessioni || [],
        giorni_conformi: null, dish_ids: piano.giorni.flatMap(g => g.pasti.flatMap(p => p.piatti.map(d => d.dish_id))) };
      const ombra = creaOmbra({ servizio: () => servizio, leggiDati: async () => datiUtenteDaProfiloBanco(profilo), fotografia, fotografia_sha256: sha, cartella });
      const dettaglioVecchio = { kcal_media_giorno: r.kcal_media_giorno, proteine_media_giorno: r.proteine_media_giorno, tempo_ms: vecchioMs };
      await ombra.pianifica({ userId: 'prova-' + id, vecchio, dettaglioVecchio, seme, sorgente: 'prova-locale' });
      console.log(`${id}: vecchio ${vecchioMs} ms, confronto scritto`);
    }
  } finally {
    await servizio.chiudi();
  }
})().catch(e => { console.error(e.message); process.exit(1); });
