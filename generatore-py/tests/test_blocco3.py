"""Ricontrollo dei grammi e limiti del blocco 3, senza allentare F3/F5."""
import copy,json,hashlib
from fractions import Fraction as F
from pathlib import Path
import pytest
from quadrio_gen.catalogo import carica
from quadrio_gen.modello import Settimana
from quadrio_gen.formato import piano
from quadrio_gen.verifica_settimana import verifica
from quadrio_gen import regole as R

@pytest.fixture(scope='module')
def soluzione():
    root=Path(__file__).parents[2];foto=root/'banco/catalogo/2026-11-03-2F.json'
    cat=carica(foto,hashlib.sha256(foto.read_bytes()).hexdigest());p=next(p for p in json.loads((root/'banco/profili.json').read_text()) if p['id']=='P01')
    w=Settimana(cat,1500,p,101,50);scelte,esaurita,motivo,diag=w.risolvi()
    assert scelte is not None and not esaurita
    out=piano(cat,scelte,101,50,esaurita,motivo,diag,p,1500)
    return cat,p,w,scelte,out

def test_obiettivo_ha_tutte_le_preferenze_e_priorita_dichiarate(soluzione):
    _,_,w,_,_=soluzione
    valori=list(R.PESI_PREFERENZE.values());assert valori==sorted(valori,reverse=True) and len(valori)==7
    nomi={x.name for x in w.m.proto.variables}
    for nome in ['proteina_obiettivo_1','fibra_obiettivo_1','quota_obiettivo_formaggi','rip_modello_2_pranzo_unico']:assert nome in nomi

def test_ricontrollo_rifiuta_olio_sotto_minimo(soluzione):
    cat,p,w,scelte,_=soluzione;s=copy.deepcopy(scelte)
    for day in s:
        for n,(pasto,r,f,oli,avanzo) in enumerate(day):
            if oli:
                day[n]=(pasto,r,f,{fid:F(0) for fid in oli},avanzo)
                with pytest.raises(ValueError,match='olio minimo'):piano(cat,s,101,50,False,None,[],p,1500)
                return
    pytest.fail('La prova richiede una ricetta con olio')

def test_ricontrollo_rifiuta_nonoili_non_proporzionali(soluzione):
    cat,p,_,scelte,out=soluzione;out=copy.deepcopy(out)
    i=next(i for g in out['giorni'] for m in g['pasti'] for d in m['piatti'] for i in d['ingredienti'] if i['gruppo']!='olio');i['grammi']+=.001
    with pytest.raises(ValueError,match='non proporzionali'):verifica(cat,out,scelte,p)

def test_ricontrollo_rifiuta_olio_aumentato_e_porzione_diversa(soluzione):
    cat,p,_,scelte,out=soluzione
    altered=copy.deepcopy(out);altered['giorni'][0]['pasti'][0]['piatti'][0]['porzione_g']+=.001
    with pytest.raises(ValueError,match='somma grammi'):verifica(cat,altered,scelte,p)
    from quadrio_gen.nutrienti import ricostruisci
    r=next(r for day in scelte for _,r,_,oli,_ in day if oli)
    with pytest.raises(ValueError,match='Olio aumentato'):ricostruisci(r,r.peso,cat,{i['food_id']:F(str(i['grams']))+1 for i in r.oli})
