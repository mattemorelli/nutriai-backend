from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from analisi_candidati import analizza
from elastico import ab,blocca_rete,costruisci
from modello_elastico import Elastico
from punto_iniziale import punto_semplice, verifica
blocca_rete()
import argparse
parser=argparse.ArgumentParser(description='Prepara tutti i candidati senza eseguire CP-SAT')
parser.add_argument('richieste',type=Path)
parser.add_argument('precedente',type=Path)
parser.add_argument('destinazione',type=Path)
args=parser.parse_args()
d=args.destinazione.resolve(); d.mkdir(parents=True,exist_ok=True)
casi=json.loads(args.richieste.read_text())
porzioni=json.loads((args.precedente/'porzioni.json').read_text())
(d/'porzioni.json').write_text(json.dumps(porzioni,ensure_ascii=False))
indice=analizza(casi,args.precedente,porzioni,d)
manifest=[]
for caso in casi:
 req=caso['richiesta']; nome=req['profilo']['id']; directory=d/nome;directory.mkdir(exist_ok=True)
 w,tr,ids=costruisci(req,caso['gradino'])
 with ab.contesto(w.profilo,caso['gradino'],ids):
  e=Elastico(w,tr,porzioni)
  if nome in indice:
   c=json.loads(Path(indice[nome]).read_text());verifica(e.m.proto,c['punti'])
  else:
   c,conflitto=punto_semplice(e)
   if conflitto:
    raise ValueError(f'Nessun piatto ammesso per le scelte: {nome} {conflitto}')
  gruppi,score,obj=e.risultato(c['punti']);c.update(famiglie=len(gruppi),score=score,obiettivo_ricostruito=obj,violazioni=gruppi)
  if any(v is None for v in c['punti']):raise ValueError('Candidato incompleto')
  (directory/'candidato-00000.json').write_text(json.dumps(c,ensure_ascii=False))
  for i,n in enumerate(c['punti']):e.m.add_hint(e.m.get_int_var_from_proto_index(i),n)
  e.m.export_to_file(str(directory/'modello.pbtxt'))
  r={'caso':nome,'step':caso['gradino'],'richiesta':req,'peso':e.peso,'variabili':len(c['punti']),'famiglie_iniziali':len(gruppi)}
  (directory/'meta.json').write_text(json.dumps(r,ensure_ascii=False));manifest.append(r)
  print(json.dumps({'preparato':nome,'famiglie':len(gruppi),'obiettivo':obj}),flush=True)
(d/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False))
