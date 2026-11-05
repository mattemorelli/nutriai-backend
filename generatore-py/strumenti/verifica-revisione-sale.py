"""Seconda verifica della revisione,senza importare il costruttore."""
import hashlib,json
from decimal import Decimal as D
from pathlib import Path
root=Path('/Users/matte/Progetti/nutriai-backend');work=Path('/Users/matte/Documents/Codex/2026-11-04/per-x20/work')
basepath=root/'banco/catalogo/2026-11-05-2G.json';raw=basepath.read_bytes();base=json.loads(raw);report=json.loads((root/'generatore-py/fase-A/revisione-sale-AB.json').read_text());dest=root/report['fotografia'];data=dest.read_bytes();new=json.loads(data);errors=[]
def check(ok,why):
 if not ok:errors.append(why)
check(hashlib.sha256(raw).hexdigest()==report['origine_sha256']=='7ba148722646a918a3bd7423fbab417394f02eda1aa2ab8fd72fa3bd7ee34e69','Originale2G cambiata');check(hashlib.sha256(data).hexdigest()==report['fotografia_sha256'],'Hash revisione errato');check((root/'banco/backup/2G-prima-revisione-sale.json').read_bytes()==raw,'Backup non identico')
for table in base['tabelle']:
 if table!='foods':check(base['tabelle'][table]==new['tabelle'][table],'Tabella estranea modificata:'+table)
B={f['id']:f for f in base['tabelle']['foods']['righe']};N={f['id']:f for f in new['tabelle']['foods']['righe']};check(B.keys()==N.keys(),'Alimenti aggiunti o cancellati');changes={}
for c in report['modifiche']:changes.setdefault(c['food_id'],{})[c['campo']]=c
for fid,b in B.items():
 n=N[fid];allowed=set(changes.get(fid,{}))
 if 'salt_100g'in allowed:allowed|={'salt_100g_stimato','salt_100g_fonte'}
 if fid=='lupini_pronti_it':allowed|={'escluso_dati_non_verificabili','macro_non_verificabili'}
 if'componente_colazione'in allowed:allowed.add('componente_colazione_motivo')
 check({k:v for k,v in b.items()if k not in allowed}=={k:v for k,v in n.items()if k not in allowed},'Campo estraneo modificato:'+fid)
 for field,c in changes.get(fid,{}).items():check(b.get(field)==c['prima']and n.get(field)==c['dopo'],'Manifesto diverso:'+fid+'/'+field)
U={str(x['fdcId']):x for x in json.loads((work/'fonti/usda-index.json').read_text())}
for c in report['modifiche']:
 if c['campo']!='salt_100g'or c['dopo']is None:continue
 code=c['provenienza']['codice_origine'];v=U[code]['nutrients']['1093'];check(v['unit'].lower()=='mg','Unità sodio diversa:'+code);check(D(str(c['dopo']))==D(str(v['amount']))*D('2.5')/1000,'Conversione errata:'+code)
check(N['lupini_pronti_it']['salt_100g']is None and N['lupini_pronti_it']['escluso_dati_non_verificabili']is True,'Sale salamoia inventato')
check(new['origine_offline']['copertura_micronutrienti']==base['origine_offline']['copertura_micronutrienti'],'Copertura micronutrienti cambiata');check(new['origine_offline']['database_modificato']is False,'Flag non offline');check(sum(bool(f.get('componente_colazione'))for f in N.values())==54,'Componenti non54')
for file,h in json.loads((root/'banco/congelamento-AB.json').read_text())['sha256'].items():check(hashlib.sha256((root/file).read_bytes()).hexdigest()==h,'R1violata:'+file)
out={'ok':not errors,'errori':errors,'verifica_indipendente':True,'fonte_sodio':'USDA SR Legacy2018-04,archivio completo originale','fotografia_sha256':hashlib.sha256(data).hexdigest(),'originale_2G_identica':True,'database_contattato':False,'modifiche_verificate':len(report['modifiche']),'r1_immutata':not any(x.startswith('R1')for x in errors)}
(root/'generatore-py/fase-A/verifica-indipendente-revisione-sale.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps(out));raise SystemExit(0 if out['ok']else 1)
