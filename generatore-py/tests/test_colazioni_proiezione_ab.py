from types import SimpleNamespace as NS
from ortools.sat.python import cp_model
from quadrio_gen.colazioni_proiezione_ab import aggiungi

def scenario(patterns,limit=2):
    m=cp_model.CpModel();rows=[];classes={};idx={}
    for day,pattern in enumerate(patterns,1):
        for kind,group in enumerate(['latte','cereali_colazione','frutta_fresca']):
            vv=[]
            for n in range(2):
                fid=f'{kind}:{n}';classes[fid]={'gruppo':group};x=m.new_bool_var(f'{day}:{fid}');idx[x.index]=x;vv.append(x)
                rows.append(NS(giorno=day,scelta=x,ricetta=NS(riga={'_ab_componente':fid})))
                m.add(x==int(n==pattern[kind]))
            m.add(sum(vv)==1)
    w=NS(componenti=rows,limite_colazioni=limit,catalogo=NS(classificazione=classes));aggiungi(w,m,idx);s=cp_model.CpSolver();s.parameters.num_search_workers=1;return s.solve(m)

def test_triplette_identiche_hanno_il_limite_corretto():
    assert scenario([(0,0,0)]*3)==cp_model.INFEASIBLE
    assert scenario([(0,0,0)]*3,3)==cp_model.OPTIMAL
    assert scenario([(0,0,0)]*4,3)==cp_model.INFEASIBLE

def test_stesso_latte_ammesso_se_le_colazioni_sono_diverse():
    patterns=[(0,0,0),(0,0,1),(0,1,0),(0,1,1),(0,0,0),(0,0,1),(0,1,0)]
    assert scenario(patterns)==cp_model.OPTIMAL
