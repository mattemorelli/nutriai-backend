'use strict';
// Giudice A-B: ricalcola dai grammi e dalla fotografia, mai dai totali promessi.
const fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const {proteineTarget}=require('../fabbisogno');
const soglie=require('./soglie.json');
const {violazioni:violazioniAbbinamenti}=require('./abbinamenti');
const {gruppi:GRUPPI_COLAZIONE,tetto_latte_yogurt_g:TETTO_LATTE_COLAZIONE}=require('../generatore-py/dati/ruoli-colazione.json');
const {indici,gruppoIngrediente,modello,CAMPI}=require('./catalogo');
// Eccezione alla colazione approvata il 6 dicembre, identificata dal piatto di catalogo.
// Elenco esplicito dei piatti col pane ammessi a colazione (Matteo, 25/12): lo stesso del generatore.
const PANE_A_COLAZIONE=new Set(Object.keys(require('../generatore-py/dati/pane-colazione.json').piatti));
const PANE_SENZA_GLUTINE_CONTORNO='950107bb-00a2-4b6b-9983-b01e4f8c779e';
const MESI_ESCLUSI_STAGIONE_PIATTO=soglie.criteri.stagione_piatto.valore;

function inizioPasti(profilo,piano){
 const inizio=profilo.inizio_settimana||piano.inizio_settimana;
 if(inizio){
  const data=new Date(inizio+'T00:00:00Z');
  if(!Number.isFinite(data.getTime())||data.toISOString().slice(0,10)!==inizio)throw Error('Data di inizio settimana non valida');
  return data;
 }
 const oggiRoma=new Date(new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Rome'}).format(new Date())+'T00:00:00Z');
 oggiRoma.setUTCDate(oggiRoma.getUTCDate()-(oggiRoma.getUTCDay()+6)%7);
 return oggiRoma;
}

const EPS=1e-7;
const MICRO=['calcium_mg_100g','iron_mg_100g','zinc_mg_100g','folate_ug_dfe_100g'];
const AI={vitamin_b12_ug_100g:4,iodine_ug_100g:150,vitamin_d_ug_100g:15,epa_dha_mg_100g:250};
const CONCESSIONI=new Set(['calorie_media','varieta_settimanale','olio_minimo','modelli','ingrediente_giornaliero','spuntini','amido_unico']);
const GRADINI_QUOTA_MINIMA=new Set(['AB_2','AB_6','AB_7']);
const SOGLIA_ALTA=3300,SOGLIA_TERZO_SPUNTINO=3200,LIMITE_GENERAZIONE_MS=60000;
const AMIDI_ALT=[{pane:80,patate:330,cereali_colazione:60,fette_biscottate:40,biscotti_secchi:50,farine_cereali:105},
                 {pane:90,patate:375,cereali_colazione:70,fette_biscottate:45,biscotti_secchi:55,farine_cereali:120}];
const PROTEINE_ALTE={carne_rossa:125,carne_bianca:185,pesce_fresco:225,pesce_conservato:100,uova:125,legumi:250,
                    crostacei_molluschi:225,formaggio_leggero:125,formaggio_grasso:60};
const BASI_SECCHE_COLAZIONE=new Set(['cereali_colazione','fette_biscottate','biscotti_secchi']);
const AMIDI_NON_PANE=new Set(['patate','pasta_riso','polenta','farine_cereali','farina_legumi','fette_biscottate','cereali_colazione','biscotti_secchi']);
const nomeCibo=food=>food.name_it||food.name||'';
const ePasta=food=>/\b(past[ae]|spaghett\w*|penne|fusill\w*|farfalle|tagliatell\w*|lasagn\w*|noodle\w*|soba|raviol\w*|tortellin\w*)\b/i.test(nomeCibo(food));
function tettoPorzione(gr,food,unico,kcal){
 const base=soglie.criteri.porzioni.valore;
 if(gr==='pasta_riso'){
  if(kcal>=SOGLIA_ALTA&&(ePasta(food)||/\briso\b/i.test(nomeCibo(food))))return kcal>=4000?(unico?160:150):(unico?145:130);
  return base.pasta_riso[unico?'piatto_unico':'primo_con_secondo'];
 }
 if(kcal>=SOGLIA_ALTA&&!/\bpolenta\b/i.test(nomeCibo(food)))return AMIDI_ALT[Number(kcal>=4000)][gr]??PROTEINE_ALTE[gr]??base.gruppi[gr];
 return base.gruppi[gr];
}
const paneGiorno=kcal=>kcal>=4000?340:kcal>=SOGLIA_ALTA?300:kcal<1750?125:kcal<=2250?175:225;
function amidoConPane(portate,modelloPasto){
 return portate.length===2
  &&portate.some(p=>p.slot==='contorno'&&p.gruppi.has('pane')&&![...p.gruppi].some(g=>AMIDI_NON_PANE.has(g)))
  &&(modelloPasto==='piatto_unico'||portate.some(p=>p.pasta&&['primo','secondo'].includes(p.slot)));
}
const valid=x=>typeof x==='number'&&Number.isFinite(x)&&x>=0;
function attrezziUtente(p){return new Set((p.attrezzi||[]).filter(x=>!['piano cottura','piano_cottura','padella','pentola'].includes(x)));}
function soglieMicro(p){const female=p.sesso==='F',young=p.eta<25,veg=['vegano','vegetariano'].includes(p.dieta);return {calcium_mg_100g:young?860:750,iron_mg_100g:female&&p.eta<50?7:6,zinc_mg_100g:female?(veg?8.9:7.6):(veg?11:9.3),folate_ug_dfe_100g:250};}
function budget(tipo,g,p){if(tipo==='colazione')return 15;if(tipo==='spuntino')return 10;const t=p.tempi_pasti?.[String(g)]?.[tipo];if(t!==undefined)return t;if(g>5)return Math.max(40,Math.min(60,p.cena_min+15));return tipo==='pranzo'?40:p.cena_min;}
function gruppoColazione(food){
 return food?.componente_colazione===true&&Object.hasOwn(GRUPPI_COLAZIONE,food.id)?GRUPPI_COLAZIONE[food.id]:null;
}
function composizioneColazione(d,idx){
 if(!Array.isArray(d.componenti_colazione)||!d.componenti_colazione.length)return false;
 if(d.componenti_colazione.length!==d.ingredienti.length)return false;
 const gr=d.ingredienti.map(i=>gruppoColazione(idx.alimenti.get(i.food_id)));
 return d.ingredienti.every(i=>idx.alimenti.get(i.food_id)?.componente_colazione===true||['miele','marmellata'].includes(gruppoIngrediente(idx.alimenti.get(i.food_id),idx.categorie[i.food_id])))&&gr.filter(x=>['latte','yogurt'].includes(x)).length===1&&gr.filter(x=>BASI_SECCHE_COLAZIONE.has(x)).length===1&&gr.includes('frutta_fresca')&&!gr.includes('pane');
}
function provaRisolutore(piano,profilo,foto,riferimento){
 const passi=piano.concessioni||[];
 const regole=new Set(),quoteMinime=new Map(),nonGraditi=new Map();
 for(const c of passi){
  if(c?.regola==='non_gradito'){
   if(piano.esito!=='piano'||!/^AB_[1-7]$/.test(piano.gradino?.id)||
      typeof c.food_id!=='string'||!c.food_id.trim()||nonGraditi.has(c.food_id)||
      typeof c.alimento!=='string'||!c.alimento.trim()||
      !Number.isInteger(c.volte)||c.volte<=0||typeof c.frase!=='string'||!c.frase.trim())
    return {ok:false,motivo:'Concessione non gradito non valida per il gradino o per l’alimento'};
   nonGraditi.set(c.food_id,c);
   continue;
  }
  if(c?.regola==='quota_minima'){
   if(piano.esito!=='piano'||!GRADINI_QUOTA_MINIMA.has(piano.gradino?.id)||
      !Object.hasOwn(soglie.criteri.quote.valore,c.gruppo)||quoteMinime.has(c.gruppo)||
      c.porzioni_mancanti!==1||typeof c.frase!=='string'||!c.frase.trim())
    return {ok:false,motivo:'Concessione quota minima non valida'};
   quoteMinime.set(c.gruppo,c.porzioni_mancanti);
   continue;
  }
  if(!CONCESSIONI.has(c?.regola)||regole.has(c.regola)||typeof c.frase!=='string'||!c.frase.trim()||
     c.regola==='spuntini'&&(!(profilo.kcal>=SOGLIA_TERZO_SPUNTINO)||!['AB_6','AB_7'].includes(piano.gradino?.id)||
                            profilo.numero_spuntini!=null&&profilo.numero_spuntini!==3)||
     c.regola==='amido_unico'&&(!(profilo.kcal>=SOGLIA_ALTA)||piano.gradino?.id!=='AB_7'))
   return {ok:false,motivo:'Concessione non ammessa per il profilo, duplicata o priva della frase italiana'};
  regole.add(c.regola);
 }
 if(piano.esito!=='impossibile'){
  if(piano.gradino?.id==='AB_7'&&!regole.has('amido_unico'))return {ok:false,motivo:'Il gradino D deve dichiarare la concessione del pane'};
  return {ok:true,quoteMinime,nonGraditi};
 }
 if(piano.stato_ricerca==='ricerca_inconclusa'&&piano.ricerca_esaurita===false&&piano.motivo?.minimo_dimostrato===false&&regole.size===0)
  return {ok:true,inconclusa:true};
 const prove=piano.diagnostica?.prove_allentamenti||[];
 if(prove.length!==(profilo.kcal>=SOGLIA_ALTA?CONCESSIONI.size+1:CONCESSIONI.size)||piano.motivo?.minimo_dimostrato!==true||piano.ricerca_esaurita!==true||
    prove.some(p=>p.status!=='INFEASIBLE'||p.minimo_dimostrato!==true||!Array.isArray(p.nucleo)))
  return {ok:false,motivo:'Impossibilità senza un nucleo minimo dimostrato a ogni gradino'};
 // Replay del modello del risolutore, in processo isolato. Un file mancante
 // o una prova non confermata fallisce: non ci si fida del testo del piano.
 const file=path.resolve(__dirname,'../generatore-py/strumenti/verifica-prove-AB.py');
 if(!fs.existsSync(file))return {ok:false,motivo:'Verificatore indipendente delle prove non disponibile'};
 if(!riferimento?.percorso_fotografia||!riferimento?.fotografia_sha256)return {ok:false,motivo:'Replay: percorso e SHA-256 della fotografia obbligatori'};
 try{
  const raw=execFileSync(path.resolve(__dirname,'../generatore-py/.venv/bin/python'),['-B',file],{input:JSON.stringify({piano,profilo,...riferimento}),encoding:'utf8',timeout:120000,maxBuffer:4*1024*1024,env:{PATH:process.env.PATH,TZ:'Europe/Rome'}});
  const r=JSON.parse(raw);return r.ok===true?r:{ok:false,motivo:r.motivo||'Replay non confermato'};
 }catch(e){return {ok:false,motivo:'Replay fallito: '+String(e.message).slice(0,250)};}
}
async function valuta(piano,p,foto,riferimento){
 const idx=indici(foto),violazioni=[],registrati={micronutrienti:[],avvisi_attesi:[],non_graditi:[],proteine_obiettivo:[]};
 const rigid=Object.keys(soglie.criteri).filter(k=>soglie.criteri[k].tipo==='rigido');
 const err=(criterio,messaggio,valore=null,limite=null,extra={})=>violazioni.push({profilo:p.id,seme:piano?.seme,criterio,messaggio,valore,limite,...extra});
 const max=(k,v,l,msg,e)=>{if(v>l+EPS)err(k,msg,v,l,e);};const min=(k,v,l,msg,e)=>{if(v+EPS<l)err(k,msg,v,l,e);};
 if(piano?.versione_formato!==1||!['piano','impossibile'].includes(piano.esito)||!Array.isArray(piano.concessioni)||!valid(piano.tempo_ms))throw Error('Formato A-B non valido');
 max('tempo',piano.tempo_ms,LIMITE_GENERAZIONE_MS,'Generazione oltre 60 s');
 const proof=provaRisolutore(piano,p,foto,riferimento);if(!proof.ok)err('concessioni',proof.motivo);
 if(piano.esito==='impossibile')return {esito:violazioni.length||proof.inconclusa?'FALLISCE':'IMPOSSIBILE DICHIARATO',criteri:Object.fromEntries(rigid.map(k=>[k,violazioni.some(v=>v.criterio===k)?'FALLISCE':'NON VALUTABILE'])),violazioni,registrati};
 if(!Array.isArray(piano.giorni)||piano.giorni.length!==7||new Set(piano.giorni.map(g=>g.giorno)).size!==7)throw Error('Sette giorni distinti richiesti');
 const relax=new Set(proof.ok?piano.concessioni.map(c=>c.regola):[]);
 const treSpuntiniScelti=p.kcal>=SOGLIA_TERZO_SPUNTINO&&p.numero_spuntini===3;
 const eff={media:relax.has('calorie_media')?.05:.03,varieta:relax.has('varieta_settimanale')?3:2,spuntini:treSpuntiniScelti||relax.has('spuntini')?3:2,olioMin:relax.has('olio_minimo')?3:5,completi:relax.has('modelli')?3:2,ingrediente:relax.has('ingrediente_giornaliero')?3:2};
 const fasciaAlta=p.kcal>=SOGLIA_ALTA,spuntiniCorretto=fasciaAlta&&[0,1].includes(p.numero_spuntini);
 const spuntiniRichiesti=spuntiniCorretto?2:p.numero_spuntini;
 if(spuntiniCorretto)registrati.avvisi_attesi.push('spuntini_minimi');
 const dieta={vegano:['carne_rossa','maiale','carne_bianca','pesce','crostacei','molluschi','uova','latticini','lattosio'],vegetariano:['carne_rossa','maiale','carne_bianca','pesce','crostacei','molluschi'],pescetariano:['carne_rossa','maiale','carne_bianca']}[p.dieta]||[];
 const bannedCats=new Set(dieta),bannedFood=new Set();
 const categorieNonGradite=new Set(),alimentiNonGraditi=new Set();
 for(const v of p.vincoli||[]){
  const preferenza=v.tipo==='non_gradito'&&v.severita==='preferibile';
  if(v.alimento)(preferenza?alimentiNonGraditi:bannedFood).add(v.alimento);
  if(v.categoria)(preferenza?categorieNonGradite:bannedCats).add(v.categoria);
 }
 for(const categorie of [bannedCats,categorieNonGradite]){
  if(categorie.has('latticini'))categorie.add('lattosio');
  if(categorie.has('carne_rossa'))categorie.add('maiale');
 }
 const corrisponde=(fid,alimenti,categorie)=>alimenti.has(fid)||[...(idx.categorie[fid]||[])].some(c=>categorie.has(c));
 const nonGradito=fid=>corrisponde(fid,alimentiNonGraditi,categorieNonGradite)||
  fid==='farina_ceci_it'&&categorieNonGradite.has('legumi')&&/ceci/i.test(idx.alimenti.get(fid)?.name_it||'');
 const targetProteico=proteineTarget({peso:p.peso_kg,altezzaCm:p.altezza_cm,minutiForza:p.forza_min_settimana});
 const ban=fid=>corrisponde(fid,bannedFood,bannedCats);
 const opt=attrezziUtente(p),cucina=new Set(p.giorni_cucina||[]),preparati=new Map(),usiSet=new Map(),usiMain=new Map(),usiSnack=new Map(),frequenze={};
 const esentiPane=new Set(soglie.criteri.varieta_settimanale.valore.dish_id_esclusi),excludeIng=new Set(soglie.criteri.ingrediente_giornaliero.valore.food_id_esclusi);
 const wk={},unknown={},ar=soglieMicro(p),coverage=foto.origine_offline?.copertura_micronutrienti||{};let weekKcal=0,completi=0,processati=0,weekGrams=0;
 const inizio=inizioPasti(p,piano);
 for(const day of [...piano.giorni].sort((a,b)=>a.giorno-b.giorno)){
  const g=day.giorno;if(!Number.isInteger(g)||g<1||g>7||!Array.isArray(day.pasti)||new Set(day.pasti.map(m=>m.id)).size!==day.pasti.length)throw Error('Giorno/pasti non validi');
  const dataPasto=new Date(inizio);dataPasto.setUTCDate(dataPasto.getUTCDate()+g-1);
  const mesePasto=dataPasto.getUTCMonth()+1;
  const total=Object.fromEntries(Object.keys(CAMPI).map(k=>[k,0])),micro={},unk={},dailyDishes=new Map(),ingredienti=new Map();let olio=0,pane=0,fv=0,sugar=0,grammi=0;
  for(const required of ['colazione','pranzo','cena'])if(!day.pasti.some(m=>m.tipo===required))err('modelli','Pasto obbligatorio assente',required,null,{giorno:g});
  const spuntini=day.pasti.filter(m=>m.tipo==='spuntino').length;
  max('spuntini',spuntini,eff.spuntini,'Troppi spuntini',{giorno:g});
  if(fasciaAlta)min('spuntini',spuntini,2,'Da 3300 kcal servono almeno due spuntini',{giorno:g});
  if(spuntiniRichiesti!=null&&spuntini!==spuntiniRichiesti)err('scelte_utente','Numero spuntini effettivo non rispettato',spuntini,spuntiniRichiesti,{giorno:g});
  for(const meal of day.pasti){
   if(!['colazione','pranzo','cena','spuntino'].includes(meal.tipo)||!meal.piatti?.length)throw Error('Pasto incompleto');
   const ctx={giorno:g,pasto:meal.id};let minuti=0,olioP=0,paneP=0,allCold=true,processed=false;const gruppiP=new Set();
   const copy=[],amidi=[],pastaDaVerificare=[];
   for(const d of meal.piatti){
    const base=idx.piatti.get(d.dish_id),compound=meal.tipo==='colazione'&&d.componenti_colazione;
    if(!base&&!compound)throw Error('Piatto sconosciuto: '+d.dish_id);
    const stagione=base?.stagione_piatto??'sempre';
    if(Object.hasOwn(MESI_ESCLUSI_STAGIONE_PIATTO,stagione)&&MESI_ESCLUSI_STAGIONE_PIATTO[stagione].includes(mesePasto)){
     err('stagione_piatto','Piatto fuori stagione',stagione,mesePasto,{...ctx,dish_id:d.dish_id,piatto:base.name});
    }
    if(d.dish_id===PANE_SENZA_GLUTINE_CONTORNO&&!bannedCats.has('glutine'))err('scelte_utente','Pane senza glutine riservato a chi esclude il glutine',d.dish_id,null,ctx);
    if(!Array.isArray(d.ingredienti)||!d.ingredienti.length)throw Error('Ingredienti assenti');
    const synthetic=compound&&composizioneColazione(d,idx);if(compound&&!synthetic)err('modelli','Colazione componibile non ammessa',null,null,ctx);
    const src=base||{meal_slot:'colazione',ruoli_coperti:['latticino','frutta','base_amidacea'],paese:'italia',profilo:'neutro',mercati:['it'],attrezzi:[],freddo:true,prep_min:10,health_score:8,occasione:'quotidiano',tecnica:'semplice',trasportabile:true};
    if(!src.mercati?.includes('it')||!(src.paese==='italia'||['mediterraneo_generico','asia_generico','latino_generico','centro_nord_generico'].includes(src.paese)&&src.profilo==='neutro'))err('solo_italia','Fuori perimetro',d.dish_id,null,ctx);
    if(!(src.health_score>=6))err('voto_salute','Punteggio sotto6',src.health_score,6,ctx);
    if(src.occasione==='occasionale')err('piatti_occasionali','Piatto occasionale nella rotazione',d.dish_id,null,ctx);
    if(g<=5&&src.tecnica&&src.tecnica!=='semplice')err('tecnica_feriali','Tecnica non semplice nei feriali',src.tecnica,'semplice',ctx);
    if(!Array.isArray(src.attrezzi))err('attrezzi','Attrezzi non verificabili',d.dish_id,null,ctx);else for(const x of src.attrezzi)if(!opt.has(x))err('attrezzi','Attrezzo non posseduto',x,[...opt],ctx);
    const fuori=p.pasti_casa? p.pasti_casa[String(g)]?.pranzo===false:p.pranzo_fuori_giorni?p.pranzo_fuori_giorni.includes(g):p.pranzo_fuori&&g<=5;
    if(meal.tipo==='pranzo'&&fuori&&src.trasportabile!==true)err('trasportabili','Pranzo fuori non trasportabile',d.dish_id,null,ctx);
    const pronto=compound||d.componente_pronto===true; // ricontrollato sotto per ricette normali
    const baseIng=base?idx.ingredienti.get(base.id):null,served=new Map(d.ingredienti.map(i=>[i.food_id,i]));
    if(served.size!==d.ingredienti.length||baseIng&&(baseIng.length!==served.size||baseIng.some(i=>!served.has(i.food_id))))throw Error('Ingredienti alterati o duplicati');
    let factor=null,nomOlio=0,actualOlio=0,mass=0;const actualTotals=Object.fromEntries(Object.keys(CAMPI).map(k=>[k,0]));const groups=new Set();
    const present=new Set();
    for(const i of d.ingredienti){
     const food=idx.alimenti.get(i.food_id);if(!food||!valid(i.grammi))throw Error('Ingrediente o quantità non validi');
     const gr=gruppoIngrediente(food,idx.categorie[i.food_id]);groups.add(gr);mass+=i.grammi;grammi+=i.grammi;
     if(i.grammi>EPS&&ban(i.food_id))err('scelte_utente','Ingrediente escluso',i.food_id,0,ctx);
     if(i.grammi>EPS&&nonGradito(i.food_id)){
      registrati.non_graditi.push({...ctx,dish_id:d.dish_id,food_id:i.food_id,alimento:nomeCibo(food),grammi:i.grammi});
     }
     for(const [k,col]of Object.entries(CAMPI)){if(!valid(food[col]))throw Error('Nutriente base non verificabile');actualTotals[k]+=i.grammi*food[col]/100;}
     if(baseIng){const nominal=baseIng.find(x=>x.food_id===i.food_id).grams;if(gr==='olio'){actualOlio+=i.grammi;}else if(nominal>0){const f=i.grammi/nominal;if(factor===null)factor=f;else if(Math.abs(f-factor)>EPS*Math.max(1,factor))err('porzioni','Ingredienti non olio non proporzionali',i.food_id,null,ctx);}else if(i.grammi>EPS)err('porzioni','Ingrediente base0 aumentato',i.food_id,0,ctx);}
     const soiaAColazione=meal.tipo==='colazione'&&['latte_soia_it','yogurt_soia_it'].includes(food.id);
     const gruppoPorzione=(compound?gruppoColazione(food):null)??(soiaAColazione?'latte':gr);
     if(gr==='pasta_riso'&&fasciaAlta&&['pranzo','cena'].includes(meal.tipo))pastaDaVerificare.push([gr,food,i.grammi,i.food_id]);
     else if(gruppoPorzione!=null){
      const cap=soiaAColazione||compound&&['latte','yogurt'].includes(gruppoPorzione)?TETTO_LATTE_COLAZIONE:tettoPorzione(gruppoPorzione,food,meal.modello==='piatto_unico',p.kcal);
      if(!valid(cap))throw Error('Gruppo senza tetto: '+gruppoPorzione);
      max('porzioni',i.grammi,cap,'Porzione ingrediente sopra tetto',{...ctx,food_id:i.food_id});
     }
     if(gr==='olio')olioP+=i.grammi;
     if(gr==='pane'){pane+=i.grammi;paneP+=i.grammi;if(meal.tipo==='colazione'&&i.grammi>EPS&&!PANE_A_COLAZIONE.has(base?.id))err('pane_colazione','Pane a colazione',i.grammi,0,ctx);}
     if(['verdura','frutta_fresca'].includes(gr))fv+=i.grammi;
     if(!valid(food.free_sugar_g_100g)){err('zuccheri_liberi','Zuccheri liberi non verificabili',i.food_id,null,ctx);}else sugar+=i.grammi*food.free_sugar_g_100g/100;
     for(const field of [...MICRO,...Object.keys(AI)]){if(valid(food[field]))micro[field]=(micro[field]||0)+i.grammi*food[field]/100;else unk[field]=(unk[field]||0)+i.grammi;}
     if(idx.categorie[i.food_id]?.has('carne_processata')&&i.grammi>EPS)processed=true;
     if(i.grammi>EPS&&!['olio','pane'].includes(gr)&&!excludeIng.has(i.food_id))present.add(i.food_id);
    }
    for(const f of present)ingredienti.set(f,(ingredienti.get(f)||0)+1);
    if(baseIng){factor=factor??0;nomOlio=baseIng.filter(i=>gruppoIngrediente(idx.alimenti.get(i.food_id),idx.categorie[i.food_id])==='olio').reduce((s,i)=>s+i.grams*factor,0);max('olio',actualOlio,nomOlio,'Olio aumentato oltre proporzione',ctx);if(nomOlio>EPS)min('olio_minimo',actualOlio,Math.min(eff.olioMin,nomOlio),'Olio sotto minimo',ctx);const rawMass=baseIng.reduce((s,i)=>s+i.grams,0);min('porzioni',mass,rawMass*.5,'Portata sotto metà ricetta',ctx);max('porzioni',mass,rawMass*2,'Portata oltre doppia ricetta',ctx);}
    if(!valid(d.porzione_g)||Math.abs(mass-d.porzione_g)>EPS*Math.max(1,mass))throw Error('Massa portata incoerente');
    for(const k of Object.keys(CAMPI)){if(!valid(d.totali?.[k])||Math.abs(d.totali[k]-actualTotals[k])>EPS*Math.max(1,actualTotals[k]))throw Error('Totale portata diverso dalla fotografia: '+k);total[k]+=actualTotals[k];}
    const ready=compound||src.freddo===true;allCold&&=ready;
    // Pronto richiede solo ingredienti già consumabili e assenza di cottura.
    const noCookIngredients=d.ingredienti.every(i=>{
     const alimento=idx.alimenti.get(i.food_id);
     const gruppo=gruppoIngrediente(alimento,idx.categorie[i.food_id]);
     return ['pane','frutta_fresca','frutta_secca','latte','yogurt'].includes(gruppo)
      ||BASI_SECCHE_COLAZIONE.has(gruppo)
      ||meal.tipo==='colazione'&&BASI_SECCHE_COLAZIONE.has(gruppoColazione(alimento))
      ||/sale|miele|zucchero|cannella|cacao/i.test(alimento.name_it||'');
    });
    const noHeat=!/boll|cuoc|cook|boil|roast|heat|toast|forno|griglia|rosol|tosta/i.test(JSON.stringify(src.steps||[]));
    const verifiedReady=compound||noCookIngredients&&noHeat;
    if(pronto&&!verifiedReady&&src.freddo!==true)err('tempo','Componente dichiarato pronto senza prova',d.dish_id,null,ctx);
    if(d.avanzo){const origins=preparati.get(d.dish_id)||[];if(!origins.some(n=>n<g&&g-n<=2&&cucina.has(n)))err('avanzi_giorni_senza_cucina','Avanzo senza origine entro2giorni',d.dish_id,null,ctx);}
    if(!cucina.has(g)&&!verifiedReady&&!ready&&!d.avanzo)err('avanzi_giorni_senza_cucina','Preparazione nuova in giorno senza cucina',d.dish_id,null,ctx);
    if(!d.avanzo&&cucina.has(g))preparati.set(d.dish_id,[...(preparati.get(d.dish_id)||[]),g]);
    const minutes=d.avanzo||verifiedReady?0:src.prep_min;if(!valid(minutes))throw Error('Minuti non verificabili');minuti+=minutes;
    const idVarieta=src.id_varieta?'\0'+src.id_varieta:d.dish_id;
    if(!esentiPane.has(idVarieta)){dailyDishes.set(idVarieta,(dailyDishes.get(idVarieta)||0)+1);if(!d.avanzo)usiSet.set(idVarieta,(usiSet.get(idVarieta)||0)+1);}
    if(['primo','secondo'].includes(src.meal_slot)&&!d.avanzo)usiMain.set(d.dish_id,(usiMain.get(d.dish_id)||0)+1);
    if(meal.tipo==='spuntino')usiSnack.set(d.dish_id,(usiSnack.get(d.dish_id)||0)+1);
    if(groups.has('pane')||src.ruoli_coperti?.includes('base_amidacea')){amidi.push({slot:src.meal_slot,gruppi:groups,pasta:d.ingredienti.some(i=>gruppoIngrediente(idx.alimenti.get(i.food_id),idx.categorie[i.food_id])==='pasta_riso'&&ePasta(idx.alimenti.get(i.food_id)))});if(meal.tipo==='cena'&&(src.meal_slot==='contorno'||groups.has('pane'))&&!groups.has('pane')&&!groups.has('patate'))err('amido_unico','Accompagnamento cena non pane/patate',d.dish_id,null,ctx);}
    const grProteico=baseIng?require('../genera').gruppoDa(baseIng.map(i=>({food_id:i.food_id,nome:idx.alimenti.get(i.food_id).name,grams:i.grams,protein_100g:idx.alimenti.get(i.food_id).protein_100g})),idx.categorie):null;
    copy.push({...d,slot:src.meal_slot,ruoli_coperti:src.ruoli_coperti||[],paese:src.paese,profilo:src.profilo,gruppo_proteico:grProteico,ingredienti:d.ingredienti.map(i=>({...i,gruppo:gruppoIngrediente(idx.alimenti.get(i.food_id),idx.categorie[i.food_id])}))});
   }
   if(['pranzo','cena'].includes(meal.tipo)){
    for(const v of violazioniAbbinamenti(copy,idx.ingredienti))err('abbinamenti',v.motivo,v.valore,null,{...ctx,piatto:v.coppia.join(' + ')});
    const strutturale=modello(copy);let detected=strutturale;if(meal.modello==='freddo_veloce'&&allCold&&minuti<=10&&detected)detected='freddo_veloce';
    if(detected!==meal.modello||!soglie.criteri.modelli.valore.ammessi.includes(detected))err('modelli','Modello non confermato dal catalogo',meal.modello,detected,ctx);
    if(detected==='completo')completi++;
    if(amidi.length>1&&!(relax.has('amido_unico')&&amidoConPane(amidi,strutturale)))err('amido_unico','Più portate amidacee',amidi.length,1,ctx);
    for(const [gr,food,grammi,food_id] of pastaDaVerificare)
     max('porzioni',grammi,tettoPorzione(gr,food,strutturale==='piatto_unico',p.kcal),'Porzione ingrediente sopra tetto',{...ctx,food_id});
    const {gruppoQuota}=require('./criteri');for(const d of copy)if(['primo','secondo'].includes(d.slot)&&d.ruoli_coperti.includes('proteina_principale')){const gr=gruppoQuota(d,idx);if(gr)gruppiP.add(gr);}
   }
   for(const gr of gruppiP)frequenze[gr]=(frequenze[gr]||0)+1;
   if(processed)processati++;
   if(fasciaAlta)max('pane',paneP,p.kcal>=4000?90:80,'Pane sopra il tetto per pasto',ctx);
   max('tempo',minuti,meal.modello==='freddo_veloce'?Math.min(10,budget(meal.tipo,g,p)):budget(meal.tipo,g,p),'Tempo oltre scelta utente',ctx);max('olio',olioP,15,'Olio oltre15g/pasto',ctx);olio+=olioP;
  }
  min('calorie',total.kcal,p.kcal*.9,'Calorie sotto90%',{giorno:g});max('calorie',total.kcal,p.kcal*1.1,'Calorie sopra110%',{giorno:g});weekKcal+=total.kcal;
  let peso=p.peso_kg;if(peso/(p.altezza_cm/100)**2>30)peso=25*(p.altezza_cm/100)**2;
  min('proteine_minime',total.proteine_g,peso*(p.eta>=65?1.1:.9),'Proteine sotto riferimento',{giorno:g});
  if(targetProteico>0){
   registrati.proteine_obiettivo.push({giorno:g,valore:total.proteine_g,obiettivo:targetProteico,rapporto:total.proteine_g/targetProteico});
  }
  if(total.sale_g>=5-EPS)err('sale','Sale deve essere strettamente sotto5g',total.sale_g,5,{giorno:g});
  max('saturi',9*total.saturi_g,total.kcal*.1,'Saturi sopra10% energia',{giorno:g});min('fibra',total.fibra_g,25,'Fibra sotto25g',{giorno:g});min('frutta_verdura',fv,400,'Frutta/verdura sotto400g',{giorno:g});
  if(sugar*4>=total.kcal*.1-EPS)err('zuccheri_liberi','Zuccheri liberi devono restare sotto10%',sugar*4/total.kcal,.1,{giorno:g});
  max('olio',olio,37,'Olio oltre37g/die',{giorno:g});max('pane',pane,paneGiorno(p.kcal),'Pane sopra tetto calorico',{giorno:g});
  for(const n of dailyDishes.values())max('varieta_giornaliera',n,1,'Stesso piatto ripetuto nel giorno',{giorno:g});for(const n of ingredienti.values())max('ingrediente_giornaliero',n,eff.ingrediente,'Ingrediente in troppe portate',{giorno:g});
  for(const field of [...MICRO,...Object.keys(AI)]){wk[field]=(wk[field]||0)+(micro[field]||0);unknown[field]=(unknown[field]||0)+(unk[field]||0);}
  for(const k of Object.keys(CAMPI))if(!valid(day.totali?.[k])||Math.abs(day.totali[k]-total[k])>EPS*Math.max(1,total[k]))throw Error('Totale giorno non coerente: '+k);
  weekGrams+=grammi;
 }
 min('calorie_media',weekKcal/7,p.kcal*(1-eff.media),'Media calorica sotto limite');max('calorie_media',weekKcal/7,p.kcal*(1+eff.media),'Media calorica sopra limite');max('modelli',completi,eff.completi,'Troppi pasti completi');max('carni_trasformate',processati,1,'Carni trasformate oltre1pasto');
 for(const [id,n] of usiSet)max('varieta_settimanale',n,id.startsWith('\0')?Math.min(2,eff.varieta):eff.varieta,'Troppe preparazioni');for(const n of usiMain.values())max('ripetizioni',n,1,'Principale ripetuta');for(const n of usiSnack.values())max('ripetizioni',n,3,'Spuntino ripetuto oltre3');
 const pastiNonGraditi=new Map();
 for(const i of registrati.non_graditi){
  if(!pastiNonGraditi.has(i.food_id))pastiNonGraditi.set(i.food_id,new Set());
  pastiNonGraditi.get(i.food_id).add(JSON.stringify([i.giorno,i.pasto]));
 }
 const dichiaratiNonGraditi=proof.nonGraditi||new Map();
 for(const [fid,pasti] of pastiNonGraditi){
  const dichiarazione=dichiaratiNonGraditi.get(fid);
  if(piano.gradino?.id==='AB_0')err('concessioni','Alimento non gradito vietato nel gradino A',pasti.size,0,{food_id:fid});
  else if(!dichiarazione||dichiarazione.volte!==pasti.size||dichiarazione.alimento!==nomeCibo(idx.alimenti.get(fid)))
   err('concessioni','Alimento non gradito servito senza dichiarazione corrispondente',pasti.size,dichiarazione?.volte??null,{food_id:fid});
 }
 for(const [fid,dichiarazione] of dichiaratiNonGraditi)
  if(!pastiNonGraditi.has(fid))err('concessioni','Alimento non gradito dichiarato ma non servito',dichiarazione.volte,0,{food_id:fid});
 const {assettoQuote}=require('./criteri');
 for(const [gr,q]of Object.entries(assettoQuote(p).limiti)){
  const frequenza=frequenze[gr]||0,mancanti=Math.max(0,q.min-frequenza);
  const dichiarate=proof.quoteMinime?.get(gr);
  if(mancanti!==dichiarate)min('quote',frequenza,q.min,'Quota sotto minimo',{gruppo:gr});
  if(dichiarate!==undefined&&dichiarate!==mancanti)err('concessioni','Quota minima dichiarata diversa dal ricalcolo',dichiarate,mancanti,{gruppo:gr});
  if(q.max!==null)max('quote',frequenza,q.max,'Quota sopra massimo',{gruppo:gr});
 }
 for(const field of [...MICRO,...Object.keys(AI)]){
  const n=wk[field]/7,nonVer=100*unknown[field]/Math.max(1,weekGrams),stato=coverage[field]?.stato||'solo_misurato_con_avviso';
  registrati.micronutrienti.push({campo:field,media_minima_nota:n,percentuale_grammi_non_verificabili:nonVer,stato});
  if(MICRO.includes(field)&&stato==='obbligatorio')min('micronutrienti',n,ar[field],'Micronutriente sottoAR',{campo:field});
  const dichiarato=piano.micronutrienti?.find(x=>x.campo===field);
  if(!dichiarato||!valid(dichiarato.media_minima_nota)||!valid(dichiarato.percentuale_grammi_non_verificabili)||Math.abs(dichiarato.media_minima_nota-n)>EPS*Math.max(1,n)||Math.abs(dichiarato.percentuale_grammi_non_verificabili-nonVer)>EPS)err('trasparenza_nutrizionale','Valore o copertura micronutriente non corrispondente al ricalcolo',dichiarato,{campo:field,media_minima_nota:n,percentuale_grammi_non_verificabili:nonVer});
  if(nonVer>EPS||MICRO.includes(field)&&stato!=='obbligatorio'||AI[field]&&n<AI[field])registrati.avvisi_attesi.push(field);
 }
 if(p.dieta==='vegano')registrati.avvisi_attesi.push('scegli bevande arricchite in calcio','integrazione B12');
 for(const expected of registrati.avvisi_attesi){
  const present=Array.isArray(piano.avvisi)&&piano.avvisi.some(x=>typeof x==='string'?x.toLowerCase().includes(expected.toLowerCase()):x.campo===expected&&typeof x.frase==='string'&&x.frase.trim());
  if(!present)err('trasparenza_nutrizionale','Manca un avviso richiesto',expected);
 }
 if(!Array.isArray(piano.micronutrienti))err('trasparenza_nutrizionale','Mancano copertura e minimi prudenti dei micronutrienti');
 return {esito:violazioni.length?'FALLISCE':'PASSA',criteri:Object.fromEntries(rigid.map(k=>[k,violazioni.some(v=>v.criterio===k)?'FALLISCE':'PASSA'])),violazioni,registrati};
}
module.exports={valuta,soglieMicro,budget,attrezziUtente,provaRisolutore,composizioneColazione};
