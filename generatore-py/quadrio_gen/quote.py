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
    scelte=[v for v in profilo.get('vincoli',[]) if v.get('categoria') and not v.get('alimento')]
    azzerati=[gr for gr in limiti if gr not in esenti and any(v['categoria']==gr for v in scelte)]
    for gr in azzerati:
        limiti[gr]=(0,limiti[gr][1])
        if gr!='legumi' and any(v['categoria']==gr and v.get('tipo') in ('allergia','intolleranza','altro') for v in scelte):
            consigliate['legumi']+=consigliate[gr];consigliate[gr]=0
    non_graditi=[gr for gr in azzerati if any(v['categoria']==gr and v.get('tipo')=='non_gradito' and v.get('severita')=='preferibile' for v in scelte)]
    if 'calendario' in profilo:
        from .calendario import da_profilo
        cal = da_profilo(profilo)
        if cal.parziale:
            # Un «non gradito» leggero azzera solo il minimo, come nelle settimane complete.
            for gr in set(azzerati) - set(non_graditi):
                limiti[gr] = (0, 0)
                consigliate[gr] = 0
            limiti, consigliate = proporziona(limiti, consigliate, cal.N, profilo.get('inizio_settimana'))
    return limiti,consigliate,esenti,non_graditi


def sgraditi(catalogo,profilo):
    food=set();cats=set()
    for v in profilo.get('vincoli',[]):
        if v.get('tipo')!='non_gradito' or v.get('severita')!='preferibile':continue
        if v.get('alimento'):food.add(v['alimento'])
        if v.get('categoria'):cats.add(v['categoria'])
    cats|={c2 for c in list(cats) for c2 in R.CONTENUTE.get(c,[])}
    return food|{fid for fid,cc in catalogo.categorie.items() if cats.intersection(cc)}


def proporziona(limiti, consigliate, n, inizio):
    """Resti maggiori sui minimi, con rotazione settimanale dei pari merito."""
    from datetime import date
    from fractions import Fraction
    from math import ceil

    if n == 0:
        return {}, {}
    scala = Fraction(n, 14)
    minimi = {gr: lo*n//14 for gr, (lo, _) in limiti.items()}
    mancanti = (sum(lo*n for lo, _ in limiti.values())+7)//14 - sum(minimi.values())
    settimana = (date.fromisoformat(inizio) if inizio else date.today()).toordinal() // 7
    for resto in range(13, 0, -1):
        pari = [gr for gr, (lo, hi) in limiti.items()
                if lo*n % 14 == resto and (hi is None or minimi[gr] < ceil(hi*scala))]
        if not pari or not mancanti:
            continue
        turno = settimana % len(pari)
        for gr in (pari[turno:] + pari[:turno])[:mancanti]:
            minimi[gr] += 1
            mancanti -= 1
    return ({gr: (minimi[gr], None if hi is None else min(hi, ceil(hi*scala)))
             for gr, (_, hi) in limiti.items()},
            {gr: valore*scala for gr, valore in consigliate.items()})
