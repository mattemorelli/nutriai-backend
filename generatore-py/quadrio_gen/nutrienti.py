"""Grammi reali con un fattore unico; solo l'olio può scendere (decisione Matteo)."""
from fractions import Fraction as F
from .catalogo import CAMPI
from . import regole as R

# CREA, tabella 9.1, come in gruppi-porzioni.js. Solo per la presentazione.
_GRAMMI_PER_CUCCHIAIO_OLIO = F('9.2')

def ricostruisci(ricetta,porzione,catalogo,oli=None,avanzo=False):
    # porzione è il peso nominale prima della riduzione dell'olio.
    if isinstance(porzione,bool) or not isinstance(porzione,(int,float,F)) or porzione<=0:raise ValueError('Porzione non positiva')
    fattore=F(str(porzione))/ricetta.peso
    ingredienti=[];tot={k:0. for k in CAMPI};exact={k:F(0) for k in CAMPI}
    for i in ricetta.ingredienti:
        f=catalogo.foods[i['food_id']];gruppo=catalogo.classificazione[i['food_id']]['gruppo'];g=F(str(i['grams']))*fattore
        if gruppo=='olio' and oli is not None:
            real=F(str(oli[i['food_id']]))
            if real<0 or real>g:raise ValueError('Olio aumentato rispetto alla proporzione')
            g=real
        ns={k:f[v] for k,v in CAMPI.items()}
        for k in CAMPI:tot[k]+=float(g)*ns[k]/100;exact[k]+=g*F(str(ns[k]))/100
        ingrediente = {'food_id':f['id'],'nome':f.get('name_it') or f['name'],'stato':f.get('stato'),'grammi':float(g),'gruppo':gruppo,'categorie':catalogo.categorie.get(f['id'],[]),'nutrienti_100g':ns}
        if gruppo == 'olio':
            ingrediente['cucchiai'] = float(g / _GRAMMI_PER_CUCCHIAIO_OLIO)
        ingredienti.append(ingrediente)
    d=ricetta.riga
    out={'dish_id':d['id'],'nome':d['name'],'slot':d['meal_slot'],'porzione_g':sum(i['grammi'] for i in ingredienti),'minuti':0 if ricetta.pronto else d['prep_min'],'minuti_catalogo':d['prep_min'],'componente_pronto':ricetta.pronto,'avanzo':avanzo,'paese':d['paese'],'profilo':d['profilo'],'generico':d['paese'] in R.GENERICI,'ruoli_coperti':d.get('ruoli_coperti') or [],'gruppo_proteico':ricetta.gruppo_proteico,'ingredienti':ingredienti,'totali':tot}
    return out,exact
