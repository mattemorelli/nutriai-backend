"""Suggerimento globale dalla proiezione necessaria dell'intera settimana.

Il modello completo e il suo obiettivo restano invariati. Si suggerisce solo
l'ordine di prova delle scelte; ogni alternativa e ogni quantità rimane libera.
"""
from ortools.sat.python import cp_model
from . import regole as R
from .rilassamento_conflitti import modello


def prepara(w,maggiorazione):
    target=round(w.kcal*R.GIORNI*1000)
    # Con un limite dell'energia reale sotto il 100%, massimizzare la sua
    # maggiorazione guida la ricerca verso il target, senza provare un ottimo.
    errore=R.GIORNI+1+(R.OLIO_GIORNO*R.SCALA_OLIO*R.GIORNI+999)//1000
    cap=maggiorazione+errore if maggiorazione is not None else target+errore
    # Con poca energia disponibile, l'ordine di visita del suggerimento
    # dipende dal seme e usa soltanto le variabili del modello già filtrato.
    seme_ordine=w.seme if cap<target and w.riservate else None
    m,idx=modello(w,seme_ordine=seme_ordine)
    ee=[m.get_int_var_from_proto_index(i) for i,v in enumerate(m.proto.variables) if v.name.startswith('energia_disponibile_')]
    if cap<target:m.maximize(sum(ee))
    else:
        d=m.new_int_var(0,3*target,'distanza_target_settimanale');m.add_abs_equality(d,sum(ee)-target);m.minimize(d)
    s=cp_model.CpSolver();s.parameters.num_search_workers=R.WORKERS;s.parameters.random_seed=0
    s.parameters.max_deterministic_time=4;s.parameters.cp_model_probing_level=0;s.parameters.symmetry_level=2
    s.parameters.linearization_level=2;s.parameters.max_presolve_iterations=2;s.parameters.search_branching=cp_model.LP_SEARCH if cap<target else cp_model.AUTOMATIC_SEARCH;s.parameters.stop_after_first_solution=True
    status=s.solve(m)
    info={'status':s.status_name(status),'tempo_deterministico':round(s.deterministic_time,R.DECIMALI_TEMPI_DIAGNOSTICI),'variabili':len(m.proto.variables),'target_settimanale_millikcal':target,'maggiorazione_millikcal':maggiorazione}
    if status==cp_model.MODEL_INVALID:raise ValueError('Proiezione non valida: '+s.solution_info())
    if status not in (cp_model.FEASIBLE,cp_model.OPTIMAL):return None,info
    return {v.scelta.index:int(s.boolean_value(idx[v.scelta.index])) for v in w.voci},info


def imposta_strategia(m,scelte):
    """Preferenze di visita dell'albero, senza vincoli o domini aggiuntivi."""
    positivi=[];negativi=[]
    for i,val in sorted(scelte.items()):
        v=m.get_bool_var_from_proto_index(i);(positivi if val else negativi).append(v if val else v.Not())
    m.proto.search_strategy.clear()
    m.add_decision_strategy(positivi+negativi,cp_model.CHOOSE_FIRST,cp_model.SELECT_MAX_VALUE)
    m.add_decision_strategy([m.get_int_var_from_proto_index(i) for i in range(len(m.proto.variables)) if i not in scelte],cp_model.CHOOSE_FIRST,cp_model.SELECT_MAX_VALUE)
