#!/usr/bin/env python3
"""Censimento offline esatto dei filtri finiti; non certifica settimane o minimo ricette."""
import argparse,gzip,hashlib,itertools,json,math,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]if Path(__file__).resolve().parent.name=='strumenti'else Path('/Users/matte/Progetti/nutriai-backend')
sys.path.insert(0,str(ROOT/'generatore-py'))
from quadrio_gen.catalogo import carica
from quadrio_gen import regole as R
R.FOOD_DIETA={} # A-B non vieta alimenti per stile culinario.
DIETS=['onnivoro','pescetariano','vegetariano','vegano']
ALLERGIES=['glutine','lattosio','frutta_guscio','crostacei','uova','soia']
TOOLS=['forno','frullatore','mixer','piastra','microonde','friggitrice','vaporiera','pressione']
GOALS={'principali':28,'principali_cena':28,'freddo_veloce':10,'trasportabili':10,'verdure':14,'amidi':6,'colazioni':8,'spuntini':8}

def mask(rows):return sum(1<<i for i in rows)
def ids(bits):
 while bits:
  low=bits&-bits;yield low.bit_length()-1;bits-=low

def run(snapshot,outdir):
 raw=snapshot.read_bytes();sha=hashlib.sha256(raw).hexdigest();cat=carica(snapshot,sha);outdir.mkdir(parents=True,exist_ok=True)
 recipes=[r for r in cat.ricette if 'it'in(r.riga.get('mercati')or[])and(r.riga['paese']=='italia'or r.riga['paese']in R.GENERICI and r.riga['profilo']=='neutro')]
 # I limiti interni non allentabili restano attivi anche nel censimento.
 recipes=[r for r in recipes if isinstance(r.riga.get('health_score'),(int,float))and r.riga['health_score']>=6 and r.riga.get('occasione')!='occasionale'and isinstance(r.riga.get('attrezzi'),list)and set(r.riga['attrezzi'])<=set(TOOLS)and all(cat.foods[i['food_id']].get('free_sugar_g_100g')is not None for i in r.ingredienti)]
 valid=[]
 for r in recipes:
  ruoli=set(r.riga.get('ruoli_coperti')or[]);unico='proteina_principale'in ruoli and'base_amidacea'in ruoli
  hi=R.PORZIONE_MAX
  for i in r.ingredienti:
   g=cat.classificazione[i['food_id']]['gruppo']
   if g and g!='olio'and i['grams']>0:hi=min(hi,(R.PASTA_RISO['piatto_unico'if unico else'primo_con_secondo']if g=='pasta_riso'else R.TETTI[g])/i['grams'])
  if hi>=R.PORZIONE_MIN:valid.append(r)
 recipes=valid;foods=[fid for fid,f in cat.foods.items()if f.get('componente_colazione')]
 foodmask={fid:1<<i for i,fid in enumerate(foods)}
 dairy=mask(i for i,fid in enumerate(foods)if cat.classificazione[fid]['gruppo']in ('latte','yogurt'))
 base=mask(i for i,fid in enumerate(foods)if cat.classificazione[fid]['gruppo']in ('cereali_colazione','fette_biscottate','biscotti_secchi'))
 fruit=mask(i for i,fid in enumerate(foods)if cat.classificazione[fid]['gruppo']=='frutta_fresca')
 def recmask(test):return mask(i for i,r in enumerate(recipes)if test(r))
 principal=recmask(lambda r:r.riga['meal_slot']in ('primo','secondo')and'proteina_principale'in(r.riga.get('ruoli_coperti')or[])and(r.riga['meal_slot']=='secondo'or'base_amidacea'in(r.riga.get('ruoli_coperti')or[])))
 simple=recmask(lambda r:r.riga.get('tecnica','semplice')=='semplice')
 cold=principal&recmask(lambda r:r.riga.get('freddo')is True and r.riga['prep_min']<=10)
 portable=principal&simple&recmask(lambda r:r.riga.get('trasportabile')is True and r.riga['prep_min']<=40)
 vegetables=recmask(lambda r:r.riga['meal_slot']=='contorno'and r.gruppo_contorno=='verdura')&simple
 starch=recmask(lambda r:r.riga['meal_slot']=='contorno'and r.gruppo_contorno in ('base','pane'))&simple
 breakfast=recmask(lambda r:r.riga['meal_slot']=='colazione'and r.riga['prep_min']<=15 and not any(cat.classificazione[i['food_id']]['gruppo']=='pane'for i in r.ingredienti))&simple
 snacks=recmask(lambda r:r.riga['meal_slot']=='spuntino'and r.riga['prep_min']<=10)&simple
 # Ogni minuto API10..180 è rappresentato. I conteggi cambiano solo a una soglia prep_min.
 boundaries=sorted({10,181}|{math.ceil(r.riga['prep_min'])for r in recipes if 10<r.riga['prep_min']<=180})
 intervals=[(a,b-1)for a,b in zip(boundaries,boundaries[1:])]
 bytime={a:recmask(lambda r:r.riga['prep_min']<=a)for a,b in intervals}
 bytools=[]
 for tm in range(256):
  owned={t for i,t in enumerate(TOOLS)if tm>>i&1};bytools.append(recmask(lambda r:set(r.riga['attrezzi'])<=owned))
 groups={gr:recmask(lambda r:r.gruppo_proteico==gr)&principal for gr in sorted(set(r.gruppo_proteico for r in recipes),key=str)}
 families=[];lookup={};cases=[];worst={k:{'mancano':0}for k in GOALS};total=0
 with_only_filters=0
 for di,diet in enumerate(DIETS):
  for am in range(64):
   selected=[a for i,a in enumerate(ALLERGIES)if am>>i&1]
   p={'dieta':diet,'vincoli':[{'categoria':a,'tipo':'allergia','severita':'assoluto'}for a in selected]}
   excluded=cat.vietati(p);allowed=recmask(lambda r:not any(i['food_id']in excluded for i in r.ingredienti));components=mask(i for i,fid in enumerate(foods)if fid not in excluded and cat.foods[fid].get('free_sugar_g_100g')is not None)
   for tm in range(256):
    bits=allowed&bytools[tm];key=(bits,components)
    if key not in lookup:
     k=len(families);lookup[key]=k
     bcount=(components&dairy).bit_count()*(components&base).bit_count()*(components&fruit).bit_count()
     fixed={'principali':(bits&principal).bit_count(),'freddo_veloce':(bits&cold&simple).bit_count(),'trasportabili':(bits&portable).bit_count(),'verdure':(bits&vegetables).bit_count(),'amidi':(bits&starch).bit_count(),'colazioni':max((bits&breakfast).bit_count(),bcount),'spuntini':(bits&snacks).bit_count()}
     rows=[]
     for lo,hi in intervals:
      counts={**fixed,'principali_cena':(bits&principal&simple&bytime[lo]).bit_count()};missing={key:max(0,goal-counts[key])for key,goal in GOALS.items()}
      rows.append({'cena_min_da':lo,'cena_min_a':hi,'conteggi':counts,'mancano':missing})
     families.append({'id':k,'riferimento':[di,am,tm],'dish_id':[recipes[i].riga['id']for i in ids(bits)],'componenti_colazione':[foods[i]for i in ids(components)],'gruppi_proteici':{str(gr):(bits&bm).bit_count()for gr,bm in groups.items()},'colazioni_componibili':bcount,'componenti_per_tipo':{'latte_yogurt':(components&dairy).bit_count(),'base':(components&base).bit_count(),'frutta':(components&fruit).bit_count()},'intervalli':rows})
    k=lookup[key];cases.append([di,am,tm,k])
    for row in families[k]['intervalli']:
     for goal,n in row['mancano'].items():
      if n>worst[goal]['mancano']:worst[goal]={'mancano':n,'caso':[di,am,tm],'cena_min':[row['cena_min_da'],row['cena_min_a']],'famiglia':k,'disponibili':row['conteggi'][goal]}
    total+=171
 result={'versione':1,'fotografia':str(snapshot.relative_to(ROOT)),'fotografia_sha256':sha,'domini':{'diete':DIETS,'allergie':ALLERGIES,'attrezzi':TOOLS,'cena_API':{'min':10,'max':180,'passo':1},'cena_UI':[20,35,60]},'codifica_caso':'[indice_dieta,maschera_allergie,maschera_attrezzi,id_famiglia]','combinazioni_opzioni':len(cases),'combinazioni_con_minuto_API':total,'famiglie_distinte':len(families),'piatti_censiti':len(recipes),'obiettivi':GOALS,'casi':cases,'famiglie':families,'peggiori_carenze':worst,'certificazione':{'filtri_finiti_censiti':True,'tutte_variabili_parte_0_2':False,'quote_su_due_settimane_verificate':False,'AR_con_piani_reali':False,'minimo_esatto_nuovi_piatti':False,'verifica_catalogo_fittizio':False}}
 payload=json.dumps(result,ensure_ascii=False,separators=(',',':')).encode();(outdir/'copertura-filtri-AB.json.gz').write_bytes(gzip.compress(payload,mtime=0))
 summary={k:v for k,v in result.items()if k not in ('casi','famiglie')};summary['sha256_dati_copertura']=hashlib.sha256(payload).hexdigest();(outdir/'copertura-filtri-AB-riepilogo.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
 defects=json.loads((ROOT/'generatore-py/fase-A/catalogo-difetti.json').read_text());certain={x['dish_id']for vv in defects.values()for x in vv if x.get('tipo')=='certo'}
 md=['# Piatti mancanti — misura preliminare riproducibile','',f'Fotografia offline `{sha}`. Censite esattamente {len(cases):,} combinazioni dieta × sottoinsieme dei6allergeni × sottoinsieme degli8attrezzi. Ogni minuto intero API10–180 è contato per intervalli equivalenti: {total:,} casi con il tempo. Le coppie e le terne di questi quattro domini sono quindi incluse nel prodotto completo.','',f'Risultati compressi in copertura-filtri-AB.json.gz: {len(families)} famiglie con gli stessi candidati. Ogni caso rimanda alla propria famiglia;ogni famiglia conserva tutti i dish_id,i componenti e i conteggi per intervallo. Ricette censite dopo filtri comuni non allentabili: {len(recipes)}.','', 'Le allergie restano assolute. Non si contano piatti sotto6,occasionali,con attrezzi sconosciuti,con zuccheri liberi ignoti o già incompatibili col fattore minimo delle porzioni. Nei conteggi feriali entrano solo tecniche semplici. I minuti sono prep_min interi dichiarati;non sommano ancora un intero pasto.','', '| Obiettivo | Numero richiesto | Disponibili nel caso più stretto | Mancanti | Dieta | Allergie | Attrezzi | Cena min |','| --- | ---: | ---: | ---: | --- | --- | --- | --- |']
 for goal,v in worst.items():
  if 'caso'not in v:md.append(f'| {goal} | {GOALS[goal]} | almeno{GOALS[goal]} | 0 | tutti | tutte | tutti | tutti |');continue
  di,am,tm=v['caso'];aa=', '.join(a for i,a in enumerate(ALLERGIES)if am>>i&1)or'nessuna';tt=', '.join(t for i,t in enumerate(TOOLS)if tm>>i&1)or'nessun opzionale';md.append(f'| {goal} | {GOALS[goal]} | {v["disponibili"]} | {v["mancano"]} | {DIETS[di]} | {aa} | {tt} | {v["cena_min"]} |')
 md+=['','## Limite della misura', '', 'Questa è la base dellaPARTE4,non il suo completamento. Mancano le coppie con tutte le altre variabili della0.2,le categorie e gli alimenti esclusi tramiteAPI,le intolleranze distinte,le quote coperibili due volte,i calendari di cucina e avanzi,e la verifica AR su settimane reali. Il conteggio di candidati per slot non dimostra una settimana fattibile. Nessuna combinazione è dichiarata impossibile per natura da questo censimento.','', 'Il numero minimo esatto dei piatti nuovi non è ancora calcolato. Le carenze per tipo non vanno sommate:una nuova ricetta può coprire più filtri,freddo,trasportabilità e tempo insieme;un nuovo componente può generare molte colazioni. Serve il modello di copertura e poi la prova con catalogo fittizio prima di dichiarareK6vero.','',f'Audit iniziale: {len(certain)}piatti distinti con almeno un difetto certo;nessuno ancora corretto. Le segnalazioni semantiche non sono tutte difetti confermati.','', f'Riproduzione: `.venv/bin/python -B strumenti/misura-copertura-AB.py --fotografia ../{snapshot.relative_to(ROOT)}`. Nessuna connessione al database.','']
 (outdir/'piatti-mancanti.md').write_text('\n'.join(md))
 print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--fotografia',type=Path,required=True);ap.add_argument('--output-dir',type=Path,default=ROOT/'generatore-py/fase-A');a=ap.parse_args();run(a.fotografia.resolve(),a.output_dir.resolve())
