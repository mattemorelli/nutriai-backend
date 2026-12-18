'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');
const { genera } = require('../../banco/adattatori/python-due-fasi');
const { valuta } = require('../../banco/criteri');
const profili = require('../../banco/profili.json');

const casi = [
  ['legumi', 'P31', 'allergia'],
  ['glutine', 'P12', 'allergia'],
  ['lattosio', 'P22', 'intolleranza'],
  ['proteine_latte', 'P01', 'allergia'],
  ['uova', 'P17', 'allergia'],
  ['pesce', 'P30', 'allergia'],
  ['crostacei', 'P01', 'allergia'],
  ['frutta_guscio', 'P01', 'allergia'],
  ['arachidi', 'P01', 'allergia'],
  ['molluschi', 'P01', 'allergia'],
  ['soia', 'P01', 'allergia'],
  ['sesamo', 'P01', 'allergia'],
  ['sedano', 'P01', 'allergia'],
  ['senape', 'P01', 'allergia'],
  ['solfiti', 'P01', 'allergia'],
  ['lupini', 'P01', 'allergia'],
];

async function main(fotografia, output) {
  assert.ok(fotografia && output, 'Uso: node collauda-esclusioni-2I.cjs <fotografia 2I> <esiti.jsonl>');
  fotografia = path.resolve(fotografia);
  const raw = fs.readFileSync(fotografia);
  const foto = JSON.parse(raw);
  const riferimento = {percorso_fotografia: fotografia, fotografia_sha256: createHash('sha256').update(raw).digest('hex')};
  assert.equal(foto.etichetta, '2I');
  const ingredientiPerCategoria = new Map(
    foto.tabelle.categorie.righe.map(({ codice }) => [codice, new Set()]),
  );
  for (const { food_id, categoria } of foto.tabelle.categorie_alimenti.righe) {
    ingredientiPerCategoria.get(categoria).add(food_id);
  }
  assert.ok(ingredientiPerCategoria.get('legumi').has('farina_ceci_it'));
  assert.ok(ingredientiPerCategoria.get('legumi').has('tofu_it'));
  assert.ok(!ingredientiPerCategoria.get('legumi').has('fagiolini_it'));
  assert.ok(ingredientiPerCategoria.get('glutine').has('panna_avena_it'));
  assert.ok(ingredientiPerCategoria.get('lattosio').has('biscotti_secchi_it'));
  assert.ok(ingredientiPerCategoria.get('lattosio').has('cioccolato_fondente_it'));

  const fd = fs.openSync(output, 'wx');
  try {
    for (const [categoria, base, tipo] of casi) {
      const vietati = ingredientiPerCategoria.get(categoria);
      assert.ok(vietati?.size, 'Categoria assente o vuota: ' + categoria);
      const profilo = structuredClone(profili.find(p => p.id === base));
      profilo.vincoli = [{ categoria, tipo, severita: 'assoluto' }];
      const seme = 101;
      let esito;
      try {
        const piano = await genera({ profilo, seme, fotografia });
        const giudizio = await valuta(piano, profilo, foto, riferimento);
        const violazioni = [];
        for (const giorno of piano.giorni) {
          for (const pasto of giorno.pasti) {
            for (const piatto of pasto.piatti) {
              for (const ingrediente of piatto.ingredienti) {
                if (ingrediente.grammi > 0 && vietati.has(ingrediente.food_id)) {
                  violazioni.push({ giorno: giorno.giorno, pasto: pasto.id,
                    piatto: piatto.dish_id, ingrediente: ingrediente.food_id });
                }
              }
            }
          }
        }
        esito = { categoria, base, seme, esito: piano.esito, giudice: giudizio.esito,
          violazioni, violazioni_giudice: giudizio.violazioni,
          tempo_ms: piano.tempo_ms, motivo: piano.motivo, gradino: piano.gradino };
        if (piano.esito !== 'piano' || giudizio.esito !== 'PASSA' || violazioni.length) process.exitCode = 1;
      } catch (errore) {
        esito = { categoria, base, seme, errore: errore.message };
        process.exitCode = 1;
      }
      fs.writeSync(fd, JSON.stringify(esito) + '\n');
      console.log(categoria, esito.giudice ?? 'ERRORE', esito.violazioni?.length ?? '—');
    }
  } finally {
    fs.closeSync(fd);
  }
}

main(...process.argv.slice(2)).catch(errore => {
  console.error(errore.message);
  process.exitCode = 1;
});
