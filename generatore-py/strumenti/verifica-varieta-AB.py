"""Misura offline della varietà fra semi;non importa il generatore o il giudice."""
import argparse,hashlib,itertools,json,math
from fractions import Fraction as F
from pathlib import Path

def principali(piano,solo_proteici=True):
 return {d['dish_id']for day in piano.get('giorni',[])for meal in day['pasti']if meal['tipo']in('pranzo','cena')for d in meal['piatti']if d['slot']in('primo','secondo')and(not solo_proteici or'proteina_principale'in d.get('ruoli_coperti',[]))}
def confronta(a,b):
 common=len(a&b);minimum=1-F(common,min(len(a),len(b)))if a and b else F(0)
 return {'principali_A':len(a),'principali_B':len(b),'in_comune':common,'diversi_A':float(1-F(common,len(a)))if a else 0,'diversi_B':float(1-F(common,len(b)))if b else 0,'minimo_direzioni':float(minimum),'passa':minimum>=F(1,2)}
def misura(r):
 rows=[]
 for profile in r['profili']:
  gs=[g for g in r['generazioni']if g['profilo']==profile['id']];byseed={g['seme']:g for g in gs};complete=set(byseed)=={101,202,303}and len(gs)==3
  declared=complete and all(g['valutazione']['esito']=='IMPOSSIBILE DICHIARATO'for g in gs)
  valid=complete and all(g['valutazione']['esito']=='PASSA'and g.get('piano',{}).get('esito')=='piano'for g in gs);pairs=[]
  if valid:
   for sa,sb in itertools.combinations([101,202,303],2):pairs.append({'semi':[sa,sb],**confronta(principali(byseed[sa]['piano']),principali(byseed[sb]['piano'])),'tutti_primi_secondi':confronta(principali(byseed[sa]['piano'],False),principali(byseed[sb]['piano'],False))})
  rows.append({'profilo':profile['id'],'semi_completi':complete,'piani_validi':valid,'impossibile_dimostrato_tutti_semi':declared,'coppie':pairs,'esito':'NON_APPLICABILE_IMPOSSIBILE'if declared else'PASSA'if valid and all(p['passa']for p in pairs)else'FALLISCE'if valid else'NON_VERIFICABILE'})
 times=sorted(g['piano']['tempo_ms']for g in r['generazioni']if g.get('piano'))
 return{'metodo':'Insiemi di dish_id principali proteici;minimo delle due percentuali direzionali. Conta il cambio delle ricette,non solo della posizione.','soglia':.5,'profili':rows,'passano':sum(x['esito']=='PASSA'for x in rows),'falliscono_varieta':sum(x['esito']=='FALLISCE'for x in rows),'non_verificabili':sum(x['esito']=='NON_VERIFICABILE'for x in rows),'impossibili_dimostrati':sum(x['esito']=='NON_APPLICABILE_IMPOSSIBILE'for x in rows),'tempi':{'campioni':len(times),'p95_ms':times[math.ceil(.95*len(times))-1]if times else None,'massimo_ms':max(times)if times else None},'banco_parziale':r['riepilogo'].get('non_eseguiti',0)>0 or r['riepilogo'].get('parziali',0)>0}
def main():
 p=argparse.ArgumentParser();p.add_argument('banco',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();raw=a.banco.read_bytes();out=misura(json.loads(raw));out.update(banco=str(a.banco),banco_sha256=hashlib.sha256(raw).hexdigest());a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:out[k]for k in ['passano','falliscono_varieta','non_verificabili','impossibili_dimostrati','tempi']}));return 0 if not out['falliscono_varieta']and not out['non_verificabili']else 1
if __name__=='__main__':raise SystemExit(main())
