"""Conseguenza booleana del limite sulle colazioni componibili.

La proiezione può perdere i codici interi del modello completo. Questi
vincoli le impediscono di suggerire tre(oquattro)triplette identiche.
Non limitano la ripetizione del singolo latte,cereale o frutto.
"""
from itertools import combinations


def aggiungi(w,m,idx):
    if not getattr(w,'componenti',None):
        return
    limit=w.limite_colazioni
    if limit not in(2,3):
        return
    byday={}
    for v in w.componenti:
        fid=v.ricetta.riga['_ab_componente']
        group=w.catalogo.classificazione[fid]['gruppo']
        kind='latte'if group in('latte','yogurt')else'base'if group in('cereali_colazione','fette_biscottate','biscotti_secchi')else'frutta'
        byday.setdefault(v.giorno,{}).setdefault(kind,{})[fid]=idx[v.scelta.index]
    equal={}
    days=sorted(byday)
    for a,b in combinations(days,2):
        same=[]
        for kind in('latte','base','frutta'):
            z=m.new_bool_var(f'ab_hint_stesso_{kind}_{a}_{b}')
            aa=byday[a].get(kind,{});bb=byday[b].get(kind,{})
            for fid in sorted(set(aa)&set(bb)):
                m.add(z>=aa[fid]+bb[fid]-1)
            same.append(z)
        z=m.new_bool_var(f'ab_hint_combo_{a}_{b}')
        m.add(z>=sum(same)-2)
        equal[a,b]=z
    for clique in combinations(days,limit+1):
        edges=[equal[a,b]for a,b in combinations(clique,2)]
        m.add(sum(edges)<=len(edges)-1)
