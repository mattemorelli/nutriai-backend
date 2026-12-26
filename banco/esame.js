'use strict';
// Esame finale (E10): dai file grezzi dei banchi stampa una sola tabella.
// Uso: node banco/esame.js <cartella> [<cartella> ...]   (--casi elenca ogni corsa non riuscita)
// Riconosce le cartelle di esegui.js, esegui-calendario.js ed esegui-budget.js. Non si fida dei riassunti:
// tutti i giudizi (criteri, budget e buon senso) sono rifatti qui su ogni piano. Quelli salvati si sommano, non bastano.
const fs = require('node:fs');
const path = require('node:path');
const {ROOT, carica, sha} = require('./util');
const {valuta: buonSenso} = require('./buon-senso');
const {fotografiaCorrente} = require('./catalogo-corrente');
const {giudica} = require('./esegui-persone');
const {listino} = require('./esegui-budget');
const profiliBanco = require('./profili.json');

const LIMITE_MS = 60000;
// Decisione di Matteo, 25/12/2026 (STATO.md e REGOLE-PIATTI.md, parte F): solo per questa persona un avviso dimostrato, con
// la proposta verificata, sta al posto del piano. Si conta a parte, mai come piano. Per tutti gli altri è «senza piano».
const AVVISO_DECISO = 'BR-E14';
// Seconda decisione, 25/12 ore 22:06: sola colazione da 5.000 kcal con allergia a glutine, lattosio e uova, con o
// senza frutta a guscio. Con un'altra allergia o un'altra dieta il caso non è deciso: resta «senza piano».
const colazioneDecisa = c => {
  const p = c.profilo, m = c.piano?.motivo;
  const allergia = x => (p.vincoli || []).some(v => v.categoria === x && v.tipo === 'allergia' && v.severita === 'assoluto');
  const altro = (p.dieta || 'onnivoro') !== 'onnivoro' || (p.vincoli || []).some(v => v.severita === 'assoluto'
    && !['glutine', 'lattosio', 'uova', 'frutta_guscio'].includes(v.categoria));
  return !altro && m?.codice === 'COLAZIONE_NON_BASTA' && c.piano.stato_ricerca === 'impossibilita_dimostrata'
    && (c.scelta || p?.scelta) === 'solo_colazione' && p?.kcal === 5000
    && ['glutine', 'lattosio', 'uova'].every(allergia) && m.kcal_massime_colazione < m.kcal_minime_colazione;
};
// Terza decisione, 26/12 ore 01:53: sola colazione, solo se è dimostrato che cosa manca. «Circa» = 100 kcal in più o in
// meno (scritto in STATO.md prima di misurare). Fuori da questi tre casi resta «senza piano».
const nutrientiDecisi = c => {
  const p = c.profilo, m = c.piano?.motivo, dieta = p?.dieta || 'onnivoro', vegano = dieta === 'vegano';
  if (!['COLAZIONE_POCHI_NUTRIENTI','COLAZIONE_NON_BASTA'].includes(m?.codice) || c.piano.stato_ricerca !== 'impossibilita_dimostrata'
    || (c.scelta || p.scelta) !== 'solo_colazione') return false;
  const dimostrato = m.codice === 'COLAZIONE_NON_BASTA' ? m.kcal_massime_colazione < m.kcal_minime_colazione
    : m.mancano?.length > 0 && m.mancano.every(n => n.massimo < n.minimo);
  const assoluti = new Set((p.vincoli || []).filter(v => v.severita === 'assoluto').map(v => v.categoria || 'alimento'));
  const evita = x => assoluti.has(x), circa = n => Math.abs(p.kcal-n) <= 100;
  const solo = (...x) => [...assoluti].every(v => x.includes(v));
  return dimostrato && ((evita('lattosio') || evita('latticini') || vegano) && evita('soia') && evita('glutine')
    || vegano && evita('glutine') && (evita('frutta_guscio') && solo('glutine','frutta_guscio') || solo('glutine') && circa(1500))
    || dieta === 'onnivoro' && evita('glutine') && evita('frutta_guscio') && solo('glutine','frutta_guscio') && circa(1280));
};
const avvisoDeciso = c => c.profilo?.id === AVVISO_DECISO && c.piano?.motivo?.codice === 'CENA_TROPPO_BREVE'
  && c.piano.stato_ricerca === 'impossibilita_dimostrata' && Boolean(c.piano.motivo.proposta)
  || colazioneDecisa(c) || nutrientiDecisi(c);
const foto = new Map();
const fotografia = file => {
  const f = path.resolve(ROOT, file);
  if (!foto.has(f)) foto.set(f, carica(f));
  return foto.get(f);
};

function leggi(dir) {
  const esiste = f => fs.existsSync(path.join(dir, f));
  if (esiste('risultati.json') || esiste('checkpoint.json')) {
    const r = carica(path.join(dir, esiste('risultati.json') ? 'risultati.json' : 'checkpoint.json'));
    if (r.generazioni) {
      const persone = new Map([...profiliBanco, ...r.profili].map(p => [p.id, p]));
      const attese = r.checkpoint?.previste ?? r.profili.length*r.semi.length;
      return {banco:'tutti', commit:r.codice_commit, attese, catalogo:r.catalogo.file,
        corse:r.generazioni.map(g => ({nome:`${g.profilo}/${g.seme}`, profilo:persone.get(g.profilo), piano:g.piano,
          ms:Math.max(g.tempi?.parete_ms ?? Infinity, g.piano?.tempo_ms ?? 0), violazioni:g.valutazione?.violazioni || [], errore:g.errore}))};
    }
    const persone = new Map((r.persone || profiliBanco).map(p => [p.id, p]));
    return {banco:r.banco || 'scelte', commit:r.commit, catalogo:r.catalogo,
      attese:r.previste ?? r.config.profili.length*r.config.scelte.length*r.config.semi.length,
      corse:r.corse.map(c => ({nome:`${c.profilo}/${c.scelta}/${c.seme}`, scelta:c.scelta, profilo:persone.get(c.profilo),
        piano:c.file ? carica(path.join(dir, c.file)).piano : null, ms:c.parete_ms, violazioni:c.violazioni || [],
        errore:c.file ? undefined : 'nessuna risposta'}))};
  }
  if (esiste('corse-budget.json')) {
    const r = carica(path.join(dir, 'corse-budget.json')), persone = new Map(profiliBanco.map(p => [p.id, p]));
    return {banco:'budget', commit:r.commit, attese:r.attese, catalogo:r.catalogo,
      corse:r.corse.map(c => ({...c, nome:`${c.profilo}/${c.fascia}`, profilo:persone.get(c.profilo),
        piano:fs.existsSync(path.join(dir, `${c.profilo}-${c.fascia}.json`)) ? carica(path.join(dir, `${c.profilo}-${c.fascia}.json`)) : null}))};
  }
  throw new Error('Cartella senza risultati riconosciuti: '+dir);
}

/** Un piano che il giudice non riesce nemmeno a leggere è una violazione, non un errore dell'esame. */
async function rigiudica(c, catalogo, contesto) {
  try { return await giudica({...c.profilo, scelta:c.scelta || 'tutti'}, c.piano, catalogo, contesto, c.ms); }
  catch (e) { return [{criterio:'giudizio', messaggio:e.message}]; }
}

async function conta(r) {
  const file = path.resolve(ROOT, r.catalogo || fotografiaCorrente()), catalogo = fotografia(file);
  const contesto = {percorso_fotografia:file, fotografia_sha256:sha(fs.readFileSync(file)), prezzi:listino()};
  const out = {banco:r.banco, commit:(r.commit || '?').slice(0,7), attese:r.attese, corse:r.corse.length,
    senza_piano:0, con_avviso:0, violazioni:0, buon_senso:0, oltre_60s:0, max_s:0, casi:[]};
  for (const c of r.corse) {
    const piano = c.piano?.esito === 'piano';
    const bocciature = piano ? buonSenso(c.profilo, c.piano, catalogo) : [];
    const violazioni = [...c.violazioni, ...(piano ? await rigiudica(c, catalogo, contesto) : [])];
    const avviso = !piano && avvisoDeciso(c);
    if (avviso) out.con_avviso++;
    else if (!piano) out.senza_piano++;
    if (piano && violazioni.length) out.violazioni++;
    if (bocciature.length) out.buon_senso++;
    if (!(c.ms <= LIMITE_MS)) out.oltre_60s++;
    out.max_s = Math.max(out.max_s, c.ms/1000);
    const m = c.piano?.motivo;
    if (avviso) out.casi.push(`${c.nome}: 1 persona con avviso, decisione di Matteo`);
    else if (!piano) out.casi.push(`${c.nome}: SENZA PIANO ${c.errore ? String(c.errore).split('\n')[0] : [m?.codice, m?.status].join(' ')}`);
    else if (violazioni.length) out.casi.push(`${c.nome}: VIOLA ${[...new Set(violazioni.map(v => v.criterio))].join(', ')}`);
    if (bocciature.length) out.casi.push(`${c.nome}: BUON SENSO ${[...new Set(bocciature.map(b => [b.criterio, b.alimento].filter(Boolean).join(' ')))].slice(0,4).join(', ')}`);
  }
  return out;
}

async function main() {
  const args = process.argv.slice(2), dirs = args.filter(a => !a.startsWith('--'));
  if (!dirs.length) throw new Error('Uso: node banco/esame.js <cartella> [...] [--casi]');
  const righe = [];
  for (const d of dirs) righe.push({cartella:d, ...await conta(leggi(path.resolve(d)))});
  const campi = ['banco','commit','attese','corse','senza_piano','con_avviso','violazioni','buon_senso','oltre_60s','max_s','cartella'];
  console.log('| '+campi.join(' | ')+' |\n|'+campi.map(() => '---').join('|')+'|');
  for (const r of righe) console.log('| '+campi.map(k => k === 'max_s' ? r[k].toFixed(1) : r[k]).join(' | ')+' |');
  if (args.includes('--casi')) for (const r of righe) for (const c of r.casi) console.log(`${r.banco} ${c}`);
  if (righe.some(r => r.corse !== r.attese || r.senza_piano || r.violazioni || r.buon_senso || r.oltre_60s)) process.exitCode = 1;
}

if (require.main === module) main().catch(e => { console.error(e); process.exitCode = 1; });
module.exports = {leggi, conta};
