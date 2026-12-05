"""Completa aritmeticamente un suggerimento, senza fissare variabili del CP.

Si parte dalle scelte proposte dalla proiezione. I coefficienti, le quantità
proporzionali e i budget sono quelli del modello completo. Il punto può essere
rifiutato: soltanto una risposta SAT del modello integrale prova la controprova.
"""
from collections import defaultdict
from fractions import Fraction as F
from math import floor,ceil
from . import regole as R


def completa(w,scelte,attivi):
    attivo=lambda g:g in attivi
    giorni=defaultdict(list);dati={};nomi={v.name:i for i,v in enumerate(w.m.proto.variables)}
    for v in w.voci:
        if scelte.get(v.scelta.index):giorni[v.giorno].append(v)
    if len(giorni)!=R.GIORNI:return None
    unici={};modelli={}
    for g,vv in giorni.items():
        for p in ('pranzo','cena'):
            pp=[v for v in vv if v.pasto==p];main=[v for v in pp if v.ricetta.riga['meal_slot'] in ('primo','secondo')]
            uno=int(len(main)==1);base=int(any({'base_amidacea','proteina_principale'}<=set(v.ricetta.riga.get('ruoli_coperti') or []) for v in main));verd=int(any('verdura' in (v.ricetta.riga.get('ruoli_coperti') or []) for v in pp))
            unici[g,p]=uno*base*verd;modelli[g,p]=(uno,base,verd,len(main))
        for v in vv:
            hi=R.PORZIONE_MAX if attivo('porzioni') else F(R.DIAGNOSI_FATTORE_DOMINIO,R.FATTORE_SCALA)
            for i in v.ricetta.ingredienti:
                gr=w.catalogo.classificazione[i['food_id']]['gruppo'];raw=F(str(i['grams']))
                gruppo_colazione=v.ricetta.riga.get('_ab_gruppo_colazione')
                if not attivo('porzioni') or (gr is None and not gruppo_colazione) or gr=='olio' or not raw:continue
                cap=R.tetto_porzione(gr,w.catalogo.foods[i['food_id']],unici.get((g,v.pasto),False),gruppo_colazione=gruppo_colazione)
                hi=min(hi,F(str(cap))/raw)
            raw=sum((F(str(i['grams'])) for i in v.ricetta.oli),F(0));dati[v.scelta.index]=(500 if attivo('porzioni') else 1,floor(hi*R.FATTORE_SCALA),raw,v.ricetta.peso-raw)
    def punto(vv,t):
        q={v.scelta.index:lo+floor((hi-lo)*t) for v in vv for lo,hi,_,_ in [dati[v.scelta.index]]}
        oo={o.index:0 for v in vv for o in v.oli.values()};caps={};pasti=defaultdict(int);tot=0
        meal_cap=R.OLIO_PASTO*R.SCALA_OLIO if attivo('olio') else 10**12;day_cap=R.OLIO_GIORNO*R.SCALA_OLIO if attivo('olio') else 10**12
        for v in vv:
            k=v.scelta.index;_,_,raw,nonolio=dati[k]
            need=max(0,ceil((v.ricetta.peso*R.PORZIONE_MIN-nonolio*F(q[k],R.FATTORE_SCALA))*R.SCALA_OLIO)) if attivo('porzioni') else 0
            if attivo('olio_minimo'):need=max(need,min(R.OLIO_MINIMO_G*R.SCALA_OLIO,ceil(raw*q[k])))
            for fid,o in v.oli.items():
                r=F(str(next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid)));caps[o.index]=min(floor(r*q[k]),R.TETTI['olio']*R.SCALA_OLIO if attivo('porzioni') else 10**12)
            for fid,o in sorted(v.oli.items(),key=lambda z:w.catalogo.foods[z[0]]['kcal_100g'],reverse=True):
                add=min(need,caps[o.index],meal_cap-pasti[v.pasto],day_cap-tot)
                if add<0:return None
                oo[o.index]+=add;pasti[v.pasto]+=add;tot+=add;need-=add
            if need>0:return None
        oli=[(v,fid,o) for v in vv for fid,o in v.oli.items()]
        for v,fid,o in sorted(oli,key=lambda z:w.catalogo.foods[z[1]]['kcal_100g'],reverse=True):
            add=max(0,min(caps[o.index]-oo[o.index],meal_cap-pasti[v.pasto],day_cap-tot));oo[o.index]+=add;pasti[v.pasto]+=add;tot+=add
        energia=sum(c*(q[v.scelta.index] if x.index==v.fattore.index else oo[x.index]) for v in vv for x,c in v.nutrienti['kcal'])
        return q,oo,energia
    # Tutte le variabili nominate del modello hanno minimo zero; le
    # costanti anonime conservano invece il loro valore esatto.
    valori={i:(0 if v.name else v.domain[0]) for i,v in enumerate(w.m.proto.variables)};totale=0
    for g,vv in giorni.items():
        pt=punto(vv,F(1))
        if pt is None:return None
        massimo=floor((w.kcal*(1+R.TOLLERANZA_GIORNO)-R.MARGINE_KCAL)*R.SCALA_NUTRIENTI)
        if attivo('calorie') and pt[2]>massimo:
            # Ricerca del punto sulla proporzione unica di ciascuna ricetta.
            # Non è un vincolo del modello: è solo un modo di completare l'hint.
            basso,alto=0,1_000_000;best=None
            while basso<=alto:
                mid=(basso+alto)//2;z=punto(vv,F(mid,1_000_000))
                if z is None or z[2]<massimo:basso=mid+1;best=z if z is not None else best
                else:alto=mid-1
            if best is None:return None
            pt=best
        q,oo,en=pt;totale+=en
        if attivo('calorie') and not ceil((w.kcal*(1-R.TOLLERANZA_GIORNO)+R.MARGINE_KCAL)*R.SCALA_NUTRIENTI)<=en<=massimo:return None
        for v in vv:
            valori[v.scelta.index]=1;valori[v.fattore.index]=q[v.scelta.index]
            for o in v.oli.values():valori[o.index]=oo[o.index]
            raw=dati[v.scelta.index][2];nome=f'olio_minimo_{g}_{v.pasto}_{v.ricetta.riga["id"]}'
            if nome in nomi:valori[nomi[nome]]=min(R.OLIO_MINIMO_G*R.SCALA_OLIO*raw.denominator,raw.numerator*q[v.scelta.index])
        for p in ('pranzo','cena'):
            uno,base,verd,n=modelli[g,p];u=unici[g,p]
            for nome,val in [('unico',u),('completo',int(n==2)),('secondo_contorno',int(n==1 and not u)),('una_principale',uno),('base_principale',base),('verdura_reale',verd),('unico_reale',u)]:
                key=f'{nome}_{g}_{p}'
                if key in nomi:valori[nomi[key]]=val
            pp=[v for v in vv if v.pasto==p]
            for v in pp:
                for nome in ('principale','porzione_unico'):
                    key=f'{nome}_{g}_{p}_{v.ricetta.riga["id"]}'
                    if key in nomi:valori[nomi[key]]=u
            for gr in R.QUOTE:valori[nomi[f'quota_{g}_{p}_{gr}']]=int(any(v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []) and w.gruppi_quote[v.ricetta.riga['id']]==gr for v in pp))
    if attivo('calorie') and not ceil((w.kcal*(1-R.TOLLERANZA_MEDIA)+R.MARGINE_KCAL)*R.GIORNI*R.SCALA_NUTRIENTI)<=totale<=floor((w.kcal*(1+R.TOLLERANZA_MEDIA)-R.MARGINE_KCAL)*R.GIORNI*R.SCALA_NUTRIENTI):return None
    for gr,a in w.assunzioni.items():valori[a.index]=int(gr in attivi)
    return valori
