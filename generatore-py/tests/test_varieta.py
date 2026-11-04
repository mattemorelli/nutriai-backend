"""Varietà: limiti, pane semplice, avanzi e gruppi diagnostici."""
from types import SimpleNamespace as NS
from fractions import Fraction as F
import pytest
from ortools.sat.python import cp_model
from quadrio_gen import regole as R
from quadrio_gen.varieta import aggiungi,verifica
from quadrio_gen.conflitti import riduci


def piano(giorni):return {'giorni':[{'giorno':g+1,'pasti':[{'piatti':[{'dish_id':id,'avanzo':avanzo} for id,avanzo in vv]}]} for g,vv in enumerate(giorni)]}

def test_due_preparazioni_passano_tre_no_avanzi_non_contano_settimana():
    verifica(piano([[('a',False)],[('a',False)]]))
    with pytest.raises(ValueError,match='settimanale'):verifica(piano([[('a',False)],[('a',False)],[('a',False)]]))
    verifica(piano([[('a',False)],[('a',True)],[('a',True)]]))

def test_doppione_giornaliero_rifiutato_anche_se_avanzo():
    verifica(piano([[('a',False),('b',False)]]))
    for avanzo in [False,True]:
        with pytest.raises(ValueError,match='giornaliera'):verifica(piano([[('a',False),('a',avanzo)]]))

def test_solo_cinque_pani_esenti_e_media03_pesi_obiettivo_invariati():
    assert len(R.PANE_SEMPLICE_ESCLUSO)==5
    for id in R.PANE_SEMPLICE_ESCLUSO:verifica(piano([[(id,False),(id,False)]]*7))
    for id in ['64be79c2-797d-45be-b728-cc9896e46c73','1ea88888-90e2-4b78-9e89-6c7982e21a4e']:
        with pytest.raises(ValueError):verifica(piano([[(id,False),(id,False)]]))
    assert R.TOLLERANZA_MEDIA==F(3,100) and R.TOLLERANZA_GIORNO==F(1,10)
    assert R.HINT_FRAZIONE_TARGET_ALTO==1 and R.HINT_FRAZIONE_TARGET_MOLTO_ALTO==1
    assert R.PESI_PREFERENZE=={'non_graditi':1e12,'proteine':1e9,'fibra':1e6,'quote':1e3,'modelli':1e2,'salute':10,'calorie':1}

@pytest.mark.parametrize('giorni,gruppo',[([1,2,3],'varieta_settimanale'),([1,1],'varieta_giornaliera')])
def test_gruppo_diagnostico_varieta_minimo_con_controprova(giorni,gruppo):
    m=cp_model.CpModel();a={g:m.new_bool_var(g) for g in ['varieta_settimanale','varieta_giornaliera']};voci=[]
    for n,g in enumerate(giorni):
        s=m.new_bool_var('piatto'+str(n));m.add(s==1);voci.append(NS(giorno=g,ricetta=NS(riga={'id':'a'},pronto=True),scelta=s))
    w=NS(m=m,assunzioni=a,voci=voci,cucina=set(range(1,8)),seme=101,profilo={'peso_kg':55,'altezza_cm':160,'dieta':'onnivoro','vincoli':[],'cena_min':40},kcal=F(1500),quote_limiti={})
    w.regola=lambda g,e:m.add(e).only_enforce_if(a[g]);aggiungi(w)
    motivo,prova=riduci(w)
    assert motivo['codice']=='vincoli_in_conflitto' and motivo['gruppi']==[gruppo] and motivo['minimo_dimostrato'] is True
    assert prova['controlli'][0]['stato'] in ['FEASIBLE','OPTIMAL'] and motivo['spiegazione']
