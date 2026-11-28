from types import SimpleNamespace as NS
from quadrio_gen.ab import metadati_nutrizionali

def prova(con_pane):
    dishes=[{'dish_id':'pp','ruoli_coperti':['proteina_principale','verdura'],'avanzo':False,'ingredienti':[{'food_id':'f','grammi':200}]}]
    recipes=[NS(riga={'id':'pp','freddo':True,'prep_min':8,'_ab_pronto_originale':False})]
    if con_pane:
        dishes.append({'dish_id':'pane','ruoli_coperti':['base_amidacea'],'avanzo':False,'ingredienti':[{'food_id':'f','grammi':50}]})
        recipes.append(NS(riga={'id':'pane','freddo':True,'prep_min':0,'_ab_pronto_originale':True}))
    out={'giorni':[{'pasti':[{'tipo':'pranzo','modello':'secondo_contorno','piatti':dishes}]}]}
    cat=NS(ricette=recipes,foods={'f':{}},fotografia={})
    return metadati_nutrizionali(out,cat,{'dieta':'onnivoro','kcal':2000})['giorni'][0]['pasti'][0]

def test_freddo_veloce_ha_anche_amido_oltre_a_proteina_e_verdura():
    assert prova(True)['modello']=='freddo_veloce'
    assert prova(False)['modello']=='secondo_contorno'
