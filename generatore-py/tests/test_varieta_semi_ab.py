import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('varieta_semi',Path(__file__).resolve().parents[1]/'strumenti/verifica-varieta-AB.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def test_confronto_conservativo_anche_se_il_numero_di_principali_cambia():
 a=set(range(14));b=set(range(8))|set(range(20,28))
 r=m.confronta(a,b);assert r['diversi_B']==.5 and r['diversi_A']<.5 and not r['passa']
 assert m.confronta(set(range(14)),set(range(7))|set(range(20,29)))['passa']
 assert not m.confronta(set(range(14)),set(reversed(range(14))))['passa']

def test_menu_incompleto_non_diventa_test_di_varieta_superato():
 r={'profili':[{'id':'X'}],'generazioni':[{'profilo':'X','seme':101,'valutazione':{'esito':'PASSA'},'piano':{'tempo_ms':1000,'esito':'piano','giorni':[]}}],'riepilogo':{'non_eseguiti':0,'parziali':1}}
 out=m.misura(r);assert out['passano']==0 and out['non_verificabili']==1 and out['banco_parziale']
