"""Quote CREA 2018, pp. 130-132; decisione di progetto, 3 novembre 2026."""
from . import regole as R


def gruppo(r,catalogo):
    valori=sorted(((catalogo.foods[i['food_id']]['protein_100g']*i['grams']/100,i['food_id']) for i in r.ingredienti),key=lambda x:-x[0])
    if valori:
        p,fid=valori[0]
        if p>0 and (p>=R.ANCORA_G or p/sum(x[0] for x in valori)>=R.ANCORA_FRAZIONE):
            if catalogo.classificazione[fid]['gruppo'] in R.GRUPPI_FORMAGGI:return 'formaggi'
    return None if r.gruppo_proteico=='formaggio' else r.gruppo_proteico


def assetto(profilo):
    kcal=profilo['kcal'];col=0 if kcal<1750 else 1 if kcal<=2250 else 2
    limiti=dict(R.QUOTE);consigliate={gr:vv[col] for gr,vv in R.FREQUENZE_CONSIGLIATE.items()}
    dieta=set(R.DIETE.get(profilo['dieta'],[]));dieta|={c2 for c in list(dieta) for c2 in R.CONTENUTE.get(c,[])}
    categorie=dict(R.GRUPPI_PROTEICI)|{'formaggi':['latticini']}
    esenti=[gr for gr in limiti if all(c in dieta for c in categorie[gr])]
    for gr in esenti:
        if gr in ('carne_rossa','carne_bianca','pesce'):consigliate['legumi']+=consigliate[gr]
        consigliate[gr]=0;limiti[gr]=(0,0)
    cats={v['categoria'] for v in profilo.get('vincoli',[]) if v.get('tipo')=='non_gradito' and v.get('severita')=='preferibile' and v.get('categoria') and not v.get('alimento')}
    cats|={c2 for c in list(cats) for c2 in R.CONTENUTE.get(c,[])}
    azzerati=[gr for gr in limiti if gr not in esenti and (gr in cats or all(c in cats for c in categorie[gr]))]
    for gr in azzerati:limiti[gr]=(0,limiti[gr][1])
    return limiti,consigliate,esenti,azzerati


def sgraditi(catalogo,profilo):
    food=set();cats=set()
    for v in profilo.get('vincoli',[]):
        if v.get('tipo')!='non_gradito' or v.get('severita')!='preferibile':continue
        if v.get('alimento'):food.add(v['alimento'])
        if v.get('categoria'):cats.add(v['categoria'])
    cats|={c2 for c in list(cats) for c2 in R.CONTENUTE.get(c,[])}
    return food|{fid for fid,cc in catalogo.categorie.items() if cats.intersection(cc)}
