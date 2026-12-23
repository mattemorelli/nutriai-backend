// Collaudo HTTP del piano Python nell'app: server.js vero, Python vero, archivio
// SQLite in memoria, database finto in sola lettura. Non tocca Supabase.
//   node scripts/collaudo-piano-locale.js [P01,P06,P08,P10,P19]
const fs = require('node:fs'), path = require('node:path'), Module = require('node:module'), crypto = require('node:crypto'), { once } = require('node:events');
const { avviaBackendLocale } = require('../test/fixtures/backend-locale.cjs');
const { creaArchivioLocale } = require('../archivio-generatore-locale');
const { ServizioPythonLocale } = require('../servizio-python-locale');
const { valuta } = require('../banco/criteri');
const { valuta: valutaCalendario } = require('../banco/criteri-calendario');
const { indici } = require('../banco/catalogo');

const radice = path.join(__dirname, '..');
const file = path.join(radice, 'banco/catalogo/2026-12-18-lancio-italia.json');
const sha = crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const foto = JSON.parse(fs.readFileSync(file, 'utf8'));
const alimenti = foto.tabelle.foods.righe;
const profili = require('../banco/profili.json');
const scelti = (process.argv[2] || 'P01,P06,P08,P10,P19').split(',');
// I giudici dei banchi, senza lanciare i banchi e senza modificarli.
function giudice(nome, coda, esporta) {
  const f = path.join(radice, 'banco', nome), testo = fs.readFileSync(f, 'utf8'), taglio = testo.indexOf(coda);
  if (taglio < 0) throw new Error('Giudice non riconosciuto: ' + nome);
  const m = new Module(f, module); m.filename = f; m.paths = module.paths;
  m._compile(testo.slice(0, taglio) + `\nmodule.exports = {${esporta}};`, f);
  return m.exports;
}
const cambi = giudice('esegui-cambi.js', '\nesegui().catch', 'verifica');
const sgarro = giudice('esegui-sgarro.js', '\ntry {\n  esegui();', 'verifica');
const budget = giudice('esegui-budget.js', '\nasync function main()', 'costo, listino');
const SEGNI = ['plan_item_id', 'bloccato', 'stato', 'ripristino_salto', 'spostato_da_giorno', 'sostituito_da_dish_id'];
const senzaSegni = x => JSON.parse(JSON.stringify(x, (k, v) => (SEGNI.includes(k) ? undefined : v)));
const adesso = () => new Date('2026-12-22T10:00:00');
const SEME = 101;
const idx = indici(foto), prezzi = budget.listino();

async function collauda(p) {
  const archivio = creaArchivioLocale(':memory:'), servizio = new ServizioPythonLocale();
  const vincoli = p.vincoli.map(v => ({ kind: v.tipo, severity: v.severita, categoria: v.categoria ?? null, food_id: v.food_id ?? null, subject: v.soggetto ?? null }));
  const tabelle = {
    users: [{ is_pro: true, sex: p.sesso, birth_year: 2026 - p.eta, height_cm: p.altezza_cm, diet: p.dieta, goal: 'mantenimento',
      household_size: 1, cook_days: p.giorni_cucina, lunch_away: p.pranzo_fuori, evening_minutes: p.cena_min, attrezzi: p.attrezzi.filter(a => a !== 'piano cottura') }],
    body_measurements: [{ weight_kg: p.peso_kg }],
    training_sessions: p.forza_min_settimana ? [{ activity: 'pesi', minutes_per_week: p.forza_min_settimana }] : [],
    user_constraints: vincoli,
    energy_targets: [{ id: 'target', kcal: p.kcal }],
  };
  const { server, richiesteDb } = avviaBackendLocale({
    archivio, servizio, adesso, fotografia: { fotografia: file, fotografia_sha256: sha },
    leggi: (url, auth) => {
      if (url.pathname === '/auth/v1/user') return { id: auth.slice(7) };
      const tabella = url.pathname.split('/').pop();
      if (tabella === 'foods') {
        const ids = (url.searchParams.get('id') || '').replace(/^in\.\(|\)$/g, '').split(',').map(x => x.replace(/"/g, ''));
        return alimenti.filter(a => ids.includes(String(a.id)));
      }
      return Number(url.searchParams.get('offset') || 0) ? [] : (tabelle[tabella] ?? []);
    },
  });
  await once(server, 'listening');
  const chiedi = async (percorso, corpo) => {
    const t0 = Date.now();
    const res = await fetch('http://127.0.0.1:' + server.address().port + percorso, {
      method: corpo ? 'POST' : 'GET', headers: { authorization: 'Bearer ' + p.id, 'content-type': 'application/json' },
      body: corpo ? JSON.stringify(corpo) : undefined,
    });
    return { stato: res.status, json: await res.json(), ms: Date.now() - t0 };
  };
  const passi = [], nota = (passo, ok, extra = '') => { passi.push({ passo, ok, extra }); console.log(p.id, ok ? 'OK ' : 'NO ', passo, extra); };
  try {
    const corpoPiano = { seme: SEME };
    let r = await chiedi('/genera-piano', corpoPiano);
    if (r.stato !== 200) { nota('genera', false, `${r.stato} ${r.json.errore ?? ''} ${r.json.motivo?.frase ?? ''} ${JSON.stringify(r.json.motivo?.dettaglio ?? '')} ${r.ms} ms`); return passi; }
    let id = r.json.id_locale;
    nota('genera', true, `${r.ms} ms`);
    const interno = x => x.piano ?? x;
    const salvato = () => interno(archivio.leggiPiano(p.id, id));
    const profiloGiudice = p;
    const giudica = async momento => {
      const v = await valuta({ ...salvato(), seme: salvato().seme ?? SEME }, profiloGiudice, foto, { percorso_fotografia: file, fotografia_sha256: sha });
      nota('giudice dopo ' + momento, v.violazioni.length === 0, v.violazioni.slice(0, 3).map(x => `${x.criterio} g${x.giorno}`).join(', '));
    };
    await giudica('genera');
    const piatti = () => salvato().giorni.flatMap(g => g.pasti.flatMap(m => m.piatti.map(d => ({ ...d, g: g.giorno, pasto: m.id }))));

    r = await chiedi('/piano/locale:' + id);
    nota('apri', r.stato === 200 && r.json.giorni.length === 7);
    r = await chiedi('/piatto/' + piatti()[1].plan_item_id);
    nota('apri un piatto', r.stato === 200 && r.json.ingredienti.length > 0, r.stato === 200 ? r.json.nome : r.json.errore);

    const controllaSpesa = async momento => {
      const s = await chiedi('/spesa?plan_id=locale:' + id);
      if (s.stato !== 200) return nota('spesa ' + momento, false, `${s.stato} ${s.json.errore}`);
      const attesi = new Map();
      for (const d of piatti()) if (d.stato !== 'saltato') for (const i of d.ingredienti) attesi.set(i.food_id, (attesi.get(i.food_id) || 0) + i.grammi);
      const voci = s.json.reparti.flatMap(x => x.voci);
      const diverse = voci.filter(v => v.grammi != null && Math.abs(v.grammi - Math.round(attesi.get(v.food_id) || 0)) > 1);
      const mancanti = [...attesi].filter(([f, g]) => g >= 1 && !voci.some(v => v.food_id === f) && !['acqua'].includes(f));
      nota('spesa ' + momento, !diverse.length && !mancanti.length,
        `${voci.length} voci` + (diverse.length ? `; diverse ${diverse.slice(0, 3).map(v => `${v.food_id} ${v.grammi}/${attesi.get(v.food_id)?.toFixed(1)}`)}` : '') +
        (mancanti.length ? `; mancanti ${mancanti.slice(0, 5).map(x => x[0])}` : ''));
    };
    await controllaSpesa('iniziale');

    // sostituisci: la prima cena che ha alternative
    let fatto = false;
    for (const d of piatti().filter(d => d.pasto.startsWith('cena') && !d.avanzo).slice(0, 4)) {
      r = await chiedi('/sostituisci', { item_id: d.plan_item_id });
      if (r.stato === 200 && r.json.proposte.length) {
        const a = await chiedi('/sostituisci/applica', { item_id: d.plan_item_id, dish_id: r.json.proposte[0].dish_id, portion_g: r.json.proposte[0].portion_g });
        nota('sostituisci', a.stato === 200, `${d.nome} -> ${r.json.proposte[0].nome}; ${r.json.proposte.length} proposte; ${r.ms}+${a.ms} ms ${a.json.errore ?? ''}`);
        fatto = a.stato === 200;
        break;
      }
      console.log(p.id, '   senza proposte:', d.nome, r.stato, r.json.errore ?? '', r.ms + ' ms');
    }
    if (!fatto && !passi.some(x => x.passo === 'sostituisci')) nota('sostituisci', false, 'nessuna proposta su 4 cene');
    await giudica('sostituisci'); await controllaSpesa('dopo il cambio');

    const tenuto = piatti().find(d => d.g === 4 && d.pasto.startsWith('cena'));
    r = await chiedi('/blocca', { plan_item_id: tenuto.plan_item_id, bloccato: true });
    nota('blocca', r.stato === 200);
    r = await chiedi('/genera-piano', { seme: SEME + 101 });
    if (r.stato === 200) {
      id = r.json.id_locale;
      nota('rigenera con il piatto tenuto', piatti().some(d => d.plan_item_id === tenuto.plan_item_id && d.dish_id === tenuto.dish_id && d.g === 4), `${r.ms} ms`);
      await giudica('rigenera');
    } else nota('rigenera con il piatto tenuto', false, `${r.stato} ${r.json.errore} ${r.ms} ms`);

    const daSaltare = piatti().find(d => d.g === 3 && !d.avanzo && !d.bloccato);
    r = await chiedi('/salta', { item_id: daSaltare.plan_item_id });
    nota('salta', r.stato === 200, r.json.errore ?? '');
    await controllaSpesa('dopo il salto');
    r = await chiedi('/salta', { item_id: daSaltare.plan_item_id, annulla: true });
    nota('rimetti', r.stato === 200, r.json.errore ?? `${r.ms} ms`);

    const daSpostare = piatti().find(d => d.g === 5 && d.pasto.startsWith('cena') && !d.avanzo);
    // Non ogni coppia di giorni e' compatibile: si provano piu' piatti finche' uno scambio riesce.
    let mosso = null, prove = 0;
    for (const d of piatti().filter(x => ['pranzo', 'cena'].includes(x.pasto) && !x.avanzo && !x.bloccato && x.g >= 2)) {
      for (const giorno of [2, 3, 5, 6, 7].filter(g => g !== d.g)) {
        r = await chiedi('/sposta', { item_id: d.plan_item_id, giorno });
        prove++;
        if (r.stato === 200) { mosso = { d, giorno }; break; }
        if (!['spostamento_non_compatibile', 'avanzi_collegati'].includes(r.json.errore)) { nota('sposta: risposta inattesa', false, `${r.stato} ${r.json.errore}`); break; }
      }
      if (mosso || prove >= 60) break;
    }
    nota('sposta', !!mosso && piatti().some(d => d.plan_item_id === mosso.d.plan_item_id && d.g === mosso.giorno),
      mosso ? `${mosso.d.nome}: giorno ${mosso.d.g} -> ${mosso.giorno}; ${prove} tentativi; ${r.ms} ms` : `nessuno su ${prove}; ultimo ${r.json.errore}`);
    await giudica('sposta');

    r = await chiedi('/esito', { plan_item_id: piatti().find(d => d.g === 2).plan_item_id, status: 'saltato', skip_reason: 'fuori_casa' });
    nota('esito mangio fuori', r.stato === 200);

    // Il piatto tenuto si libera: il cambio puo' riguardare anche lui.
    r = await chiedi('/blocca', { plan_item_id: tenuto.plan_item_id, bloccato: false });
    nota('sblocca', r.stato === 200, r.json.errore ?? '');

    // Giorni da 0 a 6: oggi martedi' = 1.
    let base = salvato();
    r = await chiedi('/genera-piano', { operazione: 'cambia_pasto', piano_corrente: base, oggi: 1, giorno: 4, pasto: 'cena', nuovo_stato: 'fuori' });
    nota('mangio fuori venerdi sera', r.stato === 200, `${r.stato} ${r.json.motivo?.frase ?? ''} ${r.ms} ms`);
    if (r.stato === 200) {
      id = r.json.id_locale;
      const v = await cambi.verifica(senzaSegni(base), { out: senzaSegni(r.json), parete_ms: r.ms }, { oggi: 1, giorno: 4, pasto: 'cena' }, p, foto, idx);
      nota('giudice dei cambi', v.violazioni.length === 0, v.violazioni.slice(0, 3).map(x => `${x.criterio}: ${x.messaggio}`).join('; '));
      await controllaSpesa('dopo mangio fuori');
      const altro = piatti().find(d => d.g === 6 && d.pasto === 'cena' && !d.avanzo);
      r = await chiedi('/sostituisci', { item_id: altro.plan_item_id });
      nota('sostituisci dopo mangio fuori', r.stato === 200, `${r.stato} ${r.json.errore ?? r.json.proposte.length + ' proposte'} ${r.ms} ms`);
    }

    // Sgarro sulla settimana gia' cambiata: il generatore tiene i pasti com'erano, quindi il giudice degli
    // sgarri (che da un piano parziale vuole la fascia per pasto anche nei giorni non toccati) non si applica.
    // Poi lo stesso sgarro su una settimana appena creata, con il giudice intero.
    for (const nuova of [false, true]) {
      const caso = nuova ? 'su settimana nuova' : 'dopo mangio fuori';
      if (nuova) {
        r = await chiedi('/genera-piano', { seme: SEME, mantieni_bloccati: false });
        if (r.stato !== 200) { nota('settimana nuova per lo sgarro', false, `${r.stato} ${r.ms} ms`); break; }
        id = r.json.id_locale;
      }
      base = salvato();
      r = await chiedi('/genera-piano', { operazione: 'imposta_sgarro', piano_corrente: base, oggi: 1, giorni: [5], pasto: 'cena' });
      nota('sgarro sabato sera ' + caso, r.stato === 200, `${r.stato} ${r.json.motivo?.frase ?? ''} ${r.ms} ms`);
      if (r.stato !== 200) continue;
      id = r.json.id_locale;
      let motivo = '';
      try { sgarro.verifica(senzaSegni(base), senzaSegni(r.json), [5], p.kcal, idx.alimenti); } catch (e) { motivo = e.message.slice(0, 200); }
      if (nuova) nota('giudice degli sgarri', !motivo, motivo);
      else console.log(p.id, '    fuori dal giudice:', motivo || 'nessuna differenza', `; piatti invariati ${r.json.cambio?.piatti_invariati ?? r.json.piatti_invariati}/${r.json.cambio?.piatti_totali_modificabili ?? r.json.piatti_totali_modificabili}`);
      nota('sabato sera senza piatti ' + caso, !piatti().some(d => d.g === 6 && d.pasto === 'cena'));
      await controllaSpesa('dopo sgarro ' + caso);
      const altro = piatti().find(d => d.g === 7 && d.pasto === 'cena' && !d.avanzo);
      if (altro) {
        r = await chiedi('/sostituisci', { item_id: altro.plan_item_id });
        nota('sostituisci dopo sgarro ' + caso, r.stato === 200, `${r.stato} ${r.json.errore ?? r.json.proposte.length + ' proposte'} ${r.ms} ms`);
        const q = r.stato === 200 && r.json.proposte[0];
        if (q) {
          const a = await chiedi('/sostituisci/applica', { item_id: altro.plan_item_id, dish_id: q.dish_id, portion_g: q.portion_g });
          nota('applica dopo sgarro ' + caso, a.stato === 200 && !piatti().some(d => d.g === 6 && d.pasto === 'cena'), `${a.stato} ${a.json.errore ?? ''}`);
        }
      }
    }

    // Due «non mi piace»: uno dato con il generatore vecchio, uno ora. Stesso seme, il piatto sparisce.
    r = await chiedi('/genera-piano', { seme: SEME, mantieni_bloccati: false });
    if (r.stato === 200) {
      id = r.json.id_locale;
      const no = piatti().find(d => d.pasto === 'cena' && !d.avanzo);
      tabelle.meal_outcomes = [{ dish_id: no.dish_id, status: 'saltato', skip_reason: 'gusto' }];
      await chiedi('/esito', { plan_item_id: no.plan_item_id, status: 'saltato', skip_reason: 'gusto' });
      const vicino = piatti().find(d => d.g === 6 && d.pasto === 'cena' && !d.avanzo && d.dish_id !== no.dish_id);
      r = await chiedi('/sostituisci', { item_id: vicino.plan_item_id });
      nota('due no: gli altri piatti si cambiano, quello non si propone', r.stato === 200 && r.json.proposte.every(x => x.dish_id !== no.dish_id), `${r.stato} ${r.json.errore ?? r.json.proposte.length + ' proposte'}`);
      r = await chiedi('/genera-piano', { seme: SEME, mantieni_bloccati: false });
      if (r.stato === 200) id = r.json.id_locale;
      nota('due no: non torna nella settimana nuova', r.stato === 200 && !piatti().some(d => d.dish_id === no.dish_id), `${no.nome}; ${r.stato} ${r.ms} ms`);
      if (r.stato === 200) await giudica('due non mi piace');
      tabelle.meal_outcomes = [];
    } else nota('due no: settimana di partenza', false, `${r.stato} ${r.ms} ms`);

    r = await chiedi('/genera-piano', { seme: SEME, mantieni_bloccati: false, budget_fascia: 'media' });
    nota('budget fascia media', r.stato === 200, `${r.stato} ${r.json.motivo?.frase ?? ''} ${r.ms} ms`);
    if (r.stato === 200) {
      id = r.json.id_locale;
      const limite = salvato().budget_limite_euro_settimana, spende = () => budget.costo(salvato(), prezzi);
      nota('budget: spesa entro il limite', spende().euro <= limite + 1e-8 && !spende().mancanti.length, `${spende().euro.toFixed(2)} su ${limite.toFixed(2)} euro`);
      await giudica('budget');
      for (const d of piatti().filter(x => x.pasto === 'cena' && !x.avanzo).slice(0, 4)) {
        r = await chiedi('/sostituisci', { item_id: d.plan_item_id });
        if (r.stato === 200 && !r.json.proposte.length) continue;
        const q = r.stato === 200 ? r.json.proposte[0] : null;
        const a = q ? await chiedi('/sostituisci/applica', { item_id: d.plan_item_id, dish_id: q.dish_id, portion_g: q.portion_g }) : r;
        nota('budget: cambio ancora entro il limite', a.stato === 200 && spende().euro <= limite + 1e-8, `${a.stato} ${a.json.errore ?? ''} ${spende().euro.toFixed(2)} euro`);
        break;
      }
    }

    for (const scelta of ['pranzo_e_cena', 'solo_cena']) {
      r = await chiedi('/genera-piano', { seme: SEME, mantieni_bloccati: false, pasti_scelti: scelta });
      if (r.stato !== 200) { nota('pasti scelti ' + scelta, [422, 503].includes(r.stato) && !!r.json.motivo?.frase, `senza piano: ${r.stato} ${r.json.motivo?.frase ?? ''} ${r.ms} ms`); continue; }
      id = r.json.id_locale;
      const v = valutaCalendario(p, scelta, senzaSegni(salvato()), foto, r.ms);
      nota('pasti scelti ' + scelta, v.violazioni.length === 0, `${r.ms} ms ${v.violazioni.slice(0, 3).map(x => x.criterio + ': ' + x.messaggio).join('; ')}`);
      await controllaSpesa(scelta);
      const d = piatti().find(x => x.pasto === 'cena' && !x.avanzo);
      const c = await chiedi('/sostituisci', { item_id: d.plan_item_id });
      nota('sostituisci con ' + scelta, c.stato === 200, `${c.stato} ${c.json.errore ?? c.json.proposte.length + ' proposte'} ${c.ms} ms`);
    }

    nota('database solo in lettura', richiesteDb.every(x => x.metodo === 'GET' || x.metodo === 'HEAD'));
  } finally {
    await servizio.chiudi();
    await new Promise(fine => server.close(fine));
  }
  return passi;
}

(async () => {
  const tutti = {};
  for (const id of scelti) tutti[id] = await collauda(profili.find(p => p.id === id));
  const no = Object.entries(tutti).flatMap(([id, passi]) => passi.filter(x => !x.ok).map(x => `${id} ${x.passo} ${x.extra}`));
  console.log(`\n${Object.values(tutti).flat().length} passi, ${no.length} non superati`);
  for (const n of no) console.log(' -', n);
  process.exit(no.length ? 1 : 0);
})();
