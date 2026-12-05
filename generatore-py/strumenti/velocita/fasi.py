"""Tempo per fase dei tentativi, per caso e gradino: python3 fasi.py <cartella-corse>"""
import json,sys
from pathlib import Path
tot={}
for d in sorted(Path(sys.argv[1]).iterdir()):
    if not d.is_dir():continue
    ev=[json.loads(l) for l in open(d/'traccia.jsonl')]
    t0=next(x['istante'] for x in ev if x['evento']=='generazione_avvio')
    for g in (0,2,6):
        e=[x for x in ev if x['gradino']==g]
        ini=None;f1=hint=fin=0;n=0;ok=0;f1p=hp=fp=[0,0]
        righe=[]
        for x in e:
            ev_=x['evento'];t=x['istante']-t0
            if ev_=='tentativo_inizio':ini=t;k=x['k']
            elif ev_=='fase1_fine':f1t=t;f1+=t-ini;pf=t
            elif ev_=='hint_pronto':hint+=t-pf;ph=t
            elif ev_=='tentativo_fine':
                fin+=t-ph;n+=1;ok+=x['esito']=='piano'
                righe.append(f"k{k}:{pf-ini:.1f}/{ph-pf:.1f}/{t-ph:.1f}{'*' if x['esito']=='piano' else ''}")
        if g==6 or g==0:
            print(f"{d.name} AB_{g} tentativi={n} piani={ok} fase1={f1:.1f}s riparazione={hint:.1f}s fase2={fin:.1f}s | {' '.join(righe)}")
