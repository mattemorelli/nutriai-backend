'use strict';
// Regole dei pasti approvate da Matteo il 24/12/2026 (dati/notte/REGOLE-PASTI.md), ricalcolate dai grammi.
// Numeri in buon-senso.json, voce regole_pasti: «ufficiale» è CREA/SINU, «adattamento» è una scelta nostra.
const {gruppoIngrediente} = require('./catalogo');
const soglie = require('./soglie.json');
const {regole_pasti: R} = require('./buon-senso.json');
const stagioni = require('../generatore-py/dati/stagionalita-approvata.json');

const EPS = 1e-6;
const PESCE = new Set(['pesce_fresco','pesce_conservato','crostacei_molluschi']), polenta = new Set(R.polenta);
const Q = R.quantita_pasto_g, LIMITI = R.percentuali.adattamento;
const MESI = new Map();
for (const {food_id, mesi} of Object.values(stagioni)) for (const id of food_id) MESI.set(id, [...(MESI.get(id) || []), ...mesi]);
const insieme = new Set(R.insalate_foglia), speciali = new Set(R.solo_senza_glutine), delattosati = new Set(R.solo_senza_lattosio), nonLegumi = new Set(R.non_legumi_pronti);
// Tetti per gruppo già decisi prima, qui sommati su tutto il pasto (stessi numeri di criteri-ab.js).
const SOMMATI = ['carne_rossa','carne_bianca','pesce_fresco','pesce_conservato','crostacei_molluschi','uova',
  'formaggio_leggero','formaggio_grasso','pane','patate','olio'];
const ALTI = {carne_rossa:125,carne_bianca:185,pesce_fresco:225,pesce_conservato:100,uova:125,crostacei_molluschi:225,
  formaggio_leggero:125,formaggio_grasso:60};
const AMIDI = [{pane:80,patate:330},{pane:90,patate:375}];
const tettoGruppo = (gr, kcal) => (kcal >= 3300 ? AMIDI[Number(kcal >= 4000)][gr] ?? ALTI[gr] : undefined) ?? soglie.criteri.porzioni.valore.gruppi[gr];
const tettoQuantita = (nome, kcal) => (kcal >= 4000 ? Q.da_4000[nome] : undefined) ?? (kcal >= 3300 ? Q.da_3300[nome] : undefined) ?? Q.adattamento[nome];
const pesoMassimo = kcal => R.peso_pasto_g.adattamento.find(f => kcal < (f.kcal_sotto ?? Infinity) && kcal <= (f.kcal_fino_a ?? Infinity)).g;

function evitaGlutine(p) {
  return (p.vincoli || []).some(v => v.categoria === 'glutine' && !(v.tipo === 'non_gradito' && v.severita === 'preferibile'));
}

/** Intolleranza al lattosio; chi scrive «allergia» può essere allergico al latte e resta senza. */
function senzaLattosio(p) {
  const v = (p.vincoli || []).filter(x => x.categoria === 'lattosio').map(x => x.tipo);
  return v.includes('intolleranza') && !v.includes('allergia');
}

/** Che cosa evita la persona: latte (o lattosio), uova, glutine, soia. */
function evitaSpeciali(p) {
  const out = new Set(p.dieta === 'vegano' ? ['latte', 'uova'] : []);
  const nomi = {lattosio:'latte', latte:'latte', proteine_latte:'latte', latticini:'latte', uova:'uova', glutine:'glutine', soia:'soia'};
  for (const v of p.vincoli || []) if (nomi[v.categoria] && !(v.tipo === 'non_gradito' && v.severita === 'preferibile')) out.add(nomi[v.categoria]);
  return out;
}

/** Limiti in kcal di un pasto; `spuntini` è il numero di spuntini del giorno (null con i pasti scelti). */
function limitiPasto(tipo, kcal, spuntini) {
  let [basso, alto] = LIMITI[tipo];
  if (tipo === 'spuntino') return [basso, kcal >= R.percentuali.spuntino_alto_da_kcal ? R.percentuali.spuntino_max_alto : alto].map(x => x*kcal/100);
  const divisore = R.percentuali.divisore_spuntini[spuntini] ?? 100;
  return [basso*kcal/divisore, alto*kcal/divisore];
}

function mese(inizio, giorno) {
  const d = new Date(inizio+'T00:00:00Z');
  d.setUTCDate(d.getUTCDate()+giorno-1);
  return d.getUTCMonth()+1;
}

/** Bocciature del piano secondo REGOLE-PASTI.md, una per ogni pasto o giorno fuori regola. */
function valuta(p, piano, foto) {
  const bocciature = [], no = (criterio, dati) => bocciature.push({criterio, ...dati});
  const alimenti = new Map(foto.tabelle.foods.righe.map(f => [f.id, f])), categorie = {};
  for (const r of foto.tabelle.categorie_alimenti.righe) (categorie[r.food_id] ??= new Set()).add(r.categoria);
  const evitati = evitaSpeciali(p);
  let pancake = 0;
  const kcal = Math.min(p.kcal, 5000), inizio = p.inizio_settimana || piano?.inizio_settimana;
  const tutti = (piano?.copertura?.scelta ?? 'tutti') === 'tutti';
  const mq = (p.altezza_cm/100)**2, peso = p.peso_kg/mq > 30 ? 25*mq : p.peso_kg;
  const minimoProteine = peso*(p.eta >= 65 ? 1.1 : .9), glutine = evitaGlutine(p), lattosio = senzaLattosio(p);
  let colazioni = 0, colazioneMin = 0, colazioneMax = 0;
  for (const g of piano?.giorni || []) {
    const spuntini = tutti ? g.pasti.filter(m => m.tipo === 'spuntino').length : null;
    let secca = 0, colazione = null;
    const energie = [];
    for (const m of g.pasti) {
      const dove = {giorno:g.giorno, pasto:m.tipo}, somme = {}, principale = ['pranzo','cena'].includes(m.tipo);
      const somma = (k, x) => { somme[k] = (somme[k] || 0) + x; };
      let energia = 0, proteine = 0, massa = 0, zuppa = false, cereali = false, pescePatate = null;
      if (m.piatti.filter(d => d.ingredienti.some(i => i.food_id === 'pangrattato_it' && i.grammi > 0)).length > 1) no('due_piatti_col_pangrattato', dove);
      for (const d of m.piatti) {
        // Filtro «piatto normale» (REGOLE-PIATTI.md, parte I), dai soli ingredienti e dal nome.
        const ids = d.ingredienti.filter(i => i.grammi > 0).map(i => i.food_id);
        const serve = new Set(ids.flatMap(id => R.solo_per_chi_evita[id] || []));
        if (m.tipo === 'colazione' && /^(pancake|cr[eê]pes|crespelle)/i.test(d.nome || '')) {
          pancake++;
          if (ids.includes('farina_riso_it')) serve.add('glutine');
          if (!ids.includes('uovo_grande_it')) serve.add('uova');
        }
        if ([...serve].some(x => !evitati.has(x))) no('piatto_speciale_a_tutti', {...dove, alimento:d.nome});
        zuppa ||= Object.hasOwn(R.zuppe, d.dish_id);
        if (!glutine && /senza glutine/i.test(d.nome || '')) no('senza_glutine_a_tutti', {...dove, alimento:d.nome});
        let pesce = false, patate = false;
        for (const i of d.ingredienti) {
          const f = alimenti.get(i.food_id);
          if (!f || !(i.grammi > 0)) continue;
          const gr = gruppoIngrediente(f, categorie[f.id] || new Set()), pronto = i.grammi*(R.conversioni_in_pronto_o_crudo[f.id] ?? 1);
          pesce ||= PESCE.has(gr);
          patate ||= gr === 'patate';
          cereali ||= gr === 'pasta_riso' || polenta.has(f.id);
          energia += i.grammi*f.kcal_100g/100;
          proteine += i.grammi*f.protein_100g/100;
          massa += i.grammi;
          if (gr === 'verdura') somma('verdura', i.grammi);
          if (insieme.has(f.id)) somma('insalata_foglia', i.grammi);
          if (['pasta_riso','farine_cereali'].includes(gr)) somma('cereali_crudi', pronto);
          if (['legumi','tofu_tempeh'].includes(gr) && !nonLegumi.has(f.id)) somma('legumi_pronti', pronto);
          if (gr === 'frutta_fresca') {
            somma('frutta_fresca', i.grammi);
            const mesi = MESI.get(f.id);
            if (!mesi?.length) no('frutta_senza_mesi', {...dove, alimento:f.name_it});
            else if (!inizio || !mesi.includes(mese(inizio, g.giorno))) no('frutta_fuori_stagione', {...dove, alimento:f.name_it});
          }
          if (gr === 'frutta_secca') secca += i.grammi;
          if (SOMMATI.includes(gr)) somma(gr, i.grammi);
          if (!glutine && (speciali.has(f.id) || /senza glutine/i.test(i.nome || ''))) no('senza_glutine_a_tutti', {...dove, alimento:f.name_it});
          if (!lattosio && delattosati.has(f.id)) no('senza_lattosio_a_tutti', {...dove, alimento:f.name_it});
        }
        if (pesce && patate) pescePatate = d.nome || d.dish_id;
      }
      // Decisione di Matteo del 25/12/2026: accanto a un piatto di pesce con patate va una verdura, non pasta, riso o altri cereali.
      if (principale && pescePatate && cereali) no('pesce_con_patate_e_cereali', {...dove, alimento:pescePatate});
      for (const [k, x] of Object.entries(somme)) {
        const limite = SOMMATI.includes(k) ? tettoGruppo(k, kcal) : tettoQuantita(k, kcal);
        if (x > limite+EPS) no('quantita_pasto', {...dove, alimento:k, valore:x, limite});
      }
      const [basso, alto] = limitiPasto(m.tipo, kcal, spuntini);
      if (energia < basso-EPS || energia > alto+EPS) no('percentuale_'+m.tipo, {...dove, valore:100*energia/kcal, limite:[100*basso/kcal, 100*alto/kcal]});
      energie.push([m.tipo, energia]);
      if (m.tipo === 'colazione') {
        const divisore = R.percentuali.divisore_spuntini[spuntini] ?? 100, [a, b] = R.percentuali.colazione_media_settimana;
        colazione = energia;
        colazioni += energia;
        colazioneMin += a*kcal/divisore;
        colazioneMax += b*kcal/divisore;
      }
      if (principale) {
        const limite = pesoMassimo(kcal)+(zuppa ? R.peso_pasto_g.zuppa_in_piu : 0);
        if (massa > limite+EPS) no('peso_pasto', {...dove, valore:massa, limite});
        const minimo = minimoProteine*R.proteine_pranzo_cena_quota_minimo;
        if (proteine < minimo-EPS) no('proteine_pasto', {...dove, valore:proteine, limite:minimo});
      }
    }
    if (colazione !== null) for (const [tipo, x] of energie)
      if (tipo === 'spuntino' && x > colazione+EPS) no('spuntino_sopra_colazione', {giorno:g.giorno, valore:x, limite:colazione});
    if (secca > Q.frutta_secca_giorno+EPS) no('frutta_secca_giorno', {giorno:g.giorno, valore:secca, limite:Q.frutta_secca_giorno});
  }
  if (pancake > R.pancake_max_settimana) no('troppi_pancake', {valore:pancake, limite:R.pancake_max_settimana});
  if (colazioni < colazioneMin-EPS || colazioni > colazioneMax+EPS)
    no('colazione_media', {valore:colazioni, limite:[colazioneMin, colazioneMax]});
  return bocciature;
}

module.exports = {valuta, limitiPasto, tettoQuantita, tettoGruppo, pesoMassimo, regole:R};
