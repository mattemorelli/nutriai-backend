'use strict';
const {proteineTarget} = require('../fabbisogno');
const ID='00000000-0000-4000-8000-000000000001';
const SCHEMI = {
  users:['id','cook_days','lunch_away','pasti_casa','evening_minutes','household_size','diet','paesi'],
  energy_targets:['id','user_id','kcal','protein_g_min','computed_at'],
  user_cuisine_preferences:['user_id','cucina','rank'],
  user_constraints:['id','user_id','kind','subject','severity','food_id','categoria','declared_at'],
  meal_outcomes:['user_id','dish_id','status','skip_reason','reported_at'],
  plans:['id','user_id','generated_at'],plan_items:['id','plan_id','day_of_week','meal','slot','dish_id','bloccato'],
};
function datiProfilo(p) {
  if(!['onnivoro','vegetariano','pescetariano','vegano'].includes(p.dieta))throw new Error('Dieta non rappresentabile: '+p.dieta);
  const vincoli=p.vincoli.map((v,i)=>{
    if(!['allergia','intolleranza','non_gradito'].includes(v.tipo)||!['assoluto','preferibile'].includes(v.severita)||Boolean(v.alimento)===Boolean(v.categoria))throw new Error('Vincolo non rappresentabile: '+JSON.stringify(v));
    return {id:'vincolo-'+i,user_id:ID,kind:v.tipo,subject:v.alimento||v.categoria,severity:v.severita,food_id:v.alimento||null,categoria:v.categoria||null,declared_at:'2026-11-02T00:00:00Z'};
  });
  const target=proteineTarget({peso:p.peso_kg,altezzaCm:p.altezza_cm,minutiForza:p.forza_min_settimana});
  return {users:[{id:ID,cook_days:p.giorni_cucina,lunch_away:p.pranzo_fuori,pasti_casa:Object.fromEntries([1,2,3,4,5,6,7].map(g=>[g,{pranzo:!(p.pranzo_fuori&&g<=5),cena:true}])),evening_minutes:p.cena_min,household_size:1,diet:p.dieta,paesi:['italia']}],energy_targets:[{id:'target-'+p.id,user_id:ID,kcal:p.kcal,protein_g_min:target,computed_at:'2026-11-02T00:00:00Z'}],user_cuisine_preferences:[],user_constraints:vincoli,meal_outcomes:[],plans:[],plan_items:[]};
}
function creaClient(foto,profilo) {
  const dati=datiProfilo(profilo),schemi={...SCHEMI},letture=[];
  for(const [nome,t] of Object.entries(foto.tabelle)){dati[nome]=t.righe;schemi[nome]=t.colonne;}
  function colonna(t,c){if(!schemi[t]?.includes(c))throw new Error(`Colonna sconosciuta: ${t}.${c}`);}
  function query(t) {
    if(!Object.hasOwn(dati,t))throw new Error('Tabella sconosciuta: '+t);
    let filtri=[],ordini=[],da=0,a=Infinity,campi=null,singola=false;
    const controlla=c=>colonna(t,c);
    const q={
      select(s){
        if(typeof s!=='string'||s==='*')throw new Error('Selezione non esplicita: '+t);
        campi=s.split(/,(?![^()]*\))/).map(x=>x.trim());
        for(const c of campi){const m=c.match(/^foods\s*\(([^()]+)\)$/);if(m){if(t!=='dish_ingredients')throw new Error('Relazione inattesa: '+t);for(const f of m[1].split(',').map(x=>x.trim()))colonna('foods',f);}else controlla(c);}
        return q;
      },
      eq(c,v){controlla(c);filtri.push(r=>r[c]===v);return q;},
      in(c,vs){controlla(c);filtri.push(r=>vs.includes(r[c]));return q;},
      contains(c,vs){controlla(c);filtri.push(r=>Array.isArray(r[c])&&vs.every(v=>r[c].includes(v)));return q;},
      order(c,o={}){controlla(c);ordini.push([c,o.ascending!==false]);return q;},
      range(d,f){if(!Number.isInteger(d)||!Number.isInteger(f)||d<0||f<d)throw new Error('Pagina non valida');da=d;a=f;return q;},
      limit(n){if(!Number.isInteger(n)||n<0)throw new Error('Limite non valido');a=da+n-1;return q;},
      maybeSingle(){singola=true;return q;},
      then(resolve,reject){return Promise.resolve().then(()=>{
        if(!campi)throw new Error('select mancante: '+t);
        letture.push({tabella:t,colonne:campi,ordine:ordini,da,a:Number.isFinite(a)?a:null});
        let righe=dati[t].filter(r=>filtri.every(f=>f(r))).slice();
        righe.sort((x,y)=>{for(const [c,asc]of ordini){const k=x[c]===y[c]?0:x[c]==null?-1:y[c]==null?1:x[c]<y[c]?-1:1;if(k)return asc?k:-k;}return 0;});
        righe=righe.slice(da,Number.isFinite(a)?a+1:undefined).map(r=>Object.fromEntries(campi.map(c=>{
          const m=c.match(/^foods\s*\(([^()]+)\)$/);
          if(!m){if(!Object.hasOwn(r,c))throw new Error(`Dato della colonna assente: ${t}.${c}`);return[c,r[c]];}
          const food=dati.foods.find(f=>f.id===r.food_id);if(!food)throw new Error('foods mancante: '+r.food_id);
          return['foods',Object.fromEntries(m[1].split(',').map(x=>x.trim()).map(f=>{if(!Object.hasOwn(food,f))throw new Error('Dato della colonna assente: foods.'+f);return[f,food[f]];}))];
        })));
        if(singola&&righe.length>1)throw new Error('maybeSingle con più righe: '+t);
        return {data:singola?(righe[0]||null):righe,error:null};
      }).then(resolve,reject);},
    };
    return new Proxy(q,{get(obj,k){if(k in obj)return obj[k];throw new Error(`Operazione sconosciuta o scrittura proibita: ${t}.${String(k)}`);}});
  }
  return {from:query,letture,async rpc(nome){
    if(nome!=='quadrio_contesto_catalogo_v1')throw new Error('RPC sconosciuta o scrittura proibita: '+nome);
    const righe=dati['quadrio_internal.catalogo_versione'];if(righe?.length!==1)throw new Error('Versione catalogo assente/ambigua');
    return {data:{catalogo_id:righe[0].catalogo_id,catalogo_versione:String(righe[0].versione)},error:null};
  }};
}
module.exports={creaClient,datiProfilo,ID};
