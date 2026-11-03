"""Un unico CP-SAT settimanale: coefficienti interi e controlli esatti a valle."""
from fractions import Fraction as F
from dataclasses import dataclass
from math import floor,ceil,lcm
import random
from ortools.sat.python import cp_model
from . import regole as R
from .catalogo import CAMPI
from .metadati import minuti_pasto,pranzo_fuori_il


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
    def __init__(self,catalogo,kcal,profilo,seme,protein_g_min=None,*,diagnostica=False,quote_limiti=None):
        self.diagnostica=diagnostica
        self.catalogo=catalogo;self.profilo=profilo;self.kcal=F(str(kcal));self.seme=seme
        self.m=cp_model.CpModel();self.voci=[];self.pasti={};self.completi=[];self.rng=random.Random(seme)
        self.assunzioni={g:self.m.new_bool_var("assunzione_"+g) for g in R.GRUPPI_CONFLITTO} if diagnostica else {}
        self.objective=[];self.ammessi=catalogo.ricette if diagnostica else catalogo.ammesse(profilo)
        self.vietati=catalogo.vietati(profilo)
        from .quote import gruppo,assetto,sgraditi
        self.protein_target=F(str(protein_g_min)) if protein_g_min is not None else proteine_minime(profilo)
        self.gruppi_quote={r.riga['id']:gruppo(r,catalogo) for r in self.ammessi}
        self.quote_limiti,self.quote_consigliate,_,self.gruppi_non_graditi=assetto({**profilo,'kcal':kcal})
        if quote_limiti is not None:self.quote_limiti=dict(quote_limiti)
        self.sgraditi=sgraditi(catalogo,profilo);self.modelli={};self.unici_reali={}
        self.cucina=set(profilo['giorni_cucina'])
        for g in range(1,R.GIORNI+1):
            self.pasto(g,'colazione')
            self.pasto(g,'pranzo');self.pasto(g,'cena')
            self.pasto(g,'spuntino_1');self.pasto(g,'spuntino_2')
        self.regola("modelli",sum(self.completi)<=R.COMPLETI_MAX)
        self.avanzi();self.nutrizione();self.vincoli_blocco3()
        if not diagnostica:
            from .obiettivo import aggiungi as preferenze
            preferenze(self)
            self.m.minimize(sum(self.objective))
        else:
            from .conflitti import conseguenze_disponibilita
            conseguenze_disponibilita(self)
            self.m.add_assumptions(list(self.assunzioni.values()))

    def regola(self,gruppo,expr):
        c=self.m.add(expr)
        if self.diagnostica:c.only_enforce_if(self.assunzioni[gruppo])
        return c

    def conseguenza(self,gruppi,expr):
        c=self.m.add(expr)
        if self.diagnostica:c.only_enforce_if([self.assunzioni[g] for g in gruppi])
        return c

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
        q=m.new_int_var(0,R.DIAGNOSI_FATTORE_DOMINIO if self.diagnostica else max(0,hi),f'q_{g}_{pasto}_{d["id"]}')
        self.regola("porzioni",q>=ceil(R.PORZIONE_MIN*R.FATTORE_SCALA)*s)
        self.regola("porzioni",q<=max(0,hi)*s)
        if self.diagnostica:m.add(q<=R.DIAGNOSI_FATTORE_DOMINIO*s);m.add(q>=s)
        oli={};nut={k:[] for k in CAMPI};pane=[];olio=[]
        nonolio=r.peso-sum((F(str(i['grams'])) for i in r.oli),F(0))
        for i in r.ingredienti:
            fid=i['food_id'];gr=self.catalogo.classificazione[fid]['gruppo'];grammi=F(str(i['grams']))
            if gr=='olio':
                o=m.new_int_var(0,max(0,ceil(grammi*(R.DIAGNOSI_FATTORE_DOMINIO/R.FATTORE_SCALA if self.diagnostica else R.PORZIONE_MAX)*R.SCALA_OLIO)),f'o_{g}_{pasto}_{d["id"]}_{fid}')
                # mg olio <= grammi ricetta * fattore in millesimi, esattamente.
                m.add(o*grammi.denominator<=grammi.numerator*q)
                oli[fid]=o;olio.append((o,1))
                self.regola('porzioni',o<=R.TETTI['olio']*R.SCALA_OLIO)
                for k,c in CAMPI.items():nut[k].append((o,round(F(str(self.catalogo.foods[fid][c]))*R.SCALA_NUTRIENTI/(100*R.SCALA_OLIO))))
            else:
                if gr=='pane':pane.append((q,grammi))
                if gr=='pasta_riso' and unico is not None:
                    self.regola('porzioni',grammi.numerator*q<=R.PASTA_RISO['primo_con_secondo']*R.FATTORE_SCALA*grammi.denominator).only_enforce_if(unico.Not())
        for k,campo in CAMPI.items():
            base=r.nutrienti_base[k]-sum((F(str(i['grams']))*F(str(self.catalogo.foods[i['food_id']][campo]))/100 for i in r.oli),F(0))
            nut[k].append((q,round(base*R.SCALA_NUTRIENTI/R.FATTORE_SCALA)))
        # Recinto sul peso reale, con l'olio ridotto incluso.
        den=lcm(nonolio.denominator,r.peso.denominator)
        massa=int(nonolio*den)*q+sum(oli.values())*den
        self.regola("porzioni",massa>=ceil(r.peso*R.PORZIONE_MIN*R.FATTORE_SCALA*den)*s)
        self.regola("porzioni",massa<=floor(r.peso*R.PORZIONE_MAX*R.FATTORE_SCALA*den)*s)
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
        unico_reale=m.new_bool_var(f'unico_reale_{g}_{pasto}') if self.diagnostica and main else u
        if main:self.unici_reali[g,pasto]=unico_reale
        vv=[];budget=minuti_pasto(tipo,g,self.profilo)
        for r in self.ammessi:
            d=r.riga;slot=d['meal_slot'];ruoli=set(d.get('ruoli_coperti') or [])
            if main:
                if slot not in ('primo','secondo','contorno'):continue
                if slot=='secondo' and 'proteina_principale' not in ruoli:continue
                if slot=='primo' and 'proteina_principale' in ruoli and 'base_amidacea' not in ruoli:continue
                if slot=='contorno' and r.gruppo_contorno is None:continue
            elif slot!=tipo:continue
            if not self.diagnostica and tipo=='colazione' and any(self.catalogo.classificazione[i['food_id']]['gruppo']=='pane' and i['grams']>0 for i in r.ingredienti):continue
            if not self.diagnostica and tipo=='pranzo' and pranzo_fuori_il(self.profilo,g) and d.get('trasportabile') is not True:continue
            if not self.diagnostica and (0 if r.pronto else d['prep_min'])>budget:continue
            v=self.aggiungi(g,pasto,r,unico_reale);vv.append(v)
            if self.diagnostica:
                if any(i['food_id'] in self.vietati for i in r.ingredienti):self.regola('scelte_utente',v.scelta==0)
                if not ('it' in (d.get('mercati') or []) and (d['paese']=='italia' or d['paese'] in R.GENERICI and d['profilo']=='neutro')):self.regola('solo_italia',v.scelta==0)
                if tipo=='colazione' and any(self.catalogo.classificazione[i['food_id']]['gruppo']=='pane' and i['grams']>0 for i in r.ingredienti):self.regola('pane',v.scelta==0)
                if tipo=='pranzo' and pranzo_fuori_il(self.profilo,g) and d.get('trasportabile') is not True:self.regola('trasportabili',v.scelta==0)
                if (0 if r.pronto else d['prep_min'])>budget:self.regola('tempo',v.scelta==0)
        self.pasti[g,pasto]=vv
        if not main:
            m.add(sum(v.scelta for v in vv)==1) if tipo=='colazione' else self.regola('spuntini',sum(v.scelta for v in vv)<=1)
        else:
            primi=[v for v in vv if v.ricetta.riga['meal_slot']=='primo']
            secondi=[v for v in vv if v.ricetta.riga['meal_slot']=='secondo']
            primi_prot=[v for v in primi if 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or [])]
            primi_non=[v for v in primi if 'proteina_principale' not in (v.ricetta.riga.get('ruoli_coperti') or [])]
            m.add(sum(v.scelta for v in primi_non)<=1)
            self.regola('modelli',sum(v.scelta for v in primi_non)==c)
            self.regola('modelli',sum(v.scelta for v in primi_prot)<=u)
            m.add(sum(v.scelta for v in secondi)+sum(v.scelta for v in primi_prot)==1)
            prote_amido=[v for v in primi_prot+secondi if 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or [])]
            if self.diagnostica:
                # Definizione del modello effettivo, indipendente dalla regola
                # che ne impone l'ammissibilità: serve a porzioni e ripetizioni.
                uno=m.new_bool_var(f'una_principale_{g}_{pasto}')
                m.add(uno+sum(v.scelta for v in primi_non)==1)
                base=m.new_bool_var(f'base_principale_{g}_{pasto}');bs=sum(v.scelta for v in prote_amido)
                m.add(bs>=1).only_enforce_if(base);m.add(bs==0).only_enforce_if(base.Not())
                verd=m.new_bool_var(f'verdura_reale_{g}_{pasto}');vs=sum(v.scelta for v in vv if 'verdura' in (v.ricetta.riga.get('ruoli_coperti') or []))
                m.add(vs>=1).only_enforce_if(verd);m.add(vs==0).only_enforce_if(verd.Not())
                for z in (uno,base,verd):m.add(unico_reale<=z)
                m.add(unico_reale>=uno+base+verd-2)
                self.regola('modelli',u==unico_reale)
            self.regola('modelli',sum(v.scelta for v in prote_amido)>=u)
            self.regola('modelli',sum(v.scelta for v in prote_amido)<=u+c)
            for categoria in ('verdura','base','pane'):
                sc=[v.scelta for v in vv if v.ricetta.riga['meal_slot']=='contorno' and v.ricetta.gruppo_contorno==categoria]
                m.add(sum(sc)<=1)
                if categoria=='base':self.regola('modelli',sum(sc)<=ss)
            self.regola('modelli',sum(v.scelta for v in vv if 'verdura' in (v.ricetta.riga.get('ruoli_coperti') or []))>=1)
            self.regola('modelli',sum(v.scelta for v in vv if 'base_amidacea' in (v.ricetta.riga.get('ruoli_coperti') or []))>=c)
        self.regola('tempo',sum((0 if v.ricetta.pronto else v.ricetta.riga['prep_min'])*v.scelta for v in vv)<=budget)
        self.regola('olio',lin([t for v in vv for t in v.olio])<=R.OLIO_PASTO*R.SCALA_OLIO)

    def avanzi(self):
        m=self.m;preparazioni={}
        for v in self.voci:
            if v.giorno in self.cucina:preparazioni.setdefault((v.giorno,v.ricetta.riga['id']),[]).append(v.scelta)
        for v in self.voci:
            if v.giorno in self.cucina or v.ricetta.pronto:continue
            prima=[s for g in range(max(1,v.giorno-R.AVANZO_GIORNI),v.giorno) if g in self.cucina for s in preparazioni.get((g,v.ricetta.riga['id']),[])]
            self.regola('avanzi_giorni_senza_cucina',v.scelta<=sum(prima))

    def nutrizione(self):
        m=self.m;S=R.SCALA_NUTRIENTI;wk={k:[] for k in CAMPI}
        for g in range(1,R.GIORNI+1):
            vs=[v for v in self.voci if v.giorno==g]
            ns={k:[t for v in vs for t in v.nutrienti[k]] for k in CAMPI}
            for k in CAMPI:wk[k]+=ns[k]
            kcal=lin(ns['kcal']);sale=lin(ns['sale_g']);sat=lin(ns['saturi_g']);prot=lin(ns['proteine_g'])
            self.regola("calorie",kcal>=ceil((self.kcal*(1-R.TOLLERANZA_GIORNO)+R.MARGINE_KCAL)*S))
            self.regola("calorie",kcal<=floor((self.kcal*(1+R.TOLLERANZA_GIORNO)-R.MARGINE_KCAL)*S))
            self.regola("sale",sale<=floor((R.SALE_GIORNO-R.MARGINE_G)*S))
            self.regola("proteine_minime",prot>=ceil((proteine_minime(self.profilo)+R.MARGINE_G)*S))
            self.regola("saturi",sat*9*R.SATURI_GIORNO.denominator<=kcal*R.SATURI_GIORNO.numerator-ceil(R.MARGINE_ENERGIA_SATURI*S*R.SATURI_GIORNO.denominator))
            self.regola("olio",lin([t for v in vs for t in v.olio])<=R.OLIO_GIORNO*R.SCALA_OLIO)
            pane=[t for v in vs for t in v.pane];den=lcm(*(c.denominator for _,c in pane)) if pane else 1
            self.regola("pane",lin([(q,int(c*den)) for q,c in pane])<=R.PANE_GIORNO*R.FATTORE_SCALA*den)
            if not self.diagnostica:
                dev=m.new_int_var(0,ceil(self.kcal*S),f'dev{g}');m.add_abs_equality(dev,kcal-round(self.kcal*S))
                self.objective.append((1/S)*dev)
        k=lin(wk['kcal']);sat=lin(wk['saturi_g'])
        self.regola("calorie",k>=ceil((self.kcal*(1-R.TOLLERANZA_MEDIA)+R.MARGINE_KCAL)*R.GIORNI*S))
        self.regola("calorie",k<=floor((self.kcal*(1+R.TOLLERANZA_MEDIA)-R.MARGINE_KCAL)*R.GIORNI*S))
        self.regola("sale",lin(wk['sale_g'])<=floor((R.SALE_MEDIA-R.MARGINE_G)*R.GIORNI*S))
        self.regola("saturi",sat*9*R.SATURI_MEDIA.denominator<=k*R.SATURI_MEDIA.numerator-ceil(R.MARGINE_ENERGIA_SATURI*S*R.GIORNI*R.SATURI_MEDIA.denominator))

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
        if status==cp_model.INFEASIBLE:
            from .conflitti import spiega
            motivo,prova=spiega(self);info['conflitto']=prova
            return None,True,{'status':'INFEASIBLE','conflitto':motivo},[info]
        if status not in (cp_model.FEASIBLE,cp_model.OPTIMAL):return None,False,info,[info]
        giorni=[[] for _ in range(R.GIORNI)]
        for v in self.voci:
            if solver.boolean_value(v.scelta):
                fattore=F(solver.value(v.fattore),R.FATTORE_SCALA)
                giorni[v.giorno-1].append((v.pasto,v.ricetta,fattore,{fid:F(solver.value(o),R.SCALA_OLIO) for fid,o in v.oli.items()},v.giorno not in self.cucina and not v.ricetta.pronto))
        return giorni,False,None,[info]


def genera(catalogo,kcal,seme,profilo,protein_g_min=None):
    return Settimana(catalogo,kcal,profilo,seme,protein_g_min).risolvi()
