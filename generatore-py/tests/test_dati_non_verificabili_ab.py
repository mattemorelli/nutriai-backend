import copy,json,hashlib
from pathlib import Path
from decimal import Decimal as D
import pytest
from quadrio_gen.catalogo import Catalogo,carica
ROOT=Path(__file__).resolve().parents[2]

def test_macro_ignoto_escluso_solo_con_motivo_esplicito_senza_mutare_foto():
 f={'id':'x','name':'x','name_it':'x','stato':'cotto','kcal_100g':100,'protein_100g':5,'sat_fat_100g':0,'salt_100g':None,'fibre_100g':5,'escluso_dati_non_verificabili':True,'macro_non_verificabili':{'salt_100g':{'motivazione':'Il prodotto in salamoia non coincide con la fonte senza sale.'}}}
 d={'id':'r','name':'r','meal_slot':'secondo','prep_min':5};foto={'tabelle':{k:{'righe':v}for k,v in {'foods':[f],'dishes':[d],'dish_ingredients':[{'dish_id':'r','food_id':'x','grams':100}],'categorie_alimenti':[]}.items()}};before=copy.deepcopy(foto)
 cat=Catalogo(foto,{'x':{'gruppo':'legumi','gruppo_regex':'legumi'}});assert cat.ricette==[]and len(cat.ricette_non_verificabili)==1 and foto==before
 f['macro_non_verificabili']={}
 with pytest.raises(ValueError,match='non giustificata'):Catalogo(foto,{'x':{'gruppo':'legumi'}})
 f['escluso_dati_non_verificabili']=False
 with pytest.raises(ValueError,match='salt_100g'):Catalogo(foto,{'x':{'gruppo':'legumi'}})

def test_revisione_sale_fonti_ufficiali_e_originale_conservato():
 base=ROOT/'banco/catalogo/2026-11-05-2G.json';assert hashlib.sha256(base.read_bytes()).hexdigest()=='7ba148722646a918a3bd7423fbab417394f02eda1aa2ab8fd72fa3bd7ee34e69'
 report=json.loads((ROOT/'generatore-py/fase-A/revisione-sale-AB.json').read_text());file=ROOT/report['fotografia'];cat=carica(file,report['fotografia_sha256']);f=cat.foods;sources=json.loads((ROOT/'generatore-py/fase-A/fonti-sale-USDA-AB.json').read_text())['schede']
 for row in report['modifiche']:
  if row['campo']!='salt_100g'or row['dopo']is None:continue
  pr=row['provenienza'];na=sources[pr['codice_origine']]['sodio']['amount'];assert D(str(row['dopo']))==D(str(na))*D('2.5')/1000
  assert f[row['food_id']]['salt_100g']==row['dopo']
 assert f['lupini_pronti_it']['salt_100g']is None and cat.ricette_non_verificabili
 assert not any(i['food_id']=='lupini_pronti_it'for r in cat.ricette for i in r.ingredienti)
 assert sum(bool(v.get('componente_colazione'))for v in f.values())==54
