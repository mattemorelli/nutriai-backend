"""Nucleo di conflitto CP-SAT, ridotto per inclusione e corredato di prove."""
from ortools.sat.python import cp_model
from . import regole as R


def controlla(w,gruppi):
    """Gli altri gruppi sono spenti esplicitamente; struttura sempre attiva."""
    w.m.clear_assumptions()
    w.m.add_assumptions([v if g in gruppi else v.Not() for g,v in w.assunzioni.items()])
    s=cp_model.CpSolver();s.parameters.num_search_workers=R.WORKERS
    s.parameters.random_seed=w.seme%2147483648
    s.parameters.max_deterministic_time=R.DIAGNOSI_BUDGET_DETERMINISTICO
    s.parameters.cp_model_presolve=False;s.parameters.linearization_level=2 if 'calorie' in gruppi else 0
    s.parameters.cp_model_probing_level=0;s.parameters.symmetry_level=0
    status=s.solve(w.m)
    if status==cp_model.MODEL_INVALID:raise ValueError('Modello diagnostico non valido: '+s.solution_info())
    return s,status


def frase(w,g):
    from .modello import proteine_minime
    scelte=[w.profilo.get('dieta','onnivoro')]+[f"{v.get('tipo','scelta').replace('_',' ')} {R.NOMI_CATEGORIE.get(v.get('categoria'),v.get('categoria') or v.get('alimento'))}" for v in w.profilo.get('vincoli',[])]
    dati={'scelte':', '.join(scelte),'kcal':float(w.kcal),'proteine':round(float(proteine_minime(w.profilo)),3),'cena_min':w.profilo['cena_min'],'senza_cucina':', '.join(R.NOMI_GIORNI[g-1] for g in range(1,8) if g not in w.cucina) or 'nessuno'}
    if g.startswith('quota_'):
        gr,lim=g[len('quota_'):].rsplit('_',1);dati['gruppo']=gr.replace('_',' ');dati['limite']=w.quote_limiti[gr][0 if lim=='min' else 1];dati['pasti']='un pasto' if dati['limite']==1 else str(dati['limite'])+' pasti'
        return R.FRASI_CONFLITTO['quota_'+lim].format(**dati)
    return R.FRASI_CONFLITTO[g].format(**dati)


def riduci(w):
    solver,status=controlla(w,set(w.assunzioni))
    if status!=cp_model.INFEASIBLE:raise ValueError('Diagnosi completa non confermata: '+solver.status_name(status))
    ids={v.index:g for g,v in w.assunzioni.items()}
    nucleo=[ids[i] for i in solver.sufficient_assumptions_for_infeasibility()]
    originale=list(nucleo);prove=[];sconosciuti=[]
    for g in list(nucleo):
        s,st=controlla(w,set(nucleo)-{g})
        prove.append({'tolto':g,'gruppi_attivi':[x for x in nucleo if x!=g],'stato':s.status_name(st),'tempo_deterministico':s.deterministic_time})
        if st==cp_model.INFEASIBLE:nucleo.remove(g)
        elif st not in (cp_model.FEASIBLE,cp_model.OPTIMAL):sconosciuti.append(g)
    spiegazione=[frase(w,g) for g in nucleo]
    if not nucleo:spiegazione=['Il catalogo non contiene le portate necessarie per comporre i pasti richiesti.']
    if sconosciuti:spiegazione.append('Insieme non dimostrato minimo: alcune controprove non sono concluse.')
    motivo={'codice':'vincoli_in_conflitto','gruppi':nucleo,'minimo_dimostrato':not sconosciuti,'spiegazione':spiegazione}
    return motivo,{'nucleo_iniziale':originale,'controlli':prove,'budget_deterministico_per_controllo':R.DIAGNOSI_BUDGET_DETERMINISTICO,'variabili':len(w.m.proto.variables)}


def spiega(w):
    from .modello import Settimana
    d=Settimana(w.catalogo,w.kcal,w.profilo,w.seme,w.protein_target,diagnostica=True,quote_limiti=w.quote_limiti)
    return riduci(d)


def conseguenze_disponibilita(w):
    """Limiti ridondanti sulle ricette, guardati da tutte le loro premesse."""
    from .metadati import minuti_pasto,pranzo_fuori_il
    def ok(v,filtri):
        d=v.ricetta.riga
        return not (
            'scelte_utente' in filtri and any(i['food_id'] in w.vietati for i in v.ricetta.ingredienti) or
            'solo_italia' in filtri and not ('it' in (d.get('mercati') or []) and (d['paese']=='italia' or d['paese'] in R.GENERICI and d['profilo']=='neutro')) or
            'tempo' in filtri and (0 if v.ricetta.pronto else d['prep_min'])>minuti_pasto(v.pasto,v.giorno,w.profilo) or
            'trasportabili' in filtri and v.pasto=='pranzo' and pranzo_fuori_il(w.profilo,v.giorno) and d.get('trasportabile') is not True)
    prim=[v for v in w.voci if v.pasto in ('pranzo','cena') and v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or [])]
    filtri=[['scelte_utente'],['solo_italia'],['scelte_utente','solo_italia'],['tempo'],['trasportabili'],['tempo','trasportabili']]
    for ff in filtri:
        vv=[v for v in prim if ok(v,ff)]
        for gr in R.QUOTE:
            ids={v.ricetta.riga['id'] for v in vv if w.gruppi_quote[v.ricetta.riga['id']]==gr}
            if not ids:w.conseguenza(ff,sum(w.frequenze[gr])==0)
            elif w.cucina==set(range(1,8)):w.conseguenza(ff+['ripetizioni'],sum(w.frequenze[gr])<=len(ids))
        if w.cucina!=set(range(1,8)):continue
        capacita=len({v.ricetta.riga['id'] for v in vv if w.gruppi_quote[v.ricetta.riga['id']] not in R.QUOTE})
        prem=list(ff)+['ripetizioni']
        for gr,(_,hi) in w.quote_limiti.items():
            n=len({v.ricetta.riga['id'] for v in vv if w.gruppi_quote[v.ricetta.riga['id']]==gr})
            if hi is None:capacita+=n
            else:
                capacita+=min(n,hi)
                if hi<n:prem.append('quota_'+gr+'_max')
        w.conseguenza(prem,14<=capacita)

    # Limite necessario ricavato dai coefficienti stessi: nessuna soglia nuova.
    # Ogni grammo di proteina richiede energia; la combinazione non può avere
    # un rapporto superiore al massimo dei suoi termini non negativi.
    from fractions import Fraction as F
    from math import ceil,floor
    from .modello import proteine_minime
    massimo=F(0)
    for v in w.voci:
        kc={x.index:c for x,c in v.nutrienti['kcal']}
        for x,c in v.nutrienti['proteine_g']:
            if c:
                if not kc.get(x.index):raise ValueError('Proteine senza energia nel catalogo')
                massimo=max(massimo,F(c,kc[x.index]))
    if massimo:
        minimo=ceil((proteine_minime(w.profilo)+R.MARGINE_G)*R.SCALA_NUTRIENTI)
        max_giorno=floor((w.kcal*(1+R.TOLLERANZA_GIORNO)-R.MARGINE_KCAL)*R.SCALA_NUTRIENTI)
        max_media=floor((w.kcal*(1+R.TOLLERANZA_MEDIA)-R.MARGINE_KCAL)*R.GIORNI*R.SCALA_NUTRIENTI)
        if minimo>massimo*max_giorno or minimo*R.GIORNI>massimo*max_media:w.conseguenza(['calorie','proteine_minime'],False)
