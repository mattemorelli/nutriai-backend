"""Suggerimento deterministico autorizzato: nessuna variabile viene fissata.

Costruisce un punto iniziale per l'intera settimana. Tutti i candidati e
tutti i vincoli rimangono nel singolo modello CP-SAT, che deve accettarlo.
"""
from math import ceil,floor
import random
from .metadati import minuti_pasto
from .modello import proteine_minime
from . import regole as R


def prepara(w):
    rng=random.Random(w.seme ^ 0x51A7)
    prof=w.profilo;target=float(w.kcal);S=R.SCALA_NUTRIENTI
    cache={}
    from collections import Counter
    debug=Counter();w.suggerimento_debug=debug
    for v in w.voci:
        r=v.ricetta
        # Minimo sul peso reale anche se l'olio viene tolto del tutto.
        nonolio=float(r.peso)-sum(i['grams'] for i in r.oli)
        low=max(ceil(R.PORZIONE_MIN*R.FATTORE_SCALA),ceil(float(r.peso)*float(R.PORZIONE_MIN)*R.FATTORE_SCALA/nonolio)) if nonolio>0 else floor(R.PORZIONE_MAX*R.FATTORE_SCALA)+1
        hi=list(v.fattore.proto.domain)[-1]
        qs={k:next(c/S for var,c in v.nutrienti[k] if var.index==v.fattore.index) for k in v.nutrienti}
        os={fid:{k:next(c/S for var,c in v.nutrienti[k] if var.index==o.index) for k in v.nutrienti} for fid,o in v.oli.items()}
        cache[v.scelta.index]=(low,hi,qs,os)

    def pick(vs):
        if not vs:return None
        if target>=R.HINT_TARGET_ALTO_DA:
            weights=[max(1,cache[v.scelta.index][1]*cache[v.scelta.index][2]['kcal'])**R.HINT_POTENZA_PESO_ENERGIA for v in vs]
            return rng.choices(vs,weights=weights,k=1)[0]
        return rng.choice(vs)

    def pool(g,p,pronte):
        return [v for v in w.pasti[g,p] if cache[v.scelta.index][0]<=cache[v.scelta.index][1] and (g in w.cucina or v.ricetta.pronto or v.ricetta.riga['id'] in pronte)]

    def scegli(g,p,pronte):
        vs=pool(g,p,pronte)
        if p not in ('pranzo','cena'):
            v=pick(vs);return [v] if v else []
        uni=[v for v in vs if v.ricetta.riga['meal_slot'] in ('primo','secondo') and {'proteina_principale','base_amidacea'}<=set(v.ricetta.riga['ruoli_coperti'])]
        sec=[v for v in vs if v.ricetta.riga['meal_slot']=='secondo' and 'base_amidacea' not in v.ricetta.riga['ruoli_coperti']]
        gruppi=[x for x in [uni,sec] if x]
        if not gruppi:return []
        main=pick(uni+sec);out=[main]
        remaining=minuti_pasto(p,g,prof)-(0 if main.ricetta.pronto else main.ricetta.riga['prep_min'])
        ruoli=set(main.ricetta.riga['ruoli_coperti'])
        for cat in ('verdura','base','pane'):
            if cat=='base' and main in uni:continue
            candidati=[v for v in vs if v.ricetta.riga['meal_slot']=='contorno' and v.ricetta.gruppo_contorno==cat and (0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])<=remaining]
            if cat=='verdura' and 'verdura' in ruoli and rng.randrange(2):continue
            if candidati:
                chosen=pick(candidati);out.append(chosen);remaining-=0 if chosen.ricetta.pronto else chosen.ricetta.riga['prep_min']
        if not any('verdura' in v.ricetta.riga['ruoli_coperti'] for v in out):return []
        return out

    # Si cercano soltanto suggerimenti, mai si dichiara INFEASIBLE qui.
    for tentativo in range(R.HINT_TENTATIVI_SETTIMANA):
        values={};preparati={};week=[]
        for g in range(1,8):
            disponibili={d for day,ids in preparati.items() if 0<g-day<=R.AVANZO_GIORNI for d in ids}
            trovato=None
            for _ in range(R.HINT_TENTATIVI_GIORNO):
                pasti={p:scegli(g,p,disponibili) for p in ['colazione','pranzo','cena','spuntino_1','spuntino_2']}
                if not all(pasti[p] for p in ['colazione','pranzo','cena']):debug['menu']+=1;continue
                vs=[v for pp in pasti.values() for v in pp]
                if any(sum((0 if v.ricetta.pronto else v.ricetta.riga['prep_min']) for v in pp)>minuti_pasto('spuntino' if p.startswith('spuntino') else p,g,prof) for p,pp in pasti.items()):debug['minuti']+=1;continue
                goal=target*R.HINT_FRAZIONE_TARGET_ALTO if target>=R.HINT_TARGET_ALTO_DA else target
                lo={v.scelta.index:cache[v.scelta.index][0] for v in vs}
                hi={v.scelta.index:cache[v.scelta.index][1] for v in vs}
                # Tetto pasta/riso nel secondo_contorno, applicato anche al suggerimento.
                for p,pp in pasti.items():
                    is_unico=any({'proteina_principale','base_amidacea'}<=set(v.ricetta.riga['ruoli_coperti']) and v.ricetta.riga['meal_slot'] in ('primo','secondo') for v in pp)
                    if not is_unico:
                        for v in pp:
                            for i in v.ricetta.ingredienti:
                                if w.catalogo.classificazione[i['food_id']]['gruppo']=='pasta_riso' and i['grams']>0:hi[v.scelta.index]=min(hi[v.scelta.index],floor(R.PASTA_RISO['primo_con_secondo']*R.FATTORE_SCALA/i['grams']))
                if any(lo[k]>hi[k] for k in lo):debug['fattori']+=1;continue
                emin=sum(cache[v.scelta.index][2]['kcal']*lo[v.scelta.index] for v in vs)
                emax=sum(cache[v.scelta.index][2]['kcal']*hi[v.scelta.index] for v in vs)
                # L'olio potrà aggiungere fino a 37 g: il fattore comune parte vicino al target.
                t=min(1,max(0,(goal-emin-R.HINT_STIMA_KCAL_OLIO)/(emax-emin))) if emax>emin else 0
                q={k:round(lo[k]+t*(hi[k]-lo[k])) for k in lo}
                oils={o.index:0 for v in vs for o in v.oli.values()}
                def nuts():
                    return {k:sum(cache[v.scelta.index][2][k]*q[v.scelta.index]+sum(cache[v.scelta.index][3][fid][k]*oils[o.index] for fid,o in v.oli.items()) for v in vs) for k in ['kcal','proteine_g','sale_g','saturi_g']}
                for adattamento in range(R.HINT_ADATTAMENTI):
                    n=nuts();delta=goal-n['kcal']
                    if abs(delta)<0.25:break
                    if delta>0:
                        # Prima quote di olio compatibili con i massimi di pasto e giorno.
                        ordine=vs[:];rng.shuffle(ordine)
                        for v in ordine:
                            per_pasto=sum(oils[o.index] for z in vs if z.pasto==v.pasto for o in z.oli.values())
                            for fid,o in v.oli.items():
                                original=next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid)
                                cap=min(R.OLIO_PASTO*R.SCALA_OLIO, floor(original*q[v.scelta.index]))
                                room=max(0,min(cap-oils[o.index],R.OLIO_PASTO*R.SCALA_OLIO-per_pasto,R.OLIO_GIORNO*R.SCALA_OLIO-sum(oils.values())))
                                c=cache[v.scelta.index][3][fid]['kcal']
                                add=min(room,max(0,round(delta/c))) if c else 0
                                oils[o.index]+=add;per_pasto+=add;delta-=add*c
                    # Poi porzioni, con lo stesso fattore per tutti i non oli.
                    ordine=vs[:];rng.shuffle(ordine)
                    for v in ordine:
                        k=v.scelta.index;c=cache[k][2]['kcal']
                        if not c:continue
                        step=max(lo[k]-q[k],min(hi[k]-q[k],round(delta/c)))
                        if step<0 and v.oli:
                            minimo_olio=max(ceil(oils[o.index]/next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid)) for fid,o in v.oli.items())
                            step=max(step,minimo_olio-q[k])
                        q[k]+=step;delta-=step*c
                n=nuts()
                pane=sum(float(c)*q[v.scelta.index]/R.FATTORE_SCALA for v in vs for _,c in v.pane)
                if abs(n['kcal']-goal)>target*R.HINT_TOLLERANZA_TARGET:debug['calorie']+=1;continue
                if pane>R.PANE_GIORNO:debug['pane']+=1;continue
                if n['proteine_g']<float(proteine_minime(prof))+float(R.MARGINE_G):debug['proteine']+=1;continue
                # Queste condizioni costruiscono un punto ammissibile settimanale;
                # NON sono aggiunte al modello né usate per escludere candidati.
                if n['sale_g']>R.SALE_MEDIA-2*float(R.MARGINE_G):debug['sale']+=1;continue
                if n['saturi_g']*9>n['kcal']*(float(R.SATURI_MEDIA)-R.HINT_MARGINE_SATURI):debug['saturi']+=1;continue
                debug['giorni_ok']+=1;trovato=(pasti,vs,q,oils,n);break
            if trovato is None:break
            pasti,vs,q,oils,n=trovato
            if g in w.cucina:preparati[g]={v.ricetta.riga['id'] for v in vs}
            week.append(n)
            for v in vs:
                values[v.scelta.index]=1;values[v.fattore.index]=q[v.scelta.index]
                for o in v.oli.values():values[o.index]=oils[o.index]
            for p in ['pranzo','cena']:
                un=any(v.ricetta.riga['meal_slot'] in ('primo','secondo') and {'proteina_principale','base_amidacea'}<=set(v.ricetta.riga['ruoli_coperti']) for v in pasti[p])
                for kind,value in [('unico',int(un)),('completo',0),('secondo_contorno',int(not un))]:
                    name=f'{kind}_{g}_{p}'
                    idx=next(i for i,x in enumerate(w.m.proto.variables) if x.name==name);values[idx]=value
            dev=next(i for i,x in enumerate(w.m.proto.variables) if x.name==f'dev{g}')
            # Ricostruzione INTERA, come l'espressione del modello.
            energia=sum(c*values.get(var.index,0) for v in vs for var,c in v.nutrienti['kcal'])
            values[dev]=abs(energia-round(w.kcal*S))
        if len(week)==7:
            return {i:values.get(i,0) for i in range(len(w.m.proto.variables))}
    return None
