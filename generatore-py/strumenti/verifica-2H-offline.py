"""Verifica indipendente degli overlay2H;solo letture JSON e conti decimali."""
import argparse,hashlib,json
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

FIELDS=['calcium_mg_100g','iron_mg_100g','zinc_mg_100g','folate_ug_dfe_100g']
CRITICAL={'carne_rossa','carne_bianca','pesce_fresco','pesce_conservato','crostacei_molluschi','legumi','farina_legumi','tofu_tempeh','formaggio_leggero','formaggio_grasso','latte','yogurt','pasta_riso','pane','farine_cereali','polenta','cereali_colazione','fette_biscottate','biscotti_secchi'}
def sha(data):return hashlib.sha256(data).hexdigest()
def verifica(base,foto,lotti,classes,base_sha):
 import re
 errors=[]
 def check(ok,message):
  if not ok:errors.append(message)
 check(bool(lotti),'Nessun lotto effettivo')
 expected={d['id']:d for d in base['tabelle']['dishes']['righe']};ii={(i['dish_id'],i['food_id']):i for i in base['tabelle']['dish_ingredients']['righe']}
 sources=[];new=corrected=0
 for name,rows,hashfile in lotti:
  correction=Path(name).name.startswith('correzioni-');sources.append({'file':name,'sha256':hashfile,'piatti':len(rows),'correzioni':correction})
  check(1<=len(rows)<=20,'Dimensione lotto:'+name)
  for d in rows:
   check((d['id']in expected)==correction,'Tipo overlay incoerente:'+d['id'])
   expected[d['id']]={k:v for k,v in d.items()if k not in('ingredienti','controlli_autore')}
   ii={key:v for key,v in ii.items()if key[0]!=d['id']}
   for ing in d['ingredienti']:
    key=(d['id'],ing['food_id']);check(key not in ii,'Ingrediente duplicato:'+str(key));ii[key]={'dish_id':d['id'],'food_id':ing['food_id'],'grams':ing['grams']}
   if correction:corrected+=1
   else:new+=1
 actual={d['id']:d for d in foto['tabelle']['dishes']['righe']};ingredients={(i['dish_id'],i['food_id']):i for i in foto['tabelle']['dish_ingredients']['righe']}
 check(actual==expected,'Ricette diverse dagli overlay dichiarati');check(ingredients==ii,'Ingredienti diversi dagli overlay dichiarati')
 for name,t in base['tabelle'].items():
  if name not in('dishes','dish_ingredients'):check(foto['tabelle'].get(name)==t,'Tabella estranea cambiata:'+name)
 for name,t in foto['tabelle'].items():
  keys=[tuple(row[k]for k in t['ordine'])for row in t['righe']]
  check(t['conteggio']==len(keys)==t['chiavi_distinte']==len(set(keys)),'Conteggio/chiavi errati:'+name)
  check(keys==sorted(keys),'Ordine non deterministico:'+name)
 origin=foto.get('origine_offline',{});check(origin.get('database_modificato')is False,'Flag database non offline');check(origin.get('sha256')==base_sha,'Origine2Gdiversa');check(origin.get('lotti')==sources,'Provenienza lotti diversa');check(foto.get('etichetta')=='2H','Etichetta diversa da2H')
 it={id for id,d in actual.items()if'it'in(d.get('mercati')or[])};grams=Counter();foods={f['id']:f for f in foto['tabelle']['foods']['righe']}
 for i in ingredients.values():
  check(i['food_id']in foods,'Alimento inesistente:'+i['food_id'])
  if i['dish_id']in it:grams[i['food_id']]+=D(str(i['grams']))
 total=sum(grams.values(),D(0));mandatory={fid for fid,g in grams.items()if g>=total/D(100)or classes[fid]['gruppo']in CRITICAL or re.search(r'spinac|biet|cicori|scarol|indivi|valerian|rucol|cavol|kale|crescione',foods[fid].get('name_it')or'',re.I)}
 coverage={}
 for field in FIELDS:
  known={id for id in grams if isinstance(foods[id].get(field),(int,float))and not isinstance(foods[id].get(field),bool)};mass=sum((grams[id]for id in known),D(0));missing=sorted(mandatory-known);pct=100*mass/total
  row={'grammi_totali':float(total),'grammi_noti':float(mass),'percentuale_grammi':float(pct),'alimenti_noti':len(known),'alimenti_totali':len(grams),'alimenti_obbligatori':len(mandatory),'obbligatori_mancanti':missing,'stato':'obbligatorio'if pct>=95 and not missing else'solo_misurato_con_avviso','grammi_mancanti_per_alimento':{id:float(grams[id])for id in sorted(set(grams)-known)}};coverage[field]=row
  reported=origin.get('copertura_micronutrienti',{}).get(field,{})
  for k,value in row.items():
   check(abs(D(str(reported.get(k,-1)))-D(str(value)))<D('0.00000001')if isinstance(value,float)else reported.get(k)==value,'Copertura diversa:'+field+'/'+k)
  if base['origine_offline']['copertura_micronutrienti'][field]['stato']=='obbligatorio':check(row['stato']=='obbligatorio','Nutriente obbligatorio declassato:'+field)
 return{'ok':not errors,'errori':errors,'connessioni_database':0,'piatti_nuovi':new,'piatti_corretti':corrected,'copertura':coverage,'metodo':'Ricostruzione indipendente da2G+lotti;confronto tutte le righe;copertura con Decimal.'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--fotografia',type=Path,required=True);p.add_argument('--lotti-dir',type=Path,required=True);p.add_argument('--classificazione',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 base=a.base.read_bytes();raw=a.fotografia.read_bytes();cl=json.loads(a.classificazione.read_text());assert cl['fotografia_sha256']==sha(raw),'Classificazione di altra fotografia'
 names=sorted([x for x in a.lotti_dir.glob('*.json')if __import__('re').fullmatch(r'(lotto|correzioni)-\d{2}\.json',x.name)],key=lambda x:(int(__import__('re').search(r'\d+',x.name)[0]),x.name))
 rows=[]
 for file in names:
  data=file.read_bytes();rows.append(('generatore-py/catalogo-nuovo/'+file.name,json.loads(data),sha(data)))
 out=verifica(json.loads(base),json.loads(raw),rows,cl['alimenti'],sha(base));out.update(fotografia_sha256=sha(raw),base_sha256=sha(base));a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:out[k]for k in ['ok','errori','piatti_nuovi','piatti_corretti']}));return 0 if out['ok']else 1
if __name__=='__main__':raise SystemExit(main())
