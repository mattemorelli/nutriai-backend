"""Maggiorazione aritmetica dell'energia, senza un secondo risolutore.

Si rilassano accoppiamenti fra giorni e ingredienti. I prezzi non sono soglie
né preferenze: sottrarli a ciascuna portata e riaggiungere il budget totale
fornisce un limite superiore valido per QUALSIASI settimana. Solo un limite
strettamente inferiore alle kcal richieste aggiunge una conseguenza al CP-SAT.
Tutti i conti del certificato sono interi, in millesimi di kcal, arrotondati
verso l'alto. L'impossibilità resta uno stato restituito dal CP-SAT.
"""
from fractions import Fraction as F
from math import ceil,floor
from . import regole as R
from .metadati import minuti_pasto,pranzo_fuori_il


def prepara(w):
    if w.cucina!=set(range(1,8)):return None
    if hasattr(w,'_base_certificato'):return w._base_certificato
    from .quote import gruppo
    righe=[]
    for r in w.catalogo.ricette:
        d=r.riga;slot=d['meal_slot'];ruoli=set(d.get('ruoli_coperti') or [])
        if slot=='secondo' and 'proteina_principale' not in ruoli:continue
        if slot=='primo' and 'proteina_principale' in ruoli and 'base_amidacea' not in ruoli:continue
        if slot=='contorno' and r.gruppo_contorno is None:continue
        gruppi={w.catalogo.classificazione[i['food_id']]['gruppo'] for i in r.ingredienti}
        amidacea='base_amidacea' in ruoli or bool(gruppi.intersection(R.GRUPPI_PANE))
        cena_no=slot=='contorno' and amidacea and (not gruppi.intersection(R.GRUPPI_PANE+R.GRUPPI_PATATE) or bool(gruppi.intersection(R.ALTRI_GRUPPI_AMIDACEI)))
        maxq=R.PORZIONE_MAX;nonq=R.PORZIONE_MAX
        for i in r.ingredienti:
            gr=w.catalogo.classificazione[i['food_id']]['gruppo'];g=F(str(i['grams']))
            if gr in (None,'olio') or not g:continue
            cap=R.tetto_porzione(gr,w.catalogo.foods[i['food_id']],slot in ('primo','secondo','contorno'))
            maxq=min(maxq,F(str(cap))/g)
            nonq=min(nonq,F(str(R.tetto_porzione(gr,w.catalogo.foods[i['food_id']])))/g)
        olio=sum((F(str(i['grams']))*F(str(w.catalogo.foods[i['food_id']]['kcal_100g']))/100 for i in r.oli),F(0))
        coeff=round((r.nutrienti_base['kcal']-olio)*R.SCALA_NUTRIENTI/R.FATTORE_SCALA)
        oc=max([0]+[round(F(str(w.catalogo.foods[i['food_id']]['kcal_100g']))*R.SCALA_NUTRIENTI/(100*R.SCALA_OLIO)) for i in r.oli])
        olioprop=sum((F(str(i['grams']))*round(F(str(w.catalogo.foods[i['food_id']]['kcal_100g']))*R.SCALA_NUTRIENTI/(100*R.SCALA_OLIO)) for i in r.oli),F(0))
        righe.append((r,slot,ruoli,gruppi,amidacea,cena_no,floor(maxq*1000),floor(nonq*1000),coeff,olioprop,oc,gruppo(r,w.catalogo)))
    w._base_certificato=righe
    return righe


def _pacchetto(w,righe,attivi,olio_separato):
    if not {'porzioni','calorie'}<=attivi:return None
    b=[];sn=[];main={};extra=[];verd=[];base=[];oilcoeff=0
    for r,slot,ruoli,gruppi,amidacea,cena_no,hi,nonhi,coeff,rawolio,oc,gruppo in righe:
        d=r.riga;rid=d['id'];t=min(w.minuti(r,g) for g in range(1,8))
        if 'scelte_utente' in attivi and any(i['food_id'] in w.vietati for i in r.ingredienti):continue
        if 'solo_italia' in attivi and not ('it' in (d.get('mercati') or []) and (d['paese']=='italia' or d['paese'] in R.GENERICI and d['profilo']=='neutro')):continue
        if 'pane' in attivi and slot=='colazione' and 'pane' in gruppi:continue
        tipo='colazione' if slot=='colazione' else 'spuntino' if slot=='spuntino' else None
        if tipo:
            if 'tempo' in attivi and not any(t<=minuti_pasto(tipo,g,w.profilo) for g in range(1,8)):continue
        else:
            if not any(('tempo' not in attivi or t<=minuti_pasto(pm,g,w.profilo)) and ('trasportabili' not in attivi or pm!='pranzo' or not pranzo_fuori_il(w.profilo,g) or d.get('trasportabile') is True) and ('amido_unico' not in attivi or pm!='cena' or not cena_no) for g in range(1,8) for pm in ('pranzo','cena')):continue
        if 'modelli' in attivi and (slot=='primo' and 'proteina_principale' not in ruoli or slot=='contorno' and r.gruppo_contorno=='base'):hi=min(hi,nonhi)
        if hi<ceil(R.PORZIONE_MIN*1000):continue
        e=ceil(F(coeff*hi*1000,R.SCALA_NUTRIENTI))
        if 'olio' in attivi and (not olio_separato or slot not in ('colazione','spuntino')):oilcoeff=max(oilcoeff,oc)
        else:
            # Ogni olio è comunque <= proporzionale, per la definizione.
            e+=ceil(rawolio*hi*1000/R.SCALA_NUTRIENTI)
        cap=R.VARIETA_SETTIMANALE if 'varieta_settimanale' in attivi and rid not in R.PANE_SEMPLICE_ESCLUSO else 14
        if slot=='colazione':b.extend([e]*min(7,cap));continue
        if slot=='spuntino':
            cap=min(cap,R.RIPETIZIONI_SPUNTINI) if 'ripetizioni' in attivi else cap
            sn.extend([e]*cap);continue
        valore=(e,t,int(amidacea),int(cena_no))
        if slot in ('primo','secondo'):
            cap=min(cap,R.RIPETIZIONI_PRINCIPALI) if 'ripetizioni' in attivi else cap
            if 'proteina_principale' in ruoli:main.setdefault(gruppo,[]).extend([valore]*cap)
            else:extra.extend([valore]*cap)
        elif r.gruppo_contorno=='verdura':verd.extend([valore]*cap)
        else:base.extend([valore]*cap)
    top=lambda xs,n:sum(sorted(xs,reverse=True)[:n])
    tempo=sum(minuti_pasto(pm,g,w.profilo) for g in range(1,8) for pm in ('pranzo','cena'))
    oil=ceil(F(oilcoeff*(min(R.OLIO_GIORNO,2*R.OLIO_PASTO) if olio_separato else R.OLIO_GIORNO)*7*R.SCALA_OLIO*1000,R.SCALA_NUTRIENTI)) if 'olio' in attivi else 0
    lim={}
    for gr in sorted(set(main)|set(w.quote_limiti),key=lambda x:x or ''):
        lo,hi=w.quote_limiti.get(gr,(0,None))
        lim[gr]=(lo if f'quota_{gr}_min' in attivi else 0,min(len(main.get(gr,[])),hi if hi is not None and f'quota_{gr}_max' in attivi else 14))
    return {'costante':top(b,7)+top(sn,7*R.SPUNTINI_MAX if 'spuntini' in attivi else len(sn))+oil,'main':main,'limiti':lim,'extra':extra,'verd':verd,'base':base,'extra_max':R.COMPLETI_MAX if 'modelli' in attivi else 14,'base_max':14 if 'amido_unico' in attivi and not R.PANE_ACCANTO else 28,'tempo':tempo,'usa_tempo':'tempo' in attivi,'usa_amido':'amido_unico' in attivi and not R.PANE_ACCANTO}


def pacchetto(w,righe,attivi,separato):
    memo=getattr(w,'_memo_certificato',None)
    if memo is None:w._memo_certificato={};memo=w._memo_certificato
    key=(frozenset(attivi),separato)
    if key not in memo:memo[key]=_pacchetto(w,righe,attivi,separato)
    return memo[key]


def valuta_pacchetto(z,prezzi):
    if z is None:return None
    p,a,l=prezzi
    if not z['usa_tempo']:p=0
    if not z['usa_amido']:a=l=0
    valore=lambda r:r[0]-p*r[1]-a*r[2]-l*r[3]
    dp={0:0}
    for gr,(lo,hi) in z['limiti'].items():
        vv=sorted((valore(r) for r in z['main'].get(gr,[])),reverse=True);pref=[0]
        for v in vv:pref.append(pref[-1]+v)
        dp={n:max((x+pref[n-k] for k,x in dp.items() if lo<=n-k<=hi),default=-10**15) for n in range(15)}
    top=lambda rows,n:sum(sorted((max(0,valore(r)) for r in rows),reverse=True)[:n])
    return z['costante']+dp[14]+top(z['extra'],z['extra_max'])+top(z['verd'],14)+top(z['base'],z['base_max'])+p*z['tempo']+a*14+l*7


def limite(w,righe,attivi,prezzi):
    aa=[valuta_pacchetto(pacchetto(w,righe,attivi,m),prezzi) for m in (True,False)]
    return None if aa[0] is None else min(aa)


def affina(w,righe,attivi,prezzi,minimo):
    best=(limite(w,righe,attivi,prezzi),prezzi)
    if best[0] is None:return best
    # Griglia di prezzi tecnici, senza alcun effetto sulle soglie o sui piani.
    scale=(1000,5000,5000);massimi=(32,120,60)
    for modo in (True,False):
        z=pacchetto(w,righe,attivi,modo)
        cache={}
        def f(x):
            key=tuple(x)
            if key not in cache:cache[key]=valuta_pacchetto(z,tuple(x[i]*scale[i] for i in range(3)))
            return cache[key]
        for start in ([round(prezzi[i]/scale[i]) for i in range(3)],[0,0,0],[8,60,30]):
            x=list(start)
            for _ in range(4):
                precedente=list(x)
                for asse in range(3):
                    if asse==0 and not z['usa_tempo'] or asse>0 and not z['usa_amido']:x[asse]=0;continue
                    lo,hi=0,massimi[asse]
                    while lo<hi:
                        mid=(lo+hi)//2;a=list(x);a[asse]=mid;b=list(a);b[asse]=mid+1
                        if f(a)<=f(b):hi=mid
                        else:lo=mid+1
                    x[asse]=lo
                value=f(x);pr=tuple(x[i]*scale[i] for i in range(3))
                if value<best[0]:best=(value,pr)
                if value<minimo:return best
                if x==precedente:break
    return best


def certifica(w):
    righe=prepara(w)
    if righe is None:return None
    attivi=set(R.GRUPPI_CONFLITTO);minimo=ceil((w.kcal*(1-R.TOLLERANZA_MEDIA)+R.MARGINE_KCAL)*7*1000)
    # Prezzi di prova, puramente tecnici: il loro valore non cambia alcuna
    # soluzione; un prezzo sfavorevole rende soltanto il limite meno stretto.
    candidati=[(2000,200000,110000),(2000,180000,130000)]
    for prezzi in candidati:
        bound=limite(w,righe,attivi,prezzi)
        if bound>=minimo:continue
        for g in R.GRUPPI_CONFLITTO:
            nuovo=limite(w,righe,attivi-{g},prezzi)
            if nuovo is not None and nuovo>=minimo:nuovo,nuovi_prezzi=affina(w,righe,attivi-{g},prezzi,minimo)
            else:nuovi_prezzi=prezzi
            if nuovo is not None and nuovo<minimo:attivi.remove(g);bound=nuovo;prezzi=nuovi_prezzi
        return {'gruppi':[g for g in R.GRUPPI_CONFLITTO if g in attivi],'limite_superiore_millikcal':bound,'minimo_richiesto_millikcal':minimo,'prezzi':list(prezzi)}
    return None


def stima(w):
    righe=prepara(w)
    if righe is None:return None
    return min(limite(w,righe,set(R.GRUPPI_CONFLITTO),p) for p in [(2000,200000,110000),(2000,180000,130000)])
