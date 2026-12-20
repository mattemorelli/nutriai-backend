"""Nucleo di conflitto CP-SAT, ridotto per inclusione e corredato di prove."""
from ortools.sat.python import cp_model
from . import regole as R


def controlla(w,gruppi):
    """Gli altri gruppi sono spenti esplicitamente; struttura sempre attiva."""
    w.m.clear_assumptions()
    w.m.add_assumptions([v if g in gruppi else v.Not() for g,v in w.assunzioni.items()])
    stretti={'solo_italia','porzioni','calorie','spuntini'}
    if getattr(w,'valori_suggerimento',None) is not None and gruppi!=set(w.assunzioni) and stretti<=gruppi:
        return controprova_globale(w,gruppi)
    s=cp_model.CpSolver();s.parameters.num_search_workers=R.WORKERS
    s.parameters.random_seed=w.seme%2147483648
    s.parameters.max_deterministic_time=R.DIAGNOSI_BUDGET_DETERMINISTICO
    s.parameters.cp_model_presolve=False;s.parameters.linearization_level=2 if 'calorie' in gruppi else 0
    s.parameters.cp_model_probing_level=0;s.parameters.symmetry_level=0
    if getattr(w,'valori_suggerimento',None) is not None:
        w.m.clear_hints()
        from .suggerimento_conflitti import prepara
        valori=prepara(w,gruppi)
        for g,v in w.assunzioni.items():valori[v.index]=int(g in gruppi)
        indici=sorted(valori)
        w.m.proto.solution_hint.vars.extend(indici)
        w.m.proto.solution_hint.values.extend([valori[i] for i in indici])
        s.parameters.search_branching=cp_model.HINT_SEARCH
        s.parameters.repair_hint=False
        s.parameters.linearization_level=2 if 'calorie' in gruppi else 0
    status=s.solve(w.m)
    if status==cp_model.MODEL_INVALID:raise ValueError('Modello diagnostico non valido: '+s.solution_info())
    if status==cp_model.UNKNOWN and getattr(w,'valori_suggerimento',None) is not None:
        rs,rst=controprova_globale(w,gruppi)
        rs.tempo_deterministico_precedente=getattr(rs,'tempo_deterministico_precedente',0)+s.deterministic_time
        return rs,rst
    return s,status


def frase(w,g):
    from .modello import proteine_minime
    scelte=[w.profilo.get('dieta','onnivoro')]+[f"{v.get('tipo','scelta').replace('_',' ')} {R.NOMI_CATEGORIE.get(v.get('categoria'),v.get('categoria') or w.catalogo.foods.get(v.get('alimento'),{}).get('name_it') or v.get('alimento'))}" for v in w.profilo.get('vincoli',[])]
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
    originale=list(nucleo);w.nucleo_iniziale=set(nucleo);prove=[];sconosciuti=[]
    for g in sorted(nucleo,key=lambda g:not g.startswith('quota_')):
        s,st=controlla(w,set(nucleo)-{g})
        prove.append({'tolto':g,'gruppi_attivi':[x for x in nucleo if x!=g],'stato':s.status_name(st),'tempo_deterministico':round(s.deterministic_time+getattr(s,'tempo_deterministico_precedente',0)+getattr(s,'tempo_deterministico_rilassamento',0),R.DECIMALI_TEMPI_DIAGNOSTICI),'metodo':getattr(s,'metodo_verifica','modello_completo')})
        if st==cp_model.INFEASIBLE:nucleo.remove(g)
        elif st not in (cp_model.FEASIBLE,cp_model.OPTIMAL):sconosciuti.append(g)
    spiegazione=[frase(w,g) for g in nucleo]
    if not nucleo:spiegazione=['Il catalogo non contiene le portate necessarie per comporre i pasti richiesti.']
    if sconosciuti:spiegazione.append('Insieme non dimostrato minimo: alcune controprove non sono concluse.')
    motivo={'codice':'vincoli_in_conflitto','gruppi':nucleo,'minimo_dimostrato':not sconosciuti,'spiegazione':spiegazione}
    return motivo,{'nucleo_iniziale':originale,'controlli':prove,'budget_deterministico_per_controllo':R.DIAGNOSI_BUDGET_DETERMINISTICO,'budget_deterministico_rilassamento_se_necessario':R.DIAGNOSI_BUDGET_PROIEZIONE,'budget_deterministico_rilassamento_auto':R.DIAGNOSI_BUDGET_PROIEZIONE_AUTO,'variabili':len(w.m.proto.variables)}


def spiega(w):
    from .modello import Settimana
    d=Settimana(w.catalogo,w.kcal,w.profilo,w.seme,w.protein_target,diagnostica=True,quote_limiti=w.quote_limiti)
    if getattr(w,'certificato_energia',None):
        d.conseguenza(w.certificato_energia['gruppi'],False)
        originali={v.name:(w.valori_suggerimento or {}).get(i,0 if v.name else v.domain[0]) for i,v in enumerate(w.m.proto.variables)}
        nomi={v.name:i for i,v in enumerate(d.m.proto.variables)}
        valori={i:originali.get(v.name,0) if v.name else v.domain[0] for i,v in enumerate(d.m.proto.variables)}
        for (g,p),vv in d.pasti.items():
            if p not in ('pranzo','cena'):continue
            scelte=[v for v in vv if valori[v.scelta.index]]
            uno=int(not any(v.ricetta.riga['meal_slot']=='primo' and 'proteina_principale' not in (v.ricetta.riga.get('ruoli_coperti') or []) for v in scelte))
            base=int(any(v.ricetta.riga['meal_slot'] in ('primo','secondo') and {'base_amidacea','proteina_principale'}<=set(v.ricetta.riga.get('ruoli_coperti') or []) for v in scelte))
            verd=int(any('verdura' in (v.ricetta.riga.get('ruoli_coperti') or []) for v in scelte))
            for nome,val in [('una_principale',uno),('base_principale',base),('verdura_reale',verd),('unico_reale',uno*base*verd)]:valori[nomi[f'{nome}_{g}_{p}']]=val
        d.valori_suggerimento=valori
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
        for gr in w.frequenze:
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
        w.conseguenza(prem,w.N<=capacita)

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
    if massimo and not w.parziale:
        minimo=ceil((proteine_minime(w.profilo)+R.MARGINE_G)*R.SCALA_NUTRIENTI)
        max_giorno=floor((w.kcal*(1+R.TOLLERANZA_GIORNO)-R.MARGINE_KCAL)*R.SCALA_NUTRIENTI)
        max_media=floor((w.kcal*(1+R.TOLLERANZA_MEDIA)-R.MARGINE_KCAL)*R.GIORNI*R.SCALA_NUTRIENTI)
        if minimo>massimo*max_giorno or minimo*R.GIORNI>massimo*max_media:w.conseguenza(['calorie','proteine_minime'],False)




def controprova_globale(w,gruppi):
    from .modello import Settimana
    from .rilassamento_conflitti import modello
    from .suggerimento_sat import imposta_strategia
    from .quantita_suggerimento import completa
    # Elimina solo scelte già uguali a zero per i gruppi attivi. Il modello
    # integrale originale resta interamente libero e verifica il testimone.
    h=Settimana(w.catalogo,w.kcal,w.profilo,w.seme,w.protein_target,diagnostica=True,quote_limiti=w.quote_limiti,gruppi_attivi=gruppi)
    h.m.clear_assumptions();m,idx=modello(h,gruppi);precedente=0
    metodi=[(cp_model.AUTOMATIC_SEARCH,R.DIAGNOSI_BUDGET_PROIEZIONE_AUTO),(cp_model.LP_SEARCH,R.DIAGNOSI_BUDGET_PROIEZIONE)]
    tolti=getattr(w,'nucleo_iniziale',set())-gruppi
    if tolti and all(g.startswith('quota_') for g in tolti):metodi.reverse()
    for metodo,budget in metodi:
        rs=cp_model.CpSolver();rs.parameters.num_search_workers=R.WORKERS;rs.parameters.random_seed=0
        rs.parameters.max_deterministic_time=budget;rs.parameters.cp_model_probing_level=0;rs.parameters.symmetry_level=2
        rs.parameters.linearization_level=2;rs.parameters.max_presolve_iterations=2;rs.parameters.search_branching=metodo;rs.parameters.stop_after_first_solution=True
        st=rs.solve(m)
        if st==cp_model.MODEL_INVALID:raise ValueError('Proiezione diagnostica non valida: '+rs.solution_info())
        if st!=cp_model.UNKNOWN:break
        precedente+=rs.deterministic_time
    if st==cp_model.UNKNOWN:
        rs.tempo_deterministico_precedente=precedente-rs.deterministic_time;rs.metodo_verifica='rilassamento_necessario'
        return rs,st
    if st==cp_model.INFEASIBLE:
        # Conseguenza necessaria dimostrata dal CP-SAT; lo stato pubblico
        # viene riconfermato sull'intero modello con tutte le sue assunzioni.
        w.conseguenza(sorted(gruppi),False)
        intero=w.m.clone();intero.clear_assumptions()
        for g,a in w.assunzioni.items():intero.add(intero.get_bool_var_from_proto_index(a.index)==int(g in gruppi))
        s=cp_model.CpSolver();s.parameters.num_search_workers=R.WORKERS;s.parameters.max_deterministic_time=R.DIAGNOSI_BUDGET_DETERMINISTICO
        s.parameters.linearization_level=0;status=s.solve(intero)
        s.tempo_deterministico_precedente=precedente+rs.deterministic_time;s.metodo_verifica='modello_completo_con_conseguenza_dimostrata'
        return s,status
    scelte_h={(v.giorno,v.pasto,v.ricetta.riga['id']):int(rs.boolean_value(idx[v.scelta.index])) for v in h.voci}
    scelte={v.scelta.index:scelte_h.get((v.giorno,v.pasto,v.ricetta.riga['id']),0) for v in w.voci}
    valori=completa(w,scelte,gruppi);intero=w.m.clone();intero.clear_hints()
    if valori is not None:
        ii=sorted(valori);intero.proto.solution_hint.vars.extend(ii);intero.proto.solution_hint.values.extend([valori[i] for i in ii])
    else:imposta_strategia(intero,scelte)
    s=cp_model.CpSolver();s.parameters.num_search_workers=R.WORKERS;s.parameters.random_seed=w.seme%2147483648
    s.parameters.max_deterministic_time=R.DIAGNOSI_BUDGET_DETERMINISTICO;s.parameters.cp_model_presolve=False
    s.parameters.cp_model_probing_level=0;s.parameters.symmetry_level=0;s.parameters.linearization_level=0 if valori is not None else 2
    s.parameters.search_branching=cp_model.HINT_SEARCH if valori is not None else cp_model.FIXED_SEARCH;s.parameters.stop_after_first_solution=True
    status=s.solve(intero)
    if status==cp_model.MODEL_INVALID:raise ValueError(s.solution_info())
    s.tempo_deterministico_precedente=precedente+rs.deterministic_time;s.metodo_verifica='modello_completo_da_proiezione'
    return s,status
