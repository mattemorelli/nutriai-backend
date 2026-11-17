"""Punto iniziale deterministico e verifica indipendente del proto elastico."""
from fractions import Fraction as F
from math import ceil, prod
from ortools.sat.python import cp_model as cp
from elastico import ab
from modello_elastico import DEFINIZIONI, RIGIDI


def valuta_expr(expr, punti):
    return expr.offset + sum(punti[i]*a for i,a in zip(expr.vars,expr.coeffs,strict=True))


def vero(lit, punti):
    return bool(punti[lit]) if lit >= 0 else not punti[-lit-1]


def verifica(proto, punti):
    if len(proto.variables) != len(punti):
        raise ValueError('Lunghezza del candidato diversa dal proto')
    for i, (v, punto) in enumerate(zip(proto.variables,punti,strict=True)):
        d=tuple(v.domain)
        if type(punto) is not int or not any(a <= punto <= b for a,b in zip(d[::2],d[1::2])):
            raise ValueError(f'Candidato fuori dal dominio {i} {v.name}: {punto}, {d}')
    for i,c in enumerate(proto.constraints):
        if not all(vero(l,punti) for l in c.enforcement_literal):
            continue
        if c.has_linear():
            n=sum(punti[j]*a for j,a in zip(c.linear.vars,c.linear.coeffs,strict=True))
            d=tuple(c.linear.domain)
            ok=any(a<=n<=b for a,b in zip(d[::2],d[1::2]))
        elif c.has_lin_max():
            z=c.lin_max
            ok=valuta_expr(z.target,punti)==max(valuta_expr(e,punti) for e in z.exprs)
        elif c.has_int_prod():
            z=c.int_prod
            ok=valuta_expr(z.target,punti)==prod(valuta_expr(e,punti) for e in z.exprs)
        elif c.has_int_div():
            z=c.int_div; a,b=[valuta_expr(e,punti) for e in z.exprs]
            if not b:
                raise ValueError('Denominatore zero nel candidato')
            q=abs(a)//abs(b)*(1 if a*b>=0 else -1)
            ok=valuta_expr(z.target,punti)==q
        elif c.has_bool_or():
            ok=any(vero(l,punti) for l in c.bool_or.literals)
        elif c.has_bool_and():
            ok=all(vero(l,punti) for l in c.bool_and.literals)
        elif not str(c).strip():
            continue
        else:
            raise ValueError(f'Vincolo non verificato {i}: {str(c)[:200]}')
        if not ok:
            raise ValueError(f'Candidato viola il vincolo elastico {i}: {str(c)[:700]}')


def punto_semplice(e):
    w=e.w
    punti=[None]*len(e.m.proto.variables)
    def setv(var, valore):
        punti[var.index]=int(valore)
    for i,v in enumerate(e.m.proto.variables):
        d=tuple(v.domain)
        if len(d)==2 and d[0]==d[1]:
            punti[i]=d[0]
    # Le scelte alimentari e gli strumenti rimangono quelli filtrati dal modello
    # originale. I divieti aggiunti esplicitamente hanno qui scelta nulla.
    vietate=set()
    for i,o in e.traccia.items():
        if set(o.famiglie) <= RIGIDI:
            c=e.orig.constraints[i]
            if c.has_linear() and tuple(c.linear.domain)==(0,0) and len(c.linear.vars)==1:
                vietate.add(tuple(c.linear.vars)[0])
    scelti=[]
    richiesti=w.profilo.get('numero_spuntini')
    richiesti=2 if ab.spuntini_da_correggere(w.profilo) else richiesti
    for (g,p),vv in w.pasti.items():
        usa=not p.startswith('spuntino_') or richiesti is None or int(p.rsplit('_',1)[1])<=richiesti
        ammessi=[v for v in vv if v.scelta.index not in vietate and not v.ricetta.riga.get('_ab_componente')]
        if usa and not ammessi:
            return None, {'giorno':g,'pasto':p,'scelte_utente':{
                k:w.profilo.get(k) for k in ('dieta','vincoli','attrezzi','numero_spuntini','esclusi')}}
        scelta=min(ammessi,key=lambda v:v.ricetta.riga['id']) if usa else None
        for v in vv:
            yes=v is scelta
            setv(v.scelta,yes)
            setv(v.fattore,1000 if yes else 0)
            for item in v.ricetta.oli:
                g_olio=F(str(item['grams']))*1000 if yes else F(0)
                if g_olio.denominator!=1:
                    raise ValueError('Porzione di riferimento con olio non rappresentabile in milligrammi')
                setv(v.oli[item['food_id']],g_olio)
        if scelta:
            scelti.append({'giorno':g,'pasto':p,'piatto':scelta.ricetta.riga['id'],'nome':scelta.ricetta.riga.get('name_it'),
                           'fattore':1000,'peso_base_g':str(scelta.ricetta.peso)})
    for (g,p),mod in w.modelli.items():
        for tipo,var in mod.items():
            setv(var,tipo=='secondo_contorno')
    for v in w.colazione_catalogo.values():
        setv(v,1)
    for i,v in enumerate(e.orig.variables):
        if v.name.startswith(('porzione_unico_','principale_')):
            _,g,p,rid=v.name.split('_',3) if v.name.startswith('principale_') else v.name.split('_',4)[1:]
            scelta=next(z for z in w.pasti[int(g),p] if z.ricetta.riga['id']==rid)
            punti[i]=punti[scelta.scelta.index]*punti[w.unici_reali[int(g),p].index]
    # Ausiliari della parte originale: uguaglianze definitorie, min/max e
    # indicatori di uguaglianza delle combinazioni di colazione.
    rimaste=[(i,c) for i,c in enumerate(e.orig.constraints)
             if e.traccia[i].famiglie==(DEFINIZIONI,) and (e.traccia[i].file,e.traccia[i].linea) not in e.preferenze]
    for _ in range(12):
        progresso=False
        for i,c in rimaste:
            if c.has_lin_max():
                z=c.lin_max
                if any(punti[j] is None for a in z.exprs for j in a.vars):
                    continue
                valore=max(valuta_expr(a,punti) for a in z.exprs)
                if len(z.target.vars)!=1:
                    raise ValueError('Target ausiliario non elementare')
                j=tuple(z.target.vars)[0]; a=tuple(z.target.coeffs)[0]
                x=F(valore-z.target.offset,a)
                if x.denominator!=1:
                    raise ValueError('Ausiliario max non intero')
                if punti[j] is None:
                    punti[j]=int(x);progresso=True
            elif c.has_linear():
                ts=dict(zip(c.linear.vars,c.linear.coeffs,strict=True));d=tuple(c.linear.domain)
                unknown=[j for j in ts if punti[j] is None]
                guards=list(c.enforcement_literal)
                if guards and len(guards)==1 and punti[guards[0] if guards[0]>=0 else -guards[0]-1] is None and not unknown:
                    val=sum(punti[j]*a for j,a in ts.items())
                    ok=any(a<=val<=b for a,b in zip(d[::2],d[1::2]))
                    lit=guards[0];punti[lit if lit>=0 else -lit-1]=int(ok if lit>=0 else not ok);progresso=True
                elif len(unknown)==1 and len(d)==2 and d[0]==d[1] and not guards:
                    j=unknown[0];x=F(d[0]-sum(punti[k]*a for k,a in ts.items() if k!=j),ts[j])
                    if x.denominator!=1:
                        raise ValueError(f'Ausiliario non intero alla riga {i}')
                    punti[j]=int(x);progresso=True
        if not progresso:
            break
    for i,v in enumerate(e.orig.variables):
        if punti[i] is None:
            if i not in e.ausiliari_preferenze:
                raise ValueError(f'Ausiliario originale senza valore {i} {v.name}')
            punti[i]=int(tuple(v.domain)[0])
    # Tutte le variabili diagnostiche sono calcolate in ordine di creazione.
    for derivazione in e.derivazioni:
        derivazione(punti)
    violati=set()
    for r in e.righe:
        if all(vero(g,punti) for g in r.guardie) and sum((1 if j==-1 else punti[j])*a for j,a in r.termini.items())+r.costante>0:
            violati.add(e.traccia[r.indice].famiglie[0])
    for nome,var in e.fam.items():
        punti[var.index]=int(nome in violati)
    verifica(e.m.proto,punti)
    return {'punti':punti,'secondi':0.0,'tempo_deterministico':0.0,'piatti':scelti},None


def compila_verifica(proto):
    """Copia i dati del proto una sola volta per controllare più punti."""
    domini=[(v.name,tuple(v.domain)) for v in proto.variables]
    righe=[]
    expr=lambda e:(e.offset,tuple(zip(e.vars,e.coeffs,strict=True)))
    for i,c in enumerate(proto.constraints):
        lit=tuple(c.enforcement_literal)
        if c.has_linear():
            dati=(tuple(zip(c.linear.vars,c.linear.coeffs,strict=True)),tuple(c.linear.domain));tipo='linear'
        elif c.has_lin_max():
            dati=(expr(c.lin_max.target),tuple(expr(e) for e in c.lin_max.exprs));tipo='lin_max'
        elif c.has_int_prod():
            dati=(expr(c.int_prod.target),tuple(expr(e) for e in c.int_prod.exprs));tipo='int_prod'
        elif c.has_int_div():
            dati=(expr(c.int_div.target),tuple(expr(e) for e in c.int_div.exprs));tipo='int_div'
        elif c.has_bool_or():
            tipo='bool_or';dati=tuple(c.bool_or.literals)
        elif c.has_bool_and():
            tipo='bool_and';dati=tuple(c.bool_and.literals)
        elif not str(c).strip():
            continue
        else:
            raise ValueError(f'Tipo da verificare non riconosciuto alla riga {i}')
        righe.append((i,lit,tipo,dati))
    return domini,righe


def verifica_compilata(compilato,punti):
    domini,righe=compilato
    if len(punti)!=len(domini):raise ValueError('Dimensione del punto errata')
    for i,((nome,d),v) in enumerate(zip(domini,punti,strict=True)):
        if type(v) is not int or not any(a<=v<=b for a,b in zip(d[::2],d[1::2])):
            raise ValueError(f'Valore fuori dal dominio: {i} {nome} {v}')
    val=lambda expr:expr[0]+sum(punti[j]*a for j,a in expr[1])
    for i,lit,tipo,dati in righe:
        if not all(vero(l,punti) for l in lit):continue
        if tipo=='linear':
            t,d=dati;v=sum(punti[j]*a for j,a in t);ok=any(a<=v<=b for a,b in zip(d[::2],d[1::2]))
        elif tipo=='lin_max':ok=val(dati[0])==max(val(e) for e in dati[1])
        elif tipo=='int_prod':ok=val(dati[0])==prod(val(e) for e in dati[1])
        elif tipo=='int_div':
            a,b=map(val,dati[1])
            if not b:raise ValueError(f'Divisione per zero alla riga {i}')
            ok=val(dati[0])==abs(a)//abs(b)*(1 if a*b>=0 else -1)
        elif tipo=='bool_or':ok=any(vero(l,punti) for l in dati)
        elif tipo=='bool_and':ok=all(vero(l,punti) for l in dati)
        if not ok:raise ValueError(f'Candidato viola la riga elastica {i} ({tipo})')
