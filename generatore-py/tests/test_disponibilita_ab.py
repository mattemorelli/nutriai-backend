from types import SimpleNamespace
from ortools.sat.python import cp_model
from quadrio_gen.disponibilita_ab import aggiungi

GROUPS=['solo_italia','avanzi_giorni_senza_cucina','ripetizioni']
def fixture(cooking,ready,foreign=0):
 m=cp_model.CpModel();aa={g:m.new_bool_var(g)for g in GROUPS}
 def reg(groups,expr):m.add(expr).only_enforce_if([aa[g]for g in groups])
 recipes=[SimpleNamespace(pronto=True,riga={'id':str(i),'meal_slot':'secondo','ruoli_coperti':['proteina_principale'],'mercati':['it'],'paese':'italia','profilo':'neutro'})for i in range(ready)]
 recipes.extend([SimpleNamespace(pronto=True,riga={'id':'foreign'+str(i),'meal_slot':'secondo','ruoli_coperti':['proteina_principale'],'mercati':['fr'],'paese':'francia','profilo':'mediterraneo'})for i in range(foreign)])
 w=SimpleNamespace(m=m,cucina=set(cooking),catalogo=SimpleNamespace(ricette=recipes),pasti={(g,p):[]for g in range(1,8)for p in('pranzo','cena')},conseguenza=reg)
 return w,aa

def test_lungo_intervallo_senza_cucina_usa_tutte_e_sole_le_premesse_necessarie():
 w,aa=fixture([1],2,foreign=8);r=aggiungi(w);assert r['giorni_senza_preparazioni_valide']==[4,5,6,7]and r['pasti_principali_richiesti']==8 and r['capacita_massima_pronti_italiani']==2
 for removed in [None,*GROUPS]:
  w.m.clear_assumptions();w.m.add_assumptions([a if k!=removed else a.Not()for k,a in aa.items()]);status=cp_model.CpSolver().solve(w.m)
  assert status==(cp_model.INFEASIBLE if removed is None else cp_model.OPTIMAL)

def test_non_aggiunge_una_contraddizione_quando_cucina_o_catalogo_bastano():
 w,_=fixture([1,3,5],2);assert aggiungi(w)is None
 w,_=fixture([1],8);assert aggiungi(w)['contraddizione']is False


def test_conflitto_globale_non_richiede_il_filtro_italiano():
 w,aa=fixture([1],2);r=aggiungi(w);assert r['premesse']==['avanzi_giorni_senza_cucina','ripetizioni']
 w.m.add_assumptions([aa['solo_italia'].Not(),aa['avanzi_giorni_senza_cucina'],aa['ripetizioni']])
 assert cp_model.CpSolver().solve(w.m)==cp_model.INFEASIBLE
