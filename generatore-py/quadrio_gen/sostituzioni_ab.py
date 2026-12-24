"""Tre sostituzioni nella sessione della settimana già generata."""
import copy
import hashlib
import json
import time
from math import ceil
from fractions import Fraction as F
from ortools.sat.python import cp_model
from . import budget_ab, regole as R, sostenibili
from .ab import concessioni_attive,contesto,dichiarazioni,metadati_nutrizionali,quote_perse,scarto_quota_minima,ultimo_passo
from .formato import piano as formato
from .servizio_ab import duplicati_colazioni
from .blocchi_ab import riordina,verifica_piano
from .storico_ab import riepilogo


def firma(plan):
    rows=[(d['giorno'],m['id'],[(x['dish_id'],[(i['food_id'],str(F(str(i['grammi']))))for i in x['ingredienti']])for x in m['piatti']])for d in plan['giorni']for m in d['pasti']]
    return hashlib.sha256(json.dumps(rows,separators=(',',':'),sort_keys=True).encode()).hexdigest()


class Sessione:
    def __init__(self,w,solver,base):
        self.w=w;self.base=copy.deepcopy(base);self.firma=firma(base)
        self.valori={x.index:solver.value(x)for v in w.voci for x in [v.scelta,v.fattore,*v.oli.values()]}
        self.soluzione=list(getattr(getattr(solver,'response_proto',None),'solution',()))

    def sostituisci(self,plan,cell,budget=1.85):
        start=time.monotonic();deadline=start+budget
        if isinstance(budget,bool)or not isinstance(budget,(int,float))or not 0<budget<=1.85:raise ValueError('Budget sostituzione fuori limite')
        if firma(plan)!=self.firma:raise ValueError('Piano diverso dalla sessione preparata')
        plan=self.base # Quantità confermate e metadati della sessione,non quelli ricevuti.
        if not isinstance(cell,dict)or set(cell)!={'giorno','pasto','posizione'}:raise ValueError('Casella non valida')
        day,meal,pos=cell['giorno'],cell['pasto'],cell['posizione']
        if isinstance(day,bool)or not isinstance(day,int)or day not in range(1,8)or isinstance(pos,bool)or not isinstance(pos,int)or pos<0:raise ValueError('Casella non valida')
        srcday=next((d for d in plan['giorni']if d['giorno']==day),None)
        if srcday is None:raise ValueError('Giorno assente dal piano')
        srcmeal=next((m for m in srcday['pasti']if m['id']==meal),None)
        if srcmeal is None or pos>=len(srcmeal['piatti']):raise ValueError('Casella assente dal piano')
        old=srcmeal['piatti'][pos];w=self.w;composed=old.get('componenti_colazione')
        target=[v for v in w.pasti[day,meal]if v.ricetta.riga['id']==old['dish_id']]
        if not composed and len(target)!=1:raise ValueError('Piatto della sessione non riconosciuto')
        if any(r['giorno']==day and r['pasto']==meal and r['posizione']==pos for r in w.blocchi_applicati):
            return {'esito':'casella_bloccata','proposte':[],'tempo_ms':(time.monotonic()-start)*1000,'completo':False,
                    'messaggio':'Questo piatto è bloccato. Sbloccalo per cercare alternative.'}
        others={x['dish_id']for i,x in enumerate(srcmeal['piatti'])if i!=pos}
        breakfast=meal=='colazione'
        if breakfast:pool=[v for v in w.pasti[day,meal]if v.ricetta.riga['id']not in others]
        else:pool=[v for v in w.pasti[day,meal]if v.ricetta.riga['meal_slot']==old['slot']and v.ricetta.riga['id']not in others and (old['slot']!='contorno'or v.ricetta.gruppo_contorno==target[0].ricetta.gruppo_contorno or v.ricetta.gruppo_contorno in ('base','pane')and target[0].ricetta.gruppo_contorno in ('base','pane'))]
        free={v.scelta.index for v in pool};m=w.m.clone();m.clear_hints();m.clear_objective()
        for v in w.voci:
            if v.scelta.index in free:continue
            variables=[v.scelta]if v.giorno==day and self.valori[v.scelta.index]else[v.scelta,v.fattore,*v.oli.values()]
            for x in variables:m.add(m.get_int_var_from_proto_index(x.index)==self.valori[x.index])
        if composed:
            original=[v.scelta for v in pool if v.ricetta.riga.get('_ab_componente')in composed];m.add(sum(original)<=len(composed)-1)
        else:
            m.add(target[0].scelta==0)
            if not breakfast:m.add(sum(v.scelta for v in pool)==1)
        suggestions=[];statuses=[];component_ids=['componente:'+fid for fid,f in w.catalogo.foods.items()if f.get('componente_colazione')]
        with contesto(w.profilo,w.step,component_ids,concesse=w.concesse):
            while len(suggestions)<3 and deadline-time.monotonic()>.16:
                solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=w.seme%2147483648
                solver.parameters.max_time_in_seconds=max(.01,(deadline-time.monotonic()-.12)/(3-len(suggestions)));solver.parameters.repair_hint=False
                solver.parameters.cp_model_probing_level=0;solver.parameters.symmetry_level=0;solver.parameters.stop_after_first_solution=True
                status=solver.solve(m);statuses.append(solver.status_name(status))
                if status not in(cp_model.FEASIBLE,cp_model.OPTIMAL):break
                days=[[]for _ in range(7)]
                for v in w.voci:
                    if solver.boolean_value(v.scelta):days[v.giorno-1].append((v.pasto,v.ricetta,F(solver.value(v.fattore),R.FATTORE_SCALA),{fid:F(solver.value(o),R.SCALA_OLIO)for fid,o in v.oli.items()},v.giorno not in w.cucina and not v.ricetta.pronto))
                view=copy.copy(w);view.m=m
                if duplicati_colazioni(view,days):continue
                out=formato(w.catalogo,days,w.seme,self.base['protein_g_min'],False,None,[],w.profilo,w.profilo['kcal'],calorie_modificabili=getattr(w,'calorie_modificabili',None))
                out=metadati_nutrizionali(out,w.catalogo,w.profilo);out=riordina(out,w.blocchi_applicati)
                out['concessioni']=dichiarazioni(w.concesse,w.step,out,w.catalogo,w.sgraditi,w.quote_perse);out['gradino']=copy.deepcopy(self.base['gradino']);out['diagnostica']['prove_allentamenti']=copy.deepcopy(self.base['diagnostica']['prove_allentamenti'])
                out['diagnostica']['storico_esiti']=riepilogo(out,w.storico_pesi);out['inizio_settimana']=self.base['inizio_settimana']
                out['diagnostica']['storico_non_riconosciuti']=w.storico_non_riconosciuti
                out['diagnostica']['ricette_escluse_dati_non_verificabili']=w.catalogo.ricette_non_verificabili
                replacement=next(mm for d in out['giorni']if d['giorno']==day for mm in d['pasti']if mm['id']==meal)
                new=[d for d in replacement['piatti']if d['dish_id']not in others]
                if len(new)!=1:raise AssertionError('Sostituzione non limitata a un piatto')
                newdish=new[0];order=[newdish['dish_id']if i==pos else d['dish_id']for i,d in enumerate(srcmeal['piatti'])];byid={d['dish_id']:d for d in replacement['piatti']}
                if set(order)!=set(byid)or len(order)!=len(byid):raise AssertionError('Altre portate del pasto cambiate')
                replacement['piatti']=[byid[rid]for rid in order];verifica_piano(out,w.profilo.get('bloccati',[]))
                budget_ab.annota_modello(out,w)
                out['tempo_ms']=(time.monotonic()-start)*1000
                changes=[]
                before={ (d['giorno'],mm['id'],x['dish_id']):x for d in plan['giorni']for mm in d['pasti']for x in mm['piatti'] }
                for d in out['giorni']:
                    for mm in d['pasti']:
                        for x in mm['piatti']:
                            prior=before.get((d['giorno'],mm['id'],x['dish_id']))
                            if prior is not None and any(abs(i['grammi']-j['grammi'])>1e-8 for i,j in zip(prior['ingredienti'],x['ingredienti'])):
                                changes.append({'giorno':d['giorno'],'pasto':mm['id'],'dish_id':x['dish_id'],'porzione_prima_g':prior['porzione_g'],'porzione_dopo_g':x['porzione_g']})
                if 'sostenibili' in plan:
                    out['sostenibili'] = copy.deepcopy(plan['sostenibili'])
                token=registra(w,solver,out);out['sessione_sostituzioni']=token
                suggestions.append({'piatto':newdish,'piano':out,'riequilibri':changes,'sessione_sostituzioni':token})
                if newdish.get('componenti_colazione'):
                    ids=set(newdish['componenti_colazione']);m.add(sum(v.scelta for v in pool if v.ricetta.riga.get('_ab_componente')in ids)<=len(ids)-1)
                else:
                    for v in pool:
                        if v.ricetta.riga['id']==newdish['dish_id']:m.add(v.scelta==0)
        risposta = {'esito':'alternative','proposte':suggestions,'completo':len(suggestions)==3,'tempo_ms':(time.monotonic()-start)*1000,'stati_ricerca':statuses,'altre_ricette_fisse':True,'riequilibrio_solo_giorno':day}
        if len(suggestions) < 3:
            if statuses and statuses[-1] == 'INFEASIBLE':
                risposta['messaggio'] = 'Non ci sono abbastanza alternative che rispettano le regole della settimana mantenendo gli altri piatti.'
            else:
                risposta['messaggio'] = 'Nel tempo disponibile non ho potuto confermare tre alternative che rispettano le regole della settimana.'
        return risposta


# Cache soltanto in memoria: fino a otto settimane/proposte recenti. I modelli
# delle proposte condividono la stessa fotografia, senza copie sul disco.
from collections import OrderedDict
import secrets
_SESSIONI=OrderedDict()


def registra(w,solver,plan):
    token=secrets.token_urlsafe(24)
    _SESSIONI[token]=Sessione(w,solver,plan)
    while len(_SESSIONI)>8:_SESSIONI.popitem(last=False)
    return token


def applica_budget_sessione(piano, profilo):
    sessione = _SESSIONI[piano['sessione_sostituzioni']]
    sessione.w.profilo = {
        **sessione.w.profilo,
        **{k: profilo[k] for k in ('budget_fascia', 'budget_settimanale_eur') if k in profilo},
    }
    budget_ab.applica(sessione.w)
    b = sessione.w.budget
    totale, _ = budget_ab.costo_piano(piano, budget_ab.prezzi())
    sessione.costo_intero = ceil(totale * b.scala)
    sessione.base = copy.deepcopy(piano)
    return sessione


def chiudi_sessione(token):
    _SESSIONI.pop(token, None)


def esegui_richiesta(request):
    start=time.monotonic();token=request.get('sessione_sostituzioni')
    if isinstance(token,str) and token not in _SESSIONI:
        from .sessioni_remote import esegui as esegui_remota
        risposta=esegui_remota(token,request,start+1.96)
        if risposta is not None:
            risposta['tempo_ms']=(time.monotonic()-start)*1000
            return risposta
    if not isinstance(token,str)or token not in _SESSIONI:
        return {'esito':'sessione_scaduta','proposte':[],'completo':False,'tempo_ms':(time.monotonic()-start)*1000,
                'messaggio':'Prepara nuovamente questo piano prima di chiedere le alternative.'}
    session=_SESSIONI[token];_SESSIONI.move_to_end(token)
    result=session.sostituisci(request['piano'],request['casella'])
    result['tempo_ms']=(time.monotonic()-start)*1000
    return result


def prepara_da_piano(request):
    """Verifica una settimana salvata al livello originale, senza rigenerarla.

    I vincoli temporanei su tutti i grammi sono solo nella copia di verifica;
    la sessione conserva il modello libero, con gli eventuali blocchi reali.
    Non accetta nuovi allentamenti o prove scritte nel piano dal chiamante.
    """
    from .ab import ModelloAB,prepara_catalogo,verifica_profilo
    from .catalogo import carica
    from .blocchi_ab import aggiungi as applica_blocchi
    from .calendario import con_quota_del_piano, da_profilo, normalizza
    from .dopo_cambio import Calorie, ModelloDopoCambio, nata_intera
    if request['profilo'].get('testo_other')or request['profilo'].get('vincoli'):
        from . import testo_other
        request={**request,'profilo':testo_other.espandi_profilo({'profilo':request['profilo'],'fotografia':request.get('fotografia'),'fotografia_sha256':request.get('fotografia_sha256')})[0]['profilo']}
    start=time.monotonic();base=request['piano'];p=copy.deepcopy(con_quota_del_piano(normalizza(request['profilo']),base));p['kcal']=request['kcal']
    for field in('bloccati','storico_esiti'):
        if field in request:p[field]=copy.deepcopy(request[field])
    verifica_profilo(p)
    p.pop('_piatti_presenti',None);p['_quote_perse']=quote_perse(base.get('concessioni',[]))
    if base.get('esito')!='piano'or not isinstance(base.get('giorni'),list)or {d.get('giorno')for d in base['giorni']}!=set(range(1,8))or len(base['giorni'])!=7:
        raise ValueError('La preparazione richiede una settimana completa')
    seed=base.get('seme')
    if isinstance(seed,bool)or not isinstance(seed,int)or not 0<=seed<=0xffffffff:raise ValueError('Seme del piano non valido')
    p['inizio_settimana']=base['inizio_settimana']
    # Un piatto rifiutato dopo la nascita del piano non impedisce di modificare gli altri.
    p['_piatti_presenti']=[(d['giorno'],m['id'],x['dish_id'])for d in base['giorni']for m in d['pasti']for x in m['piatti']]
    cat=prepara_catalogo(carica(request['fotografia'],request['fotografia_sha256']))
    riepilogo_sostenibili = None
    if sostenibili.attivi({'sostenibili': request.get('sostenibili', 'sostenibili' in base)}):
        riepilogo_sostenibili = sostenibili.riepilogo(cat)
        if sostenibili.contiene_esclusi(base, riepilogo_sostenibili):
            return {'esito': 'piano_non_preparabile',
                    'messaggio': 'Il piano salvato contiene alimenti esclusi dalla scelta sostenibile.'}
        p['vincoli'] = [*p.get('vincoli', []), *sostenibili.vincoli(cat)]
    ids=['componente:'+fid for fid,f in cat.foods.items()if f.get('componente_colazione')]
    dichiarate=base.get('concessioni',[])
    altre=[c['regola']for c in dichiarate if c['regola'] not in ('quota_minima','non_gradito')]
    concesse=frozenset(altre)
    gradino = base.get('gradino')
    gradini = {f'AB_{passo}': passo for passo in range(ultimo_passo(p) + 1)}
    identificativo = gradino.get('id') if isinstance(gradino, dict) else None
    if not isinstance(identificativo, str) or identificativo not in gradini:
        raise ValueError('Gradino originale del piano non valido')
    step = gradini[identificativo]
    budget_ab.verifica_originale(base, p, da_profilo(p), p['kcal'])
    if len(concesse)!=len(altre) or not concesse<=concessioni_attive(p,step):
        raise ValueError('Concessioni del piano non ammesse per il profilo')
    quote_dichiarate=[(c.get('gruppo'),c.get('porzioni_mancanti'))for c in dichiarate if c['regola']=='quota_minima']
    if any(not isinstance(gr,str) or type(n) is not int or n < 1
           or n > max(p['_quote_perse'].get(gr,0),scarto_quota_minima(step)) for gr,n in quote_dichiarate):
        raise ValueError('Concessione quota minima non valida')
    def non_graditi(concessioni):
        return sorted((c.get('food_id'),c.get('alimento'),c.get('volte'))
                      for c in concessioni if c['regola']=='non_gradito')
    if any(not isinstance(c.get('food_id'),str) or not isinstance(c.get('alimento'),str) or
           type(c.get('volte')) is not int or c['volte']<=0
           for c in dichiarate if c['regola']=='non_gradito'):
        raise ValueError('Concessione non gradito non valida')
    non_graditi_dichiarati=non_graditi(dichiarate)
    if step==0 and non_graditi_dichiarati:
        raise ValueError('Concessione non gradito vietata nel gradino A')
    with contesto(p,step,ids,concesse=concesse):
        calorie=None
        if nata_intera(request,p):
            calorie=Calorie(da_profilo(p),p['kcal'],base)
            w=ModelloDopoCambio(cat,p,seed,request['protein_g_min'],False,step,concesse=concesse,calorie=calorie)
        else:w=ModelloAB(cat,p,seed,request['protein_g_min'],False,step,concesse=concesse)
        budget_ab.applica(w)
        view=copy.copy(w);view.m=w.m.clone();view.m.clear_hints();view.m.clear_objective()
        full=[{'giorno':d['giorno'],'pasti':d['pasti']}for d in base['giorni']]
        view.profilo={**p,'bloccati':full};applica_blocchi(view)
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=seed%2147483648
        solver.parameters.max_time_in_seconds=1.5;solver.parameters.cp_model_probing_level=0;solver.parameters.symmetry_level=0;solver.parameters.repair_hint=False
        status=solver.solve(view.m)
        if status not in(cp_model.FEASIBLE,cp_model.OPTIMAL):
            return {'esito':'piano_non_preparabile','stato_ricerca':solver.status_name(status),'tempo_ms':(time.monotonic()-start)*1000,
                    'messaggio':'Queste quantità non sono state confermate con il profilo e le regole originali attuali. Nessuna prova di impossibilità della persona.'}
        days=[[]for _ in range(7)]
        for v in w.voci:
            if solver.boolean_value(v.scelta):days[v.giorno-1].append((v.pasto,v.ricetta,F(solver.value(v.fattore),R.FATTORE_SCALA),{fid:F(solver.value(o),R.SCALA_OLIO)for fid,o in v.oli.items()},v.giorno not in w.cucina and not v.ricetta.pronto))
        if duplicati_colazioni(view,days):
            return {'esito':'piano_non_preparabile','tempo_ms':(time.monotonic()-start)*1000,'messaggio':'Le ripetizioni della colazione non rispettano la regola originale.'}
        out=formato(cat,days,seed,request['protein_g_min'],False,None,[],p,p['kcal'],calorie_modificabili=calorie);out=metadati_nutrizionali(out,cat,p)
        out=riordina(out,view.blocchi_applicati);verifica_piano(out,full)
        out['concessioni']=dichiarazioni(concesse,step,out,cat,w.sgraditi,w.quote_perse)
        quote_effettive=[(c['gruppo'],c['porzioni_mancanti'])for c in out['concessioni']if c['regola']=='quota_minima']
        if sorted(quote_dichiarate)!=sorted(quote_effettive):raise ValueError('Quote minime dichiarate diverse dal ricontrollo')
        if non_graditi_dichiarati!=non_graditi(out['concessioni']):
            raise ValueError('Non graditi dichiarati diversi dal ricontrollo')
        out['gradino']={'id':'AB_'+str(step),'soglia_salute':6};out['diagnostica']['prove_allentamenti']=[]
        out['diagnostica']['preparato_da_piano']=True;out['inizio_settimana']=p['inizio_settimana'];out['tempo_ms']=(time.monotonic()-start)*1000
        out['diagnostica']['storico_esiti']=riepilogo(out,w.storico_pesi)
        out['diagnostica']['storico_non_riconosciuti']=w.storico_non_riconosciuti
        out['diagnostica']['ricette_escluse_dati_non_verificabili']=cat.ricette_non_verificabili
        budget_ab.annota_modello(out,w)
        if riepilogo_sostenibili is not None:
            out['sostenibili'] = riepilogo_sostenibili
        token=registra(w,solver,out);out['sessione_sostituzioni']=token
        return {'esito':'piano_preparato','piano':out,'sessione_sostituzioni':token,'tempo_ms':(time.monotonic()-start)*1000}
