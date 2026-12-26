'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {valuta} = require('../regole-pasti');
const {valuta: buonSenso, regole} = require('../buon-senso');
const {fotografiaCorrente} = require('../catalogo-corrente');
const {carica} = require('../util');
const foto = carica(fotografiaCorrente());
const persona = {peso_kg:60, altezza_cm:170, eta:30, kcal:2000, vincoli:[]};
const cibo = o => Object.entries(o).map(([food_id, grammi]) => ({food_id, grammi}));
const pasto = (tipo, ingredienti, dish_id = 'prova') => ({tipo, piatti:[{dish_id, nome:'Prova', ingredienti:cibo(ingredienti)}]});
const colazione = o => pasto('colazione', o ?? {latte_ps_it:250, fette_biscottate_it:30, mela_it:150});
const pranzo = o => pasto('pranzo', o ?? {'169736':110, passata_pomodoro_it:100, ceci_scatola_sciacquati_it:120, '171413':15});
const cena = o => pasto('cena', o ?? {'171077':150, '170393':200, pane_comune_crea:60, '171413':20});
const spuntino = o => pasto('spuntino', o ?? {'171304':100, mela_it:50});
const giornata = (...pasti) => ({inizio_settimana:'2026-12-21', copertura:{scelta:'tutti'}, giorni:[{giorno:1, pasti}]});
const criteri = (piano, p = persona) => valuta(p, piano, foto).map(b => b.criterio+(b.criterio === 'quantita_pasto' ? ' '+b.alimento : ''));
const normale = () => giornata(colazione(), pranzo(), cena({'171077':150, '170393':200, pane_comune_crea:60, '171413':15, '170028':80}), spuntino(), spuntino());

test('una giornata normale passa e il giudice di buon senso usa anche queste regole', () => {
  assert.deepEqual(criteri(normale()), []);
  const p = normale();
  p.giorni[0].pasti[4] = spuntino({noci_it:30, '171304':250});
  assert.ok(buonSenso(persona, p, foto).some(b => b.criterio === 'percentuale_spuntino'));
});
test('percentuali di ogni pasto, spuntino mai sopra la colazione', () => {
  assert.ok(criteri(giornata(colazione({latte_ps_it:200, mela_it:100}))).includes('percentuale_colazione'));
  assert.ok(criteri(giornata(pranzo({'169736':60}))).includes('percentuale_pranzo'));
  assert.ok(criteri(giornata(cena({'169736':200, '171413':15}))).includes('percentuale_cena'));
  assert.ok(criteri(giornata(spuntino({mela_it:100}))).includes('percentuale_spuntino'));
  const p = giornata(colazione({latte_ps_it:250, fette_biscottate_it:30, mela_it:50}), spuntino({noci_it:30, mela_it:150}), spuntino());
  assert.ok(criteri(p, {...persona, kcal:2900}).includes('spuntino_sopra_colazione'));
});
test('con meno di due spuntini i limiti crescono solo se la settimana è completa', () => {
  // 41% a pranzo: sopra 40, sotto 40/0,95.
  const grande = pranzo({'169736':110, ceci_scatola_sciacquati_it:200, '171413':15, passata_pomodoro_it:100});
  const kcal = 2065;
  const fuori = p => criteri(p, {...persona, kcal}).includes('percentuale_pranzo');
  assert.equal(fuori(giornata(grande, spuntino(), spuntino())), true);
  assert.equal(fuori(giornata(grande, spuntino())), false);
  const scelti = giornata(grande);
  scelti.copertura.scelta = 'solo_pranzo';
  assert.equal(fuori(scelti), true);
});
test('le quantità si sommano su tutti i piatti del pasto', () => {
  const p = giornata(pranzo({'170393':200}));
  p.giorni[0].pasti[0].piatti.push({dish_id:'altro', nome:'Altro', ingredienti:cibo({passata_pomodoro_it:150})});
  assert.ok(criteri(p).includes('quantita_pasto verdura'));
  assert.ok(criteri(giornata(cena({rucola_it:90, valeriana_it:80}))).includes('quantita_pasto insalata_foglia'));
  assert.ok(criteri(giornata(cena({'169736':70, '168877':50}))).includes('quantita_pasto cereali_crudi'));
  assert.ok(criteri(giornata(cena({fave_secche_it:85}))).includes('quantita_pasto legumi_pronti'));
  assert.ok(criteri(giornata(cena({uovo_grande_it:110}))).includes('quantita_pasto uova'));
  const alto = {...persona, kcal:3400};
  assert.ok(!criteri(giornata(cena({'169736':140})), alto).includes('quantita_pasto cereali_crudi'));
  assert.ok(criteri(giornata(cena({'169736':150})), alto).includes('quantita_pasto cereali_crudi'));
  assert.ok(criteri(giornata(colazione({noci_it:20}), spuntino({mandorle_it:20}))).includes('frutta_secca_giorno'));
});
test('peso del pasto, con 150 g in più per le zuppe', () => {
  const grammi = {'170393':300, '170028':250, '171077':150, passata_pomodoro_it:100};
  assert.ok(criteri(giornata(pasto('pranzo', grammi))).includes('peso_pasto'));
  assert.ok(!criteri(giornata(pasto('pranzo', grammi, '11111111-0001-0001-0001-000000000001'))).includes('peso_pasto'));
});
test('proteine sufficienti sia a pranzo sia a cena', () => {
  assert.ok(criteri(giornata(cena({'168877':100, '171413':15}))).includes('proteine_pasto'));
});
test('frutta solo nei suoi mesi e mai senza mesi approvati', () => {
  assert.ok(criteri(giornata(colazione({latte_ps_it:250, avena_it:30, pesche_it:150}))).includes('frutta_fuori_stagione'));
  assert.ok(criteri(giornata(colazione({latte_ps_it:250, avena_it:30, ciliegie_it:150}))).includes('frutta_senza_mesi'));
  const estate = giornata(colazione({latte_ps_it:250, avena_it:30, pesche_it:150}));
  estate.inizio_settimana = '2026-07-06';
  assert.ok(!criteri(estate).includes('frutta_fuori_stagione'));
});
test('versioni senza glutine e relativa scritta solo a chi evita il glutine', () => {
  const p = giornata(colazione({latte_ps_it:250, fette_biscottate_sg_it:30, mela_it:150}));
  assert.ok(criteri(p).includes('senza_glutine_a_tutti'));
  assert.ok(!criteri(p, {...persona, vincoli:[{tipo:'intolleranza', categoria:'glutine'}]}).includes('senza_glutine_a_tutti'));
  const nome = giornata(colazione({latte_ps_it:250, fiocchi_mais_sg_it:30, mela_it:150}));
  assert.ok(!criteri(nome).includes('senza_glutine_a_tutti'));
  nome.giorni[0].pasti[0].piatti[0].nome = 'Fiocchi di mais senza glutine';
  assert.ok(criteri(nome).includes('senza_glutine_a_tutti'));
});
test('la media settimanale della colazione resta fra 15 e 20%', () => {
  const p = giornata(colazione(), spuntino(), spuntino());
  assert.ok(criteri(p).includes('colazione_media') === false);
  assert.ok(criteri(p, {...persona, kcal:2300}).includes('colazione_media'));
});
test('nessuna bevanda o yogurt di soia conta come legumi pronti (criterio del 24/12)', () => {
  const tabella = require('../buon-senso.json'), nomi = require('../../generatore-py/dati/ruoli-colazione.json');
  const soia = Object.entries(tabella.alimenti).filter(([, a]) => /(latte|bevanda|yogurt) di soia/i.test(a.nome)).map(([id]) => id);
  assert.ok(soia.length >= 3 && nomi);
  assert.deepEqual(soia.filter(id => !JSON.stringify(tabella).match(new RegExp(`"non_legumi_pronti":\\[[^\\]]*"${id}"`))), []);
});

test('i numeri del giudice sono uguali a quelli del generatore', () => {
  assert.deepEqual(regole.regole_pasti, carica('generatore-py/dati/regole-pasti.json'));
});
test('il latte senza lattosio esce solo a chi è intollerante, mai a chi è allergico', () => {
  const p = normale(), con = (...tipi) => criteri(p, {...persona, vincoli:tipi.map(tipo => ({tipo, categoria:'lattosio'}))}).includes('senza_lattosio_a_tutti');
  p.giorni[0].pasti[0] = colazione({'2705391':250, fette_biscottate_it:30, mela_it:150});
  assert.equal(con(), true);
  assert.equal(con('intolleranza'), false);
  assert.equal(con('allergia'), true);
  assert.equal(con('intolleranza', 'allergia'), true);
});

test('piatti speciali solo a chi ne ha bisogno, al massimo tre colazioni con pancake', () => {
  const speciale = (nome, o, p = persona) => {
    const piano = giornata(colazione(o));
    piano.giorni[0].pasti[0].piatti[0].nome = nome;
    return criteri(piano, p).includes('piatto_speciale_a_tutti');
  };
  const con = (...categorie) => ({...persona, vincoli:categorie.map(categoria => ({categoria, tipo:'intolleranza', severita:'assoluto'}))});
  assert.equal(speciale('Yogurt', {yogurt_soia_it:200}), true);
  assert.equal(speciale('Yogurt', {yogurt_soia_it:200}, con('lattosio')), false);
  assert.equal(speciale('Latte', {latte_mandorla_it:200}, con('lattosio')), true);
  assert.equal(speciale('Latte', {latte_mandorla_it:200}, con('lattosio', 'soia')), false);
  assert.equal(speciale('Pancake con farina di riso', {farina_riso_it:50, uovo_grande_it:50}), true);
  assert.equal(speciale('Pancake con farina di riso', {farina_riso_it:50, uovo_grande_it:50}, con('glutine')), false);
  assert.equal(speciale('Crêpes vegane', {farina_00_it:50, latte_soia_it:100}, con('lattosio')), true);
  assert.equal(speciale('Crêpes vegane', {farina_00_it:50, latte_soia_it:100}, {...persona, dieta:'vegano'}), false);
  const piano = n => ({...giornata(), giorni:Array.from({length:n}, (_, i) => {
    const p = colazione({farina_00_it:50, uovo_grande_it:50, latte_ps_it:100});
    p.piatti[0].nome = 'Pancake alla banana';
    return {giorno:i+1, pasti:[p]};
  })});
  assert.equal(criteri(piano(3)).includes('troppi_pancake'), false);
  assert.equal(criteri(piano(4)).includes('troppi_pancake'), true);
});
test('mai due piatti col pangrattato nello stesso pasto', () => {
  const p = giornata(pranzo({'169736':90, pangrattato_it:20}));
  assert.equal(criteri(p).includes('due_piatti_col_pangrattato'), false);
  p.giorni[0].pasti[0].piatti.push({dish_id:'altro', nome:'Altro', ingredienti:cibo({pangrattato_it:10})});
  assert.equal(criteri(p).includes('due_piatti_col_pangrattato'), true);
});
test('pesce con patate: accanto una verdura, mai pasta, riso o altri cereali', () => {
  const con = (...piatti) => ({...pasto('cena', {}), piatti:piatti.map((o, k) => ({dish_id:'p'+k, nome:'Piatto '+k, ingredienti:cibo(o)}))});
  const bocciato = m => criteri(giornata(m)).includes('pesce_con_patate_e_cereali');
  const pescePatate = {'173686':120, '170028':150};
  for (const cereale of ['169736', '168877', 'farro_perlato_it', 'orzo_it', 'couscous_integrale_it', 'polenta_taragna_it', '168899'])
    assert.ok(bocciato(con(pescePatate, {[cereale]:60})), cereale);
  assert.ok(bocciato(con({polpo_it:150, '170028':150}, {'169736':60})));
  assert.ok(!bocciato(con(pescePatate, {'170393':200}, {pane_comune_crea:50})));
  assert.ok(!bocciato(con({'173686':120}, {'169736':60})), 'il pesce senza patate resta come prima');
  assert.ok(!bocciato(con({'171077':120, '170028':150}, {'169736':60})), 'la carne non è decisa');
});
