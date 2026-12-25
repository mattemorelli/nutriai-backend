'use strict';
// Banco per persone qualsiasi, ognuna con la sua scelta di pasti, il suo budget e il suo seme (E1 budget ed E2).
// Uso: node banco/esegui-persone.js <persone.json|budget> <cartella nuova>
// «budget»: i 36 profili del banco per le tre fasce, con i semi 101, 202 e 303 a rotazione.
// Ogni persona: profilo del banco più {scelta, seme}; budget_fascia e budget_settimanale_eur stanno nel profilo.
// Se la cartella esiste ed è dello stesso commit, riparte da dove era arrivata. La legge banco/esame.js.
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {ROOT, sha, carica} = require('./util');
const {fotografiaCorrente} = require('./catalogo-corrente');
const {genera} = require('./adattatori/python-due-fasi');
const tutti = require('./criteri');
const calendario = require('./criteri-calendario');
const {listino, costo, sogliaFascia} = require('./esegui-budget');

const FASCE = ['bassa','media','alta'], SEMI = [101,202,303];

function personeBudget() {
  return require('./profili.json').flatMap((p, i) => FASCE.map((fascia, j) =>
    ({...p, id:`${p.id}-${fascia}`, budget_fascia:fascia, scelta:'tutti', seme:SEMI[(i+j)%3], inizio_settimana:'2026-12-14'})));
}

/** Il limite di spesa si ricalcola qui dalle soglie e dai prezzi, senza fidarsi del piano. */
function violazioniBudget(p, piano, prezzi) {
  if (!p.budget_fascia && !p.budget_settimanale_eur) return [];
  const {euro, mancanti} = costo(piano, prezzi), kcal = piano.copertura?.target_coperto_kcal;
  const limite = p.budget_fascia ? sogliaFascia(p, p.budget_fascia)*kcal/1000 : p.budget_settimanale_eur;
  const out = [];
  if (mancanti.length) out.push({criterio:'budget', messaggio:'Ingredienti senza prezzo', valore:mancanti});
  if (!(euro <= limite+1e-6)) out.push({criterio:'budget', messaggio:'Spesa oltre il limite', valore:euro, limite});
  if (!(Math.abs((piano.costo_piano_euro_settimana ?? NaN)-euro) < 1e-6)) out.push({criterio:'budget', messaggio:'Costo dichiarato diverso', valore:piano.costo_piano_euro_settimana, limite:euro});
  return out;
}

async function giudica(p, piano, foto, contesto, ms) {
  const {scelta, seme, ...profilo} = p;
  const v = scelta === 'tutti' ? await tutti.valuta(piano, profilo, foto, contesto) : calendario.valuta(profilo, scelta, piano, foto, ms);
  const violazioni = [...(v.violazioni || [])];
  if (v.esito === 'FALLISCE' && !violazioni.length) violazioni.push({criterio:'giudizio', messaggio:'FALLISCE senza dettagli'});
  return [...violazioni, ...violazioniBudget(p, piano, contesto.prezzi)];
}

async function main([origine, cartella]) {
  if (!origine || !cartella) throw new Error('Uso: node banco/esegui-persone.js <persone.json|budget> <cartella>');
  const persone = origine === 'budget' ? personeBudget() : carica(path.resolve(origine)).map(p => ({scelta:'tutti', seme:101, ...p}));
  if (new Set(persone.map(p => p.id)).size !== persone.length) throw new Error('ID ripetuti');
  const fotografia = fotografiaCorrente(), foto = carica(fotografia), dir = path.resolve(cartella), file = path.join(dir, 'checkpoint.json');
  const contesto = {percorso_fotografia:fotografia, fotografia_sha256:sha(fs.readFileSync(fotografia)), prezzi:listino()};
  const commit = execFileSync('git', ['rev-parse','HEAD'], {cwd:ROOT, encoding:'utf8'}).trim();
  let r = {banco:origine === 'budget' ? 'budget' : path.basename(origine, '.json'), commit, catalogo:path.relative(ROOT, fotografia), previste:persone.length, persone, corse:[]};
  if (fs.existsSync(file)) {
    const prima = carica(file);
    if (prima.commit !== commit || JSON.stringify(prima.persone) !== JSON.stringify(persone)) throw new Error('Cartella di un altro commit o di altre persone: '+dir);
    r = prima;
  }
  fs.mkdirSync(dir, {recursive:true});
  for (const p of persone) {
    if (r.corse.some(c => c.profilo === p.id)) continue;
    const {scelta, seme, ...profilo} = p, c = {profilo:p.id, scelta, seme, violazioni:[]};
    process.env.QUADRIO_CALENDARIO_SCELTA = scelta;
    const t = performance.now();
    try {
      const piano = await genera({profilo, seme, fotografia});
      c.parete_ms = performance.now()-t;
      c.file = p.id+'.json';
      fs.writeFileSync(path.join(dir, c.file), JSON.stringify({piano})+'\n');
      c.esito = piano.esito;
      if (piano.esito === 'piano') c.violazioni = await giudica(p, piano, foto, contesto, c.parete_ms);
      else c.motivo = [piano.motivo?.codice, piano.motivo?.status].join('/');
    } catch (e) {
      c.parete_ms ??= performance.now()-t;
      c.esito = 'errore';
      c.violazioni.push({criterio:'esecuzione', messaggio:e.message.slice(0, 1000)});
    }
    r.corse.push(c);
    fs.writeFileSync(file+'.tmp', JSON.stringify(r)+'\n');
    fs.renameSync(file+'.tmp', file);
    console.log(p.id, scelta, p.budget_fascia ?? p.budget_settimanale_eur ?? '', seme, c.esito, (c.parete_ms/1000).toFixed(1)+'s', c.motivo ?? '', [...new Set(c.violazioni.map(v => v.criterio))].join(','));
  }
  if (r.corse.some(c => c.esito !== 'piano' || c.violazioni.length)) process.exitCode = 1;
}

if (require.main === module) main(process.argv.slice(2)).catch(e => { console.error(e); process.exitCode = 1; });
module.exports = {personeBudget, violazioniBudget, giudica};
