"""Punto iniziale deterministico: nessuna modifica a vincoli, domini o candidati.

Le scelte qui sono soltanto una ricerca euristica; INFEASIBLE può provenire
esclusivamente dall'unico CP-SAT settimanale, mai da questa funzione.
"""
from math import ceil,floor
from fractions import Fraction as F
from collections import Counter
import random
from .metadati import minuti_pasto
from .modello import proteine_minime
from . import regole as R


def prepara(w):
    rng=random.Random(w.seme ^ 0x51A7);prof=w.profilo;target=float(w.kcal);S=R.SCALA_NUTRIENTI
    debug=Counter();w.suggerimento_debug=debug;w.traccia_suggerimento=[];cache={};rcache={}
    principali=[v for v in w.voci if v.pasto in ('pranzo','cena') and v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []) and list(v.fattore.proto.domain)[-1]>=500]
    for gr,(lo,_) in w.quote_limiti.items():
        if lo and not any(w.gruppi_quote[v.ricetta.riga['id']]==gr for v in principali):debug['minimo_senza_candidati_'+gr]+=1;return None
    if w.cucina==set(range(1,8)):
        ids={gr:{v.ricetta.riga['id'] for v in principali if w.gruppi_quote[v.ricetta.riga['id']]==gr} for gr in set(w.gruppi_quote.values())}
        cap=sum(min(len(v),14 if w.quote_limiti.get(gr,(0,None))[1] is None else w.quote_limiti[gr][1]) for gr,v in ids.items())
        if cap<14:debug['capacita_principali_inferiore_14']+=1;return None
    nomi={v.name:i for i,v in enumerate(w.m.proto.variables)}
    for v in w.voci:
        r=v.ricetta;rid=r.riga['id']
        if rid not in rcache:
            raw=sum((F(str(i['grams'])) for i in r.oli),F(0));nonolio=float(r.peso-raw)
            low=max(500,ceil((float(r.peso)/2-5)*1000/nonolio)) if raw>10 and nonolio>0 else 500
            gr={w.catalogo.classificazione[i['food_id']]['gruppo'] for i in r.ingredienti}
            alimenti={i['food_id'] for i in r.ingredienti if i['food_id'] not in R.INGREDIENTE_FOOD_ESCLUSI and w.catalogo.classificazione[i['food_id']]['gruppo'] not in R.INGREDIENTE_GRUPPI_ESCLUSI}
            amido='base_amidacea' in (r.riga.get('ruoli_coperti') or []) or bool(gr.intersection(R.GRUPPI_PANE))
            cena_no=amido and (r.riga['meal_slot']=='contorno' or gr.intersection(R.GRUPPI_PANE)) and (not gr.intersection(R.GRUPPI_PANE+R.GRUPPI_PATATE) or bool(gr.intersection(R.ALTRI_GRUPPI_AMIDACEI)))
            rcache[rid]=(low,gr,alimenti,amido,cena_no,raw,(any(i['food_id'] in w.sgraditi for i in r.ingredienti) or w.gruppi_quote[rid] in w.gruppi_non_graditi))
        qs={k:next(c/S for var,c in v.nutrienti[k] if var.index==v.fattore.index) for k in v.nutrienti}
        os={fid:{k:next(c/S for var,c in v.nutrienti[k] if var.index==o.index) for k in v.nutrienti} for fid,o in v.oli.items()}
        cache[v.scelta.index]=(list(v.fattore.proto.domain)[-1],qs,os)
    def prop(v):return rcache[v.ricetta.riga['id']]
    punteggi={};bonus_cache={}
    for (gg,pp),vv in w.pasti.items():
        if pp not in ('pranzo','cena'):continue
        budget=minuti_pasto(pp,gg,prof);key=(tuple(v.ricetta.riga['id'] for v in vv),budget,pp=='cena')
        if key not in bonus_cache:
            lati=[v for v in vv if v.ricetta.riga['meal_slot']=='contorno' and not (pp=='cena' and prop(v)[4])]
            verdure=[(cache[v.scelta.index][0]*cache[v.scelta.index][1]['kcal'],0 if v.ricetta.pronto else v.ricetta.riga['prep_min']) for v in lati if v.ricetta.gruppo_contorno=='verdura']
            amidacei=[(0,0)]+[(cache[v.scelta.index][0]*cache[v.scelta.index][1]['kcal'],0 if v.ricetta.pronto else v.ricetta.riga['prep_min']) for v in lati if v.ricetta.gruppo_contorno in ('base','pane')]
            verd=[max([0]+[e for e,t in verdure if t<=b]) for b in range(budget+1)]
            entrambi=[max(e+verd[b-t] for e,t in amidacei if t<=b) for b in range(budget+1)]
            bonus_cache[key]=(verd,entrambi)
        verd,entrambi=bonus_cache[key]
        for v in vv:
            if v.ricetta.riga['meal_slot'] not in ('primo','secondo'):continue
            rim=budget-(0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])
            if rim>=0:punteggi[v.scelta.index]=cache[v.scelta.index][0]*cache[v.scelta.index][1]['kcal']+(verd[rim] if prop(v)[3] else entrambi[rim])
    def pick(vs,frequenze,principale=False):
        if not vs:return None
        if principale:
            per_gruppo={}
            for v in vs:per_gruppo.setdefault(w.gruppi_quote[v.ricetta.riga['id']],[]).append(v)
            gruppi=list(per_gruppo);pesi=[]
            for gr in gruppi:
                lo=w.quote_limiti.get(gr,(0,None))[0];cons=float(w.quote_consigliate.get(gr,0))
                peso=1+10*max(0,lo-frequenze[gr])+max(0,cons-frequenze[gr])
                if target>=R.HINT_TARGET_MOLTO_ALTO_DA:peso=6 if gr=='legumi' else 5*max(0,lo-frequenze[gr])+0.0001
                dopo=0
                for gg in range(g+1,8):
                    if gg in w.cucina:break
                    dopo+=1
                if g in w.cucina and dopo>=2 and gr=='legumi':peso*=100
                if all(prop(v)[6] for v in per_gruppo[gr]):peso*=0.002
                pesi.append(peso)
            vs=per_gruppo[rng.choices(gruppi,weights=pesi,k=1)[0]]
        preferiti=[v for v in vs if not prop(v)[6]]
        if preferiti:vs=preferiti  # preferenza del solo suggerimento, candidati CP invariati.
        weights=[]
        for v in vs:
            hi,qs,_=cache[v.scelta.index];gr=w.gruppi_quote[v.ricetta.riga['id']]
            weight=1.
            if target>=R.HINT_TARGET_ALTO_DA:weight*=max(1,punteggi.get(v.scelta.index,hi*qs['kcal']) if principale else hi*qs['kcal'])**(R.HINT_POTENZA_MOLTO_ALTO if target>=R.HINT_TARGET_MOLTO_ALTO_DA else R.HINT_POTENZA_PESO_ENERGIA)
            if principale and gr in w.quote_limiti:
                lo,_=w.quote_limiti[gr];weight*=1+10*max(0,lo-frequenze[gr])+max(0,float(w.quote_consigliate[gr])-frequenze[gr])
            if prop(v)[6]:weight*=0.002
            weights.append(weight)
        return rng.choices(vs,weights=weights,k=1)[0]
    for tentativo in range(R.HINT_TENTATIVI_SETTIMANA):
        values={};preparati={};week=[];giorni_hint=[];completi_usati=0;usi=Counter();snack=Counter();frequenze=Counter();selezionati=[]
        for g in range(1,8):
            disponibili={d for day,ids in preparati.items() if 0<g-day<=R.AVANZO_GIORNI for d in ids};trovato=None
            for prova in range(R.HINT_TENTATIVI_GIORNO):
                dayfood=Counter();local_snack=Counter();local_freq=Counter();local_usi=Counter();pasti={};completi_locali=0
                def pool(p,come_principale=False,quota=False):
                    out=[]
                    for v in w.pasti[g,p]:
                        r=v.ricetta;rid=r.riga['id'];low,gr,foods,amido,cena_no,raw,sgradito=prop(v)
                        if low>cache[v.scelta.index][0] or (p=='cena' and cena_no):continue
                        if g not in w.cucina and not r.pronto and rid not in disponibili:continue
                        if any(dayfood[f]>=R.INGREDIENTE_PORTATE_MAX for f in foods):continue
                        if p.startswith('spuntino') and snack[rid]+local_snack[rid]>=R.RIPETIZIONI_SPUNTINI:continue
                        if come_principale:
                            if (g in w.cucina or r.pronto) and usi[rid]+local_usi[rid]>=R.RIPETIZIONI_PRINCIPALI:continue
                        if quota:
                                grq=w.gruppi_quote[rid]
                                if grq in w.quote_limiti:
                                    lo,hi=w.quote_limiti[grq]
                                    if hi is not None and frequenze[grq]+local_freq[grq]>=hi:continue
                                restanti=14-sum(frequenze.values())-sum(local_freq.values())-sum(1 for z in selezionati if z.pasto in ('pranzo','cena') and z.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (z.ricetta.riga.get('ruoli_coperti') or []) and w.gruppi_quote[z.ricetta.riga['id']] not in w.quote_limiti)
                                bisogni={k:max(0,lo-frequenze[k]-local_freq[k]) for k,(lo,_) in w.quote_limiti.items()}
                                if sum(bisogni.values())>=restanti and not bisogni.get(grq,0):continue
                        out.append(v)
                    return out
                def aggiungi(v,p,unico=False):
                    if v is None:return
                    pasti.setdefault(p,[]).append(v);r=v.ricetta;rid=r.riga['id'];dayfood.update(prop(v)[2])
                    if p.startswith('spuntino'):local_snack[rid]+=1
                    if r.riga['meal_slot'] in ('primo','secondo') or unico:
                        if g in w.cucina or r.pronto:local_usi[rid]+=1
                    if p in ('pranzo','cena') and r.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (r.riga.get('ruoli_coperti') or []):
                        gr=w.gruppi_quote[rid]
                        if gr in w.quote_limiti:local_freq[gr]+=1
                for p in ('colazione','pranzo','cena','spuntino_1','spuntino_2'):
                    if p not in ('pranzo','cena'):aggiungi(pick(pool(p),frequenze),p);continue
                    vs=pool(p,True,True)
                    vv=[v for v in vs if v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []) and (v.ricetta.riga['meal_slot']=='secondo' or prop(v)[3])]
                    prova_completo=target>=2800 and g>=6 and completi_locali==0 and completi_usati+completi_locali<R.COMPLETI_MAX and rng.random()<0.75
                    if prova_completo:
                        secondi=[v for v in vv if v.ricetta.riga['meal_slot']=='secondo' and not prop(v)[3]]
                        if secondi:vv=secondi
                        else:prova_completo=False
                    main=pick(vv,frequenze+local_freq,True)
                    if main is None:continue
                    un='base_amidacea' in (main.ricetta.riga.get('ruoli_coperti') or []);aggiungi(main,p)
                    remaining=minuti_pasto(p,g,prof)-(0 if main.ricetta.pronto else main.ricetta.riga['prep_min'])
                    if prova_completo:
                        primi=[v for v in pool(p,True,False) if v.ricetta.riga['meal_slot']=='primo' and 'proteina_principale' not in (v.ricetta.riga.get('ruoli_coperti') or []) and 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or []) and (0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])<=remaining]
                        primo=pick(primi,frequenze)
                        if primo is not None:aggiungi(primo,p);remaining-=0 if primo.ricetta.pronto else primo.ricetta.riga['prep_min'];completi_locali+=1
                    def lati(categorie):
                        return [v for v in pool(p,un) if v.ricetta.riga['meal_slot']=='contorno' and v.ricetta.gruppo_contorno in categorie and (0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])<=remaining and not (prop(v)[3] and any(prop(z)[3] for z in pasti[p])) and (not un or g in w.cucina or v.ricetta.pronto or usi[v.ricetta.riga['id']]>0)]
                    if not any('verdura' in (z.ricetta.riga.get('ruoli_coperti') or []) for z in pasti[p]) or target>=R.HINT_TARGET_ALTO_DA and g in w.cucina:
                        side=pick(lati(('verdura',)),frequenze)
                        if side is not None:aggiungi(side,p,un);remaining-=0 if side.ricetta.pronto else side.ricetta.riga['prep_min']
                    if not any(prop(z)[3] for z in pasti[p]):
                        side=pick(lati(('base','pane')),frequenze)
                        if side is not None:aggiungi(side,p,un)
                if not all(pasti.get(p) and any('verdura' in (v.ricetta.riga.get('ruoli_coperti') or []) for v in pasti[p]) for p in ('pranzo','cena')) or not pasti.get('colazione'):debug['menu']+=1;continue
                vs=[v for pp in pasti.values() for v in pp]
                if any(sum((0 if v.ricetta.pronto else v.ricetta.riga['prep_min']) for v in pp)>minuti_pasto('spuntino' if p.startswith('spuntino') else p,g,prof) for p,pp in pasti.items()):debug['minuti']+=1;continue
                goal=target
                if target>=R.HINT_TARGET_ALTO_DA:
                    goal=min(target*1.099,max(target*.901,(target*R.HINT_FRAZIONE_TARGET_ALTO*7-sum(n['kcal'] for n in week))/(8-g)))
                if target>=R.HINT_TARGET_MOLTO_ALTO_DA:
                    goal=target*R.HINT_FRAZIONE_TARGET_MOLTO_ALTO
                if prova>=R.HINT_TENTATIVI_TARGET_MORBIDO and target>=R.HINT_TARGET_ALTO_DA:
                    goal=min(target*1.099,max(target*.901,(target*(1-float(R.TOLLERANZA_MEDIA))*R.GIORNI+1-sum(n['kcal'] for n in week))/(8-g)))
                lo={v.scelta.index:prop(v)[0] for v in vs};hi={v.scelta.index:cache[v.scelta.index][0] for v in vs}
                for p,pp in pasti.items():
                    is_unico=p in ('pranzo','cena') and len([v for v in pp if v.ricetta.riga['meal_slot'] in ('primo','secondo')])==1 and any(v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or []) for v in pp)
                    if not is_unico:
                        for v in pp:
                            for i in v.ricetta.ingredienti:
                                if w.catalogo.classificazione[i['food_id']]['gruppo']=='pasta_riso' and i['grams']>0:hi[v.scelta.index]=min(hi[v.scelta.index],floor(100*1000/i['grams']))
                if any(lo[k]>hi[k] for k in lo):debug['fattori']+=1;continue
                emin=sum(cache[v.scelta.index][1]['kcal']*lo[v.scelta.index] for v in vs);emax=sum(cache[v.scelta.index][1]['kcal']*hi[v.scelta.index] for v in vs)
                t=min(1,max(0,(goal-emin-R.HINT_STIMA_KCAL_OLIO)/(emax-emin))) if emax>emin else 0
                q={k:round(lo[k]+t*(hi[k]-lo[k])) for k in lo};oils={o.index:0 for v in vs for o in v.oli.values()}
                def minimi():
                    for v in vs:
                        cap={fid:floor(float(F(str(next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid)))*q[v.scelta.index])+1e-9) for fid in v.oli}
                        for fid,o in v.oli.items():oils[o.index]=min(oils[o.index],cap[fid])
                        minimo=min((R.OLIO_MINIMO_G*R.SCALA_OLIO),ceil(float(prop(v)[5]*q[v.scelta.index])-1e-9));resto=minimo-sum(oils[o.index] for o in v.oli.values())
                        for fid,o in v.oli.items():add=max(0,min(resto,cap[fid]-oils[o.index]));oils[o.index]+=add;resto-=add
                        if resto>0:return False
                    return sum(oils.values())<=(R.OLIO_GIORNO*R.SCALA_OLIO) and all(sum(oils[o.index] for v in pp for o in v.oli.values())<=(R.OLIO_PASTO*R.SCALA_OLIO) for pp in pasti.values())
                def nuts():return{k:sum(cache[v.scelta.index][1][k]*q[v.scelta.index]+sum(cache[v.scelta.index][2][fid][k]*oils[o.index] for fid,o in v.oli.items()) for v in vs) for k in ('kcal','proteine_g','sale_g','saturi_g','fibra_g')}
                if not minimi():debug['olio_minimo']+=1;continue
                for adattamento in range(R.HINT_ADATTAMENTI):
                    n=nuts();delta=goal-n['kcal']
                    if abs(delta)<.25:break
                    ordine=vs[:];rng.shuffle(ordine)
                    if delta>0:
                        for v in ordine:
                            meal=sum(oils[o.index] for z in pasti[v.pasto] for o in z.oli.values())
                            for fid,o in v.oli.items():
                                raw=next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid);cap=floor(raw*q[v.scelta.index]);room=max(0,min(cap-oils[o.index],(R.OLIO_PASTO*R.SCALA_OLIO)-meal,(R.OLIO_GIORNO*R.SCALA_OLIO)-sum(oils.values())));c=cache[v.scelta.index][2][fid]['kcal'];add=min(room,max(0,round(delta/c))) if c else 0
                                oils[o.index]+=add;meal+=add;delta-=add*c
                    for v in ordine:
                        k=v.scelta.index;c=cache[k][1]['kcal']
                        if not c:continue
                        step=max(lo[k]-q[k],min(hi[k]-q[k],round(delta/c)));q[k]+=step;delta-=step*c
                    if not minimi():break
                n=nuts()
                debug['massimo_kcal_g'+str(g)]=max(debug['massimo_kcal_g'+str(g)],round(n['kcal']))
                if not minimi():debug['olio']+=1;continue
                if not target*.901<=n['kcal']<=target*1.099 or abs(n['kcal']-goal)>target*(R.HINT_TOLLERANZA_TARGET_ALTO if target>=R.HINT_TARGET_ALTO_DA else R.HINT_TOLLERANZA_TARGET):debug['calorie']+=1;continue
                if sum(float(c)*q[v.scelta.index]/R.FATTORE_SCALA for v in vs for _,c in v.pane)>150:debug['pane']+=1;continue
                if n['proteine_g']<float(proteine_minime(prof))+float(R.MARGINE_G):debug['proteine']+=1;continue
                # Solo per il punto iniziale: rendere ogni giorno compatibile con
                # la media dà una settimana valida, senza cambiare il modello.
                if n['sale_g']>R.SALE_MEDIA-2*float(R.MARGINE_G):debug['sale']+=1;continue
                if n['saturi_g']*9>n['kcal']*(float(R.SATURI_MEDIA)-R.HINT_MARGINE_SATURI):debug['saturi']+=1;continue
                debug['giorni_ok']+=1;trovato=(pasti,vs,q,oils,n,local_usi,local_snack,local_freq,completi_locali);break
            if trovato is None:debug['giorno_senza_menu_'+str(g)]+=1;break
            pasti,vs,q,oils,n,lu,ls,lf,lc=trovato;completi_usati+=lc;usi.update(lu);snack.update(ls);frequenze.update(lf);selezionati+=vs
            if g in w.cucina:preparati[g]={v.ricetta.riga['id'] for v in vs}
            giorni_hint.append({'g':g,'vs':vs,'pasti':pasti,'q':q,'oli':oils,'hi':hi})
            week.append(n);w.traccia_suggerimento.append({'tentativo':tentativo,'giorno':g,'kcal':n['kcal'],'piatti':[v.ricetta.riga['name'] for v in vs]})
            for v in vs:
                values[v.scelta.index]=1;values[v.fattore.index]=q[v.scelta.index]
                for o in v.oli.values():values[o.index]=oils[o.index]
                rid=v.ricetta.riga['id'];nome=f'olio_minimo_{g}_{v.pasto}_{rid}'
                if nome in nomi:
                    raw=prop(v)[5];values[nomi[nome]]=min((R.OLIO_MINIMO_G*R.SCALA_OLIO)*raw.denominator,raw.numerator*q[v.scelta.index])
            for p in ('pranzo','cena'):
                nc=sum(v.ricetta.riga['meal_slot'] in ('primo','secondo') for v in pasti[p]);un=nc==1 and any(v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or []) for v in pasti[p])
                for kind,value in [('unico',int(un)),('completo',int(nc==2)),('secondo_contorno',int(nc==1 and not un))]:values[nomi[f'{kind}_{g}_{p}']]=value
                for v in pasti[p]:
                    if v.ricetta.riga['meal_slot']=='contorno':values[nomi[f'principale_{g}_{p}_{v.ricetta.riga["id"]}']]=int(un)
                for gr in R.QUOTE:values[nomi[f'quota_{g}_{p}_{gr}']]=int(any(v.ricetta.riga['meal_slot'] in ('primo','secondo') and w.gruppi_quote[v.ricetta.riga['id']]==gr for v in pasti[p]))
            ns={k:sum(c*values.get(var.index,0) for v in vs for var,c in v.nutrienti[k]) for k in ('kcal','proteine_g','fibra_g')}
            values[nomi[f'dev{g}']]=abs(ns['kcal']-round(w.kcal*S));values[nomi[f'proteina_obiettivo_{g}']]=abs(ns['proteine_g']-round(w.protein_target*S));ft=max(R.FIBRA_MIN_G*S*R.FIBRA_G_KCAL.denominator,ns['kcal']*R.FIBRA_G_KCAL.numerator)
            values[nomi[f'fibra_target_{g}']]=ft;values[nomi[f'fibra_obiettivo_{g}']]=abs(ns['fibra_g']*R.FIBRA_G_KCAL.denominator-ft)
        if len(week)==7:
            # Ribilanciamento aritmetico del punto dell'INTERA settimana:
            # si sfrutta il margine delle porzioni nei giorni più ricchi per
            # compensare quelli con meno energia. Nessun vincolo è modificato.
            def totali(dd):
                return {k:sum(cache[v.scelta.index][1][k]*dd['q'][v.scelta.index]+sum(cache[v.scelta.index][2][fid][k]*dd['oli'][o.index] for fid,o in v.oli.items()) for v in dd['vs']) for k in ('kcal','proteine_g','sale_g','saturi_g','fibra_g')}
            necessari=max(0,target*(1-float(R.TOLLERANZA_MEDIA))*7+1-sum(x['kcal'] for x in week))
            for dd in giorni_hint:
                if necessari<=0:break
                for v in sorted(dd['vs'],key=lambda v:(dd['hi'][v.scelta.index]-dd['q'][v.scelta.index])*cache[v.scelta.index][1]['kcal'],reverse=True):
                    if necessari<=0:break
                    k=v.scelta.index;coeff=cache[k][1]['kcal'];old=dd['q'][k]
                    if coeff<=0:continue
                    old_n=totali(dd);o_backup=dd['oli'].copy()
                    step=min(dd['hi'][k]-old,max(0,ceil(necessari/coeff)),max(0,int((target*1.099-old_n['kcal'])/coeff)))
                    if step<=0:continue
                    dd['q'][k]+=step
                    minimo=min((R.OLIO_MINIMO_G*R.SCALA_OLIO),ceil(float(prop(v)[5]*dd['q'][k])-1e-9));resto=minimo-sum(dd['oli'][o.index] for o in v.oli.values())
                    for fid,o in v.oli.items():
                        raw=next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid);add=max(0,min(resto,floor(raw*dd['q'][k])-dd['oli'][o.index]));dd['oli'][o.index]+=add;resto-=add
                    nn=totali(dd);pane=sum(float(c)*dd['q'][z.scelta.index]/R.FATTORE_SCALA for z in dd['vs'] for _,c in z.pane)
                    if resto>0 or sum(dd['oli'].values())>(R.OLIO_GIORNO*R.SCALA_OLIO) or any(sum(dd['oli'][o.index] for z in pp for o in z.oli.values())>(R.OLIO_PASTO*R.SCALA_OLIO) for pp in dd['pasti'].values()) or pane>150 or nn['kcal']>target*1.099 or nn['sale_g']>R.SALE_MEDIA-2*float(R.MARGINE_G) or nn['saturi_g']*9>nn['kcal']*(float(R.SATURI_MEDIA)-R.HINT_MARGINE_SATURI):
                        dd['q'][k]=old;dd['oli']=o_backup;continue
                    necessari=max(0,necessari-(nn['kcal']-old_n['kcal']))
            # Il punto finale e tutti gli ausiliari vengono ricostruiti dopo
            # il ribilanciamento, sempre senza toccare il proto del modello.
            week=[]
            for dd in giorni_hint:
                g=dd['g'];week.append(totali(dd))
                for v in dd['vs']:
                    values[v.fattore.index]=dd['q'][v.scelta.index]
                    for o in v.oli.values():values[o.index]=dd['oli'][o.index]
                    nome=f'olio_minimo_{g}_{v.pasto}_{v.ricetta.riga["id"]}'
                    if nome in nomi:
                        raw=prop(v)[5];values[nomi[nome]]=min((R.OLIO_MINIMO_G*R.SCALA_OLIO)*raw.denominator,raw.numerator*dd['q'][v.scelta.index])
                ns={k:sum(c*values.get(var.index,0) for v in dd['vs'] for var,c in v.nutrienti[k]) for k in ('kcal','proteine_g','fibra_g')}
                values[nomi[f'dev{g}']]=abs(ns['kcal']-round(w.kcal*S));values[nomi[f'proteina_obiettivo_{g}']]=abs(ns['proteine_g']-round(w.protein_target*S));ft=max(R.FIBRA_MIN_G*S*R.FIBRA_G_KCAL.denominator,ns['kcal']*R.FIBRA_G_KCAL.numerator)
                values[nomi[f'fibra_target_{g}']]=ft;values[nomi[f'fibra_obiettivo_{g}']]=abs(ns['fibra_g']*R.FIBRA_G_KCAL.denominator-ft)
        if len(week)==7 and all(frequenze[gr]>=lo for gr,(lo,_) in w.quote_limiti.items()):
            from .ripara_suggerimento import completa
            values,week=completa(w,giorni_hint,cache,rcache)
            w.suggerimento_ammissibile=float(w.kcal)*(1-float(R.TOLLERANZA_MEDIA))+float(R.MARGINE_KCAL)<=sum(n['kcal'] for n in week)/7<=float(w.kcal)*(1+float(R.TOLLERANZA_MEDIA))-float(R.MARGINE_KCAL)
            return values
    return None
