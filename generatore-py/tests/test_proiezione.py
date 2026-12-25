"""J3: modello invariato, due conflitti nuovi e controprove integrali."""
import gc,time
import pytest
from ortools.sat.python import cp_model
from quadrio_gen.modello import Settimana
from quadrio_gen.modello_cp import ModelloCP
from quadrio_gen.certificato_energia import prepara as dati_limite,limite
from test_conflitti import catalogo,PROFILI,verifica_testimone


@pytest.mark.parametrize('diagnostica,gruppi',[(False,None),(True,{'porzioni','calorie','solo_italia'})])
def test_indicizzazione_non_cambia_un_solo_vincolo(catalogo,monkeypatch,diagnostica,gruppi):
    import quadrio_gen.modello as mod
    p=PROFILI['P01'];a=Settimana(catalogo,p['kcal'],p,101,diagnostica=diagnostica,gruppi_attivi=gruppi)
    monkeypatch.setattr(mod,'ModelloCP',cp_model.CpModel)
    b=Settimana(catalogo,p['kcal'],p,101,diagnostica=diagnostica,gruppi_attivi=gruppi)
    assert str(a.m.proto)==str(b.m.proto)
    assert all(not v.name or v.domain[0]==0 for v in a.m.proto.variables)
    del a,b;gc.collect()


@pytest.mark.parametrize('id',['P07','P34'])
def test_impossibili_calorici_minimi_con_testimoni_integrali(catalogo,monkeypatch,id):
    import quadrio_gen.conflitti as cf
    originale=cf.riduci;salvati=[]
    def cattura(w):
        risultato=originale(w);salvati.append(w);return risultato
    monkeypatch.setattr(cf,'riduci',cattura)
    p=PROFILI[id];inizio=time.perf_counter();w=Settimana(catalogo,p['kcal'],p,101)
    giorni,esaurita,motivo,diag=w.risolvi();tempo=time.perf_counter()-inizio
    assert giorni is None and esaurita is True
    assert motivo['conflitto']['minimo_dimostrato'] is True
    assert tempo<=30
    d=salvati[0];core=set(motivo['conflitto']['gruppi'])
    assert 'varieta_settimanale' in core
    for g in sorted(core):
        attivi=core-{g};s,st=cf.controlla(d,attivi)
        assert st in (cp_model.FEASIBLE,cp_model.OPTIMAL),(id,g,s.status_name(st))
        verifica_testimone(d,s,attivi)
        # Il limite aritmetico non può escludere un vero testimone.
        b=limite(d,dati_limite(d),attivi,tuple(w.certificato_energia['prezzi']))
        if b is not None:
            energia=sum(c*s.value(x) for v in d.voci for x,c in v.nutrienti['kcal'])
            from quadrio_gen import regole as R
            assert b*R.SCALA_NUTRIENTI>=energia*1000
    del w,d;gc.collect()


# P13 al posto di P25 dal 25/12: senza i piatti di soia, solo per chi evita il latte, P25 non basta più a questa fotografia di novembre.
@pytest.mark.parametrize('id,seme,target,esito',[('P07',101,152,'impossibile'),('P13',303,60,'piano')])
def test_riproducibilita_fra_processi_distinti(id,seme,target,esito):
    from test_generazione import avvia,richiesta
    p=PROFILI[id];req=richiesta(seme);req.update(profilo=p,kcal=p['kcal'],protein_g_min=target)
    a,b=avvia(req),avvia(req)
    for out in (a,b):
        assert out['esito']==esito
        if esito=='impossibile':
            assert out['ricerca_esaurita'] is True
            assert out['motivo']['minimo_dimostrato'] is True
            assert out['tempo_ms']<=30000
        else:
            assert len(out['giorni'])==7 and out['tempo_ms']<=10000
        del out['tempo_ms']
    assert a==b
