import copy
from types import SimpleNamespace as NS
import pytest
from quadrio_gen.riuso_ab import misure,non_peggiora
from quadrio_gen.ab import MICRO,AI

P={'sesso':'M','eta':30,'dieta':'onnivoro','kcal':200,'_protein_target':10}

def fixture():
    foods={fid:{'id':fid,'name':name,'name_it':name,'stato':'crudo','unita':unit,'peso_pezzo_g':piece,'free_sugar_g_100g':0,**{f:0 for f in [*MICRO,*AI]}}for fid,name,unit,piece in [('a','Mela','pezzi',200),('b','Pane integrale','confezione',500)]}
    cat=NS(foods=foods,classificazione={'a':{'gruppo':'frutta_fresca'},'b':{'gruppo':'pane'}},categorie={},ricette=[NS(riga={'id':'r','health_score':8.5})])
    plan={'giorni':[{'giorno':1,'pasti':[{'id':'colazione','piatti':[{'dish_id':'r','slot':'colazione','ingredienti':[{'food_id':'a','grammi':100},{'food_id':'b','grammi':50}]}]}],
            'totali':{'kcal':200,'proteine_g':10,'fibra_g':25,'sale_g':1,'saturi_g':1}}]}
    return plan,cat


def test_misura_alimenti_distinti_e_pezzi_sulla_spesa_della_famiglia():
    p,c=fixture();one=misure(p,c);two=misure(p,c,2)
    assert one['ingredienti_diversi']==2 and one['resto_nominale_pezzi_g']==100
    assert two['ingredienti_diversi']==2 and two['resto_nominale_pezzi_g']==0
    assert len(one['pezzi'])==1 # La confezione di pane non è un singolo pezzo da finire.


def test_peso_pezzo_mancante_non_diventa_un_risparmio_misurato():
    p,c=fixture();before=misure(p,c);c.foods['a']['peso_pezzo_g']=None;after=misure(p,c)
    assert after['grammi_pezzi_non_misurabili']==100
    assert not non_peggiora(before,after,P)


@pytest.mark.parametrize('field,delta',[('fibra_g',-1),('fv_g',-1),('proteine_g',-1),('sale_g',.1),('saturi_frazione',.01),('zuccheri_frazione',.01),('kcal',-1)])
def test_rifiuta_un_peggioramento_del_giorno(field,delta):
    p,c=fixture();before=misure(p,c);after=copy.deepcopy(before);after['giorni'][0][field]+=delta
    assert not non_peggiora(before,after,P)


@pytest.mark.parametrize('field,delta',[('salute_media',-.1),('integrali_frazione',-.1),('carni_trasformate_g',1),('carne_rossa_g',1)])
def test_rifiuta_peggioramenti_di_qualita(field,delta):
    p,c=fixture();before=misure(p,c);after=copy.deepcopy(before);after[field]+=delta
    assert not non_peggiora(before,after,P)


def test_non_perde_varieta_ne_copertura_verificabile_ne_micronutrienti():
    p,c=fixture();before=misure(p,c)
    for kind in ['varieta','ignoti','micro']:
        after=copy.deepcopy(before)
        if kind=='varieta':after['varieta_per_slot']['colazione']=0
        elif kind=='ignoti':after['percentuale_grammi_ignoti']['iodine_ug_100g']=1
        else:before['micronutrienti_noti']['calcium_mg_100g']=5000;after['micronutrienti_noti']['calcium_mg_100g']=4999
        assert not non_peggiora(before,after,P)


def test_il_piano_invariato_resta_sempre_un_esito_ammesso():
    p,c=fixture();before=misure(p,c);original=copy.deepcopy(before)
    assert non_peggiora(before,copy.deepcopy(before),P) and before==original
