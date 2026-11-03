import hashlib,json
from pathlib import Path
from quadrio_gen.catalogo import carica
from quadrio_gen.modello import Settimana
from quadrio_gen.suggerimento import prepara


def test_suggerimento_non_cambia_variabili_vincoli_o_candidati():
    root=Path(__file__).parents[2]
    foto=root/'banco/catalogo/2026-11-03-2F.json'
    profilo=next(p for p in json.loads((root/'banco/profili.json').read_text()) if p['id']=='P01')
    cat=carica(foto,hashlib.sha256(foto.read_bytes()).hexdigest())
    w=Settimana(cat,1500,profilo,101)
    prima=str(w.m.proto)
    candidati=[(v.giorno,v.pasto,v.ricetta.riga['id']) for v in w.voci]
    valori=prepara(w)
    assert valori is not None
    assert set(valori)==set(range(len(w.m.proto.variables)))
    assert str(w.m.proto)==prima
    assert candidati==[(v.giorno,v.pasto,v.ricetta.riga['id']) for v in w.voci]
