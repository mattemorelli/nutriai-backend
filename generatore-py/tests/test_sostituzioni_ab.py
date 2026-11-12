import copy
from types import SimpleNamespace as NS
import pytest
from ortools.sat.python import cp_model
from quadrio_gen.sostituzioni_ab import Sessione,firma,registra,esegui_richiesta,_SESSIONI


def fixture():
    m=cp_model.CpModel();s=m.new_bool_var('s');q=m.new_int_var(1000,1000,'q');m.add(s==1)
    v=NS(scelta=s,fattore=q,oli={},ricetta=NS(riga={'id':'a'}));solver=cp_model.CpSolver();solver.solve(m)
    plan={'giorni':[{'giorno':1,'pasti':[{'id':'pranzo','piatti':[{'dish_id':'a','ingredienti':[{'food_id':'f','grammi':100}]}]}]}]}
    w=NS(m=m,voci=[v],pasti={(1,'pranzo'):[v]},blocchi_applicati=[{'giorno':1,'pasto':'pranzo','posizione':0}])
    return w,solver,plan


def test_blocco_non_viene_rimosso_dalla_sostituzione_e_input_invariato():
    w,s,p=fixture();session=Sessione(w,s,p);before=copy.deepcopy(p)
    out=session.sostituisci(p,{'giorno':1,'pasto':'pranzo','posizione':0})
    assert out['esito']=='casella_bloccata'and out['proposte']==[]and p==before


def test_piano_manomesso_non_usa_la_sessione_di_un_altro_piano():
    w,s,p=fixture();session=Sessione(w,s,p);p['giorni'][0]['pasti'][0]['piatti'][0]['ingredienti'][0]['grammi']=101
    with pytest.raises(ValueError,match='diverso dalla sessione'):session.sostituisci(p,{'giorno':1,'pasto':'pranzo','posizione':0})


@pytest.mark.parametrize('cell',[{}, {'giorno':True,'pasto':'pranzo','posizione':0},{'giorno':1,'pasto':'pranzo','posizione':False},{'giorno':1,'pasto':'cena','posizione':0},{'giorno':2,'pasto':'pranzo','posizione':0}])
def test_casella_malformata_o_assente(cell):
    w,s,p=fixture()
    with pytest.raises(ValueError):Sessione(w,s,p).sostituisci(p,cell)


def test_cache_limitata_token_opachi_e_scadenza_esplicita():
    _SESSIONI.clear();w,s,p=fixture();tokens=[registra(w,s,p)for _ in range(10)]
    assert len(set(tokens))==10 and len(_SESSIONI)==8 and tokens[0]not in _SESSIONI
    assert esegui_richiesta({'sessione_sostituzioni':tokens[0]})['esito']=='sessione_scaduta'
    assert esegui_richiesta({'sessione_sostituzioni':{}})['esito']=='sessione_scaduta'
    _SESSIONI.clear()


def test_budget_non_puo_superare_la_riserva_per_due_secondi():
    w,s,p=fixture()
    with pytest.raises(ValueError,match='Budget'):Sessione(w,s,p).sostituisci(p,{'giorno':1,'pasto':'pranzo','posizione':0},budget=3)


def test_firma_resiste_al_passaggio_JSON_che_converte_100_float_in_100_intero():
    w,s,p=fixture();other=copy.deepcopy(p)
    other['giorni'][0]['pasti'][0]['piatti'][0]['ingredienti'][0]['grammi']=100.0
    assert firma(p)==firma(other)
    assert Sessione(w,s,p).sostituisci(other,{'giorno':1,'pasto':'pranzo','posizione':0})['esito']=='casella_bloccata'


def test_sessione_remota_riusa_il_processo_e_ferma_una_richiesta_bloccata():
    import subprocess
    import sys
    import time
    from quadrio_gen import sessioni_remote

    codice = """
import json,sys,time
for raw in sys.stdin:
    dati=json.loads(raw)
    if dati.get('blocca'):
        time.sleep(5)
    print(json.dumps({'esito':'alternative','proposte':[{'sessione_sostituzioni':'figlio'}]}),flush=True)
"""
    proc=subprocess.Popen([sys.executable,'-B','-c',codice],text=True,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    sessioni_remote.registra(proc,'radice')
    try:
        assert sessioni_remote.esegui('radice',{},time.monotonic()+1)['esito']=='alternative'
        start=time.monotonic()
        assert sessioni_remote.esegui('figlio',{'blocca':True},start+.20) is None
        assert time.monotonic()-start<.75 and proc.poll() is not None
    finally:
        sessioni_remote._chiudi_sessioni()
