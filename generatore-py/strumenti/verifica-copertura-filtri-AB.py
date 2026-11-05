#!/usr/bin/env python3
"""Verifica strutturale e monotonia della misura; nessun richiamo al generatore."""
import argparse,gzip,hashlib,json
from pathlib import Path

def verifica(percorso):
 raw=gzip.decompress(percorso.read_bytes());d=json.loads(raw);families=d['famiglie'];cases=d['casi'];index={tuple(c[:3]):c[3]for c in cases}
 assert len(index)==len(cases)==4*64*256
 assert set(index)=={(di,am,tm)for di in range(4)for am in range(64)for tm in range(256)}
 sets={f['id']:set(f['dish_id'])for f in families};components={f['id']:set(f['componenti_colazione'])for f in families}
 for f in families:
  assert len(sets[f['id']])==len(f['dish_id'])
  intervals=f['intervalli'];assert intervals[0]['cena_min_da']==10 and intervals[-1]['cena_min_a']==180
  for a,b in zip(intervals,intervals[1:]):assert a['cena_min_a']+1==b['cena_min_da']
  prev=-1
  for row in intervals:
   n=row['conteggi'];assert n['principali']>=n['principali_cena']>=prev;prev=n['principali_cena']
   assert n['principali']>=n['freddo_veloce'] and n['principali']>=n['trasportabili']
   assert all(row['mancano'][k]==max(0,v-n[k])for k,v in d['obiettivi'].items())
  c=f['componenti_per_tipo'];assert f['colazioni_componibili']==c['latte_yogurt']*c['base']*c['frutta']
 pairs=0
 for (di,am,tm),family in index.items():
  for i in range(6):
   other=index[di,am|1<<i,tm];assert sets[other]<=sets[family]and components[other]<=components[family];pairs+=1
  for i in range(8):
   other=index[di,am,tm|1<<i];assert sets[family]<=sets[other]and components[family]==components[other];pairs+=1
 return {'ok':True,'sha256_dati':hashlib.sha256(raw).hexdigest(),'casi':len(cases),'famiglie':len(families),'relazioni_monotonia_verificate':pairs,'nota':'Verifica del censimento,non fattibilità nutrizionale delle settimane o minimo dei piatti nuovi.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('file',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();r=verifica(a.file);s=json.dumps(r,ensure_ascii=False,indent=2)+'\n';print(s,end='')
 if a.output:a.output.write_text(s)
