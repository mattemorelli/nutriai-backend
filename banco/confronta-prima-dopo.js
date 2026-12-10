'use strict';

const fs = require('node:fs');
const path = require('node:path');
const {indici} = require('./catalogo');
const {violazioni} = require('./abbinamenti');

const root = path.resolve(__dirname, '..');
const leggi = file => JSON.parse(fs.readFileSync(path.resolve(root, file), 'utf8'));
const secondi = ms => (ms / 1000).toFixed(2).replace('.', ',');
const chiave = g => g.profilo + '/' + g.seme;

function verificaCampione(prima, dopo) {
  const chiavi = r => r.generazioni.map(chiave).sort().join(' ');
  for (const r of [prima, dopo]) {
    if (r.profili.length !== 36 || r.generazioni.length !== 108 ||
        new Set(r.generazioni.map(chiave)).size !== 108 ||
        r.generazioni.some(g => g.errore || !Number.isFinite(g.tempi.parete_ms))) {
      throw new Error('Conteggi o misure del banco inattesi');
    }
  }
  const profili = r => r.profili.map(({esito, tempi, ...p}) => p);
  if (chiavi(prima) !== chiavi(dopo) || prima.adattatore !== dopo.adattatore ||
      JSON.stringify(prima.semi) !== JSON.stringify(dopo.semi) ||
      JSON.stringify(profili(prima)) !== JSON.stringify(profili(dopo))) {
    throw new Error('Profili, semi o adattatore diversi');
  }
  const settimane = r => new Set(r.generazioni.flatMap(g => g.piano?.inizio_settimana ? [g.piano.inizio_settimana] : []));
  if ([...settimane(prima)].join() !== [...settimane(dopo)].join()) throw new Error('Settimane diverse');
}

function misura(r, foto) {
  const {ingredienti} = indici(foto);
  const pasti = new Map();
  for (const g of r.generazioni) {
    for (const giorno of g.piano?.giorni ?? []) {
      for (const pasto of giorno.pasti.filter(p => ['pranzo', 'cena'].includes(p.tipo))) {
        pasti.set(chiave(g) + '/' + giorno.giorno + '/' + pasto.tipo, {
          piatti: pasto.piatti.map(p => p.dish_id).sort().join(','),
          vietato: violazioni(pasto.piatti, ingredienti).length > 0,
        });
      }
    }
  }
  const tempi = r.generazioni.map(g => g.tempi.parete_ms);
  return {
    trovati: r.generazioni.filter(g => g.piano?.esito === 'piano').length,
    promossi: r.generazioni.filter(g => g.valutazione.esito === 'PASSA').length,
    profili: r.profili.filter(p => p.esito === 'PASSA').length,
    media: secondi(tempi.reduce((a, b) => a + b, 0) / tempi.length) + ' s',
    massimo: secondi(Math.max(...tempi)) + ' s',
    pasti,
  };
}

function motivo(g) {
  if (g.valutazione.esito === 'PASSA') return 'piano promosso';
  const violazioni = g.valutazione.violazioni.map(v => v.criterio + ' (' + v.messaggio + ')');
  return violazioni.length ? [...new Set(violazioni)].join(', ') :
    (g.piano?.motivo?.chiusura ?? g.piano?.motivo?.codice ?? g.valutazione.esito);
}

const [filePrima, fileDopo, destinazione] = process.argv.slice(2);
const prima = leggi(filePrima), dopo = leggi(fileDopo);
verificaCampione(prima, dopo);
const a = misura(prima, leggi(prima.catalogo.file));
const b = misura(dopo, leggi(dopo.catalogo.file));
const righe = [
  '# Banco Catalogo Italia — prima e dopo', '',
  '108 corse per fotografia. Adattatore python-due-fasi, Python 3.14.10, stessi 36 profili e semi 101, 202 e 303.', '',
  '| Misura | Prima | Dopo |', '|---|---:|---:|',
];
for (const [campo, titolo] of Object.entries({
  trovati: 'Piani trovati', promossi: 'Piani promossi', profili: 'Profili promossi',
  media: 'Tempo medio a parete', massimo: 'Tempo massimo a parete',
})) righe.push(`| ${titolo} | ${a[campo]} | ${b[campo]} |`);
righe.push('', '- Commit del prima `' + prima.codice_commit + '` e del dopo `' + dopo.codice_commit + '`.',
  '- Risultati del prima in `' + filePrima + '` e del dopo in `' + fileDopo + '`.',
  '- Il dopo comprende sia le modifiche della fotografia sia il nuovo vincolo. I due effetti non sono isolati dai tempi o dagli esiti del confronto.', '');
const confrontabili = [...a.pasti].filter(([k]) => b.pasti.has(k));
const vietatiPrima = confrontabili.filter(([, p]) => p.vietato);
const cambiati = vietatiPrima.filter(([k, p]) => p.piatti !== b.pasti.get(k).piatti);
righe.push(`Su ${confrontabili.length} pranzi e cene confrontabili, ${vietatiPrima.length} del prima violano la nuova regola. Di questi, ${cambiati.length} hanno portate diverse nel dopo. Nel dopo, il controllo sui piani restituiti rileva ${[...b.pasti.values()].filter(p => p.vietato).length} pasti in violazione.`, '');
const vecchi = new Map(prima.profili.map(p => [p.id, p.esito]));
righe.push('## Profili che cambiano esito', '');
const profili = dopo.profili.filter(p => p.esito !== vecchi.get(p.id));
if (!profili.length) righe.push('Nessuno.');
else for (const p of profili) righe.push(`- ${p.id} passa da ${vecchi.get(p.id)} a ${p.esito}.`);
const corse = new Map(prima.generazioni.map(g => [chiave(g), g]));
righe.push('', '## Corse che cambiano esito e motivi', '');
const cambiate = dopo.generazioni.filter(g => g.valutazione.esito !== corse.get(chiave(g)).valutazione.esito);
if (!cambiate.length) righe.push('Nessuna.');
else for (const g of cambiate) righe.push(`- ${chiave(g)} ha avuto «${motivo(corse.get(chiave(g)))}» nel prima e «${motivo(g)}» nel dopo.`);
const resoconto = righe.join('\n') + '\n';
if (destinazione) fs.writeFileSync(path.resolve(root, destinazione), resoconto, {flag: 'wx'});
else process.stdout.write(resoconto);
