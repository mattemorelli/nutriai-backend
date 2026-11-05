import copy
from fractions import Fraction as F
from types import SimpleNamespace as NS
import pytest
from ortools.sat.python import cp_model
from quadrio_gen.blocchi_ab import aggiungi, normalizza, riordina


def dish(rid='a'):
    return {'dish_id': rid, 'fattore_scala': {'numeratore': 1, 'denominatore': 1},
            'ingredienti': [{'food_id': 'food', 'grammi': 100}, {'food_id': 'oil', 'grammi': 2}]}


def fixture(blocks):
    m = cp_model.CpModel(); pasti = {}; voci = []
    for meal in ('colazione','pranzo','cena','spuntino_1'):
        vv = []
        for rid in ('a','b'):
            s = m.new_bool_var(meal+rid); q = m.new_int_var(0,2000,'q'+meal+rid); o = m.new_int_var(0,8000,'o'+meal+rid)
            m.add(q <= 2000*s); m.add(q >= 500*s); m.add(o <= 4*q)
            recipe = NS(riga={'id': rid}, ingredienti=({'food_id':'food','grams':100},{'food_id':'oil','grams':4}), peso=F(104))
            v = NS(giorno=1,pasto=meal,ricetta=recipe,scelta=s,fattore=q,oli={'oil':o}); vv.append(v); voci.append(v)
        m.add(sum(v.scelta for v in vv) <= 1 if meal.startswith('spuntino') else sum(v.scelta for v in vv) == 1)
        pasti[1,meal] = vv
    return NS(m=m,pasti=pasti,voci=voci,profilo={'bloccati':blocks},regola=lambda group,expr:m.add(expr))


def test_casella_preserva_quantita_olio_e_alternative_non_bloccate():
    block = {'giorno':1,'pasto':'pranzo','posizione':0,'piatto':dish()}; before = copy.deepcopy(block)
    w = fixture([block]); aggiungi(w); s = cp_model.CpSolver()
    assert s.solve(w.m) in (cp_model.FEASIBLE,cp_model.OPTIMAL)
    a,b = w.pasti[1,'pranzo']; assert s.value(a.scelta)==1 and s.value(b.scelta)==0
    assert s.value(a.fattore)==1000 and s.value(a.oli['oil'])==2000
    w.m.add(w.pasti[1,'cena'][1].scelta==1)
    assert s.solve(w.m) in (cp_model.FEASIBLE,cp_model.OPTIMAL) and block==before


def test_giorno_intero_non_aggiunge_piatti_ne_spuntini():
    block={'giorno':1,'pasti':[{'id':meal,'piatti':[dish()]}for meal in('colazione','pranzo','cena')]}
    w=fixture([block]); aggiungi(w); s=cp_model.CpSolver()
    assert s.solve(w.m) in (cp_model.FEASIBLE,cp_model.OPTIMAL)
    assert all(s.value(v.scelta)==0 for v in w.pasti[1,'spuntino_1'])
    for meal in('colazione','pranzo','cena'):
        a,b=w.pasti[1,meal]; assert s.value(a.scelta)==1 and s.value(b.scelta)==0 and s.value(a.fattore)==1000


def test_blocco_non_indebolisce_un_divieto_della_persona():
    w=fixture([{'giorno':1,'pasto':'pranzo','posizione':0,'piatto':dish()}])
    w.m.add(w.pasti[1,'pranzo'][0].scelta==0); aggiungi(w); s=cp_model.CpSolver()
    assert s.solve(w.m)==cp_model.INFEASIBLE


def test_ingredienti_contraddittori_non_vengono_corretti_silenziosamente():
    d=dish(); d['ingredienti'][0]['grammi']=101
    w=fixture([{'giorno':1,'pasto':'pranzo','posizione':0,'piatto':d}])
    with pytest.raises(ValueError,match='Grammi bloccati'):aggiungi(w)
    d=dish(); d['ingredienti'][1]['grammi']=5
    w=fixture([{'giorno':1,'pasto':'pranzo','posizione':0,'piatto':d}])
    with pytest.raises(ValueError,match='Olio bloccato'):aggiungi(w)


def test_riordina_la_posizione_senza_cambiare_piatti_e_grammi():
    a,b=dish('a'),dish('b'); before=copy.deepcopy([a,b])
    plan={'giorni':[{'giorno':1,'pasti':[{'id':'pranzo','piatti':[b,a]}]}]}
    rows,_=normalizza([{'giorno':1,'pasto':'pranzo','posizione':1,'piatto':b}]);riordina(plan,rows)
    assert plan['giorni'][0]['pasti'][0]['piatti']==before


@pytest.mark.parametrize('blocks',[None,[{'giorno':8,'pasti':[]}],[{'giorno':1,'pasti':[]}],
    [{'giorno':1,'pasto':'colazione','posizione':1,'piatto':dish()}],
    [{'giorno':1,'pasto':'pranzo','posizione':0,'piatto':dish()}]*2])
def test_blocchi_malformati_rifiutati(blocks):
    with pytest.raises(ValueError):normalizza(blocks)


def test_colazione_componibile_blocca_ogni_quantita_senza_farla_diventare_tre_piatti():
    import hashlib
    m=cp_model.CpModel(); foods={'milk':125,'base':30,'fruit':150}; vv=[]
    for fid,mass in foods.items():
        s=m.new_bool_var(fid);q=m.new_int_var(0,2000,'q'+fid)
        vv.append(NS(scelta=s,fattore=q,oli={},ricetta=NS(riga={'id':'componente:'+fid},peso=F(mass))))
    rid='colazione_composta:'+hashlib.sha256('|'.join(sorted(foods)).encode()).hexdigest()[:20]
    d={'dish_id':rid,'componenti_colazione':list(foods),'ingredienti':[{'food_id':fid,'grammi':mass}for fid,mass in foods.items()]}
    w=NS(m=m,pasti={(1,'colazione'):vv},profilo={'bloccati':[{'giorno':1,'pasto':'colazione','posizione':0,'piatto':d}]},regola=lambda group,expr:m.add(expr))
    aggiungi(w);s=cp_model.CpSolver();assert s.solve(m)==cp_model.OPTIMAL
    assert all(s.value(v.scelta)==1 and s.value(v.fattore)==1000 for v in vv)


def test_ricontrollo_indipendente_restituzione_rifiuta_grammi_cambiati_e_spuntini_extra():
    from quadrio_gen.blocchi_ab import verifica_piano
    meals=[{'id':meal,'piatti':[dish()]}for meal in('colazione','pranzo','cena')]
    blocks=[{'giorno':1,'pasti':copy.deepcopy(meals)}];plan={'giorni':[{'giorno':1,'pasti':meals}]}
    verifica_piano(plan,blocks)
    meals[0]['piatti'][0]['ingredienti'][0]['grammi']=101
    with pytest.raises(ValueError,match='grammi cambiati'):verifica_piano(plan,blocks)
    meals[0]['piatti'][0]['ingredienti'][0]['grammi']=100
    meals.append({'id':'spuntino_1','piatti':[dish('b')]})
    with pytest.raises(ValueError,match='giorno intero'):verifica_piano(plan,blocks)
