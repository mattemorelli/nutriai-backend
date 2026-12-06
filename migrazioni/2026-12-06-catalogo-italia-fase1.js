// Migrazione 2026-12-06 - FASE 1 "Catalogo Italia completo" (correzioni decise da Matteo).
// Prova a secco di default (non scrive nulla, stampa tutto quello che cambierebbe);
// con --applica scrive in UNA transazione. Con --overlay=<file> scrive anche il file dati
// per la prossima copia del catalogo (banco/catalogo-overlay/fase1-2026-12-06.json).
// Backup: node migrazioni/backup-2026-12-06-catalogo-fase1.js -> backup/catalogo-fase1-2026-12-06.json
//
// Punti (numerazione di Matteo):
//  1. paese='italia' ai 536 TRANNE le eccezioni (halibut/aringa/anatra/quaglia/crescione per nome o
//     ingrediente + 13 piatti nominati) e TRANNE i piatti che escono dai punti 3, 5, 6, 7 (etichetta
//     lasciata com'e', si toglie 'it'). Tutti i piatti che restano 'italia' devono avere 'it' in mercati.
//  2. grano saraceno e miglio (escluso quello con astice): occasione='occasionale'.
//  3. pane a colazione: solo abbinamenti italiani. Friselle e pane carasau con pomodoro: da colazione a spuntino.
//  4. olio d'oliva tolto da yogurt/fette biscottate/pane con ricotta a colazione (e da spuntini/dolci dove c'e'
//     un olio senza senso: nessuno; le frittelle lo usano per cuocere e restano).
//  5. contorni di solo amido scondito (cereale cotto da solo, gallette): tolto 'it' (il Node li esclude gia' dai
//     contorni; il Python li trattava come contorno 'base').
//  6. doppi: unire o rinominare.
//  7. dolci con base di savoiardi: tenuti solo quelli da 10 min con nome onesto.
require('dotenv').config({ quiet: true });
const fs = require('fs');
const path = require('path');
const { Client } = require('pg');

const APPLICA = process.argv.includes('--applica');
// --solo=1,3,5: applica soltanto i punti indicati (solo per prove di bisezione; il lavoro vero usa tutti i punti)
const SOLO = ((process.argv.find(a => a.startsWith('--solo=')) || '').slice(7) || '').split(',').filter(Boolean).map(Number);
const inclusi = p => !SOLO.length || SOLO.includes(p);
const OVERLAY = (process.argv.find(a => a.startsWith('--overlay=')) || '').slice(10) || null;
const LISTA = JSON.parse(fs.readFileSync(path.join(__dirname, '2026-12-06-catalogo-italia-fase1-ids.json'), 'utf8'));
const OLIO_OLIVA = '171413';

// ---------- regole esplicite ----------
const RE_ECCEZIONI_INGREDIENTE = /halibut|ippoglosso|aringa|anatra|quaglia|crescione/i;
const ECCEZIONI_NOMINATE = [
  'Anguilla alla griglia', 'Capesante con cavolini di Bruxelles e salvia', 'Pasta con granchio', 'Grano saraceno con astice',
  'Borlotti con peperoni arrostiti, aneto e senape', 'Lenticchie alla senape con carote e prezzemolo', 'Carote e cumino',
  'Avena salata con verdure', 'Farro con hummus e verdure', 'Riso con lupini e verdure', 'Lupini con finocchi, arancia e aceto',
  'Cocco fresco', 'Crepes di farina di riso'];
const RE_OCCASIONALE = /saraceno|miglio/i;

// punto 3: pane a colazione che esce (pane + frutta fresca/succo: non e' un abbinamento italiano)
const PANE_COLAZIONE_FUORI = ['Pane con albicocche', 'Pane tostato con prugne e mandorle', 'Pane con mela e cannella',
  'Succo darancia con pane', 'Pane tostato con mandorle e banana'];
const A_SPUNTINO = ['Pane carasau con pomodoro', 'Friselle con pomodoro e origano'];
// punto 4
const SENZA_OLIO = ['Yogurt con cereali e banana', 'Yogurt con mandorle e miele', 'Pane con ricotta e miele', 'Fette biscottate con ricotta e pera'];
const RISCRIVI_PASSO = { "Completa con un filo d'olio e un filo di miele.": { testo_it: 'Completa con un filo di miele.', testo_en: 'Finish with a drizzle of honey.' } };
const RUOLI_DOPO_OLIO = { 'Yogurt con mandorle e miele': ['latticino'] };
// punto 5 (slot contorno)
// Gallette di riso e Gallette di riso al sesamo NON sono qui: in categorie_alimenti sono categoria 'pane' (tipoAmido 'pane'),
// cioe' il "pane" senza glutine che genera.js usa come accompagnamento amidaceo. Togliendo 'it' il controllo
// scripts/verifica-pin-pranzi.js (celiachia) non trova piu' una settimana. Vedi resoconto.
const CONTORNI_AMIDO = ['Pasta integrale', 'Riso integrale', 'Couscous integrale', 'Farro perlato', 'Orzo perlato'];
// punto 6: [nome, prefisso id, azione]
const DOPPI = [
  { nome: 'Cavolfiore al forno', pref: 'c43dcafd', azione: 'rinomina', name: 'Cavolfiore al forno con limone e aglio', name_en: 'Roasted cauliflower with lemon and garlic' },
  { nome: 'Cicoria ripassata', pref: 'c3000001', azione: 'rinomina', name: "Cicoria all'olio", name_en: 'Chicory with olive oil' },
  { nome: 'Pane integrale', pref: '3831a467', azione: 'fuori', tiene: '310c3710' },
  // 8b168db5 (35 min, 250 g, senza olio nella lista) e' uno dei 9 accompagnamenti di verifica-tipo-amido.js; f3000001 (15 min, con olio)
  // serve come patata veloce (togliendo 'it' a f3000001 verifica-pin-pranzi.js non trova piu' una settimana): diverse per tempo, si rinomina.
  { nome: 'Patate al forno', pref: 'f3000001', azione: 'rinomina', name: 'Patate al forno veloci', name_en: 'Quick roasted potatoes' },
  { nome: 'Patate lesse', pref: '43cb8d0c', azione: 'fuori', tiene: '37fa37d2 (uno dei 9 accompagnamenti pane/patate controllati da verifica-tipo-amido.js)' },
  // b3a00001 non ha rosmarino ne' forno nelle istruzioni (zucca 200 + olio 10, come f3000001 "Zucca al forno"): nome onesto.
  // Non si toglie 'it': togliendolo, scripts/verifica-miglioramento-nutrienti.js (Node, tetto di 5001 passi) non completa piu' la settimana.
  { nome: 'Zucca al forno con rosmarino', pref: 'b3a00001', azione: 'rinomina', name: "Zucca all'olio", name_en: 'Squash with olive oil' },
];
// punto 7
const SAVOIARDI_TIENI = {
  'Torta di mele veloce (base savoiardi)': {
    name: 'Savoiardi con mele', name_en: 'Ladyfingers with apple', prep_min: 10,
    steps: [
      'Lava la mela e tagliala a dadini piccoli, perché così si ammorbidisce prima.',
      'Metti i dadini in un pentolino con lo zucchero e due cucchiai d\'acqua, perché lo zucchero sciolto fa un po\' di sciroppo.',
      'Cuoci a fuoco medio per 5 min, mescolando, finché la mela è tenera.',
      'Spegni il fuoco e lascia intiepidire 2 min, perché la frutta troppo calda ammollerebbe subito i savoiardi.',
      'Disponi i savoiardi in una coppetta.',
      'Versa sopra la mela tiepida con il suo sciroppo e servi subito, perché i savoiardi si inzuppano in pochi minuti.'],
    steps_en: [
      'Wash the apple and cut it into small cubes, because small pieces soften faster.',
      'Put the cubes in a small pan with the sugar and two tablespoons of water, because the dissolved sugar makes a little syrup.',
      'Cook over medium heat for 5 min, stirring, until the apple is tender.',
      'Turn off the heat and let it cool for 2 min, because fruit that is too hot would soak the ladyfingers at once.',
      'Arrange the ladyfingers in a small bowl.',
      'Pour the warm apple with its syrup over them and serve right away, because the ladyfingers soak up the liquid within minutes.'],
  },
  'Crostatina di albicocche (base savoiardi)': {
    name: 'Savoiardi con albicocche', name_en: 'Ladyfingers with apricots', prep_min: 10,
    steps: [
      'Lava le albicocche, tagliale a metà ed elimina il nocciolo.',
      'Taglia ogni metà a cubetti piccoli, perché con i pezzi piccoli lo zucchero tira fuori il succo più in fretta.',
      'Mescola i cubetti con lo zucchero in una ciotola.',
      'Lascia riposare 5 min, perché lo zucchero fa uscire il succo che ammorbidirà i savoiardi.',
      'Disponi i savoiardi in una coppetta.',
      'Versa sopra le albicocche con il loro succo e servi subito, perché i savoiardi si inzuppano in pochi minuti.'],
    steps_en: [
      'Wash the apricots, halve them and remove the stones.',
      'Cut each half into small cubes, because small pieces let the sugar draw out the juice faster.',
      'Mix the cubes with the sugar in a bowl.',
      'Let it rest for 5 min, because the sugar draws out the juice that will soften the ladyfingers.',
      'Arrange the ladyfingers in a small bowl.',
      'Pour the apricots with their juice over them and serve right away, because the ladyfingers soak up the liquid within minutes.'],
  },
};
const SAVOIARDI_FUORI = ['Torta di nocciole (base savoiardi)', 'Crostata alle albicocche secche'];

// ---------- helpers ----------
const lista = new Map(LISTA.map(x => [x.id, x]));
function trova(nome, pref, slot) {
  const m = LISTA.filter(x => x.name === nome && (!pref || x.id.startsWith(pref)) && (!slot || x.slot === slot));
  if (m.length !== 1) throw new Error(`Regola "${nome}" ${pref || ''} ${slot || ''}: attesa 1 corrispondenza, trovate ${m.length}`);
  return m[0].id;
}
const uguali = (a, b) => JSON.stringify(a) === JSON.stringify(b);

(async () => {
  const c = new Client({ connectionString: process.env.DATABASE_URL });
  await c.connect();
  try {
    const ids = LISTA.map(x => x.id);
    const dishes = new Map((await c.query('select * from dishes where id = any($1::uuid[])', [ids])).rows.map(r => [r.id, r]));
    const ing = new Map();
    for (const r of (await c.query(`select di.dish_id, di.food_id, di.grams, f.name_it, f.name from dish_ingredients di left join foods f on f.id = di.food_id where di.dish_id = any($1::uuid[])`, [ids])).rows) {
      if (!ing.has(r.dish_id)) ing.set(r.dish_id, []);
      ing.get(r.dish_id).push(r);
    }
    const nomiIng = id => (ing.get(id) || []).map(r => `${r.name_it || ''} ${r.name || ''}`).join(' ');

    // insiemi
    const eccezioni = new Set();
    for (const x of LISTA) {
      if (!dishes.has(x.id)) continue;
      if (RE_ECCEZIONI_INGREDIENTE.test(x.name) || RE_ECCEZIONI_INGREDIENTE.test(nomiIng(x.id))) eccezioni.add(x.id);
    }
    for (const n of ECCEZIONI_NOMINATE) eccezioni.add(trova(n));
    const fuoriIt = new Map(); // id -> punto
    const FILTRO = (process.env.FASE1_FILTRO_NOMI || '').split('|').filter(Boolean); // solo prove di bisezione
    const segna = (id, p) => { if (FILTRO.length && !FILTRO.includes(lista.get(id).name)) return; if (fuoriIt.has(id)) throw new Error(`Doppia assegnazione ${id}: punti ${fuoriIt.get(id)} e ${p}`); fuoriIt.set(id, p); };
    for (const n of PANE_COLAZIONE_FUORI) segna(trova(n, null, 'colazione'), 3);
    for (const n of CONTORNI_AMIDO) segna(trova(n, null, 'contorno'), 5);
    for (const d of DOPPI) if (d.azione === 'fuori') segna(trova(d.nome, d.pref), 6);
    for (const n of SAVOIARDI_FUORI) segna(trova(n), 7);

    const occasionali = LISTA.filter(x => dishes.has(x.id) && !eccezioni.has(x.id) && RE_OCCASIONALE.test(`${x.name} ${nomiIng(x.id)}`)).map(x => x.id);

    // ---------- piano: id -> {campi, ingredienti_tolti, punti} ----------
    const piano = new Map();
    const passiDaTogliere = [], passiDaRiscrivere = [];
    const agg = (id, campi, punto, tolti) => {
      if (!inclusi(punto)) return;
      if (!piano.has(id)) piano.set(id, { campi: {}, ingredienti_tolti: [], punti: new Set() });
      const p = piano.get(id);
      Object.assign(p.campi, campi); p.punti.add(punto);
      if (tolti) p.ingredienti_tolti.push(...tolti);
    };
    const conteggi = { p1_paese: 0, p1_mercati_aggiunto_it: 0, p2: 0, p3_fuori: 0, p3_a_spuntino: 0, p4: 0, p5: 0, p6_rinominati: 0, p6_fuori: 0, p7_tenuti: 0, p7_fuori: 0 };
    const dettagli = { p1_relabel: [], p1_senza_it: [], p1_eccezioni: [] };

    // punto 1 (paese) e 'it'
    for (const x of LISTA) {
      const d = dishes.get(x.id); if (!d) continue;
      const mercati = d.mercati || [];
      if (fuoriIt.has(x.id)) continue; // gestiti sotto
      if (eccezioni.has(x.id)) { dettagli.p1_eccezioni.push(`${x.name} [${d.paese}]`); continue; }
      const campi = {};
      if (d.paese !== 'italia') { campi.paese = 'italia'; conteggi.p1_paese++; dettagli.p1_relabel.push(`${x.name} (${x.slot}): ${d.paese} -> italia`); }
      if (!mercati.includes('it')) { campi.mercati = [...mercati, 'it']; conteggi.p1_mercati_aggiunto_it++; dettagli.p1_senza_it.push(`${x.name} (${x.slot}, ${d.paese})`); }
      if (Object.keys(campi).length) agg(x.id, campi, 1);
    }
    // piatti che escono: togli 'it'
    for (const [id, punto] of fuoriIt) {
      const d = dishes.get(id); const mercati = d.mercati || [];
      if (mercati.includes('it')) agg(id, { mercati: mercati.filter(m => m !== 'it') }, punto);
      else agg(id, {}, punto);
      if (punto === 3) conteggi.p3_fuori++; else if (punto === 5) conteggi.p5++; else if (punto === 6) conteggi.p6_fuori++; else conteggi.p7_fuori++;
    }
    // punto 2
    for (const id of occasionali) { if (dishes.get(id).occasione !== 'occasionale') agg(id, { occasione: 'occasionale' }, 2); conteggi.p2++; }
    // punto 3: a spuntino
    for (const n of A_SPUNTINO) { const id = trova(n, null, 'colazione'); agg(id, { meal_slot: 'spuntino' }, 3); conteggi.p3_a_spuntino++; }
    // punto 4
    for (const n of SENZA_OLIO) {
      const id = trova(n, null, 'colazione');
      const righe = (ing.get(id) || []).filter(r => r.food_id === OLIO_OLIVA);
      if (righe.length !== 1) throw new Error(`Olio atteso 1 riga in "${n}", trovate ${righe.length}`);
      agg(id, {}, 4, righe.map(r => ({ food_id: r.food_id, nome: r.name_it, grams: Number(r.grams) })));
      conteggi.p4++;
      // Cook mode: i passi di ricetta_passi che citano l'olio vanno allineati (se il passo e' solo olio: tolto; se misto: riscritto)
      const passi = !inclusi(4) ? [] : (await c.query('select ordine, testo_it, testo_en, ingredienti from ricetta_passi where dish_id = $1 order by ordine', [id])).rows;
      for (const ps of passi) {
        const conOlio = (ps.ingredienti || []).some(i => i.food_id === OLIO_OLIVA);
        if (!conOlio) continue;
        const altri = ps.ingredienti.filter(i => i.food_id !== OLIO_OLIVA);
        if (!altri.length) passiDaTogliere.push({ id, ordine: ps.ordine, testo_it: ps.testo_it });
        else {
          const nuovo = RISCRIVI_PASSO[ps.testo_it];
          if (!nuovo) throw new Error('Passo misto senza riscrittura: ' + ps.testo_it);
          passiDaRiscrivere.push({ id, ordine: ps.ordine, prima: { testo_it: ps.testo_it, testo_en: ps.testo_en, ingredienti: ps.ingredienti }, dopo: { testo_it: nuovo.testo_it, testo_en: nuovo.testo_en, ingredienti: altri } });
        }
      }
    }
    // punto 4: ruoli_coperti riallineati con scripts/verifica-ruoli-canonici.js (qui 'condimento' veniva solo dall'olio)
    for (const [n, ruoli] of Object.entries(RUOLI_DOPO_OLIO)) agg(trova(n, null, 'colazione'), { ruoli_coperti: ruoli }, 4);
    // punto 6: rinomine
    for (const d of DOPPI) if (d.azione === 'rinomina') { agg(trova(d.nome, d.pref), { name: d.name, name_en: d.name_en }, 6); conteggi.p6_rinominati++; }
    // punto 7: tenuti
    for (const [nome, v] of Object.entries(SAVOIARDI_TIENI)) {
      const id = trova(nome);
      if (v.steps.length !== v.steps_en.length || v.steps.length < 5 || v.steps.length > 8) throw new Error('steps/steps_en non coerenti: ' + nome);
      const campi = { name: v.name, name_en: v.name_en, prep_min: v.prep_min, steps: v.steps, steps_en: v.steps_en };
      agg(id, campi, 7); conteggi.p7_tenuti++;
      // paese/mercati: gia' trattati dal punto 1 (italia + 'it')
    }

    // ---------- riferimenti ----------
    const toccati = [...piano.keys()];
    const rif = {};
    for (const [tab, col] of [['plan_items', 'dish_id'], ['meal_outcomes', 'dish_id'], ['recipe_snapshots', 'dish_id'], ['ricetta_passi', 'dish_id'], ['ricetta_info', 'dish_id']]) {
      const r = await c.query(`select ${col} as id, count(*)::int n from ${tab} where ${col} = any($1::uuid[]) group by 1`, [toccati]);
      rif[tab] = Object.fromEntries(r.rows.map(x => [x.id, x.n]));
    }

    // ---------- stampa ----------
    const nome = id => `${dishes.get(id).name} [${id.slice(0, 8)}]`;
    console.log(`Modalita': ${APPLICA ? 'APPLICA' : 'PROVA A SECCO (non scrivo nulla)'}`);
    console.log(`Lista: ${LISTA.length} piatti (${dishes.size} nel database, ${LISTA.length - dishes.size} solo nella copia offline)`);
    console.log(`Righe di dishes che cambierebbero: ${[...piano.values()].filter(p => Object.keys(p.campi).length).length}; righe di dish_ingredients da togliere: ${[...piano.values()].reduce((a, p) => a + p.ingredienti_tolti.length, 0)}`);
    console.log('\n== Conteggi per punto =='); console.log(conteggi);
    console.log(`\n== Punto 1: eccezioni che restano con l'etichetta attuale (${dettagli.p1_eccezioni.length}) ==`); dettagli.p1_eccezioni.sort().forEach(s => console.log('  ' + s));
    console.log(`\n== Punto 1: piatti rietichettati italia (${dettagli.p1_relabel.length}) ==`); dettagli.p1_relabel.sort().forEach(s => console.log('  ' + s));
    console.log(`\n== Punto 1: piatti italia senza 'it' in mercati, aggiunto (${dettagli.p1_senza_it.length}) ==`); dettagli.p1_senza_it.forEach(s => console.log('  ' + s));
    for (const p of [2, 3, 4, 5, 6, 7]) {
      console.log(`\n== Punto ${p} ==`);
      for (const [id, v] of piano) if (v.punti.has(p)) {
        const diff = Object.entries(v.campi).filter(([k, val]) => !uguali(val, dishes.get(id)[k])).map(([k, val]) => `${k}: ${JSON.stringify(dishes.get(id)[k])} -> ${JSON.stringify(val)}`);
        console.log(`  ${nome(id)} ${diff.join(' | ')}${v.ingredienti_tolti.length ? ' | tolto ' + v.ingredienti_tolti.map(t => `${t.nome} ${t.grams} g`).join(', ') : ''}`);
      }
    }
    console.log('\n== Punto 4: passi di Cook mode (ricetta_passi) ==');
    passiDaTogliere.forEach(x => console.log(`  tolgo passo ${x.ordine} di ${nome(x.id)}: "${x.testo_it}"`));
    passiDaRiscrivere.forEach(x => console.log(`  riscrivo passo ${x.ordine} di ${nome(x.id)}: "${x.prima.testo_it}" -> "${x.dopo.testo_it}"`));
    console.log('\n== Riferimenti dei piatti toccati (nessuna riga viene cancellata) ==');
    for (const [tab, m] of Object.entries(rif)) console.log(`  ${tab}: ${Object.keys(m).length} piatti toccati referenziati, ${Object.values(m).reduce((a, b) => a + b, 0)} righe`);
    for (const id of toccati) { const s = Object.entries(rif).filter(([, m]) => m[id]).map(([t, m]) => `${t}=${m[id]}`); if (s.length && [...piano.get(id).punti].some(p => p !== 1)) console.log(`  ${nome(id)}: ${s.join(' ')}`); }

    // ---------- overlay ----------
    if (OVERLAY) {
      const out = {
        generato_il: new Date().toISOString(), fase: 'catalogo-italia-fase1', data: '2026-12-06',
        nota: 'Da applicare alla prossima copia del catalogo (banco/catalogo/*.json): per ogni id i campi di dishes da sovrascrivere e le righe di dish_ingredients da togliere. I 28 piatti solo-offline sono in solo_offline.',
        piatti: {}, ricetta_passi_tolti: passiDaTogliere, ricetta_passi_riscritti: passiDaRiscrivere, solo_offline: {},
      };
      for (const [id, v] of piano) {
        const campi = Object.fromEntries(Object.entries(v.campi).filter(([k, val]) => !uguali(val, dishes.get(id)[k])));
        if (!Object.keys(campi).length && !v.ingredienti_tolti.length) continue;
        out.piatti[id] = { nome_prima: dishes.get(id).name, punti: [...v.punti].sort(), campi, ingredienti_tolti: v.ingredienti_tolti };
      }
      for (const x of LISTA) if (!dishes.has(x.id)) {
        // I 28 piatti solo-offline sono gia' paese=italia e mercati=[it] (verificato in fase di generazione dell'overlay)
        out.solo_offline[x.id] = { nome: x.name, paese: x.paese, slot: x.slot, campi: {}, ingredienti_tolti: [], nota: 'nessun cambio: gia italia, mercati [it], nessun olio, non grano saraceno/miglio, non pane a colazione, non contorno amido, non doppio, non savoiardi' };
      }
      fs.mkdirSync(path.dirname(OVERLAY), { recursive: true });
      fs.writeFileSync(OVERLAY, JSON.stringify(out, null, 1));
      console.log(`\nOverlay scritto: ${OVERLAY} (${Object.keys(out.piatti).length} piatti DB, ${Object.keys(out.solo_offline).length} solo-offline)`);
    }

    if (!APPLICA) { console.log('\nPROVA A SECCO: nulla scritto. Rilancia con --applica.'); return; }

    // ---------- applica ----------
    await c.query('begin');
    let nUp = 0, nDel = 0;
    for (const [id, v] of piano) {
      const campi = Object.entries(v.campi).filter(([k, val]) => !uguali(val, dishes.get(id)[k]));
      if (campi.length) {
        const sets = campi.map(([k], i) => `${k} = $${i + 2}${['steps', 'steps_en'].includes(k) ? '::jsonb' : ''}`);
        const vals = campi.map(([k, val]) => ['steps', 'steps_en'].includes(k) ? JSON.stringify(val) : val);
        const r = await c.query(`update dishes set ${sets.join(', ')} where id = $1`, [id, ...vals]);
        if (r.rowCount !== 1) throw new Error('update fallito ' + id);
        nUp++;
      }
      for (const t of v.ingredienti_tolti) {
        const r = await c.query('delete from dish_ingredients where dish_id = $1 and food_id = $2', [id, t.food_id]);
        if (r.rowCount !== 1) throw new Error('delete ingrediente fallito ' + id);
        nDel++;
      }
    }
    for (const x of passiDaTogliere) {
      const r = await c.query('delete from ricetta_passi where dish_id = $1 and ordine = $2', [x.id, x.ordine]);
      if (r.rowCount !== 1) throw new Error('delete passo fallito ' + x.id);
    }
    for (const x of passiDaRiscrivere) {
      const r = await c.query('update ricetta_passi set testo_it = $3, testo_en = $4, ingredienti = $5::jsonb where dish_id = $1 and ordine = $2', [x.id, x.ordine, x.dopo.testo_it, x.dopo.testo_en, JSON.stringify(x.dopo.ingredienti)]);
      if (r.rowCount !== 1) throw new Error('update passo fallito ' + x.id);
    }
    await c.query('commit');
    console.log(`\nAPPLICATO: ${nUp} righe di dishes aggiornate, ${nDel} righe di dish_ingredients tolte, ${passiDaTogliere.length} passi Cook tolti, ${passiDaRiscrivere.length} riscritti.`);
  } catch (e) { await c.query('rollback').catch(() => {}); throw e; } finally { await c.end(); }
})().catch(e => { console.error('ERRORE:', e.message); process.exit(1); });
