const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const [root, profiles, id, catalog] = process.argv.slice(2);
const profile = JSON.parse(fs.readFileSync(profiles)).find(p => p.id === id);
const { datiProfilo } = require(path.join(root, 'banco/client-memoria.js'));
const target = datiProfilo(profile).energy_targets[0];
const fotografia = path.join(root, catalog);
console.log(JSON.stringify({
  profilo: profile, seme: 101, fotografia,
  fotografia_sha256: crypto.createHash('sha256').update(fs.readFileSync(fotografia)).digest('hex'),
  kcal: target.kcal, protein_g_min: target.protein_g_min,
}));
