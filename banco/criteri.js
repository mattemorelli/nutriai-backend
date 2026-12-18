'use strict';
const assert=require('node:assert/strict');
const soglie=require('./soglie.json');
const {TETTO,TETTO_PASTA_RISO}=require('../gruppi-porzioni');
const {CATEGORIE_DIETA,CONTENUTE_IN,GRUPPO_DA_CATEGORIA,caricaVincoli}=require('../genera');
const {creaClient,ID,datiProfilo}=require('./client-memoria');
const {modello,CAMPI}=require('./catalogo');
const RIGIDI=Object.keys(soglie.criteri).filter(k=>soglie.criteri[k].tipo==='rigido');
const EPS=1e-8; // Solo errore numerico floating point, non tolleranza nutrizionale.
const finito=n=>typeof n==='number'&&Number.isFinite(n)&&n>=0;
function budgetTempo(tipo,giorno,profilo){
  const t=soglie.criteri.tempo.valore;
  if(tipo==='colazione')return t.colazione;
  if(tipo==='spuntino')return t.spuntino;
  if(giorno>5)return Math.max(t.weekend.min,Math.min(t.weekend.max,profilo.cena_min+t.weekend.aggiunta));
  return tipo==='pranzo'?t.pranzo_feriale:profilo.cena_min;
}
function verificaFonti(){
  const {gruppi,pasta_riso}=soglie.criteri.porzioni.valore;
  const originali=Object.fromEntries(Object.entries(gruppi).filter(([k])=>!Object.hasOwn(soglie.criteri.porzioni.fonti_gruppi_2d,k)));
  assert.deepEqual({gruppi:originali,pasta_riso},{gruppi:TETTO,pasta_riso:TETTO_PASTA_RISO},'I tetti originali sono cambiati: serve revisione esplicita delle soglie');
  assert.equal(soglie.criteri.quote.livello,3,'Quote rigide interne devono restare Livello3');assert.ok(soglie.criteri.quote.fonte.includes('decisione di progetto'),'Fonte delle quote interne assente');
  assert.equal(soglie.criteri.quote.documento.url,'https://www.crea.gov.it/documents/59764/0/LINEE-GUIDA+DEFINITIVO.pdf','Documento CREA delle quote cambiato');
}
function validaFormato(p){
  if(p.versione_formato!==1||!['piano','impossibile'].includes(p.esito)||typeof p.ricerca_esaurita!=='boolean'||!finito(p.tempo_ms)||!Number.isInteger(p.seme)||!Array.isArray(p.concessioni))throw new Error('Formato comune non valido');
  if(p.esito==='impossibile'){if(!p.motivo||p.giorni?.length)throw new Error('Impossibilità senza motivo o con piano parziale');return;}
  if(!p.gradino||!Array.isArray(p.giorni)||p.giorni.length!==7||new Set(p.giorni.map(g=>g.giorno)).size!==7)throw new Error('Servono sette giorni distinti e un gradino esplicito');
  for(const g of p.giorni){
    if(!Number.isInteger(g.giorno)||g.giorno<1||g.giorno>7||!Array.isArray(g.pasti)||new Set(g.pasti.map(m=>m.id)).size!==g.pasti.length)throw new Error('Giorno o occasioni non validi');
    const tot=Object.fromEntries(Object.keys(CAMPI).map(k=>[k,0]));
    for(const m of g.pasti){
      if(!['colazione','pranzo','cena','spuntino'].includes(m.tipo)||!m.piatti?.length)throw new Error('Pasto non valido');
      for(const d of m.piatti){
        if(!d.dish_id||!d.slot||!finito(d.porzione_g)||d.porzione_g<=0||!finito(d.minuti)||typeof d.avanzo!=='boolean'||!Array.isArray(d.ruoli_coperti)||!d.ingredienti?.length)throw new Error('Piatto incompleto');
        let grammi=0;const t=Object.fromEntries(Object.keys(CAMPI).map(k=>[k,0]));
        for(const i of d.ingredienti){
          if(!i.food_id||!finito(i.grammi)||!Object.hasOwn(i,'gruppo')||!Array.isArray(i.categorie))throw new Error('Ingrediente incompleto');
          grammi+=i.grammi;
          for(const k of Object.keys(CAMPI)){if(!finito(i.nutrienti_100g?.[k]))throw new Error('Nutriente assente: '+i.food_id+'.'+k);t[k]+=i.grammi*i.nutrienti_100g[k]/100;}
        }
        if(Math.abs(grammi-d.porzione_g)>EPS*Math.max(1,grammi))throw new Error('Grammi ingredienti diversi dalla porzione');
        for(const k of Object.keys(CAMPI)){if(!finito(d.totali?.[k])||Math.abs(t[k]-d.totali[k])>EPS*Math.max(1,t[k]))throw new Error('Totale piatto incoerente: '+k);tot[k]+=t[k];}
      }
    }
    for(const k of Object.keys(CAMPI))if(!finito(g.totali?.[k])||Math.abs(tot[k]-g.totali[k])>EPS*Math.max(1,tot[k]))throw new Error('Totale giorno incoerente: '+k);
  }
}
async function valutaStorico(piano,profilo,foto){
  verificaFonti();validaFormato(piano);
  if(piano.esito==='impossibile')return{esito:piano.ricerca_esaurita?'IMPOSSIBILE DICHIARATO':'FALLISCE',criteri:Object.fromEntries(RIGIDI.map(k=>[k,'NON VALUTABILE'])),violazioni:[],registrati:{motivo:piano.motivo,ricerca_esaurita:piano.ricerca_esaurita,gradino:piano.gradino,concessioni:piano.concessioni,tempo_ms:piano.tempo_ms,attrezzi:{dichiarati:profilo.attrezzi,attivo:false}}};
  const lim=k=>soglie.criteri[k].valore;
  const violazioni=[],nonClassificati=[],preferenze=[],fibra=[],proteineTarget=[],contorniProteici=[];
  const segnala=(criterio,giorno,pasto,valore,limite,messaggio,dettagli={})=>violazioni.push({profilo:profilo.id,seme:piano.seme,giorno,pasto,criterio,valore,limite,messaggio,...dettagli});
  const max=(k,g,m,v,l,msg,extra)=>{if(v>l+EPS)segnala(k,g,m,v,l,msg,extra);};
  const min=(k,g,m,v,l,msg,extra)=>{if(v+EPS<l)segnala(k,g,m,v,l,msg,extra);};
  const vincoli=await caricaVincoli(creaClient(foto,profilo),ID,profilo.dieta);
  const peso=profilo.peso_kg/(profilo.altezza_cm/100)**2>lim('proteine_minime').bmi_correzione?lim('proteine_minime').bmi_riferimento*(profilo.altezza_cm/100)**2:profilo.peso_kg;
  const target=datiProfilo(profilo).energy_targets[0].protein_g_min;
  const indiceQuote=require('./catalogo').indici(foto);
  const frequenze={},usiPrincipali=new Map(),usiSpuntini=new Map();let completi=0;
  const generici=[];
  for(const g of piano.giorni.slice().sort((a,b)=>a.giorno-b.giorno)){
    const n=g.giorno,t=g.totali;let olioG=0,paneG=0;
    const kcal=lim('calorie');
    min('calorie',n,null,t.kcal,profilo.kcal*(1-kcal.giorno_tolleranza),'Calorie sotto il minimo giornaliero');
    max('calorie',n,null,t.kcal,profilo.kcal*(1+kcal.giorno_tolleranza),'Calorie sopra il massimo giornaliero');
    min('proteine_minime',n,null,t.proteine_g,peso*lim('proteine_minime').g_kg,'Proteine sotto il minimo dal peso');
    max('sale',n,null,t.sale_g,lim('sale').giorno_g,'Sale sopra il massimo giornaliero');
    if(t.kcal<=0)throw new Error('Energia giornaliera nulla');
    max('saturi',n,null,t.saturi_g*9/t.kcal,lim('saturi').giorno_frazione_energia,'Saturi sopra il massimo giornaliero');
    fibra.push({giorno:n,valore:t.fibra_g,minimo:Math.max(lim('fibra').min_g,t.kcal*lim('fibra').g_kcal)});
    proteineTarget.push({giorno:n,valore:t.proteine_g,obiettivo:target,rapporto:t.proteine_g/target});
    for(const tipo of ['colazione','pranzo','cena'])if(!g.pasti.some(m=>m.tipo===tipo))segnala(tipo==='colazione'?'tempo':'modelli',n,tipo,0,1,'Pasto obbligatorio assente');
    max('spuntini',n,'spuntino',g.pasti.filter(m=>m.tipo==='spuntino').length,lim('spuntini'),'Troppi spuntini');
    for(const m of g.pasti){
      let olioP=0;const gruppiPasto=new Set();
      const modelloEffettivo=['pranzo','cena'].includes(m.tipo)?modello(m.piatti):m.tipo;
      if(['pranzo','cena'].includes(m.tipo)){
        if(!lim('modelli').ammessi.includes(modelloEffettivo)||m.modello!==modelloEffettivo)segnala('modelli',n,m.id,{dichiarato:m.modello,effettivo:modelloEffettivo},lim('modelli').ammessi,'Struttura del pasto non ammessa');
        if(modelloEffettivo==='completo')completi++;
      }
      const budget=budgetTempo(m.tipo,n,profilo);
      max('tempo',n,m.id,m.piatti.reduce((s,d)=>s+d.minuti,0),budget,'Somma dei minuti oltre il tempo del pasto');
      for(const d of m.piatti){
        const extra={dish_id:d.dish_id,piatto:d.nome};
        if(d.slot==='contorno'&&d.ruoli_coperti.includes('proteina_principale'))contorniProteici.push({giorno:n,pasto:m.id,...extra,ruoli:d.ruoli_coperti,motivo:'Etichetta proteica del contorno da correggere; non convalida il modello del pasto',fonte:'decisione di progetto, 2 novembre 2026'});
        const generico=lim('solo_italia').paesi_generici.includes(d.paese);
        if(d.paese!==lim('solo_italia').paese&&!(generico&&d.profilo===lim('solo_italia').profilo_generico))segnala('solo_italia',n,m.id,{paese:d.paese,profilo:d.profilo},lim('solo_italia'),'Piatto fuori dal perimetro Italia/neutri',extra);
        if(generico)generici.push({giorno:n,pasto:m.id,...extra,paese:d.paese,profilo:d.profilo,ammesso:d.profilo===lim('solo_italia').profilo_generico});
        if(d.ruoli_coperti.includes('proteina_principale')&&['primo','secondo'].includes(d.slot)&&['pranzo','cena'].includes(m.tipo)){const gruppo=gruppoQuota(d,indiceQuote);if(gruppo)gruppiPasto.add(gruppo);}
        if(m.tipo==='spuntino'){
          const v=(usiSpuntini.get(d.dish_id)||0)+1;usiSpuntini.set(d.dish_id,v);
          max('ripetizioni',n,m.id,v,lim('ripetizioni').spuntino,'Spuntino ripetuto oltre il massimo settimanale',extra);
        }
        if(['primo','secondo'].includes(d.slot)||modelloEffettivo==='piatto_unico'){
          if(!d.avanzo){const v=(usiPrincipali.get(d.dish_id)||0)+1;usiPrincipali.set(d.dish_id,v);max('ripetizioni',n,m.id,v,lim('ripetizioni').principali,'Portata principale ripetuta',extra);}
          else if(!usiPrincipali.has(d.dish_id))segnala('ripetizioni',n,m.id,'avanzo senza precedente preparazione','preparazione precedente','Avanzo non verificabile',extra);
        }
        for(const i of d.ingredienti){
          const info={...extra,food_id:i.food_id,alimento:i.nome};
          if(i.grammi>EPS&&vincoli.foodIdVietati.has(i.food_id))segnala('scelte_utente',n,m.id,i.grammi,lim('scelte_utente'),'Ingrediente escluso da dieta o vincolo assoluto',info);
          if(i.grammi>EPS&&vincoli.foodIdSgraditi.has(i.food_id))preferenze.push({giorno:n,pasto:m.id,grammi:i.grammi,...info});
          if(i.gruppo==null)nonClassificati.push({giorno:n,pasto:m.id,grammi:i.grammi,...info});
          else {
            const tetto=i.gruppo==='pasta_riso'?lim('porzioni').pasta_riso[modelloEffettivo==='piatto_unico'?'piatto_unico':'primo_con_secondo']:lim('porzioni').gruppi[i.gruppo];
            if(!finito(tetto))throw new Error('Gruppo classificato senza tetto: '+i.gruppo);
            max('porzioni',n,m.id,i.grammi,tetto,'Ingrediente oltre il massimo senza moltiplicatori',{...info,gruppo:i.gruppo});
          }
          if(i.gruppo==='olio')olioP+=i.grammi;
          if(i.gruppo==='pane'){paneG+=i.grammi;if(m.tipo==='colazione')max('pane',n,m.id,i.grammi,lim('pane').colazione_g,'Pane a colazione',info);}
        }
      }
      for(const gr of gruppiPasto)frequenze[gr]=(frequenze[gr]||0)+1;
      olioG+=olioP;max('olio',n,m.id,olioP,lim('olio').pasto_g,'Olio oltre il massimo per pasto');
    }
    max('olio',n,null,olioG,lim('olio').giorno_g,'Olio oltre il massimo giornaliero');
    max('pane',n,null,paneG,lim('pane').giorno_g,'Pane oltre il massimo giornaliero');
  }
  const somma=k=>piano.giorni.reduce((s,g)=>s+g.totali[k],0);
  const mediaKcal=somma('kcal')/7;
  min('calorie',null,null,mediaKcal,profilo.kcal*(1-lim('calorie').media_tolleranza),'Media calorica settimanale sotto il minimo');
  max('calorie',null,null,mediaKcal,profilo.kcal*(1+lim('calorie').media_tolleranza),'Media calorica settimanale sopra il massimo');
  max('sale',null,null,somma('sale_g')/7,lim('sale').media_g,'Media settimanale del sale oltre il massimo');
  max('saturi',null,null,somma('saturi_g')*9/somma('kcal'),lim('saturi').media_frazione_energia,'Saturi oltre il massimo energetico della settimana');
  max('modelli',null,null,completi,lim('modelli').completo_settimana_max,'Troppi pasti completi nella settimana');
  const assetto=assettoQuote(profilo),esenzioni=assetto.esenti;
  for(const [gr,q] of Object.entries(assetto.limiti)){
    const n=frequenze[gr]||0;
    min('quote',null,null,n,q.min,'Frequenza proteica sotto il minimo',{gruppo:gr});
    if(q.max!==null)max('quote',null,null,n,q.max,'Frequenza proteica sopra il massimo',{gruppo:gr});
  }
  violazioni.push(...valutaNuovi(piano,profilo,foto));
  violazioni.push(...valutaVarieta(piano,profilo));
  return{esito:violazioni.length?'FALLISCE':'PASSA',criteri:Object.fromEntries(RIGIDI.map(k=>[k,violazioni.some(v=>v.criterio===k)?'FALLISCE':'PASSA'])),violazioni,registrati:{fibra,proteine_obiettivo:proteineTarget,non_graditi:preferenze,ingredienti_non_classificati:nonClassificati,contorni_proteici_da_correggere:contorniProteici,generici,frequenze_proteiche:frequenze,gruppi_esenti_per_dieta:esenzioni,quote_consigliate:assetto.consigliate,quote_minimi_azzerati_non_graditi:assetto.non_graditi,gradino:piano.gradino,concessioni:piano.concessioni,tempo_ms:piano.tempo_ms,attrezzi:{dichiarati:profilo.attrezzi,attivo:lim('attrezzi').attivo,motivo:lim('attrezzi').motivo}}};
}
async function valuta(piano,profilo,foto,riferimento){return require('./criteri-ab').valuta(piano,profilo,foto,riferimento);}
module.exports={valuta,valutaStorico,validaFormato,verificaFonti,RIGIDI,budgetTempo};

// PARTE 1, blocco 3. Solo aggiunte: i quattordici controlli precedenti restano invariati.
// Fonte: decisione di progetto, 3 novembre 2026.
function valutaNuovi(piano,profilo,foto){
  const fuori=[],nuove=soglie.criteri;
  const aggiungi=(criterio,giorno,pasto,valore,limite,messaggio,extra={})=>fuori.push({profilo:profilo.id,seme:piano.seme,giorno,pasto,criterio,valore,limite,messaggio,...extra});
  const {indici,gruppoIngrediente}=require('./catalogo'),idx=indici(foto);
  const amido=nuove.amido_unico.valore,esclusi=new Set(nuove.ingrediente_giornaliero.valore.food_id_esclusi);
  const olioGruppi=new Set(nuove.olio_minimo.valore.gruppi_olio);
  const paneGruppi=new Set(amido.gruppi_pane),patateGruppi=new Set(amido.gruppi_patate);
  for(const g of piano.giorni){
    const usi=new Map();
    for(const m of g.pasti){
      if(['pranzo','cena'].includes(m.tipo)){
        const portate=m.piatti.filter(d=>d.ruoli_coperti.includes('base_amidacea')||d.ingredienti.some(i=>paneGruppi.has(i.gruppo)));
        if(portate.length>amido.massimo_portate)aggiungi('amido_unico',g.giorno,m.id,portate.length,amido.massimo_portate,'Più di una portata amidacea',{piatti:portate.map(d=>({dish_id:d.dish_id,nome:d.nome}))});
        if(m.tipo==='cena')for(const d of portate){
          const pane=d.ingredienti.some(i=>paneGruppi.has(i.gruppo));
          if(d.slot==='contorno'||pane){
            const ammesso=d.ingredienti.some(i=>paneGruppi.has(i.gruppo)||patateGruppi.has(i.gruppo));
            const altro=d.ingredienti.some(i=>amido.altri_gruppi_amidacei.includes(i.gruppo));
            if(!ammesso||altro)aggiungi('amido_unico',g.giorno,m.id,d.ingredienti.map(i=>i.gruppo),[...amido.gruppi_pane,...amido.gruppi_patate],'A cena il contorno amidaceo può essere soltanto pane o patate',{dish_id:d.dish_id,piatto:d.nome});
          }
        }
      }
      for(const d of m.piatti){
        const presenti=new Set(d.ingredienti.filter(i=>!nuove.ingrediente_giornaliero.valore.gruppi_esclusi.includes(i.gruppo)&&!esclusi.has(i.food_id)).map(i=>i.food_id));
        for(const fid of presenti){const elenco=usi.get(fid)||[];elenco.push({pasto:m.id,dish_id:d.dish_id,piatto:d.nome});usi.set(fid,elenco);}
        const base=idx.ingredienti.get(d.dish_id);
        // La condizione riguarda le ricette con olio nella fotografia, non il solo gruppo dichiarato nel piano.
        const oli=base?.filter(i=>olioGruppi.has(gruppoIngrediente(idx.alimenti.get(i.food_id),idx.categorie[i.food_id])))||[];
        if(oli.length){
          const reali=new Map(d.ingredienti.map(i=>[i.food_id,i]));
          if(reali.size!==base.length||base.some(i=>!reali.has(i.food_id)))throw new Error('olio_minimo: ingredienti diversi dalla ricetta '+d.dish_id);
          const idsOlio=new Set(oli.map(i=>i.food_id));
          const fattori=[];
          for(const i of base)if(!idsOlio.has(i.food_id)){
            if(i.grams===0){if(reali.get(i.food_id).grammi!==0)throw new Error('olio_minimo: ingrediente con base zero alterato');}
            else fattori.push(reali.get(i.food_id).grammi/i.grams);
          }
          if(!fattori.length)throw new Error('olio_minimo: fattore non determinabile senza ingrediente non olio');
          const fattore=fattori[0];
          if(!Number.isFinite(fattore)||fattore<0||fattori.some(f=>Math.abs(f-fattore)>EPS*Math.max(1,Math.abs(fattore))))throw new Error('olio_minimo: ingredienti non olio non proporzionali in '+d.dish_id);
          const proporzionale=oli.reduce((s,i)=>s+i.grams*fattore,0),servito=oli.reduce((s,i)=>s+reali.get(i.food_id).grammi,0);
          const minimo=Math.min(nuove.olio_minimo.valore.minimo_g,proporzionale);
          if(servito+EPS<minimo)aggiungi('olio_minimo',g.giorno,m.id,servito,minimo,'Olio sotto il minimo della portata',{dish_id:d.dish_id,piatto:d.nome,olio_proporzionale_g:proporzionale,fattore});
        }
      }
    }
    for(const [fid,portate]of usi)if(portate.length>nuove.ingrediente_giornaliero.valore.massimo_portate)aggiungi('ingrediente_giornaliero',g.giorno,null,portate.length,nuove.ingrediente_giornaliero.valore.massimo_portate,'Ingrediente presente in troppe portate dello stesso giorno',{food_id:fid,alimento:idx.alimenti.get(fid)?.name_it||idx.alimenti.get(fid)?.name||fid,portate});
  }
  return fuori;
}
module.exports.valutaNuovi=valutaNuovi;

// Quote 3b: decisione del 3 novembre 2026, fonte CREA 2018 pp. 130-132.
function gruppoQuota(d,idx){
  const base=idx.ingredienti.get(d.dish_id);
  // Le fixture storiche sintetiche non hanno ricetta: per i vecchi gruppi
  // resta valido il metadato; il gruppo formaggi richiede sempre l'ancora.
  if(!base){if(d.gruppo_proteico==='formaggio')throw new Error('Ancora formaggi non verificabile: '+d.dish_id);return d.gruppo_proteico;}
  const contributi=base.map(i=>({food_id:i.food_id,proteina:(idx.alimenti.get(i.food_id).protein_100g||0)*i.grams/100})).filter(x=>x.proteina>0).sort((a,b)=>b.proteina-a.proteina);
  const top=contributi[0],tot=contributi.reduce((s,i)=>s+i.proteina,0);
  if(top&&(top.proteina>=10||top.proteina/tot>=0.25)){
    const {gruppoIngrediente}=require('./catalogo'),f=idx.alimenti.get(top.food_id),gr=gruppoIngrediente(f,idx.categorie[top.food_id]);
    if(['formaggio_leggero','formaggio_grasso'].includes(gr))return 'formaggi';
  }
  // Il vecchio gruppo latticini non distingue latte/yogurt dai formaggi.
  return d.gruppo_proteico==='formaggio'?null:d.gruppo_proteico;
}
function assettoQuote(profilo){
  const q=soglie.criteri.quote,limiti=structuredClone(q.valore);
  const col=profilo.kcal<1750?0:profilo.kcal<=2250?1:2;
  const consigliate=Object.fromEntries(Object.keys(limiti).map(gr=>[gr,q.consigliate[gr][col]]));
  const dieta=new Set((CATEGORIE_DIETA[profilo.dieta]||[]).flatMap(c=>[c,...(CONTENUTE_IN[c]||[])]));
  const categorie={...Object.fromEntries(GRUPPO_DA_CATEGORIA),formaggi:['latticini']};
  const esenti=Object.keys(limiti).filter(gr=>categorie[gr].every(c=>dieta.has(c)));
  for(const gr of esenti){if(['carne_rossa','carne_bianca','pesce'].includes(gr))consigliate.legumi+=consigliate[gr];consigliate[gr]=0;limiti[gr]={min:0,max:0};}
  const scelte=(profilo.vincoli||[]).filter(v=>v.categoria&&!v.alimento);
  // Solo la categoria omonima: crostacei/molluschi non azzerano pesce.
  const azzerati=Object.keys(limiti).filter(gr=>!esenti.includes(gr)&&scelte.some(v=>v.categoria===gr));
  for(const gr of azzerati){
    limiti[gr].min=0;
    if(gr!=='legumi'&&scelte.some(v=>v.categoria===gr&&['allergia','intolleranza'].includes(v.tipo))){consigliate.legumi+=consigliate[gr];consigliate[gr]=0;}
  }
  const nonGraditi=azzerati.filter(gr=>scelte.some(v=>v.categoria===gr&&v.tipo==='non_gradito'&&v.severita==='preferibile'));
  return{limiti,consigliate,esenti,non_graditi:nonGraditi};
}
module.exports.gruppoQuota=gruppoQuota;
module.exports.assettoQuote=assettoQuote;

// Blocco 3b-varietà. Fonte: decisione di progetto, 3 novembre 2026.
function valutaVarieta(piano,profilo){
  const fuori=[],sett=soglie.criteri.varieta_settimanale.valore,gior=soglie.criteri.varieta_giornaliera.valore;
  const esclusiSett=new Set(sett.dish_id_esclusi),esclusiGior=new Set(gior.dish_id_esclusi),preparazioni=new Map();
  function segnala(criterio,g,m,d,n,limite){fuori.push({profilo:profilo.id,seme:piano.seme,giorno:g,pasto:m,valore:n,limite,criterio,dish_id:d.dish_id,piatto:d.nome,messaggio:criterio==='varieta_settimanale'?'Piatto preparato troppe volte nella settimana':'Stesso piatto presente più volte nel giorno'});}
  for(const g of piano.giorni){
    const presenze=new Map();
    for(const m of g.pasti)for(const d of m.piatti){
      if(!esclusiGior.has(d.dish_id)){const n=(presenze.get(d.dish_id)||0)+1;presenze.set(d.dish_id,n);if(n>gior.massimo)segnala('varieta_giornaliera',g.giorno,m.id,d,n,gior.massimo);}
      if(!d.avanzo&&!esclusiSett.has(d.dish_id)){const n=(preparazioni.get(d.dish_id)||0)+1;preparazioni.set(d.dish_id,n);if(n>sett.massimo)segnala('varieta_settimanale',g.giorno,m.id,d,n,sett.massimo);}
    }
  }
  return fuori;
}
module.exports.valutaVarieta=valutaVarieta;
