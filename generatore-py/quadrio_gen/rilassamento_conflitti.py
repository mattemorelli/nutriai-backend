"""Proiezione necessaria della stessa settimana, per ricerca e controprove.

Un punto fattibile qui è solo un suggerimento: lo verifica il modello completo
con tutte le scelte e quantità libere. INFEASIBLE qui prova impossibilità.
Nelle controprove si sostituiscono soltanto gli zeri già imposti dai filtri
attivi, come Italia e allergie; nessuna scelta ammissibile viene eliminata.
"""
from random import Random

from ortools.sat.python import cp_model
from . import regole as R
from .metadati import minuti_pasto,pranzo_fuori_il


def modello(w,gruppi=None,*,seme_ordine=None):
    m=cp_model.CpModel();idx={};costanti={};zeri=set();nomi_zeri=set()
    if gruppi is not None:
        for g,a in w.assunzioni.items():costanti[a.index]=int(g in gruppi)
        for v in w.voci:
            r=v.ricetta;d=r.riga;g=v.giorno;p=v.pasto;tipo='spuntino' if p.startswith('spuntino') else p
            vietato=(
                'solo_italia' in gruppi and not ('it' in (d.get('mercati') or []) and (d['paese']=='italia' or d['paese'] in R.GENERICI and d['profilo']=='neutro')) or
                'scelte_utente' in gruppi and any(i['food_id'] in w.vietati for i in r.ingredienti) or
                'tempo' in gruppi and (0 if r.pronto else d['prep_min'])>minuti_pasto(tipo,g,w.profilo) or
                'trasportabili' in gruppi and p=='pranzo' and pranzo_fuori_il(w.profilo,g) and d.get('trasportabile') is not True or
                'pane' in gruppi and p=='colazione' and any(w.catalogo.classificazione[i['food_id']]['gruppo']=='pane' and i['grams']>0 for i in r.ingredienti) or
                'porzioni' in gruppi and w._limiti_cache[d['id'],p not in ('pranzo','cena')]<R.PORZIONE_MIN*R.FATTORE_SCALA)
            if vietato:
                zeri.add(v.scelta.index);costanti[v.scelta.index]=0
                nomi_zeri.update([f'principale_{g}_{p}_{d["id"]}',f'porzione_unico_{g}_{p}_{d["id"]}'])
    variabili,vincoli=descrizione(w)
    if seme_ordine is not None:
        variabili=list(variabili)
        Random(seme_ordine).shuffle(variabili)
    for i,nome,dom in variabili:
        if dom[0]==dom[-1]:costanti[i]=dom[0]
        if nome in nomi_zeri:costanti[i]=0
        idx[i]=m.new_constant(costanti[i]) if i in costanti else m.new_int_var(dom[0],dom[-1],nome)
    MIN=-9223372036854775808;MAX=9223372036854775807
    def letterale(i):return idx[i] if i>=0 else idx[-i-1].Not()
    def espressione(e):
        off,vv,cc=e
        return off+sum(a*(costanti[i] if i in costanti else idx[i]) for i,a in zip(vv,cc))
    for tipo,guardie,dati in vincoli:
        enf=[];spento=False
        for i in guardie:
            j=i if i>=0 else -i-1
            if j in costanti:
                if bool(costanti[j])!=(i>=0):spento=True;break
            else:enf.append(letterale(i))
        if spento:continue
        if tipo=='linear':
            vv,cc,dom=dati
            offset=sum(a*costanti[i] for i,a in zip(vv,cc) if i in costanti)
            tt=[(idx[i],a) for i,a in zip(vv,cc) if i not in costanti]
            if not tt and any(dom[j]<=offset<=dom[j+1] for j in range(0,len(dom),2)):continue
            flat=[]
            for j in range(0,len(dom),2):
                lo=max(MIN,dom[j]-offset);hi=min(MAX,dom[j+1]-offset)
                if lo<=hi:flat.extend([lo,hi])
            nc=m.add_linear_expression_in_domain(sum(x*a for x,a in tt),cp_model.Domain.from_flat_intervals(flat))
        elif tipo=='bool_or':
            if any(j in costanti and bool(costanti[j])==(i>=0) for i in dati for j in [i if i>=0 else -i-1]):continue
            nc=m.add_bool_or([letterale(i) for i in dati if (i if i>=0 else -i-1) not in costanti])
        else:nc=m.add_max_equality(espressione(dati[0]),[espressione(e) for e in dati[1:]])
        nc.only_enforce_if(enf)
    from .energia_disponibile import aggiungi
    ee=aggiungi(w,m,idx,gruppi,zeri);m.maximize(sum(ee))
    return m,idx


def leggi(v):
    # I vettori nativi non espongono un iteratore: leggere gli indici evita
    # l'eccezione di fine sequenza per ogni campo del proto.
    return tuple(v[i] for i in range(len(v)))


def descrizione(w):
    """Legge una volta il proto; le controprove riusano tuple immutabili."""
    n=len(w.m.proto.constraints)
    if getattr(w,'_descrizione_proiezione',None) is not None and w._descrizione_proiezione[0]==n:return w._descrizione_proiezione[1:]
    if hasattr(w.m,'booleani'):
        variabili=[(i,nome,dom) for i,(nome,dom) in sorted(w.m.booleani.items())];ids=set(w.m.booleani)
        cc=(w.m.proto.constraints[i] for i in sorted(w.m.vincoli_booleani))
    else:
        variabili=[];ids=set()
        for i,v in enumerate(w.m.proto.variables):
            dom=leggi(v.domain)
            if dom not in ((0,1),(0,0),(1,1)):continue
            variabili.append((i,v.name,dom));ids.add(i)
        cc=w.m.proto.constraints
    vincoli=[]
    def expr(e):return e.offset,leggi(e.vars),leggi(e.coeffs)
    for c in cc:
        enf=leggi(c.enforcement_literal)
        if any((i if i>=0 else -i-1) not in ids for i in enf):continue
        if c.has_linear():
            lin=c.linear;vv=leggi(lin.vars)
            if any(i not in ids for i in vv):continue
            tipo='linear';dati=(vv,leggi(lin.coeffs),leggi(lin.domain))
        elif c.has_bool_or():
            tipo='bool_or';dati=leggi(c.bool_or.literals)
            if any((i if i>=0 else -i-1) not in ids for i in dati):continue
        elif c.has_lin_max():
            lm=c.lin_max;dati=tuple(expr(e) for e in [lm.target,*lm.exprs])
            if any(i not in ids for _,vv,_ in dati for i in vv):continue
            tipo='lin_max'
        else:continue
        vincoli.append((tipo,enf,dati))
    w._descrizione_proiezione=(n,variabili,vincoli)
    return variabili,vincoli
