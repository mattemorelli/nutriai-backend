"""Miglioramento locale del solo punto iniziale, a modello immutato."""
from collections import Counter
from math import ceil,floor
from . import regole as R
from .metadati import minuti_pasto
from .modello import proteine_minime


def completa(w,giorni,cache,rcache):
    S=R.SCALA_NUTRIENTI;target=float(w.kcal)
    attivi=getattr(w,'gruppi_hint',None);attivo=lambda g:attivi is None or g in attivi
    op=R.OLIO_PASTO if attivo('olio') else R.TETTI['olio']*len(w.voci)
    og=R.OLIO_GIORNO if attivo('olio') else op*5
    def prop(v):return rcache[v.ricetta.riga['id']]
    calcolati={}
    def nut(dd):
        precedente=calcolati.get(dd['g'])
        if precedente is not None and precedente[0] is dd['vs'] and precedente[1] is dd['q'] and precedente[2] is dd['oli']:return precedente[3]
        n={k:sum(cache[v.scelta.index][1][k]*dd['q'][v.scelta.index]+sum(cache[v.scelta.index][2][fid][k]*dd['oli'][o.index] for fid,o in v.oli.items()) for v in dd['vs']) for k in ('kcal','proteine_g','sale_g','saturi_g','fibra_g')}
        calcolati[dd['g']]=(dd['vs'],dd['q'],dd['oli'],n)
        return n
    def unico(pp):
        main=[v for v in pp if v.ricetta.riga['meal_slot'] in ('primo','secondo')]
        return len(main)==1 and {'proteina_principale','base_amidacea'}<=set(main[0].ricetta.riga['ruoli_coperti'])
    def contatori():
        usi=Counter();snack=Counter()
        for dd in giorni:
            for p,pp in dd['pasti'].items():
                un=unico(pp)
                for v in pp:
                    rid=v.ricetta.riga['id']
                    if v.ricetta.riga['meal_slot'] in ('primo','secondo') or un:usi[rid]+=1
                    if p.startswith('spuntino'):snack[rid]+=1
        return usi,snack
    def oli_massimi(dd):
        # Quantità proporzionale, minimo per portata, 15/pasto e 37/giorno.
        # Ogni proposta riparte dai minimi: altrimenti l'olio già assegnato
        # alle altre portate occupava il budget prima della ridistribuzione.
        dd['oli']={o.index:0 for v in dd['vs'] for o in v.oli.values()}
        for v in dd['vs']:
            k=v.scelta.index;resto=min((R.OLIO_MINIMO_G*R.SCALA_OLIO),ceil(float(prop(v)[5]*dd['q'][k])-1e-9))-sum(dd['oli'].get(o.index,0) for o in v.oli.values())
            for fid,o in v.oli.items():
                raw=next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid);cap=min(R.TETTI['olio']*R.SCALA_OLIO,floor(raw*dd['q'][k]+1e-9));add=max(0,min(resto,cap-dd['oli'].get(o.index,0)));dd['oli'][o.index]=dd['oli'].get(o.index,0)+add;resto-=add
            if resto>0:return False
        if sum(dd['oli'].values())>(og*R.SCALA_OLIO):return False
        for p,pp in dd['pasti'].items():
            meal=sum(dd['oli'].get(o.index,0) for v in pp for o in v.oli.values())
            if meal>(op*R.SCALA_OLIO):return False
            for v in pp:
                for fid,o in v.oli.items():
                    raw=next(i['grams'] for i in v.ricetta.oli if i['food_id']==fid);room=max(0,min(min(R.TETTI['olio']*R.SCALA_OLIO,floor(raw*dd['q'][v.scelta.index]+1e-9))-dd['oli'].get(o.index,0),(op*R.SCALA_OLIO)-meal,(og*R.SCALA_OLIO)-sum(dd['oli'].values())));dd['oli'][o.index]+=room;meal+=room
        return True
    def valido(dd,prima,nuovo):
        if nuovo['kcal']<=prima['kcal']+.01:return False
        if nuovo['kcal']>target*1.0999:return False
        if attivo('proteine_minime') and nuovo['proteine_g']<float(proteine_minime(w.profilo))+.001 or attivo('sale') and nuovo['sale_g']>R.SALE_GIORNO-float(R.MARGINE_G) or attivo('saturi') and nuovo['saturi_g']*9>nuovo['kcal']*float(R.SATURI_GIORNO)-float(R.MARGINE_ENERGIA_SATURI):return False
        wk=[nut(d) for d in giorni if d is not dd]+[nuovo]
        if attivo('sale') and sum(x['sale_g'] for x in wk)>R.SALE_MEDIA*R.GIORNI-R.GIORNI*float(R.MARGINE_G) or attivo('saturi') and sum(x['saturi_g']*9 for x in wk)>sum(x['kcal'] for x in wk)*float(R.SATURI_MEDIA)-R.GIORNI*float(R.MARGINE_ENERGIA_SATURI):return False
        if attivo('pane') and sum(float(c)*dd['q'][v.scelta.index]/R.FATTORE_SCALA for v in dd['vs'] for _,c in v.pane)>R.PANE_GIORNO:return False
        usi,snack=contatori()
        if attivo('ripetizioni') and (any(n>R.RIPETIZIONI_PRINCIPALI for n in usi.values()) or any(n>R.RIPETIZIONI_SPUNTINI for n in snack.values())):return False
        freq=Counter()
        for day in giorni:
            for p,pp in day['pasti'].items():
                if p in ('pranzo','cena'):
                    for v in pp:
                        if v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []):freq[w.gruppi_quote[v.ricetta.riga['id']]]+=1
        if any(freq[gr]<lo or hi is not None and freq[gr]>hi for gr,(lo,hi) in w.quote_limiti.items()):return False
        weekly=Counter();esclusi=set(R.PANE_SEMPLICE_ESCLUSO)
        for day in giorni:
            daily=Counter(v.ricetta.riga['id'] for v in day['vs'] if v.ricetta.riga['id'] not in esclusi)
            if attivo('varieta_giornaliera') and any(n>R.VARIETA_GIORNALIERA for n in daily.values()):return False
            weekly.update(v.ricetta.riga['id'] for v in day['vs'] if v.ricetta.riga['id'] not in esclusi and (day['g'] in w.cucina or v.ricetta.pronto))
        if attivo('varieta_settimanale') and any(n>R.VARIETA_SETTIMANALE for n in weekly.values()):return False
        foods=Counter(f for v in dd['vs'] for f in prop(v)[2])
        if attivo('ingrediente_giornaliero') and any(n>R.INGREDIENTE_PORTATE_MAX for n in foods.values()):return False
        for p,pp in dd['pasti'].items():
            tipo='spuntino' if p.startswith('spuntino') else p
            if attivo('tempo') and sum(0 if v.ricetta.pronto else v.ricetta.riga['prep_min'] for v in pp)>minuti_pasto(tipo,dd['g'],w.profilo):return False
            if tipo in ('pranzo','cena') and not any('verdura' in (v.ricetta.riga.get('ruoli_coperti') or []) for v in pp):return False
        return nuovo['kcal']>prima['kcal']+.01
    from .bilancia_suggerimento import bilancia
    if getattr(w,'gruppi_hint',None) is None:bilancia(w,giorni,cache,rcache)
    # Gli scambi possono togliere energia a un giorno: prima di cambiare
    # ricette si usa il margine d'olio ancora servibile alle stesse porzioni.
    for dd in giorni:
        if sum(nut(d)['kcal'] for d in giorni)>=target*7:break
        prima=nut(dd);backup=dict(dd['oli'])
        if not (oli_massimi(dd) and valido(dd,prima,nut(dd))):dd['oli']=backup
    # Solo quando non ci sono dipendenze da avanzi: nelle altre settimane il
    # suggerimento già costruito resta intatto e viene verificato dal CP-SAT.
    if w.cucina==set(range(1,8)):
        for _ in range(R.HINT_RIPARAZIONI_MAX if attivi is None else 2):
            bisogno=target*7-sum(nut(d)['kcal'] for d in giorni)
            if bisogno<=0:break
            usi,snack=contatori();migliorato=False
            for dd in giorni:
                if migliorato:break
                prima=nut(dd)
                for old in list(dd['vs']):
                    if migliorato:break
                    p=old.pasto;r=old.ricetta;rid=r.riga['id'];pp=dd['pasti'][p];un=unico(pp)
                    conta=r.riga['meal_slot'] in ('primo','secondo') or un
                    alternative=[]
                    for new in w.pasti[dd['g'],p]:
                        rr=new.ricetta;nr=rr.riga['id']
                        amidi_intercambiabili=not un and rr.gruppo_contorno in ('pane','base') and r.gruppo_contorno in ('pane','base')
                        if nr==rid or rr.riga['meal_slot']!=r.riga['meal_slot'] or rr.gruppo_contorno!=r.gruppo_contorno and not amidi_intercambiabili or prop(new)[3]!=prop(old)[3] or (attivo('amido_unico') and p=='cena' and prop(new)[4]):continue
                        if ('proteina_principale' in (rr.riga.get('ruoli_coperti') or []))!=('proteina_principale' in (r.riga.get('ruoli_coperti') or [])) or ('base_amidacea' in (rr.riga.get('ruoli_coperti') or []))!=('base_amidacea' in (r.riga.get('ruoli_coperti') or [])):continue
                        if attivo('ripetizioni') and (conta and usi[nr]>=R.RIPETIZIONI_PRINCIPALI or p.startswith('spuntino') and snack[nr]>=R.RIPETIZIONI_SPUNTINI):continue
                        hi=cache[new.scelta.index][0]
                        if not un:
                            for i in rr.ingredienti:
                                if w.catalogo.classificazione[i['food_id']]['gruppo']=='pasta_riso' and i['grams']>0:hi=min(hi,floor((R.tetto_porzione('pasta_riso',w.catalogo.foods[i['food_id']])*R.FATTORE_SCALA)/i['grams']))
                        if hi<prop(new)[0]:continue
                        gain=hi*cache[new.scelta.index][1]['kcal']-dd['q'][old.scelta.index]*cache[old.scelta.index][1]['kcal']
                        alternative.append((prop(new)[6],-gain,new,hi))
                    for _,_,new,hi in sorted(alternative,key=lambda x:(x[0],x[1])):
                        old_vs=dd['vs'];old_pasti=dd['pasti'];old_q=dd['q'];old_oli=dd['oli']
                        dd['vs']=[new if v.scelta.index==old.scelta.index else v for v in old_vs];dd['pasti']={p0:[new if v.scelta.index==old.scelta.index else v for v in zz] for p0,zz in old_pasti.items()};dd['q']={k:v for k,v in old_q.items() if k!=old.scelta.index};dd['q'][new.scelta.index]=hi;dd['oli']={k:v for k,v in old_oli.items() if k not in {o.index for o in old.oli.values()}}
                        if oli_massimi(dd):
                            dopo=nut(dd)
                            if valido(dd,prima,dopo):migliorato=True;break
                            # Mossa a due portate: liberare un ingrediente che
                            # compare già due volte può permettere uno spuntino
                            # più energetico, con saldo complessivo positivo.
                            conflitti={f for f,n in Counter(f for v in dd['vs'] for f in prop(v)[2]).items() if n>2}
                            troppo_lungo=attivo('tempo') and sum(0 if v.ricetta.pronto else v.ricetta.riga['prep_min'] for v in dd['pasti'][p])>minuti_pasto('spuntino' if p.startswith('spuntino') else p,dd['g'],w.profilo)
                            if conflitti or troppo_lungo:
                                base_vs=dd['vs'];base_pasti=dd['pasti'];base_q=dd['q'];base_oli=dd['oli']
                                for victim in base_vs:
                                    if victim.scelta.index==new.scelta.index or not (prop(victim)[2].intersection(conflitti) or troppo_lungo and victim.pasto==p):continue
                                    up=unico(base_pasti[victim.pasto]);opzioni=[]
                                    for vv in w.pasti[dd['g'],victim.pasto]:
                                        if vv.ricetta.riga['meal_slot']!=victim.ricetta.riga['meal_slot'] or vv.ricetta.gruppo_contorno!=victim.ricetta.gruppo_contorno or prop(vv)[3]!=prop(victim)[3] or prop(vv)[2].intersection(conflitti) or (victim.pasto=='cena' and prop(vv)[4]):continue
                                        if attivo('ripetizioni') and (up or vv.ricetta.riga['meal_slot'] in ('primo','secondo')) and usi[vv.ricetta.riga['id']]:continue
                                        if ('proteina_principale' in (vv.ricetta.riga.get('ruoli_coperti') or []))!=('proteina_principale' in (victim.ricetta.riga.get('ruoli_coperti') or [])):continue
                                        if troppo_lungo and victim.pasto==p and sum(0 if z.ricetta.pronto else z.ricetta.riga['prep_min'] for z in base_pasti[p] if z.scelta.index!=victim.scelta.index)+(0 if vv.ricetta.pronto else vv.ricetta.riga['prep_min'])>minuti_pasto('spuntino' if p.startswith('spuntino') else p,dd['g'],w.profilo):continue
                                        hhi=cache[vv.scelta.index][0]
                                        if not up:
                                            for ii in vv.ricetta.ingredienti:
                                                if w.catalogo.classificazione[ii['food_id']]['gruppo']=='pasta_riso' and ii['grams']>0:hhi=min(hhi,floor((R.tetto_porzione('pasta_riso',w.catalogo.foods[ii['food_id']])*R.FATTORE_SCALA)/ii['grams']))
                                        if hhi>=prop(vv)[0]:opzioni.append((hhi*cache[vv.scelta.index][1]['kcal'],vv,hhi))
                                    for _,vv,hhi in sorted(opzioni,key=lambda x:-x[0])[:10]:
                                        dd['vs']=[vv if v.scelta.index==victim.scelta.index else v for v in base_vs];dd['pasti']={p0:[vv if v.scelta.index==victim.scelta.index else v for v in zz] for p0,zz in base_pasti.items()};dd['q']={k:v for k,v in base_q.items() if k!=victim.scelta.index};dd['q'][vv.scelta.index]=hhi;dd['oli']={k:v for k,v in base_oli.items() if k not in {o.index for o in victim.oli.values()}}
                                        if oli_massimi(dd) and valido(dd,prima,nut(dd)):migliorato=True;w.suggerimento_debug['riparazioni_due_portate']+=1;break
                                        dd['vs']=base_vs;dd['pasti']=base_pasti;dd['q']=base_q;dd['oli']=base_oli
                                    if migliorato:break
                                if migliorato:break

                        dd['vs']=old_vs;dd['pasti']=old_pasti;dd['q']=old_q;dd['oli']=old_oli
            if not migliorato:break
    # Ricostruzione totale: nessun residuo della ricetta sostituita negli
    # ausiliari. Il solver riceve un punto; tutte le variabili restano libere.
    nomi={v.name:i for i,v in enumerate(w.m.proto.variables)};values={};freq=Counter();week=[]
    for dd in giorni:
        g=dd['g'];week.append(nut(dd))
        for v in dd['vs']:
            values[v.scelta.index]=1;values[v.fattore.index]=dd['q'][v.scelta.index]
            for o in v.oli.values():values[o.index]=dd['oli'][o.index]
            nome=f'olio_minimo_{g}_{v.pasto}_{v.ricetta.riga["id"]}'
            if nome in nomi:
                raw=prop(v)[5];values[nomi[nome]]=min((R.OLIO_MINIMO_G*R.SCALA_OLIO)*raw.denominator,raw.numerator*dd['q'][v.scelta.index])
        for p,pp in dd['pasti'].items():
            if f'energia_olio_{g}_{p}' in nomi:values[nomi[f'energia_olio_{g}_{p}']]=sum(dd['oli'][o.index] for v in pp for o in v.oli.values())
        for p in ('pranzo','cena'):
            pp=dd['pasti'][p];un=unico(pp);nc=sum(v.ricetta.riga['meal_slot'] in ('primo','secondo') for v in pp)
            for kind,val in [('unico',int(un)),('completo',int(nc==2)),('secondo_contorno',int(nc==1 and not un))]:values[nomi[f'{kind}_{g}_{p}']]=val
            for v in pp:
                nome=f'porzione_unico_{g}_{p}_{v.ricetta.riga["id"]}'
                if nome in nomi:values[nomi[nome]]=int(un)
                if v.ricetta.riga['meal_slot']=='contorno':values[nomi[f'principale_{g}_{p}_{v.ricetta.riga["id"]}']]=int(un)
            for gr in R.QUOTE:
                n=int(any(v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []) and w.gruppi_quote[v.ricetta.riga['id']]==gr for v in pp));values[nomi[f'quota_{g}_{p}_{gr}']]=n;freq[gr]+=n
        ns={k:sum(c*values.get(var.index,0) for v in dd['vs'] for var,c in v.nutrienti[k]) for k in ('kcal','proteine_g','fibra_g')}
        if f'energia_disponibile_{g}' in nomi:values[nomi[f'energia_disponibile_{g}']]=ceil(ns['kcal']*1000/S)
        if f'dev{g}' in nomi:
            values[nomi[f'dev{g}']]=abs(ns['kcal']-round(w.kcal*S));values[nomi[f'proteina_obiettivo_{g}']]=abs(ns['proteine_g']-round(w.protein_target*S));ft=max(R.FIBRA_MIN_G*S*R.FIBRA_G_KCAL.denominator,ns['kcal']*R.FIBRA_G_KCAL.numerator);values[nomi[f'fibra_target_{g}']]=ft;values[nomi[f'fibra_obiettivo_{g}']]=abs(ns['fibra_g']*R.FIBRA_G_KCAL.denominator-ft)
    for gr,cons in w.quote_consigliate.items():
        if f'quota_obiettivo_{gr}' in nomi:values[nomi[f'quota_obiettivo_{gr}']]=abs(2*freq[gr]-round(2*cons))
    for g in range(2,8):
        for p in ('pranzo','cena'):
            for kind in ('unico','completo','secondo_contorno'):
                if f'rip_modello_{g}_{p}_{kind}' in nomi:values[nomi[f'rip_modello_{g}_{p}_{kind}']]=min(values.get(nomi[f'{kind}_{g-1}_{p}'],0),values.get(nomi[f'{kind}_{g}_{p}'],0))
    for i,v in enumerate(w.m.proto.variables):
        if i not in values:values[i]=0 if v.name else v.domain[0]
    return values,week
