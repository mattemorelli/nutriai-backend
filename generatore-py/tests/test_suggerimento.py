import hashlib,json
import pytest
from pathlib import Path
from quadrio_gen.catalogo import carica
from quadrio_gen.modello import Settimana
from quadrio_gen.suggerimento import prepara


@pytest.mark.parametrize('identificativo',['P01','P34','P30'])
def test_suggerimento_non_cambia_variabili_vincoli_o_candidati(identificativo):
    root=Path(__file__).parents[2]
    foto=root/'banco/catalogo/2026-11-03-2F.json'
    profilo=next(p for p in json.loads((root/'banco/profili.json').read_text()) if p['id']==identificativo)
    cat=carica(foto,hashlib.sha256(foto.read_bytes()).hexdigest())
    w=Settimana(cat,profilo['kcal'],profilo,101)
    prima=str(w.m.proto)
    candidati=[(v.giorno,v.pasto,v.ricetta.riga['id']) for v in w.voci]
    valori=prepara(w)
    assert valori is not None
    assert set(valori)==set(range(len(w.m.proto.variables)))
    for i,valore in valori.items():
        dominio=list(w.m.proto.variables[i].domain)
        assert any(dominio[j]<=valore<=dominio[j+1] for j in range(0,len(dominio),2))
    assert str(w.m.proto)==prima
    assert candidati==[(v.giorno,v.pasto,v.ricetta.riga['id']) for v in w.voci]

    if identificativo=='P34':assert w.suggerimento_debug['riparazioni_due_portate']>0

    if identificativo=='P30':
        senza_preferenza={**profilo,'vincoli':[]}
        assert [r.riga['id'] for r in cat.ammesse(profilo)]==[r.riga['id'] for r in cat.ammesse(senza_preferenza)]
