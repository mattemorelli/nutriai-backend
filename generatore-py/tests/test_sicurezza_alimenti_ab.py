from types import SimpleNamespace as NS
from ortools.sat.python import cp_model
from quadrio_gen.sicurezza_alimenti_ab import aggiungi

def solve(rows):
    m=cp_model.CpModel();voci=[]
    for n,(day,g,q,fid)in enumerate(rows):
        factor=m.new_int_var(q,q,'q'+str(n))
        voci.append(NS(giorno=day,fattore=factor,ricetta=NS(ingredienti=({'food_id':fid,'grams':g},))))
    foods={'lino':{'name_it':'Semi di lino'},'olio':{'name_it':'Olio di lino'},'girasole':{'name_it':'Semi di girasole'},'olio_en':{'name':'Flaxseed oil'}}
    w=NS(m=m,voci=voci,catalogo=NS(foods=foods),regola=lambda group,expr:m.add(expr))
    aggiungi(w);s=cp_model.CpSolver();s.parameters.num_search_workers=1;return s.solve(m)

def test_lino_sommato_fra_pasti_con_quantita_esatte():
    assert solve([(1,10,1000,'lino'),(1,5,1000,'lino')])==cp_model.OPTIMAL
    assert solve([(1,10,1000,'lino'),(1,5.001,1000,'lino')])==cp_model.INFEASIBLE
    assert solve([(1,10,2000,'lino')])==cp_model.INFEASIBLE

def test_limite_giornaliero_non_settimanale_e_non_su_olio_o_altri_semi():
    assert solve([(1,15,1000,'lino'),(2,15,1000,'lino'),(1,30,1000,'girasole'),(1,30,1000,'olio'),(1,30,1000,'olio_en')])==cp_model.OPTIMAL
