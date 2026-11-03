"""Un unico CP-SAT settimanale: coefficienti interi e controlli esatti a valle."""
from fractions import Fraction as F
from dataclasses import dataclass
from math import floor,ceil,lcm
import random
from ortools.sat.python import cp_model
from . import regole as R
from .catalogo import CAMPI
from .metadati import minuti_pasto


def proteine_minime(profilo):
    peso=F(str(profilo['peso_kg']));altezza=F(str(profilo['altezza_cm']))/100
    if peso/altezza**2>R.BMI_CORREZIONE:peso=R.BMI_RIFERIMENTO*altezza**2
    return peso*R.PROTEINE_KG


def lin(termini):
    return cp_model.LinearExpr.weighted_sum([v for v,c in termini],[c for v,c in termini])


@dataclass
class Voce:
    giorno:int
    pasto:str
    ricetta:object
    scelta:object
    fattore:object
    oli:dict
    nutrienti:dict
    pane:list
    olio:list


class Settimana:
    def __init__(self,catalogo,kcal,profilo,seme,protein_g_min=None):
        self.catalogo=catalogo;self.profilo=profilo;self.kcal=F(str(kcal));self.seme=seme
        self.m=cp_model.CpModel();self.voci=[];self.pasti={};self.completi=[];self.rng=random.Random(seme)
        self.objective=[];self.ammessi=catalogo.ammesse(profilo)
        from .quote import gruppo,assetto,sgraditi
        self.protein_target=F(str(protein_g_min)) if protein_g_min is not None else proteine_minime(profilo)
        self.gruppi_quote={r.riga['id']:gruppo(r,catalogo) for r in self.ammessi}
        self.quote_limiti,self.quote_consigliate,_,self.gruppi_non_graditi=assetto({**profilo,'kcal':kcal})
        self.sgraditi=sgraditi(catalogo,profilo);self.modelli={}
        self.cucina=set(profilo['giorni_cucina'])
        for g in range(1,R.GIORNI+1):
            self.pasto(g,'colazione')
            self.pasto(g,'pranzo');self.pasto(g,'cena')
            self.pasto(g,'spuntino_1');self.pasto(g,'spuntino_2')
        self.m.add(sum(self.completi)<=R.COMPLETI_MAX)
        self.avanzi();self.nutrizione();self.vincoli_blocco3()
        from .obiettivo import aggiungi as preferenze
        preferenze(self)
        self.m.minimize(sum(self.objective))

    def aggiungi(self,g,pasto,r,unico):
        m=self.m;d=r.riga;ruoli=set(d.get('ruoli_coperti') or [])
        s=m.new_bool_var(f's_{g}_{pasto}_{d["id"]}')
        massimo=R.PORZIONE_MAX
        for i in r.ingredienti:
            gr=self.catalogo.classificazione[i['food_id']]['gruppo']
            if gr is None or gr=='olio' or i['grams']==0:continue
            tetto=R.PASTA_RISO['primo_con_secondo' if unico is None else 'piatto_unico'] if gr=='pasta_riso' else R.TETTI[gr]
            massimo=min(massimo,F(str(tetto))/F(str(i['grams'])))
        hi=floor(massimo*R.FATTORE_SCALA)
        q=m.new_int_var(0,max(0,hi),f'q_{g}_{pasto}_{d["id"]}')
        m.add(q>=ceil(R.PORZIONE_MIN*R.FATTORE_SCALA)*s)
        m.add(q<=max(0,hi)*s)
        oli={};nut={k:[] for k in CAMPI};pane=[];olio=[]
        nonolio=r.peso-sum((F(str(i['grams'])) for i in r.oli),F(0))
        for i in r.ingredienti:
            fid=i['food_id'];gr=self.catalogo.classificazione[fid]['gruppo'];grammi=F(str(i['grams']))
            if gr=='olio':
                o=m.new_int_var(0,max(0,ceil(grammi*R.PORZIONE_MAX*R.SCALA_OLIO)),f'o_{g}_{pasto}_{d["id"]}_{fid}')
                # mg olio <= grammi ricetta * fattore in millesimi, esattamente.
                m.add(o*grammi.denominator<=grammi.numerator*q)
                oli[fid]=o;olio.append((o,1))
                m.add(o<=R.TETTI['olio']*R.SCALA_OLIO)
                for k,c in CAMPI.items():nut[k].append((o,round(F(str(self.catalogo.foods[fid][c]))*R.SCALA_NUTRIENTI/(100*R.SCALA_OLIO))))
            else:
                if gr=='pane':pane.append((q,grammi))
                if gr=='pasta_riso' and unico is not None:
                    m.add(grammi.numerator*q<=R.PASTA_RISO['primo_con_secondo']*R.FATTORE_SCALA*grammi.denominator).only_enforce_if(unico.Not())
        for k,campo in CAMPI.items():
            base=r.nutrienti_base[k]-sum((F(str(i['grams']))*F(str(self.catalogo.foods[i['food_id']][campo]))/100 for i in r.oli),F(0))
            nut[k].append((q,round(base*R.SCALA_NUTRIENTI/R.FATTORE_SCALA)))
        # Recinto sul peso reale, con l'olio ridotto incluso.
        den=lcm(nonolio.denominator,r.peso.denominator)
        massa=int(nonolio*den)*q+sum(oli.values())*den
        m.add(massa>=ceil(r.peso*R.PORZIONE_MIN*R.FATTORE_SCALA*den)*s)
        m.add(massa<=floor(r.peso*R.PORZIONE_MAX*R.FATTORE_SCALA*den)*s)
        v=Voce(g,pasto,r,s,q,oli,nut,pane,olio);self.voci.append(v)
        self.objective.append(-self.rng.random()*R.PESO_CASUALE*s)
        return v

    def pasto(self,g,pasto):
        m=self.m;tipo='spuntino' if pasto.startswith('spuntino') else pasto
        main=tipo in ('pranzo','cena');u=m.new_bool_var(f'unico_{g}_{pasto}') if main else None
        c=m.new_bool_var(f'completo_{g}_{pasto}') if main else None
        ss=m.new_bool_var(f'secondo_contorno_{g}_{pasto}') if main else None
        if main:
            m.add(u+c+ss==1);self.completi.append(c)
            self.modelli[g,pasto]={'unico':u,'completo':c,'secondo_contorno':ss}
        vv=[];budget=minuti_pasto(tipo,g,self.profilo)
        for r in self.ammessi:
            d=r.riga;slot=d['meal_slot'];ruoli=set(d.get('ruoli_coperti') or [])
            if main:
                if slot not in ('primo','secondo','contorno'):continue
                if slot=='secondo' and 'proteina_principale' not in ruoli:continue
                if slot=='primo' and 'proteina_principale' in ruoli and 'base_amidacea' not in ruoli:continue
                if slot=='contorno' and r.gruppo_contorno is None:continue
            elif slot!=tipo:continue
            if tipo=='colazione' and any(self.catalogo.classificazione[i['food_id']]['gruppo']=='pane' and i['grams']>0 for i in r.ingredienti):continue
            if tipo=='pranzo' and g<=5 and self.profilo['pranzo_fuori'] and d.get('trasportabile') is not True:continue
            if (0 if r.pronto else d['prep_min'])>budget:continue
            v=self.aggiungi(g,pasto,r,u);vv.append(v)
        self.pasti[g,pasto]=vv
        if not main:
            m.add(sum(v.scelta for v in vv)==1 if tipo=='colazione' else sum(v.scelta for v in vv)<=1)
        else:
            primi=[v for v in vv if v.ricetta.riga['meal_slot']=='primo']
            secondi=[v for v in vv if v.ricetta.riga['meal_slot']=='secondo']
            primi_prot=[v for v in primi if 'proteina_principale' in v.ricetta.riga['ruoli_coperti']]
            primi_non=[v for v in primi if 'proteina_principale' not in v.ricetta.riga['ruoli_coperti']]
            m.add(sum(v.scelta for v in primi_non)==c)
            m.add(sum(v.scelta for v in primi_prot)<=u)
            m.add(sum(v.scelta for v in secondi)+sum(v.scelta for v in primi_prot)==1)
            prote_amido=[v for v in primi_prot+secondi if 'base_amidacea' in v.ricetta.riga['ruoli_coperti']]
            m.add(sum(v.scelta for v in prote_amido)>=u)
            m.add(sum(v.scelta for v in prote_amido)<=u+c)
            for categoria in ('verdura','base','pane'):
                sc=[v.scelta for v in vv if v.ricetta.riga['meal_slot']=='contorno' and v.ricetta.gruppo_contorno==categoria]
                m.add(sum(sc)<=ss if categoria=='base' else sum(sc)<=1)
            m.add(sum(v.scelta for v in vv if 'verdura' in v.ricetta.riga['ruoli_coperti'])>=1)
            m.add(sum(v.scelta for v in vv if 'base_amidacea' in v.ricetta.riga['ruoli_coperti'])>=c)
        m.add(sum((0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])*v.scelta for v in vv)<=budget)
        m.add(lin([t for v in vv for t in v.olio])<=R.OLIO_PASTO*R.SCALA_OLIO)

    def avanzi(self):
        m=self.m;preparazioni={}
        for v in self.voci:
            if v.giorno in self.cucina:preparazioni.setdefault((v.giorno,v.ricetta.riga['id']),[]).append(v.scelta)
        for v in self.voci:
            if v.giorno in self.cucina or v.ricetta.pronto:continue
            prima=[s for g in range(max(1,v.giorno-R.AVANZO_GIORNI),v.giorno) if g in self.cucina for s in preparazioni.get((g,v.ricetta.riga['id']),[])]
            m.add(v.scelta<=sum(prima))

    def nutrizione(self):
        m=self.m;S=R.SCALA_NUTRIENTI;wk={k:[] for k in CAMPI}
        for g in range(1,R.GIORNI+1):
            vs=[v for v in self.voci if v.giorno==g]
            ns={k:[t for v in vs for t in v.nutrienti[k]] for k in CAMPI}
            for k in CAMPI:wk[k]+=ns[k]
            kcal=lin(ns['kcal']);sale=lin(ns['sale_g']);sat=lin(ns['saturi_g']);prot=lin(ns['proteine_g'])
            m.add(kcal>=ceil((self.kcal*(1-R.TOLLERANZA_GIORNO)+R.MARGINE_KCAL)*S))
            m.add(kcal<=floor((self.kcal*(1+R.TOLLERANZA_GIORNO)-R.MARGINE_KCAL)*S))
            m.add(sale<=floor((R.SALE_GIORNO-R.MARGINE_G)*S))
            m.add(prot>=ceil((proteine_minime(self.profilo)+R.MARGINE_G)*S))
            m.add(sat*9*R.SATURI_GIORNO.denominator<=kcal*R.SATURI_GIORNO.numerator-ceil(R.MARGINE_ENERGIA_SATURI*S*R.SATURI_GIORNO.denominator))
            m.add(lin([t for v in vs for t in v.olio])<=R.OLIO_GIORNO*R.SCALA_OLIO)
            pane=[t for v in vs for t in v.pane];den=lcm(*(c.denominator for _,c in pane)) if pane else 1
            m.add(lin([(q,int(c*den)) for q,c in pane])<=R.PANE_GIORNO*R.FATTORE_SCALA*den)
            dev=m.new_int_var(0,ceil(self.kcal*S),f'dev{g}');m.add_abs_equality(dev,kcal-round(self.kcal*S))
            self.objective.append((1/S)*dev)
        k=lin(wk['kcal']);sat=lin(wk['saturi_g'])
        m.add(k>=ceil((self.kcal*(1-R.TOLLERANZA_MEDIA)+R.MARGINE_KCAL)*R.GIORNI*S))
        m.add(k<=floor((self.kcal*(1+R.TOLLERANZA_MEDIA)-R.MARGINE_KCAL)*R.GIORNI*S))
        m.add(lin(wk['sale_g'])<=floor((R.SALE_MEDIA-R.MARGINE_G)*R.GIORNI*S))
        m.add(sat*9*R.SATURI_MEDIA.denominator<=k*R.SATURI_MEDIA.numerator-ceil(R.MARGINE_ENERGIA_SATURI*S*R.GIORNI*R.SATURI_MEDIA.denominator))

    def vincoli_blocco3(self):
        from .vincoli_settimana import aggiungi
        aggiungi(self)

    def risolvi(self):
        from .suggerimento import prepara
        suggerimento=prepara(self)
        if suggerimento is not None:
            for i,v in suggerimento.items():self.m.add_hint(self.m.get_int_var_from_proto_index(i),v)
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=R.WORKERS
        solver.parameters.random_seed=self.seme%2147483648
        solver.parameters.max_deterministic_time=R.MAX_DETERMINISTIC_TIME
        solver.parameters.log_to_stdout=False
        solver.parameters.cp_model_probing_level=0
        solver.parameters.symmetry_level=0
        if suggerimento is not None:
            solver.parameters.cp_model_presolve=False
            solver.parameters.search_branching=cp_model.HINT_SEARCH
            solver.parameters.linearization_level=0
            solver.parameters.max_deterministic_time=R.MAX_DETERMINISTIC_TIME_CON_SUGGERIMENTO
            if not getattr(self,'suggerimento_ammissibile',True):
                solver.parameters.repair_hint=True
                solver.parameters.hint_conflict_limit=10000
                solver.parameters.linearization_level=2
                solver.parameters.max_deterministic_time=2

        status=solver.solve(self.m)
        info={'status':solver.status_name(status),'deterministic_time':solver.deterministic_time,'modello':'settimanale_unico','variabili':len(self.m.proto.variables),'suggerimento_completo':suggerimento is not None,'suggerimento_ammissibile':getattr(self,'suggerimento_ammissibile',False),'suggerimento_debug':dict(self.suggerimento_debug)}
        if status==cp_model.MODEL_INVALID:raise ValueError('CP-SAT MODEL_INVALID: '+solver.solution_info())
        if status not in (cp_model.FEASIBLE,cp_model.OPTIMAL):return None,status==cp_model.INFEASIBLE,info,[info]
        giorni=[[] for _ in range(R.GIORNI)]
        for v in self.voci:
            if solver.boolean_value(v.scelta):
                fattore=F(solver.value(v.fattore),R.FATTORE_SCALA)
                giorni[v.giorno-1].append((v.pasto,v.ricetta,fattore,{fid:F(solver.value(o),R.SCALA_OLIO) for fid,o in v.oli.items()},v.giorno not in self.cucina and not v.ricetta.pronto))
        return giorni,False,None,[info]


def genera(catalogo,kcal,seme,profilo,protein_g_min=None):
    return Settimana(catalogo,kcal,profilo,seme,protein_g_min).risolvi()
