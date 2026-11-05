"""Cattura il piano iniziale soltanto per il confronto indipendente del banco."""
import copy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from quadrio_gen.main import blocca_rete,esegui
blocca_rete()
import quadrio_gen.riuso_ab as riuso
original=riuso.ottimizza
captured={}

def capture(w,solver,base,deadline,budget=2.5):
    captured['prima']=copy.deepcopy(base)
    return original(w,solver,base,deadline,budget)

riuso.ottimizza=capture
request=json.load(sys.stdin);request['riuso_ingredienti']=True;request['prepara_sostituzioni']=False
out=esegui(request)
json.dump({'prima':captured.get('prima'),'dopo':out},sys.stdout,ensure_ascii=False,allow_nan=False,separators=(',',':'))
sys.stdout.write('\n')
