"""Riuso prudente: stessi principali, salute e varietà almeno come nel piano base."""
import copy
import math
import json
import re
import time
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from math import ceil,lcm
from ortools.sat.python import cp_model
from .solve_scadenza import nuovo_solver
from . import regole as R
from .ab import contesto,dichiarazioni,target_micro,MICRO,AI,metadati_nutrizionali
from .calendario import da_profilo
from .alimenti_ab import frutta_verdura
from .modello import lin
from .formato import piano as formato
from .servizio_ab import duplicati_colazioni
from .blocchi_ab import riordina,verifica_piano
from .storico_ab import riepilogo


@lru_cache
def pesi_confezioni():
    percorso = Path(__file__).parents[1] / 'dati' / 'confezioni-riuso.json'
    dati = json.loads(percorso.read_text(encoding='utf-8'))
    return {fid: voce['grammi'] for fid, voce in dati.items()}


def avanzi_confezioni(foods, confezioni, people):
    resti = {}
    for fid, g in foods.items():
        if fid in confezioni:
            peso = confezioni[fid]
            massa = round(g * people, 6)
            resti[fid] = round(ceil(massa / peso) * peso - massa, 6)
    return {
        'avanzi_confezioni_g': round(sum(resti.values()), 6),
        'avanzi_confezioni_per_alimento_g': resti,
        'alimenti_senza_confezione': sorted(foods.keys() - confezioni.keys()),
    }


def misure(plan,cat,people=1,*,confezioni=None):
    foods=Counter();micro=Counter();unknown=Counter();days=[];var=defaultdict(set);scores=[];grain=0;whole=0;processed=0;red=0;lookup={r.riga['id']:r.riga for r in cat.ricette}
    ripetizioni = Counter()
    for day in plan['giorni']:
        if not day['pasti']:continue
        fv=0;free=0
        for meal in day['pasti']:
            for dish in meal['piatti']:
                ripetizioni[dish['dish_id']] += 1
                var[dish['slot']].add(dish['dish_id']);scores.append((lookup.get(dish['dish_id'])or{'health_score':8.5})['health_score'])
                for i in dish['ingredienti']:
                    fid=i['food_id'];g=i['grammi'];f=cat.foods[fid]
                    if g<=0:continue
                    foods[fid]+=g
                    cats=cat.categorie.get(fid,[])
                    if 'carne_processata'in cats:processed+=g
                    if 'carne_rossa'in cats or 'maiale'in cats:red+=g
                    gr=cat.classificazione[fid]['gruppo'];name=f.get('name_it')or f['name']
                    if gr in('pasta_riso','pane','farine_cereali','cereali_colazione','fette_biscottate','biscotti_secchi'):
                        portion=50 if gr=='pane'else 30 if gr in('cereali_colazione','fette_biscottate','biscotti_secchi')else 240 if f.get('stato')=='cotto'else 80
                        amount=g/portion;grain+=amount
                        if re.search(r'integral|avena|whole|farro|orzo|saraceno',name,re.I)and not re.search(r'perlat',name,re.I):whole+=amount
                    if frutta_verdura(f,cat.classificazione[fid]['gruppo']):fv+=g
                    free+=g*f['free_sugar_g_100g']/100
                    for field in [*MICRO,*AI]:
                        if f.get(field)is None:unknown[field]+=g
                        else:micro[field]+=g*f[field]/100
        total=day['totali'];days.append({**total,'fv_g':fv,'zuccheri_frazione':free*4/total['kcal'],'saturi_frazione':total['saturi_g']*9/total['kcal']})
    remainder=0;pieces=[];unknown_pieces=0
    for fid,g in sorted(foods.items()):
        f=cat.foods[fid];piece=f.get('peso_pezzo_g')
        if f.get('unita')!='pezzi':continue
        if isinstance(piece,bool)or not isinstance(piece,(int,float))or not math.isfinite(piece)or piece<=0:
            unknown_pieces+=g*people;continue
        mass=round(g*people,6);number=max(1,ceil((mass-1e-7)/piece));left=max(0,number*piece-mass);remainder+=left
        pieces.append({'food_id':fid,'grammi_totali':mass,'peso_pezzo_g':piece,'pezzi_nominali':number,'resto_nominale_g':left})
    return {'piatti_ripetuti': sum(n > 1 for n in ripetizioni.values()),
            'ripetizioni': sum(n - 1 for n in ripetizioni.values()),
            'massimo_ripetizioni_piatto': max(ripetizioni.values(), default=0),
            **avanzi_confezioni(foods, confezioni if confezioni is not None else {}, people),
            'ingredienti_diversi':len(foods),'food_id':sorted(foods),'resto_nominale_pezzi_g':remainder,'grammi_pezzi_non_misurabili':unknown_pieces,'pezzi':pieces,'giorni':days,'micronutrienti_noti':dict(micro),'percentuale_grammi_ignoti':{f:100*unknown[f]/sum(foods.values())for f in [*MICRO,*AI]},'varieta_per_slot':{s:len(ids)for s,ids in var.items()},'salute_media':sum(scores)/len(scores),'integrali_frazione':whole/grain if grain else 0,'carni_trasformate_g':processed,'carne_rossa_g':red}


def non_peggiora(before,after,p):
    cal=da_profilo(p)
    D=cal.D
    pri=target_micro(p,True);goals={**{f:v*D for f,v in pri.items()},**{f:v*D for f,v in AI.items()}}
    if after['grammi_pezzi_non_misurabili']>before['grammi_pezzi_non_misurabili']+1e-7:return False
    if after['carni_trasformate_g']>before['carni_trasformate_g']+1e-7 or after['carne_rossa_g']>before['carne_rossa_g']+1e-7:return False
    if after['salute_media']+1e-7<before['salute_media']or after['integrali_frazione']+1e-7<before['integrali_frazione']:return False
    if any(after[f] > before[f] for f in ('piatti_ripetuti', 'ripetizioni', 'massimo_ripetizioni_piatto')):
        return False
    if any(after['varieta_per_slot'].get(s,0)<n for s,n in before['varieta_per_slot'].items()):return False
    if any(after['micronutrienti_noti'].get(f,0)+1e-5<min(before['micronutrienti_noti'].get(f,0),goals[f])for f in goals):return False
    if any(after['percentuale_grammi_ignoti'][f]>before['percentuale_grammi_ignoti'][f]+1e-7 for f in goals):return False
    for g,a,b in zip((g for g in range(1,8) if cal.quota(g)),before['giorni'],after['giorni']):
        quota=cal.quota(g)
        if any(b[f]+1e-7<a[f]for f in('fibra_g','fv_g'))or b['proteine_g']+1e-7<min(a['proteine_g'],p.get('_protein_target',a['proteine_g'])*quota):return False
        if any(b[f]>a[f]+1e-7 for f in('sale_g','saturi_frazione','zuccheri_frazione')):return False
        if abs(b['kcal']-p['kcal']*quota)>abs(a['kcal']-p['kcal']*quota)+1e-5:return False
    return True


def ottimizza(w,original,base,deadline,budget=2.5):
    start=time.monotonic();people=w.profilo.get('household_size',1)
    if isinstance(people,bool)or not isinstance(people,int)or not 1<=people<=12:raise ValueError('household_size non valido per il riuso')
    D=w.D
    if not D:return base,original
    confezioni = pesi_confezioni()
    before=misure(base,w.catalogo,people,confezioni=confezioni);deadline=min(deadline,start+budget)
    def finish(out,solver,status,applied=False):
        after = misure(out, w.catalogo, people, confezioni=confezioni) if applied else before
        out['diagnostica']['riuso_ingredienti'] = {
            'applicato': applied, 'status': status,
            'prima': before['ingredienti_diversi'], 'dopo': after['ingredienti_diversi'],
            'avanzi_confezioni_prima_g': before['avanzi_confezioni_g'],
            'avanzi_confezioni_dopo_g': after['avanzi_confezioni_g'],
            'principali_invariati': True, 'salute_varieta_ricontrollate': True,
            'tempo_ms': (time.monotonic() - start) * 1000,
        }
        return out,solver
    if deadline-time.monotonic()<.4:return finish(base,original,'NON_TENTATO_TEMPO')
    component_ids=['componente:'+fid for fid,f in w.catalogo.foods.items()if f.get('componente_colazione')]
    with contesto(w.profilo,w.step,component_ids,concesse=w.concesse):
        m=w.m.clone();m.clear_hints();m.clear_objective();used=defaultdict(list);masses=defaultdict(list);recipes=defaultdict(list)
        for v in w.voci:
            d=v.ricetta.riga;main=v.pasto in('pranzo','cena')
            if not original.value(v.scelta)and any(i['grams']>0 and i['food_id']not in before['food_id']for i in v.ricetta.ingredienti):m.add(v.scelta==0)
            if d['meal_slot']in('primo','secondo')or main and original.value(w.unici_reali[v.giorno,v.pasto]):m.add(v.scelta==original.value(v.scelta))
            if not d.get('_ab_componente'):recipes[d['id']].append(v.scelta)
            for i in v.ricetta.ingredienti:
                if i['grams']<=0:continue
                fid=i['food_id'];used[fid].append(v.scelta)
                if fid in v.oli:masses[fid].append((v.oli[fid],F(1,R.SCALA_OLIO)))
                else:masses[fid].append((v.fattore,F(str(i['grams']))/R.FATTORE_SCALA))
        zs=[]
        for fid,ss in used.items():
            z=m.new_bool_var('riuso_food_'+fid);m.add_max_equality(z,ss);m.add_hint(z,int(any(original.value(s)for s in ss)));zs.append(z)
        distinct=[];baseline_distinct=0
        for rid,ss in recipes.items():
            z=m.new_bool_var('riuso_ricetta_'+rid);m.add_max_equality(z,ss);m.add_hint(z,int(any(original.value(s)for s in ss)));distinct.append(z)
            baseline_distinct+=any(original.value(s)for s in ss)
        m.add(sum(distinct)>=baseline_distinct)
        score_sum=sum(round(v.ricetta.riga['health_score']*10)*original.value(v.scelta)for v in w.voci);score_n=sum(original.value(v.scelta)for v in w.voci)
        m.add(sum((round(v.ricetta.riga['health_score']*10)*score_n-score_sum)*v.scelta for v in w.voci)>=0)
        for g in w.giorni_attivi:
            vv=[v for v in w.voci if v.giorno==g];tt={f:[t for v in vv for t in v.nutrienti[f]]for f in('kcal','proteine_g','fibra_g','sale_g','saturi_g')}
            tt['fv_g']=[t for v in vv for t in w.quantita(v,'frutta_verdura_g')];tt['sugar']=[t for v in vv for t in w.quantita(v,'free_sugar_g_100g')]
            values={f:sum(c*original.value(x)for x,c in rows)for f,rows in tt.items()}
            for f in('fibra_g','fv_g'):m.add(lin(tt[f])>=values[f])
            m.add(lin(tt['proteine_g'])>=min(values['proteine_g'],round(w.protein_target*w.quote_giorni[g]*R.SCALA_NUTRIENTI)))
            m.add(lin(tt['sale_g'])<=values['sale_g'])
            energy=lin(tt['kcal']);target=round(w.kcal*w.quote_giorni[g]*R.SCALA_NUTRIENTI);distance=abs(values['kcal']-target)
            m.add(energy>=target-distance);m.add(energy<=target+distance)
            for f in('saturi_g','sugar'):
                ratio=ceil(F(values[f]*10000,values['kcal']));m.add(10000*lin(tt[f])<=ratio*energy)
        goals={**{f:v*D for f,v in target_micro(w.profilo,True).items()},**{f:v*D for f,v in AI.items()}}
        for field,goal in goals.items():
            tt=[t for v in w.voci for t in w.quantita(v,field)];value=sum(c*original.value(x)for x,c in tt)
            m.add(lin(tt)>=min(value,round(goal*R.SCALA_NUTRIENTI)))
        undesirable=[v.scelta for v in w.voci if any(i['food_id']in w.sgraditi for i in v.ricetta.ingredienti)or w.gruppi_quote[v.ricetta.riga['id']]in w.gruppi_non_graditi]
        m.add(sum(undesirable)<=sum(original.value(x)for x in undesirable))
        history=[(x,round(c*1000))for x,c in w.storico_termini]
        if history:m.add(lin(history)<=sum(c*original.value(x)for x,c in history))
        remainders=[];max_left=0
        for fid,rows in masses.items():
            piece = confezioni.get(fid)
            if piece is None:
                continue
            den=lcm(*[c.denominator for x,c in rows],F(str(piece)).denominator);unit=int(F(str(piece))*den)
            tt=[(x,int(c*den)*people)for x,c in rows];mass=lin(tt);upper=sum(c*list(x.proto.domain)[-1]for x,c in tt)
            n=m.new_int_var(0,ceil(F(upper,unit))+1,'riuso_pezzi_'+fid);rest=m.new_int_var(0,unit-1,'riuso_resto_'+fid)
            m.add(n*unit==mass+rest)
            known=sum(c*original.value(x)for x,c in tt);number=ceil(F(known,unit));m.add_hint(n,number);m.add_hint(rest,number*unit-known)
            remainders.append((rest,1/den));max_left+=piece
        m.minimize((ceil(max_left)+1)*sum(zs)+sum(c*x for x,c in remainders))
        for i in range(len(w.m.proto.variables)):
            x=w.m.get_int_var_from_proto_index(i);m.add_hint(m.get_int_var_from_proto_index(i),original.value(x))
        remaining=deadline-time.monotonic()
        if remaining<.15:return finish(base,original,'NON_TENTATO_COSTRUZIONE')
        solver=nuovo_solver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=w.seme%2147483648
        solver.parameters.max_time_in_seconds=max(.01,remaining-.12);solver.parameters.max_deterministic_time=2
        solver.parameters.cp_model_probing_level=0;solver.parameters.symmetry_level=0;solver.parameters.repair_hint=False
        status=solver.solve(m)
        if status not in(cp_model.FEASIBLE,cp_model.OPTIMAL):return finish(base,original,solver.status_name(status))
        days=[[]for _ in range(7)]
        for v in w.voci:
            if solver.boolean_value(v.scelta):days[v.giorno-1].append((v.pasto,v.ricetta,F(solver.value(v.fattore),R.FATTORE_SCALA),{fid:F(solver.value(o),R.SCALA_OLIO)for fid,o in v.oli.items()},v.giorno not in w.cucina and not v.ricetta.pronto))
        if duplicati_colazioni(w, days, aggiungi_tagli=False):
            return finish(base, original, 'SCARTATO_VARIETA_COLAZIONI')
        from .abbinamenti import verifica as verifica_abbinamenti
        try:
            verifica_abbinamenti(days)
            out = formato(w.catalogo, days, w.seme, base['protein_g_min'], False, None, [],
                          w.profilo, w.profilo['kcal'])
            out = metadati_nutrizionali(out, w.catalogo, w.profilo)
            out = riordina(out, w.blocchi_applicati)
            verifica_piano(out, w.profilo.get('bloccati', []))
        except ValueError:
            return finish(base, original, 'SCARTATO_RICONTROLLO')
        out['concessioni']=dichiarazioni(w.concesse,w.step,out,w.catalogo,w.sgraditi,w.quote_perse);out['gradino']=copy.deepcopy(base['gradino']);out['diagnostica']=copy.deepcopy(base['diagnostica']);out['inizio_settimana']=base['inizio_settimana'];out['tempo_ms']=base['tempo_ms']
        after=misure(out,w.catalogo,people,confezioni=confezioni)
        metriche = ('ingredienti_diversi', 'avanzi_confezioni_g')
        if not any(after[k] < before[k] for k in metriche) or any(after[k] > before[k] for k in metriche):
            return finish(base, original, 'NESSUN_MIGLIORAMENTO')
        if not non_peggiora(before,after,{**w.profilo,'_protein_target':float(w.protein_target)}):return finish(base,original,'SCARTATO_SALUTE_O_VARIETA')
        out['diagnostica']['storico_esiti']=riepilogo(out,w.storico_pesi)
        return finish(out,solver,solver.status_name(status),True)
