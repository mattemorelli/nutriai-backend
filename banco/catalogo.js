'use strict';
const {classificaGruppo,risolviGruppo}=require('../gruppi-porzioni');
const {gruppoDa,GENERICI}=require('../genera');
const soglie=require('./soglie.json');
const CAMPI={kcal:'kcal_100g',proteine_g:'protein_100g',saturi_g:'sat_fat_100g',sale_g:'salt_100g',fibra_g:'fibre_100g'};
const FONTE_DECISIONI_2C='decisione di progetto, 2 novembre 2026';
// Assegnazioni approvate per gli alimenti identificati nella PARTE 2B.
// Categorie allergeniche e classificatore originale restano intatti.
const ASSEGNAZIONI_2C={gallette_riso_it:'fette_biscottate',bietola_it:'verdura',pastinaca_it:'verdura',grano_saraceno_it:'pasta_riso',miglio_it:'pasta_riso','169745':'pasta_riso',crema_riso_it:'cereali_colazione',latte_mandorla_it:'latte'};
const FONTE_DECISIONI_2D='decisione di progetto, 2 novembre 2026, PARTE 2D';
// Soltanto i tipi di alimento approvati; nessuna categoria allergenica modificata.
const ASSEGNAZIONI_2D={
 datteri_it:'frutta_essiccata','168191':'frutta_essiccata',fichi_secchi_it:'frutta_essiccata',albicocche_secche_it:'frutta_essiccata',uvetta_it:'frutta_essiccata',
 farina_ceci_it:'farina_legumi',farina_mais_it:'farine_cereali',farina_mais_bianca_it:'farine_cereali',farina_riso_it:'farine_cereali',farina_riso_glutinoso_it:'farine_cereali',farina_00_it:'farine_cereali',polenta_taragna_it:'farine_cereali',
 '169094':'olive',olive_verdi_it:'olive',marmellata_it:'marmellata',cioccolato_fondente_it:'cioccolato',miele_it:'miele',
 zucchero_it:'zucchero',zucchero_canna_it:'zucchero','169655':'zucchero','169656':'zucchero','167557':'fette_biscottate'
};
function gruppoIngrediente(f,categorie){
  // Cacao usato come aroma: nessun gruppo e nessun tetto, decisione 2D.
  if(f.id==='cacao_it')return null;
  return ASSEGNAZIONI_2D[f.id]??ASSEGNAZIONI_2C[f.id]??risolviGruppo(classificaGruppo(f.name_it,f.fat_100g,categorie,f.categoria_impatto));
}
const totaleVuoto=()=>Object.fromEntries(Object.keys(CAMPI).map(k=>[k,0]));
function indici(foto){
  const tab=n=>{if(!foto.tabelle[n])throw new Error('Tabella assente nella fotografia: '+n);return foto.tabelle[n].righe;};
  const alimenti=new Map(tab('foods').map(x=>[x.id,x])),piatti=new Map(tab('dishes').map(x=>[x.id,x])),categorie={},ingredienti=new Map();
  for(const r of tab('categorie_alimenti'))(categorie[r.food_id]??=new Set()).add(r.categoria);
  for(const r of tab('dish_ingredients')){if(!ingredienti.has(r.dish_id))ingredienti.set(r.dish_id,[]);ingredienti.get(r.dish_id).push(r);}
  return {alimenti,piatti,categorie,ingredienti};
}
function modello(piatti){
  const copre=(p,r)=>p.ruoli_coperti.includes(r),principali=piatti.filter(p=>['primo','secondo'].includes(p.slot));
  // Il ruolo proteico di un contorno (es. taccole/germogli) non basta.
  const ruoli=new Set(piatti.flatMap(p=>p.ruoli_coperti.filter(r=>r!=='proteina_principale'||p.slot!=='contorno')));
  if(!ruoli.has('proteina_principale')||!ruoli.has('verdura'))return null;
  if(principali.length===1&&['proteina_principale','base_amidacea'].every(r=>copre(principali[0],r))&&piatti.every(p=>p===principali[0]||p.slot==='contorno'))return 'piatto_unico';
  const primo=piatti.some(p=>p.slot==='primo'&&!copre(p,'proteina_principale'));
  const secondo=piatti.some(p=>p.slot==='secondo'&&copre(p,'proteina_principale'));
  if(primo&&secondo&&ruoli.has('base_amidacea'))return 'completo';
  if(secondo&&!piatti.some(p=>p.slot==='primo'))return 'secondo_contorno';
  return null;
}
function ricostruisci(r,idx){
  const d=idx.piatti.get(r.dish_id),base=idx.ingredienti.get(r.dish_id);
  if(!d||!base?.length)throw new Error('Piatto/ingredienti mancanti: '+r.dish_id);
  const peso=base.reduce((s,i)=>s+Number(i.grams),0);
  if(!(peso>0)||!Number.isFinite(r.portion_g)||r.portion_g<=0)throw new Error('Porzione non valida: '+r.dish_id);
  const ingredienti=base.map(i=>{
    const f=idx.alimenti.get(i.food_id);if(!f)throw new Error('Alimento mancante: '+i.food_id);
    const grammi=Number(i.grams)*r.portion_g/peso;
    if(!Number.isFinite(grammi)||grammi<0)throw new Error('Grammi non validi: '+i.food_id);
    const nutrienti_100g=Object.fromEntries(Object.entries(CAMPI).map(([k,c])=>{
      if(typeof f[c]!=='number'||!Number.isFinite(f[c])||f[c]<0)throw new Error(`Nutriente non verificabile: ${i.food_id}.${c}`);
      return[k,f[c]];
    }));
    const gruppo=gruppoIngrediente(f,idx.categorie[f.id]);
    return{food_id:f.id,nome:f.name_it||f.name,stato:f.stato,grammi,gruppo,categorie:[...(idx.categorie[f.id]||[])],nutrienti_100g};
  });
  // gruppoDa legge protein_100g (non un campo proteina precalcolato).
  // Come genera.js, classifica la ricetta base prima del porzionamento.
  const prot=base.map(i=>({food_id:i.food_id,nome:idx.alimenti.get(i.food_id).name||'',grams:Number(i.grams),protein_100g:idx.alimenti.get(i.food_id).protein_100g}));
  const pronto=soglie.interpretazioni.pronti;
  const passi=typeof d.steps==='string'?d.steps:JSON.stringify(d.steps||[]);
  const componente_pronto=ingredienti.every(i=>pronto.gruppi.includes(i.gruppo)||new RegExp(pronto.nomi_regex,'i').test(i.nome))&&!new RegExp(pronto.cottura_regex,'i').test(passi);
  if(!componente_pronto&&(typeof d.prep_min!=='number'||d.prep_min<0))throw new Error('Minuti assenti: '+d.id);
  const totali=totaleVuoto();for(const i of ingredienti)for(const k of Object.keys(CAMPI))totali[k]+=i.grammi*i.nutrienti_100g[k]/100;
  return {dish_id:d.id,nome:d.name,slot:r.slot,porzione_g:r.portion_g,minuti:componente_pronto?0:d.prep_min,minuti_catalogo:d.prep_min,componente_pronto,avanzo:Boolean(r.avanzi),paese:d.paese,profilo:d.profilo,generico:GENERICI.includes(d.paese),ruoli_coperti:d.ruoli_coperti||[],gruppo_proteico:gruppoDa(prot,idx.categorie),ingredienti,totali};
}
module.exports={indici,ricostruisci,modello,totaleVuoto,CAMPI,gruppoIngrediente,ASSEGNAZIONI_2C,FONTE_DECISIONI_2C,ASSEGNAZIONI_2D,FONTE_DECISIONI_2D};
