"""Perché «sposta» rifiuta: stato del ricontrollo per ogni scambio pranzo/cena, su un piano «tutti» del banco.
Come /sposta: prima a grammi fermi, poi con le porzioni dei due giorni.
Uso: scambi.py P08 <secondi massimi per il ricontrollo o 0 per quelli veri>"""
import sys, json, copy, collections, hashlib, pathlib
R=pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0,str(R/'generatore-py'))
from quadrio_gen import sostituzioni_ab as S
pid=sys.argv[1]; limite=float(sys.argv[2])
r=json.load(open(R/'banco/risultati/notte-f8-tutti/risultati.json'))
g=next(x for x in r['generazioni'] if x['profilo']==pid); piano=g['piano']
prof=next(p for p in json.load(open(R/'banco/profili.json')) if p['id']==pid)
foto=str(R/r['catalogo']['file']); sha=hashlib.sha256(open(foto,'rb').read()).hexdigest()
if limite:
    vero=S.cp_model.CpSolver.solve
    def solve(self,m,*a):
        self.parameters.max_time_in_seconds=limite; self.parameters.num_search_workers=8; return vero(self,m,*a)
    S.cp_model.CpSolver.solve=solve
porzioni=None
def prova(p,giorni=None):
    global porzioni
    q={'piano':p,'profilo':prof,'kcal':prof['kcal'],'protein_g_min':g.get('protein_g_min',piano.get('protein_g_min',MIN)),'fotografia':foto,'fotografia_sha256':sha}
    if giorni:q['giorni_modificabili']=giorni
    try:
        o=S.prepara_da_piano(q); porzioni=o.get('porzioni_cambiate'); return o['esito']if o['esito']=='piano_preparato' else o.get('stato_ricerca',o.get('messaggio'))
    except Exception as e: return type(e).__name__+': '+str(e)[:90]
MIN=prof.get('protein_g_min') or round(prof.get('peso_kg',prof.get('peso',70))*0.9)
print(pid,'controllo senza scambio:',prova(copy.deepcopy(piano)),'min prot',MIN,flush=True)
esiti=collections.Counter(); scambi=[]
L=[(d['giorno'],m['id'],i,x) for d in piano['giorni'] for m in d['pasti'] if m['id'] in('pranzo','cena') for i,x in enumerate(m['piatti'])]
def legato(x): return x.get('avanzo') or sum(y[3]['dish_id']==x['dish_id'] and bool(y[3].get('avanzo')) for y in L)
coppie=[(a,b) for a in L for b in L if a[0]<b[0] and a[1]==b[1] and a[3].get('slot')==b[3].get('slot') and a[3]['dish_id']!=b[3]['dish_id'] and not legato(a[3]) and not legato(b[3])]
n=int(sys.argv[3]) if len(sys.argv)>3 else len(coppie)
if n<len(coppie): coppie=[coppie[i*len(coppie)//n] for i in range(n)]
for a,b in coppie:
        if True:
            p=copy.deepcopy(piano)
            def pasto(c): return next(m for m in p['giorni'][c[0]-1]['pasti'] if m['id']==c[1])
            pasto(a)['piatti'][a[2]]=copy.deepcopy(b[3]); pasto(b)['piatti'][b[2]]=copy.deepcopy(a[3])
            s=prova(p); cambi=None
            if s!='piano_preparato':
                s2=prova(p,[a[0],b[0]])
                if s2=='piano_preparato': s='con_porzioni'; cambi=porzioni
            esiti[s]+=1; scambi.append({'a':[a[0],a[1],a[3]['nome']],'b':[b[0],b[1],b[3]['nome']],'stato':s,'porzioni':cambi,'piano':p})
print(pid,len(scambi),'scambi',dict(esiti))
V=[(sum(c['variazione_grammi'] for c in s['porzioni']),len(s['porzioni'])) for s in scambi if s['stato']=='con_porzioni']
if V: print(pid,'grammi cambiati: mediana',round(sorted(v[0] for v in V)[len(V)//2]),'massimo',round(max(v[0] for v in V)),'piatti toccati in media',round(sum(v[1] for v in V)/len(V),1))
json.dump({'profilo':prof,'catalogo':foto,'scambi':scambi},open(pathlib.Path(__file__).parent/f'scambi-dopo-{pid}.json','w'))
