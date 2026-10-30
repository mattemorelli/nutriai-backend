// Solo fixture in memoria: non crea account o piani sul database.
const {test}=require('node:test'),assert=require('node:assert/strict');
const {ingredientiPorzionati,calcolaIngredienti,valoriIngredientiRiga,improntaQuantita}=require('./ricette-salvate');
const {riepilogoIngredienti}=require('./ingredienti-piano');
const {preservaQuantitaGiornaliere}=require('./quantita-modifiche');
const {conPiatto}=require('./piatti-piano');
const base=[
 {food_id:'riso',grams:100,foods:{name:'Rice',name_it:'Riso',kcal_100g:360,protein_100g:7,carb_100g:80,sugar_100g:0,fat_100g:1,sat_fat_100g:.2,fibre_100g:2,salt_100g:0}},
 {food_id:'olio',grams:10,foods:{name:'Oil',kcal_100g:900,protein_100g:0,carb_100g:0,sugar_100g:0,fat_100g:100,sat_fat_100g:15,fibre_100g:0,salt_100g:0}},
 {food_id:'noci',grams:10,foods:{name:'Nuts',categoria_impatto:'frutta_secca',kcal_100g:600,protein_100g:20,carb_100g:10,sugar_100g:2,fat_100g:60,sat_fat_100g:5,fibre_100g:7,salt_100g:0}},
];
const riga=(ingredient_grams,extra={})=>({dish_id:'d',portion_g:240,day_of_week:1,stato:'previsto',ingredient_grams,...extra});
const uniforme={riso:200,olio:20,noci:20},specifici={riso:225,olio:10,noci:5};
const vicino=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,`${a} != ${b}`);
test('legacy assente e NULL: identici grammi da portion_g',()=>{
 const a=ingredientiPorzionati(riga(undefined),base),b=ingredientiPorzionati(riga(null),base);
 assert.deepEqual(a,b);assert.deepEqual(a.map(i=>i.grams),[200,20,20]);
});
test('grammi espliciti uniformi: identici ingredienti e nutrienti legacy',()=>{
 assert.deepEqual(ingredientiPorzionati(riga(uniforme),base),ingredientiPorzionati(riga(null),base));
 assert.deepEqual(valoriIngredientiRiga(riga(uniforme),calcolaIngredienti(base)),valoriIngredientiRiga(riga(null),calcolaIngredienti(base)));
});
test('condimenti separati: nessuna seconda scalatura dalla porzione',()=>{
 const v=valoriIngredientiRiga(riga(specifici),calcolaIngredienti(base));
 vicino(v.fat,15.25);vicino(v.kcal,930);assert.equal(v.grams,240);assert.equal(v.grammiFruttaSecca,5);
 assert.deepEqual(v.ingredienti.map(i=>i.grams),[225,10,5]);
});
for(const [nome,valore]of [
 ['oggetto vuoto',{}],['ingrediente mancante',{riso:230,olio:10}],['estraneo',{riso:220,olio:10,noci:5,altro:5}],
 ['sostituito',{riso:225,olio:10,altro:5}],['negativo',{riso:235,olio:10,noci:-5}],
 ['stringa',{riso:'225',olio:10,noci:5}],['null',{riso:null,olio:10,noci:5}],['NaN',{riso:NaN,olio:10,noci:5}],
 ['infinito',{riso:Infinity,olio:10,noci:5}],['array',[225,10,5]],['totale diverso',{riso:220,olio:10,noci:5}],
 ['tutti zero',{riso:0,olio:0,noci:0}],['booleano',false],
])test('dati presenti invalidi rifiutati, senza ripiego: '+nome,()=>assert.throws(()=>ingredientiPorzionati(riga(valore),base),/non verificabili/));
test('duplicati della ricetta non possono usare lo stesso peso due volte',()=>assert.throws(()=>ingredientiPorzionati(riga(specifici),[...base,base[0]]),/non verificabili/));
test('precisione decimale mantenuta fino al lettore finale',()=>{
 const quantita={riso:225.125,olio:10.125,noci:4.75};assert.deepEqual(ingredientiPorzionati(riga(quantita),base).map(i=>i.grams),[225.125,10.125,4.75]);
});
test('input e copia ricetta non vengono modificati',()=>{
 const r=riga(specifici),prima=JSON.stringify([r,base]);ingredientiPorzionati(r,base);assert.equal(JSON.stringify([r,base]),prima);
});
test('due righe della stessa ricetta: riepilogo usa la composizione di ognuna',()=>{
 const p=calcolaIngredienti(base),m=new Map([['d',p]]),[g]=riepilogoIngredienti([riga(uniforme),riga(specifici)],m,2000);
 assert.equal(g.ingredienti.find(i=>i.food_id==='riso').grammi,425);assert.equal(g.ingredienti.find(i=>i.food_id==='olio').grammi,30);
 assert.equal(g.frutta_secca.grammi,25);assert.equal(g.grassi.grammi,49.3);
});
test('avanzi inclusi nel giorno previsto e righe saltate escluse',()=>{
 const p=calcolaIngredienti(base),[g]=riepilogoIngredienti([riga(specifici,{avanzi:true}),riga(uniforme,{stato:'saltato'})],new Map([['d',p]]),2000);
 assert.equal(g.ingredienti.find(i=>i.food_id==='olio').grammi,10);assert.equal(g.frutta_secca.grammi,5);
});
test('ingrediente a zero: non compare come quantita da preparare nel riepilogo',()=>{
 const [g]=riepilogoIngredienti([riga({riso:230,olio:10,noci:0})],new Map([['d',calcolaIngredienti(base)]]),2000);
 assert.ok(!g.ingredienti.some(i=>i.food_id==='noci'));assert.equal(g.frutta_secca.grammi,0);
});
test('controlli giornalieri: nuovo aumento di grassi valutato dai grammi reali',()=>{
 const p=calcolaIngredienti(base),m=new Map([['d',p]]),prima=riga({riso:225,olio:10,noci:5}),dopo=riga({riso:150,olio:70,noci:20});
 assert.equal(preservaQuantitaGiornaliere([prima],[dopo],m,{kcal:2000},[1]),false);
 assert.equal(preservaQuantitaGiornaliere([prima],[prima],m,{kcal:2000},[1]),true);
});
test('sostituzione prepara il ripiego nuovo senza ereditare grammi vecchi',()=>{
 const r=riga(specifici,{recipe_snapshot_id:'s'}),n=conPiatto(r,'altro');
 assert.equal(n.ingredient_grams,null);assert.equal(n.recipe_snapshot_id,null);assert.equal(r.ingredient_grams,specifici);
});
test('impronta stabile rispetto all ordine, diversa se cambia la composizione',()=>{
 assert.equal(improntaQuantita(riga(specifici)),improntaQuantita(riga({noci:5,olio:10,riso:225})));
 assert.notEqual(improntaQuantita(riga(uniforme)),improntaQuantita(riga(specifici)));assert.equal(improntaQuantita(riga(null)),null);
});
