"""Entrypoint del replay offline:nessuna rete,nessuna credenziale."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from quadrio_gen.main import blocca_rete
blocca_rete()
from quadrio_gen.servizio_ab import verifica_prove
try:
 r=json.load(sys.stdin);out=verifica_prove(r['piano'],r['profilo'],r['percorso_fotografia'],r['fotografia_sha256'])
except Exception as e:out={'ok':False,'motivo':type(e).__name__+': '+str(e)}
json.dump(out,sys.stdout,ensure_ascii=False)
