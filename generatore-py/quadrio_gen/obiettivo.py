"""Preferenze del blocco 3, tutte morbide; nessun filtro di candidati."""
from math import ceil
from . import regole as R
from .modello import lin


def togli(w,modello):
    """Cancella obiettivo e definizioni che servono solo a lui. `modello` è w.m o un suo clone.

    Massimi e valori assoluti sulle somme di tutta la giornata costavano fino a 75 s di preparazione, oltre il limite di tempo.
    """
    modello.clear_objective()
    for i in w.vincoli_obiettivo:modello.proto.constraints[i].clear_lin_max()


def aggiungi(w):
    m=w.m;S=R.SCALA_NUTRIENTI;P=R.PESI_PREFERENZE
    w.ausiliari_obiettivo=[]
    def assoluto(nome,expr,limite,peso):
        d=m.new_int_var(0,limite,nome);w.vincoli_obiettivo.append(m.add_abs_equality(d,expr).index)
        w.objective.append(peso*d);w.ausiliari_obiettivo.append((d,expr,'abs'));return d
    for v in w.voci:
        if any(i['food_id'] in w.sgraditi for i in v.ricetta.ingredienti) or w.gruppi_quote[v.ricetta.riga['id']] in w.gruppi_non_graditi:w.objective.append(P['non_graditi']*v.scelta)
        w.objective.append(-P['salute']*float(v.ricetta.riga['health_score'])*v.scelta)
    for g in w.giorni_attivi:
        quota = w.quote_giorni[g]
        fibra_min = round(R.FIBRA_MIN_G*S*quota)
        vs=[v for v in w.voci if v.giorno==g]
        ns={k:[t for v in vs for t in v.nutrienti[k]] for k in ('kcal','proteine_g','fibra_g')}
        bounds={k:sum(abs(c)*list(v.proto.domain)[-1] for v,c in tt) for k,tt in ns.items()}
        bound=lambda k:bounds[k]
        target=round(w.protein_target*quota*S)
        assoluto(f'proteina_obiettivo_{g}',lin(ns['proteine_g'])-target,bound('proteine_g')+abs(target),P['proteine']/S)
        ft=m.new_int_var(0,max(fibra_min*R.FIBRA_G_KCAL.denominator,bound('kcal')*R.FIBRA_G_KCAL.numerator),f'fibra_target_{g}')
        c=m.add_max_equality(ft,[fibra_min*R.FIBRA_G_KCAL.denominator,lin(ns['kcal'])*R.FIBRA_G_KCAL.numerator]);w.vincoli_obiettivo.append(c.index);w.ausiliari_obiettivo.append((ft,[fibra_min*R.FIBRA_G_KCAL.denominator,lin(ns['kcal'])*R.FIBRA_G_KCAL.numerator],'max'))
        assoluto(f'fibra_obiettivo_{g}',lin(ns['fibra_g'])*R.FIBRA_G_KCAL.denominator-ft,bound('fibra_g')*R.FIBRA_G_KCAL.denominator+max(fibra_min*R.FIBRA_G_KCAL.denominator,bound('kcal')*R.FIBRA_G_KCAL.numerator),P['fibra']/(S*R.FIBRA_G_KCAL.denominator))
    scala = 28 if w.parziale else 2
    for gr,cons in w.quote_consigliate.items():
        target = round(scala*cons)
        assoluto(f'quota_obiettivo_{gr}',scala*sum(w.frequenze[gr])-target,14*scala+target,P['quote']/scala)
    for c in w.completi:w.objective.append(P['modelli']*c)
    for g in range(2,8):
        for p in ('pranzo','cena'):
            if (g-1,p) not in w.modelli or (g,p) not in w.modelli:continue
            for kind in ('unico','completo','secondo_contorno'):
                z=m.new_bool_var(f'rip_modello_{g}_{p}_{kind}')
                a=w.modelli[g-1,p][kind];b=w.modelli[g,p][kind]
                m.add_min_equality(z,[a,b]);w.objective.append(P['modelli']*z);w.ausiliari_obiettivo.append((z,[a,b],'min'))
