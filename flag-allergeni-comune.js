// Logica condivisa fra verifica-flag-allergeni.js (controllo) e
// ricalcola-flag-allergeni.js (correzione): stessa mappa, stessa regola, cosi'
// non possono divergere. Regola: il flag di un piatto e' vero se almeno un suo
// ingrediente (dish_ingredients) ha la categoria corrispondente in categorie_alimenti.
require('dotenv').config({ quiet: true });
const { createClient } = require('@supabase/supabase-js');
const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_KEY || process.env.SUPABASE_KEY);

// flag su dishes -> categoria in categorie_alimenti da cui si deriva
const MAPPA_FLAG = {
  contiene_glutine: 'glutine',
  contiene_lattosio: 'lattosio',
  contiene_frutta_secca: 'frutta_guscio',
};

async function paginato(tabella, select) {
  const ordine = {
    dishes: ['id'], dish_ingredients: ['dish_id', 'food_id'],
    categorie_alimenti: ['food_id', 'categoria'],
  }[tabella];
  if (!ordine) throw new Error('Ordinamento non definito per ' + tabella);
  let tutti = [];
  let offset = 0;
  while (true) {
    let query = supabase.from(tabella).select(select);
    for (const colonna of ordine) query = query.order(colonna);
    const { data, error } = await query.range(offset, offset + 999);
    if (error) throw new Error(`lettura ${tabella}: ${error.message}`);
    tutti.push(...data);
    if (data.length < 1000) break;
    offset += 1000;
  }
  return tutti;
}

// Ritorna { dishes, nIngredienti, discrepanze: [{dish_id, nome, flag, attuale, corretto, mercatoIT}] }
async function calcolaDiscrepanze() {
  const categorieServono = [...new Set(Object.values(MAPPA_FLAG))];
  const righeCategorie = (await paginato('categorie_alimenti', 'food_id, categoria'))
    .filter(r => categorieServono.includes(r.categoria));

  const foodIdPerCategoria = {};
  for (const cat of categorieServono) foodIdPerCategoria[cat] = new Set();
  for (const r of righeCategorie) foodIdPerCategoria[r.categoria].add(r.food_id);

  const ingredienti = await paginato('dish_ingredients', 'dish_id, food_id');
  const dishes = await paginato('dishes', 'id, name, mercati, ' + Object.keys(MAPPA_FLAG).join(', '));

  const foodsPerDish = new Map();
  for (const r of ingredienti) {
    if (!foodsPerDish.has(r.dish_id)) foodsPerDish.set(r.dish_id, []);
    foodsPerDish.get(r.dish_id).push(r.food_id);
  }

  const discrepanze = [];
  for (const d of dishes) {
    const foods = foodsPerDish.get(d.id) || [];
    for (const [flag, categoria] of Object.entries(MAPPA_FLAG)) {
      const corretto = foods.some(f => foodIdPerCategoria[categoria].has(f));
      const attuale = Boolean(d[flag]);
      if (attuale !== corretto) {
        discrepanze.push({
          dish_id: d.id, nome: d.name, flag, attuale, corretto,
          mercatoIT: (d.mercati || []).includes('it'),
        });
      }
    }
  }
  return { dishes, nIngredienti: ingredienti.length, discrepanze };
}

module.exports = { MAPPA_FLAG, paginato, calcolaDiscrepanze };
