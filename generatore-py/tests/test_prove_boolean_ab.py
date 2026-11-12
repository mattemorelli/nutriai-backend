import time
from types import SimpleNamespace
from ortools.sat.python import cp_model
from quadrio_gen import prove_boolean_ab as B

def fixture(monkeypatch,groups=('solo_italia','avanzi_giorni_senza_cucina')):
 m=cp_model.CpModel();x=m.new_bool_var('x');aa={k:m.new_bool_var(k)for k in groups};m.add(x==1).only_enforce_if(aa[groups[0]]);m.add(x==0).only_enforce_if(aa[groups[1]])
 w=SimpleNamespace(m=m,assunzioni=aa,voci=[],profilo={})
 def projection(d):
  z=d.m.clone();z.clear_assumptions();return z,{i:z.get_int_var_from_proto_index(i)for i in range(len(z.proto.variables))}
 monkeypatch.setattr(B,'costruisci_proiezione',projection);return w

def test_nucleo_puro_riconfermato_con_controprove_integrali(monkeypatch):
 w=fixture(monkeypatch);p=B.certifica(w,101,0,time.monotonic()+5)
 assert p['status']=='INFEASIBLE'and p['minimo_dimostrato']is True
 assert set(p['nucleo'])=={'solo_italia','avanzi_giorni_senza_cucina'}
 assert p['persistente_fino_al_passo']==B.ultimo_passo(w.profilo)
 assert len(p['controprove'])==2 and all(x['status']in('OPTIMAL','FEASIBLE')for x in p['controprove'])

def test_non_usa_il_percorso_invariante_per_nutrienti_o_budget_scaduto(monkeypatch):
 w=fixture(monkeypatch,('solo_italia','calorie'))
 assert B.certifica(w,101,0,time.monotonic()+5)is None
 assert B.certifica(w,101,0,time.monotonic()-1)is None
