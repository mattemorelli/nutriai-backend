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


def prepara(w,rapido=False):
    rng=random.Random(w.seme ^ 0x51A7);prof=w.profilo;target=float(w.kcal);S=R.SCALA_NUTRIENTI
    attivi=getattr(w,'gruppi_hint',None)
    attivo=lambda g:attivi is None or g in attivi
    vw=R.VARIETA_SETTIMANALE if attivo('varieta_settimanale') else 14
    vd=R.VARIETA_GIORNALIERA if attivo('varieta_giornaliera') else 14
    rp=R.RIPETIZIONI_PRINCIPALI if attivo('ripetizioni') else 14
    rs=R.RIPETIZIONI_SPUNTINI if attivo('ripetizioni') else 14
    fi=R.INGREDIENTE_PORTATE_MAX if attivo('ingrediente_giornaliero') else 1000
    op=R.OLIO_PASTO if attivo('olio') else R.TETTI['olio']*len(w.voci)
    og=R.OLIO_GIORNO if attivo('olio') else op*5
    cm=R.COMPLETI_MAX if attivo('modelli') else 14
    def limite_minuti(p,g,prof):return minuti_pasto(p,g,prof) if attivo('tempo') else sum(sorted((v.ricetta.riga['prep_min'] for v in w.pasti[g,p if p!='spuntino' else 'spuntino_1']),reverse=True)[:5])
    w.richiedi_suggerimento_globale=False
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
            rcache[rid]=(low,gr,alimenti,amido,cena_no,raw,(any(i['food_id'] in w.sgraditi for i in r.ingredienti) or w.gruppi_quote[rid] in w.gruppi_non_graditi or rid in getattr(w,'principali_recenti_hint',set())))
        qs={k:next(c/S for var,c in v.nutrienti[k] if var.index==v.fattore.index) for k in v.nutrienti}
        os={fid:{k:next(c/S for var,c in v.nutrienti[k] if var.index==o.index) for k in v.nutrienti} for fid,o in v.oli.items()}
        cache[v.scelta.index]=(getattr(w,'hint_hi',{}).get(v.scelta.index,list(v.fattore.proto.domain)[-1]),qs,os)
    def prop(v):return rcache[v.ricetta.riga['id']]
    punteggi={};bonus_cache={}
    for (gg,pp),vv in w.pasti.items():
        if pp not in ('pranzo','cena'):continue
        budget=limite_minuti(pp,gg,prof);key=(tuple(v.ricetta.riga['id'] for v in vv),budget,pp=='cena')
        if key not in bonus_cache:
            lati=[v for v in vv if v.ricetta.riga['meal_slot']=='contorno' and not (attivo('amido_unico') and pp=='cena' and prop(v)[4])]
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
    # Pianificazione morbida dei gruppi dell'intera settimana: scegliere i
    # minimi giorno per giorno consumava i piatti più densi troppo presto.
    # Nessuna ricetta è eliminata; il piano è soltanto un suggerimento al CP.
    punteggi_gruppi={}
    for v in principali:
        rid=v.ricetta.riga['id'];gr=w.gruppi_quote[rid]
        e=cache[v.scelta.index][0]*cache[v.scelta.index][1]['kcal']
        score=e-2*(0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])-(200 if attivo('modelli') else 600)*int(prop(v)[3])
        if prop(v)[6]:score-=10000
        score+=max(0,getattr(w,'storico_pesi_hint',{}).get(rid,0))
        punteggi_gruppi.setdefault(gr,{})[rid]=score
    dp={0:(0,{})}
    for gr,rr in punteggi_gruppi.items():
        vv=sorted(rr.values(),reverse=True);lo,hi=w.quote_limiti.get(gr,(0,None));hi=min(len(vv),14 if hi is None else hi);pref=[0]
        for e in vv:pref.append(pref[-1]+e)
        nd={}
        for n,(e,conti) in dp.items():
            for k in range(lo,hi+1):
                if n+k<=14 and (n+k not in nd or e+pref[k]>nd[n+k][0]):nd[n+k]=(e+pref[k],{**conti,gr:k})
        dp=nd
    pianificate=dp.get(14,(0,{}))[1]
    pianificate_preparazioni={}
    if attivi is None and w.cucina!=set(range(1,8)):
        # Pianifica le quote sulle preparazioni che serviranno anche come
        # avanzi: un venerdì copre tre pasti dello stesso gruppo, non uno.
        gg=list(punteggi_gruppi);scores={gr:sorted(rr.values(),reverse=True) for gr,rr in punteggi_gruppi.items()}
        pos=[]
        for day in sorted(w.cucina):
            mult=1
            while day+mult<=7 and day+mult not in w.cucina and mult<=R.AVANZO_GIORNI:mult+=1
            for pm in ('pranzo','cena'):pos.append((day,pm,mult))
        zero=(0,)*len(gg);stati={(zero,zero):(0,[])}
        for day,pm,mult in pos:
            nd={}
            for (freq,prep),(score,scelte) in stati.items():
                for j,gr in enumerate(gg):
                    lo,hi=w.quote_limiti.get(gr,(0,None))
                    if hi is not None and freq[j]+mult>hi or prep[j]>=len(scores[gr]):continue
                    ff=list(freq);pp=list(prep);ff[j]+=mult;pp[j]+=1;key=(tuple(ff),tuple(pp));val=score+scores[gr][prep[j]]*mult
                    if key not in nd or val>nd[key][0]:nd[key]=(val,scelte+[gr])
            stati=nd
        validi=[v for (freq,prep),v in stati.items() if all(freq[j]>=w.quote_limiti.get(gr,(0,None))[0] for j,gr in enumerate(gg))]
        if validi:
            _,scelte=max(validi,key=lambda x:x[0]);pianificate_preparazioni={(day,pm):gr for (day,pm,_),gr in zip(pos,scelte)}
    def pick(vs,frequenze,principale=False,bonus=None):
        if not vs:return None
        if principale:
            per_gruppo={}
            for v in vs:per_gruppo.setdefault(w.gruppi_quote[v.ricetta.riga['id']],[]).append(v)
            gruppi=list(per_gruppo);pesi=[]
            for gr in gruppi:
                lo=w.quote_limiti.get(gr,(0,None))[0];cons=float(w.quote_consigliate.get(gr,0))
                peso=1+10*max(0,lo-frequenze[gr])+max(0,cons-frequenze[gr])
                if target>=R.HINT_TARGET_ALTO_DA and pianificate:
                    peso*=1+10000*max(0,pianificate.get(gr,0)-frequenze[gr])
                dopo=0
                for gg in range(g+1,8):
                    if gg in w.cucina:break
                    dopo+=1
                if g in w.cucina and dopo>=2 and gr=='legumi':peso*=100
                if (g,vs[0].pasto) in pianificate_preparazioni and pianificate_preparazioni[g,vs[0].pasto]==gr:peso*=1000000
                if all(prop(v)[6] for v in per_gruppo[gr]):peso*=0.002
                pesi.append(peso)
            vs=per_gruppo[rng.choices(gruppi,weights=pesi,k=1)[0]]
        preferiti=[v for v in vs if not prop(v)[6]]
        if preferiti:vs=preferiti  # preferenza del solo suggerimento, candidati CP invariati.
        dinamici={}
        if principale and target>=R.HINT_TARGET_ALTO_DA:
            gg,pp=vs[0].giorno,vs[0].pasto;budget=limite_minuti(pp,gg,prof)
            verd=[0.]*(budget+1);verd_u=[0.]*(budget+1);basi=[(0.,0)]
            for z in w.pasti[gg,pp]:
                rr=z.ricetta;rid=rr.riga['id'];tt=0 if rr.pronto else rr.riga['prep_min']
                if rr.riga['meal_slot']!='contorno' or tt>budget or (attivo('amido_unico') and pp=='cena' and prop(z)[4]):continue
                if rid not in R.PANE_SEMPLICE_ESCLUSO and (day_dish[rid]>=vd or (gg in w.cucina or rr.pronto) and varieta[rid]+local_var[rid]>=vw):continue
                if gg not in w.cucina and not rr.pronto and rid not in disponibili:continue
                if any(dayfood[f]>=fi for f in prop(z)[2]):continue
                ee=cache[z.scelta.index][0]*cache[z.scelta.index][1]['kcal']
                if rr.gruppo_contorno=='verdura':
                    verd[tt]=max(verd[tt],ee)
                    if ((gg in w.cucina or rr.pronto) and usi[rid]+local_usi[rid]<rp) or (gg not in w.cucina and not rr.pronto and usi[rid]>0):verd_u[tt]=max(verd_u[tt],ee)
                elif rr.gruppo_contorno in ('base','pane'):basi.append((ee,tt))
            for b in range(1,budget+1):verd[b]=max(verd[b],verd[b-1]);verd_u[b]=max(verd_u[b],verd_u[b-1])
            entrambi=[max(e+verd[b-tt] for e,tt in basi if tt<=b) for b in range(budget+1)]
            for v in vs:
                rim=budget-(0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])
                if rim>=0:dinamici[v.scelta.index]=cache[v.scelta.index][0]*cache[v.scelta.index][1]['kcal']+(verd_u[rim] if prop(v)[3] else entrambi[rim])
        weights=[]
        for v in vs:
            hi,qs,_=cache[v.scelta.index];gr=w.gruppi_quote[v.ricetta.riga['id']]
            weight=1.
            if target>=R.HINT_TARGET_ALTO_DA:weight*=max(1,dinamici.get(v.scelta.index,punteggi.get(v.scelta.index,hi*qs['kcal'])) if principale else (bonus.get(v.scelta.index,hi*qs['kcal']) if bonus is not None else hi*qs['kcal']))**(R.HINT_POTENZA_MOLTO_ALTO if target>=R.HINT_TARGET_MOLTO_ALTO_DA else R.HINT_POTENZA_PESO_ENERGIA)
            if principale and gr in w.quote_limiti:
                lo,_=w.quote_limiti[gr];weight*=1+10*max(0,lo-frequenze[gr])+max(0,float(w.quote_consigliate[gr])-frequenze[gr])
            if prop(v)[6]:weight*=0.002
            weights.append(weight)
        return rng.choices(vs,weights=weights,k=1)[0]
    for tentativo in range(R.HINT_TENTATIVI_SETTIMANA if attivi is None else 1):
        values={};preparati={};week=[];giorni_hint=[];completi_usati=0;usi=Counter();snack=Counter();frequenze=Counter();selezionati=[];varieta=Counter()
        for g in range(1,8):
            disponibili={d for day,ids in preparati.items() if 0<g-day<=R.AVANZO_GIORNI for d in ids};trovato=None;migliore_basso=None
            for prova in range(R.HINT_TENTATIVI_GIORNO if attivi is None else 20):
                if prova>=(R.HINT_TENTATIVI_TARGET_MORBIDO if attivi is None else 10) and migliore_basso is not None:
                    if rapido and attivi is None and w.cucina==set(range(1,8)):
                        w.richiedi_suggerimento_globale=True
                        return None
                    trovato=migliore_basso;debug['giorni_da_ribilanciare']+=1;break
                dayfood=Counter();local_snack=Counter();local_freq=Counter();local_usi=Counter();local_var=Counter();day_dish=Counter();pasti={};completi_locali=0
                def pool(p,come_principale=False,quota=False):
                    out=[]
                    for v in w.pasti[g,p]:
                        r=v.ricetta;rid=r.riga['id'];low,gr,foods,amido,cena_no,raw,sgradito=prop(v)
                        if any(z.scelta.index==v.scelta.index for z in pasti.get(p,[])):continue
                        if low>cache[v.scelta.index][0] or (attivo('amido_unico') and p=='cena' and cena_no):continue
                        if rid not in R.PANE_SEMPLICE_ESCLUSO:
                            if day_dish[rid]>=vd:continue
                            if (g in w.cucina or r.pronto) and varieta[rid]+local_var[rid]>=vw:continue
                        if g not in w.cucina and not r.pronto and rid not in disponibili:continue
                        if any(dayfood[f]>=fi for f in foods):continue
                        if p.startswith('spuntino') and snack[rid]+local_snack[rid]>=rs:continue
                        if come_principale:
                            if (g in w.cucina or r.pronto) and usi[rid]+local_usi[rid]>=rp:continue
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
                    day_dish[rid]+=1
                    if g in w.cucina or r.pronto:local_var[rid]+=1
                    if p.startswith('spuntino'):local_snack[rid]+=1
                    if r.riga['meal_slot'] in ('primo','secondo') or unico:
                        if g in w.cucina or r.pronto:local_usi[rid]+=1
                    if p in ('pranzo','cena') and r.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (r.riga.get('ruoli_coperti') or []):
                        gr=w.gruppi_quote[rid]
                        if gr in w.quote_limiti:local_freq[gr]+=1
                principali_ordine=sorted(('pranzo','cena'),key=lambda p:(not (p=='pranzo' and prof.get('pranzo_fuori')),limite_minuti(p,g,prof)))
                for p in ('colazione','spuntino_1','spuntino_2',*principali_ordine):
                    if p not in ('pranzo','cena'):
                        aggiungi(pick(pool(p),frequenze),p)
                        if p.startswith('spuntino') and not attivo('spuntini'):aggiungi(pick(pool(p),frequenze),p)
                        continue
                    vs=pool(p,True,True)
                    vv=[v for v in vs if v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []) and (v.ricetta.riga['meal_slot']=='secondo' or prop(v)[3])]
                    prova_completo=target>=2800 and (g>=6 or not attivo('modelli')) and limite_minuti(p,g,prof)>=40 and completi_locali==0 and completi_usati+completi_locali<cm and rng.random()<0.75
                    if prova_completo:
                        secondi=[v for v in vv if v.ricetta.riga['meal_slot']=='secondo' and not prop(v)[3]]
                        if secondi:vv=secondi
                        else:prova_completo=False
                    main=pick(vv,frequenze+local_freq,True)
                    if main is None:continue
                    un='base_amidacea' in (main.ricetta.riga.get('ruoli_coperti') or []);aggiungi(main,p)
                    remaining=limite_minuti(p,g,prof)-(0 if main.ricetta.pronto else main.ricetta.riga['prep_min'])
                    if prova_completo:
                        primi=[v for v in pool(p,True,False) if v.ricetta.riga['meal_slot']=='primo' and 'proteina_principale' not in (v.ricetta.riga.get('ruoli_coperti') or []) and 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or []) and (0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])<=remaining]
                        primo=pick(primi,frequenze)
                        if primo is not None:aggiungi(primo,p);remaining-=0 if primo.ricetta.pronto else primo.ricetta.riga['prep_min'];completi_locali+=1
                    def lati(categorie):
                        return [v for v in pool(p,un) if v.ricetta.riga['meal_slot']=='contorno' and v.ricetta.gruppo_contorno in categorie and (0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])<=remaining and not (attivo('amido_unico') and prop(v)[3] and any(prop(z)[3] for z in pasti[p])) and (not un or g in w.cucina or v.ricetta.pronto or usi[v.ricetta.riga['id']]>0)]
                    if not any('verdura' in (z.ricetta.riga.get('ruoli_coperti') or []) for z in pasti[p]) or target>=R.HINT_TARGET_ALTO_DA and g in w.cucina:
                        verdure=lati(('verdura',));bonus=None;ometti=False
                        if not any(prop(z)[3] for z in pasti[p]) or not attivo('amido_unico'):
                            categorie=('pane',) if attivo('modelli') and any(prop(z)[3] for z in pasti[p]) else ('base','pane')
                            basi=lati(categorie);bonus={}
                            def energia(vv):
                                hh=cache[vv.scelta.index][0]
                                if not un:
                                    for ii in vv.ricetta.ingredienti:
                                        if attivo('porzioni') and w.catalogo.classificazione[ii['food_id']]['gruppo']=='pasta_riso' and ii['grams']>0:hh=min(hh,floor(100000/ii['grams']))
                                return hh*cache[vv.scelta.index][1]['kcal']
                            for vv in verdure:
                                rim=remaining-(0 if vv.ricetta.pronto else vv.ricetta.riga['prep_min'])
                                compatibili=[zz for zz in basi if (0 if zz.ricetta.pronto else zz.ricetta.riga['prep_min'])<=rim and not any(dayfood[f]+int(f in prop(vv)[2])+int(f in prop(zz)[2])>fi for f in prop(vv)[2]|prop(zz)[2])]
                                bonus[vv.scelta.index]=energia(vv)+max([0]+[energia(zz) for zz in compatibili])
                            ometti=any('verdura' in (z.ricetta.riga.get('ruoli_coperti') or []) for z in pasti[p]) and max([0]+[energia(zz) for zz in basi])>max([0]+list(bonus.values()))
                        side=None if ometti else pick(verdure,frequenze,bonus=bonus)
                        if side is not None:aggiungi(side,p,un);remaining-=0 if side.ricetta.pronto else side.ricetta.riga['prep_min']
                    if not any(prop(z)[3] for z in pasti[p]) or not attivo('amido_unico'):
                        categorie=('pane',) if attivo('modelli') and any(prop(z)[3] for z in pasti[p]) else ('base','pane')
                        side=pick(lati(categorie),frequenze)
                        if side is not None:aggiungi(side,p,un)
                if not all(pasti.get(p) and any('verdura' in (v.ricetta.riga.get('ruoli_coperti') or []) for v in pasti[p]) for p in ('pranzo','cena')) or not pasti.get('colazione'):debug['menu']+=1;continue
                vs=[v for pp in pasti.values() for v in pp]
                if any(sum((0 if v.ricetta.pronto else v.ricetta.riga['prep_min']) for v in pp)>limite_minuti('spuntino' if p.startswith('spuntino') else p,g,prof) for p,pp in pasti.items()):debug['minuti']+=1;continue
                # Il punto iniziale mira sempre al 100%, il riequilibrio
                # della settimana corregge gli scostamenti fra i giorni.
                goal=target
                lo={v.scelta.index:prop(v)[0] for v in vs};hi={v.scelta.index:cache[v.scelta.index][0] for v in vs}
                for p,pp in pasti.items():
                    is_unico=p in ('pranzo','cena') and len([v for v in pp if v.ricetta.riga['meal_slot'] in ('primo','secondo')])==1 and any(v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or []) for v in pp)
                    if not is_unico:
                        for v in pp:
                            for i in v.ricetta.ingredienti:
                                if attivo('porzioni') and w.catalogo.classificazione[i['food_id']]['gruppo']=='pasta_riso' and i['grams']>0:hi[v.scelta.index]=min(hi[v.scelta.index],floor(100*1000/i['grams']))
                if any(lo[k]>hi[k] for k in lo):debug['fattori']+=1;continue
                emin=sum(cache[v.scelta.index][1]['kcal']*lo[v.scelta.index] for v in vs);emax=sum(cache[v.scelta.index][1]['kcal']*hi[v.scelta.index] for v in vs)
                t=min(1,max(0,(goal-emin-R.HINT_STIMA_KCAL_OLIO)/(emax-emin))) if emax>emin else 0
                q={k:round(lo[k]+t*(hi[k]-lo[k])) for k in lo};oils={o.index:0 for v in vs for o in v.oli.values()}
                def minimi():
                    for v in vs:
                        cap={fid:min(R.TETTI['olio']*R.SCALA_OLIO,floor(float(F(str(next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid)))*q[v.scelta.index])+1e-9)) for fid in v.oli}
                        for fid,o in v.oli.items():oils[o.index]=min(oils[o.index],cap[fid])
                        minimo=min((R.OLIO_MINIMO_G*R.SCALA_OLIO),ceil(float(prop(v)[5]*q[v.scelta.index])-1e-9));resto=minimo-sum(oils[o.index] for o in v.oli.values())
                        for fid,o in v.oli.items():add=max(0,min(resto,cap[fid]-oils[o.index]));oils[o.index]+=add;resto-=add
                        if resto>0:return False
                    return sum(oils.values())<=(og*R.SCALA_OLIO) and all(sum(oils[o.index] for v in pp for o in v.oli.values())<=(op*R.SCALA_OLIO) for pp in pasti.values())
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
                                raw=next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid);cap=min(R.TETTI['olio']*R.SCALA_OLIO,floor(raw*q[v.scelta.index]));room=max(0,min(cap-oils[o.index],(op*R.SCALA_OLIO)-meal,(og*R.SCALA_OLIO)-sum(oils.values())));c=cache[v.scelta.index][2][fid]['kcal'];add=min(room,max(0,round(delta/c))) if c else 0
                                oils[o.index]+=add;meal+=add;delta-=add*c
                    for v in ordine:
                        k=v.scelta.index;c=cache[k][1]['kcal']
                        if not c:continue
                        step=max(lo[k]-q[k],min(hi[k]-q[k],round(delta/c)));q[k]+=step;delta-=step*c
                    if not minimi():break
                n=nuts()
                debug['massimo_kcal_g'+str(g)]=max(debug['massimo_kcal_g'+str(g)],round(n['kcal']))
                if not minimi():debug['olio']+=1;continue
                if attivo('pane') and sum(float(c)*q[v.scelta.index]/R.FATTORE_SCALA for v in vs for _,c in v.pane)>150:debug['pane']+=1;continue
                if attivo('proteine_minime') and n['proteine_g']<float(proteine_minime(prof))+float(R.MARGINE_G):debug['proteine']+=1;continue
                # Solo per il punto iniziale: rendere ogni giorno compatibile con
                # la media dà una settimana valida, senza cambiare il modello.
                if attivo('sale') and n['sale_g']>R.SALE_MEDIA-2*float(R.MARGINE_G):debug['sale']+=1;continue
                if attivo('saturi') and n['saturi_g']*9>n['kcal']*(float(R.SATURI_MEDIA)-R.HINT_MARGINE_SATURI):debug['saturi']+=1;continue
                if not target*.901<=n['kcal']<=target*1.099 or abs(n['kcal']-goal)>target*R.HINT_TOLLERANZA_TARGET:
                    debug['calorie']+=1
                    if target>=R.HINT_TARGET_ALTO_DA and n['kcal']<goal and (migliore_basso is None or n['kcal']>migliore_basso[4]['kcal']):migliore_basso=(pasti,vs,q,oils,n,local_usi,local_snack,local_freq,completi_locali,local_var,hi)
                    continue
                debug['giorni_ok']+=1;trovato=(pasti,vs,q,oils,n,local_usi,local_snack,local_freq,completi_locali,local_var,hi);break
            if trovato is None:debug['giorno_senza_menu_'+str(g)]+=1;break
            pasti,vs,q,oils,n,lu,ls,lf,lc,lv,hi=trovato;varieta.update(lv);completi_usati+=lc;usi.update(lu);snack.update(ls);frequenze.update(lf);selezionati+=vs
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
            if f'dev{g}' in nomi:
                values[nomi[f'dev{g}']]=abs(ns['kcal']-round(w.kcal*S));values[nomi[f'proteina_obiettivo_{g}']]=abs(ns['proteine_g']-round(w.protein_target*S));ft=max(R.FIBRA_MIN_G*S*R.FIBRA_G_KCAL.denominator,ns['kcal']*R.FIBRA_G_KCAL.numerator)
                values[nomi[f'fibra_target_{g}']]=ft;values[nomi[f'fibra_obiettivo_{g}']]=abs(ns['fibra_g']*R.FIBRA_G_KCAL.denominator-ft)
        if len(week)==7:
            # Ribilanciamento aritmetico del punto dell'INTERA settimana:
            # si sfrutta il margine delle porzioni nei giorni più ricchi per
            # compensare quelli con meno energia. Nessun vincolo è modificato.
            def totali(dd):
                return {k:sum(cache[v.scelta.index][1][k]*dd['q'][v.scelta.index]+sum(cache[v.scelta.index][2][fid][k]*dd['oli'][o.index] for fid,o in v.oli.items()) for v in dd['vs']) for k in ('kcal','proteine_g','sale_g','saturi_g','fibra_g')}
            necessari=max(0,target*7-sum(x['kcal'] for x in week))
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
                    if resto>0 or sum(dd['oli'].values())>(og*R.SCALA_OLIO) or any(sum(dd['oli'][o.index] for z in pp for o in z.oli.values())>(op*R.SCALA_OLIO) for pp in dd['pasti'].values()) or attivo('pane') and pane>150 or nn['kcal']>target*1.099 or attivo('sale') and nn['sale_g']>R.SALE_MEDIA-2*float(R.MARGINE_G) or attivo('saturi') and nn['saturi_g']*9>nn['kcal']*(float(R.SATURI_MEDIA)-R.HINT_MARGINE_SATURI):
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
                if f'dev{g}' in nomi:
                    values[nomi[f'dev{g}']]=abs(ns['kcal']-round(w.kcal*S));values[nomi[f'proteina_obiettivo_{g}']]=abs(ns['proteine_g']-round(w.protein_target*S));ft=max(R.FIBRA_MIN_G*S*R.FIBRA_G_KCAL.denominator,ns['kcal']*R.FIBRA_G_KCAL.numerator)
                    values[nomi[f'fibra_target_{g}']]=ft;values[nomi[f'fibra_obiettivo_{g}']]=abs(ns['fibra_g']*R.FIBRA_G_KCAL.denominator-ft)
        if len(week)==7 and all(frequenze[gr]>=lo for gr,(lo,_) in w.quote_limiti.items()):
            from .ripara_suggerimento import completa
            values,week=completa(w,giorni_hint,cache,rcache)
            w.suggerimento_ammissibile=all(target*.9+float(R.MARGINE_KCAL)<=n['kcal']<=target*1.1-float(R.MARGINE_KCAL) for n in week) and float(w.kcal)*(1-float(R.TOLLERANZA_MEDIA))+float(R.MARGINE_KCAL)<=sum(n['kcal'] for n in week)/7<=float(w.kcal)*(1+float(R.TOLLERANZA_MEDIA))-float(R.MARGINE_KCAL)
            return values
    return None
