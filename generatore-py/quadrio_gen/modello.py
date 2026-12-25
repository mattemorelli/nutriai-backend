"""Un unico CP-SAT settimanale: coefficienti interi e controlli esatti a valle."""
from fractions import Fraction as F
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from math import floor,ceil,lcm
import random
from ortools.sat.python import cp_model
from . import regole as R
from .calendario import da_profilo, normalizza, spuntini_pasti_scelti
from .catalogo import CAMPI,ricette_riservate
from .modello_cp import ModelloCP
from .metadati import minuti_pasto,pranzo_fuori_il


MESI_ESCLUSI_STAGIONE_PIATTO = {
    'inverno': frozenset((6, 7, 8, 9)),
    'estate': frozenset((11, 12, 1, 2, 3)),
}


def mesi_pasti(profilo):
    inizio = profilo.get('inizio_settimana')
    if inizio:
        lunedi = date.fromisoformat(inizio)
    else:
        oggi = datetime.now(ZoneInfo('Europe/Rome')).date()
        lunedi = oggi - timedelta(days=oggi.weekday())
    return tuple((lunedi + timedelta(days=g)).month for g in range(R.GIORNI))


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
    def __init__(self,catalogo,kcal,profilo,seme,protein_g_min=None,*,diagnostica=False,quote_limiti=None,gruppi_attivi=None,escludi_non_graditi=False,preferenze=True):
        profilo = normalizza(profilo)
        self.calendario = da_profilo(profilo)
        self.parziale = self.calendario.parziale
        self.D, self.N = self.calendario.D, self.calendario.N
        self.quote_giorni = {g: self.calendario.quota(g) for g in range(1, 8)}
        self.giorni_attivi = [g for g, quota in self.quote_giorni.items() if quota]
        self.diagnostica=diagnostica;self.gruppi_attivi=gruppi_attivi
        self.preferenze=preferenze;self.vincoli_obiettivo=[];self.minimi_energia=[];self.minimi_proteine=[]
        self._limiti_cache={};self._massa_cache={};self._coefficienti_base={};self._coefficienti_olio={};self._grammi_cache={}
        self.catalogo=catalogo;self.profilo=profilo;self.kcal=F(str(kcal));self.seme=seme
        self.m=(cp_model.CpModel() if not preferenze or diagnostica and gruppi_attivi is None else ModelloCP());self.voci=[];self.pasti={};self.completi=[];self.rng=random.Random(seme)
        self.assunzioni={g:self.m.new_bool_var("assunzione_"+g) for g in R.GRUPPI_CONFLITTO} if diagnostica else {}
        self.objective=[];self.ammessi=catalogo.ricette if diagnostica else catalogo.ammesse(profilo)
        self.vietati=catalogo.vietati(profilo)
        self.riservate=ricette_riservate(profilo)
        if gruppi_attivi is not None:
            if 'scelte_utente' in gruppi_attivi:self.ammessi=[r for r in self.ammessi if r.riga['id'] not in self.riservate and not any(i['food_id'] in self.vietati for i in r.ingredienti)]
            if 'solo_italia' in gruppi_attivi:self.ammessi=[r for r in self.ammessi if 'it' in (r.riga.get('mercati') or []) and (r.riga['paese']=='italia' or r.riga['paese'] in R.GENERICI and r.riga['profilo']=='neutro')]
        from .quote import gruppo,assetto,sgraditi
        self.sgraditi=sgraditi(catalogo,profilo)
        self.sgraditi_esclusi=self.sgraditi if escludi_non_graditi else set()
        self.ricette_sgradite=set()
        if self.sgraditi_esclusi:
            self.ricette_sgradite={r.riga['id'] for r in self.ammessi if any(
                i['food_id'] in self.sgraditi_esclusi and i['grams']>0 and
                catalogo.classificazione[i['food_id']]['gruppo']!='olio' for i in r.ingredienti)}
            if not diagnostica:
                self.ammessi=[r for r in self.ammessi if r.riga['id'] not in self.ricette_sgradite]
        self.protein_target=F(str(protein_g_min)) if protein_g_min is not None else proteine_minime(profilo)
        self.gruppi_quote={r.riga['id']:gruppo(r,catalogo) for r in self.ammessi}
        self.quote_limiti,self.quote_consigliate,_,self.gruppi_non_graditi=assetto({**profilo,'kcal':kcal})
        if quote_limiti is not None:self.quote_limiti=dict(quote_limiti)
        self.modelli={};self.unici_reali={}
        self.cucina=set(profilo['giorni_cucina'])
        self.mesi_pasti = mesi_pasti(profilo)
        for g in self.giorni_attivi:
            for pasto in self.calendario.pasti_richiesti(g):
                self.pasto(g, pasto)
            if self.calendario.scelta == 'tutti' or spuntini_pasti_scelti(profilo, self.calendario):
                self.pasto(g,'spuntino_1');self.pasto(g,'spuntino_2')
        self.regola("modelli",sum(self.completi)<=R.COMPLETI_MAX)
        self.avanzi();self.nutrizione();self.vincoli_blocco3()
        from .varieta import aggiungi as varieta
        varieta(self)
        if not diagnostica and preferenze:
            from .obiettivo import aggiungi as aggiungi_preferenze
            aggiungi_preferenze(self)
            self.m.minimize(sum(self.objective))
        elif diagnostica:
            from .conflitti import conseguenze_disponibilita
            conseguenze_disponibilita(self)
            self.m.add_assumptions(list(self.assunzioni.values()))

    def regola(self,gruppo,expr):
        c=self.m.add(expr if self.gruppi_attivi is None or gruppo in self.gruppi_attivi else True)
        minimi={'calorie':self.minimi_energia,'proteine_minime':self.minimi_proteine}.get(gruppo)
        if minimi is not None and c.proto.has_linear():
            dominio=list(c.proto.linear.domain)
            if len(dominio)==2 and dominio[0]>-10**17 and dominio[1]>10**17:minimi.append(c.index)
        if self.diagnostica and self.gruppi_attivi is None:c.only_enforce_if(self.assunzioni[gruppo])
        return c

    def conseguenza(self,gruppi,expr):
        c=self.m.add(expr if self.gruppi_attivi is None or set(gruppi)<=self.gruppi_attivi else True)
        if self.diagnostica and self.gruppi_attivi is None:c.only_enforce_if([self.assunzioni[g] for g in gruppi])
        return c

    def aggiungi(self,g,pasto,r,unico):
        m=self.m;d=r.riga;ruoli=set(d.get('ruoli_coperti') or [])
        s=m.new_bool_var(f's_{g}_{pasto}_{d["id"]}')
        if self.diagnostica and d['id'] in self.ricette_sgradite:
            self.regola('scelte_utente',s==0)
        chiave=(d['id'],unico is None)
        if chiave not in self._limiti_cache:
            massimo=R.PORZIONE_MAX
            for i in r.ingredienti:
                gr=self.catalogo.classificazione[i['food_id']]['gruppo']
                gruppo_colazione=d.get('_ab_gruppo_colazione')
                if (gr is None and not gruppo_colazione) or gr=='olio' or i['grams']==0:continue
                tetto=R.tetto_porzione(gr,self.catalogo.foods[i['food_id']],unico is not None,gruppo_colazione=gruppo_colazione)
                massimo=min(massimo,F(str(tetto))/F(str(i['grams'])))
            self._limiti_cache[chiave]=floor(massimo*R.FATTORE_SCALA)
        hi=self._limiti_cache[chiave]
        q=m.new_int_var(0,R.DIAGNOSI_FATTORE_DOMINIO if self.diagnostica and (self.gruppi_attivi is None or 'porzioni' not in self.gruppi_attivi) else max(0,hi),f'q_{g}_{pasto}_{d["id"]}')
        self.regola("porzioni",q>=ceil(R.PORZIONE_MIN*R.FATTORE_SCALA)*s)
        self.regola("porzioni",q<=max(0,hi)*s)
        if hi<ceil(R.PORZIONE_MIN*R.FATTORE_SCALA):self.regola('porzioni',s==0)
        if self.diagnostica:m.add(q<=R.DIAGNOSI_FATTORE_DOMINIO*s);m.add(q>=s)
        # Inviluppo della stessa porzione condizionale: non aggiunge regole,
        # ma rende visibile anche al rilassamento il tetto 100/110 del pasto.
        nonhi=hi
        if unico is not None:
            for i in r.ingredienti:
                if self.catalogo.classificazione[i['food_id']]['gruppo']=='pasta_riso' and i['grams']>0:
                    nonhi=min(nonhi,floor(F(str(R.tetto_porzione('pasta_riso',self.catalogo.foods[i['food_id']])))*R.FATTORE_SCALA/F(str(i['grams']))))
            if nonhi<hi and (d['meal_slot']=='primo' and 'proteina_principale' not in ruoli or d['meal_slot']=='contorno' and r.gruppo_contorno=='base'):
                # Queste selezioni implicano già unico=false nei modelli.
                self.conseguenza(['porzioni','modelli'],q<=nonhi*s)
            if nonhi<hi:
                z=m.new_bool_var(f'porzione_unico_{g}_{pasto}_{d["id"]}')
                m.add(z<=s);m.add(z<=unico);m.add(z>=s+unico-1)
                self.regola('porzioni',q<=nonhi*s+(hi-nonhi)*z)
        oli={};nut={k:[] for k in CAMPI};pane=[];olio=[]
        if d['id'] not in self._massa_cache:
            nonolio=r.peso-sum((F(str(i['grams'])) for i in r.oli),F(0));den=lcm(nonolio.denominator,r.peso.denominator)
            self._massa_cache[d['id']]=(nonolio,den,ceil(r.peso*R.PORZIONE_MIN*R.FATTORE_SCALA*den),floor(r.peso*R.PORZIONE_MAX*R.FATTORE_SCALA*den))
        nonolio,den,peso_min,peso_max=self._massa_cache[d['id']]
        for i in r.ingredienti:
            fid=i['food_id'];gr=self.catalogo.classificazione[fid]['gruppo'];gkey=(d['id'],fid,str(i['grams']))
            if gkey not in self._grammi_cache:self._grammi_cache[gkey]=F(str(i['grams']))
            grammi=self._grammi_cache[gkey]
            if gr=='olio':
                o=m.new_int_var(0,max(0,ceil(grammi*(R.DIAGNOSI_FATTORE_DOMINIO/R.FATTORE_SCALA if self.diagnostica else R.PORZIONE_MAX)*R.SCALA_OLIO)),f'o_{g}_{pasto}_{d["id"]}_{fid}')
                # mg olio <= grammi ricetta * fattore in millesimi, esattamente.
                m.add(o*grammi.denominator<=grammi.numerator*q)
                oli[fid]=o;olio.append((o,1))
                self.regola('porzioni',o<=R.TETTI['olio']*R.SCALA_OLIO)
                if fid in self.sgraditi_esclusi:
                    self.regola('scelte_utente',o==0)
                for k,c in CAMPI.items():
                    if (fid,k) not in self._coefficienti_olio:self._coefficienti_olio[fid,k]=round(F(str(self.catalogo.foods[fid][c]))*R.SCALA_NUTRIENTI/(100*R.SCALA_OLIO))
                    nut[k].append((o,self._coefficienti_olio[fid,k]))
            else:
                if gr=='pane':pane.append((q,grammi))
                if gr=='pasta_riso' and unico is not None:
                    self.regola('porzioni',grammi.numerator*q<=R.tetto_porzione(gr,self.catalogo.foods[fid])*R.FATTORE_SCALA*grammi.denominator).only_enforce_if(unico.Not())
        for k,campo in CAMPI.items():
            if (d['id'],k) not in self._coefficienti_base:
                base=r.nutrienti_base[k]-sum((F(str(i['grams']))*F(str(self.catalogo.foods[i['food_id']][campo]))/100 for i in r.oli),F(0))
                self._coefficienti_base[d['id'],k]=round(base*R.SCALA_NUTRIENTI/R.FATTORE_SCALA)
            nut[k].append((q,self._coefficienti_base[d['id'],k]))
        # Recinto sul peso reale, con l'olio ridotto incluso.
        massa=int(nonolio*den)*q+sum(oli.values())*den
        self.regola("porzioni",massa>=peso_min*s)
        self.regola("porzioni",massa<=peso_max*s)
        v=Voce(g,pasto,r,s,q,oli,nut,pane,olio);self.voci.append(v)
        if self.preferenze:self.objective.append(-self.rng.random()*R.PESO_CASUALE*s)
        return v

    def piatto_in_stagione(self, ricetta, giorno):
        esclusi = MESI_ESCLUSI_STAGIONE_PIATTO.get(ricetta.riga.get('stagione_piatto'), ())
        return self.mesi_pasti[giorno - 1] not in esclusi

    def adatta_al_pasto(self, ricetta, tipo):
        return True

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
            if not self.piatto_in_stagione(r, g) or not self.adatta_al_pasto(r, tipo):continue
            if (not self.diagnostica or self.gruppi_attivi is not None and 'pane' in self.gruppi_attivi) and tipo=='colazione' and any(self.catalogo.classificazione[i['food_id']]['gruppo']=='pane' and i['grams']>0 for i in r.ingredienti):continue
            if (not self.diagnostica or self.gruppi_attivi is not None and 'trasportabili' in self.gruppi_attivi) and tipo=='pranzo' and pranzo_fuori_il(self.profilo,g) and d.get('trasportabile') is not True:continue
            if (not self.diagnostica or self.gruppi_attivi is not None and 'tempo' in self.gruppi_attivi) and self.minuti(r,g)>budget:continue
            v=self.aggiungi(g,pasto,r,unico_reale);vv.append(v)
            if self.diagnostica:
                if d['id'] in self.riservate or any(i['food_id'] in self.vietati for i in r.ingredienti):self.regola('scelte_utente',v.scelta==0)
                if not ('it' in (d.get('mercati') or []) and (d['paese']=='italia' or d['paese'] in R.GENERICI and d['profilo']=='neutro')):self.regola('solo_italia',v.scelta==0)
                if tipo=='colazione' and any(self.catalogo.classificazione[i['food_id']]['gruppo']=='pane' and i['grams']>0 for i in r.ingredienti):self.regola('pane',v.scelta==0)
                if tipo=='pranzo' and pranzo_fuori_il(self.profilo,g) and d.get('trasportabile') is not True:self.regola('trasportabili',v.scelta==0)
                if self.minuti(r,g)>budget:self.regola('tempo',v.scelta==0)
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
        self.regola('tempo',sum(self.minuti(v.ricetta,g)*v.scelta for v in vv)<=budget)
        self.regola('olio',lin([t for v in vv for t in v.olio])<=R.OLIO_PASTO*R.SCALA_OLIO)

    def minuti(self,ricetta,giorno):
        # Un avanzo si scalda e basta: i minuti di preparazione contano solo il giorno in cui si cucina.
        return 0 if ricetta.pronto or giorno not in self.cucina else ricetta.riga['prep_min']

    def avanzi(self):
        m=self.m;preparazioni={}
        for v in self.voci:
            if v.giorno in self.cucina:preparazioni.setdefault((v.giorno,v.ricetta.riga['id']),[]).append(v.scelta)
        for v in self.voci:
            if v.giorno in self.cucina or v.ricetta.pronto:continue
            prima=[s for g in range(max(1,v.giorno-R.AVANZO_GIORNI),v.giorno) if g in self.cucina for s in preparazioni.get((g,v.ricetta.riga['id']),[])]
            self.regola('avanzi_giorni_senza_cucina',v.scelta<=sum(prima))

    def fascia_calorica_giorno(self, g):
        quota = self.quote_giorni[g]
        if not quota:
            return 0, 0
        target = self.kcal * quota
        return (target*(1-R.TOLLERANZA_GIORNO) + R.MARGINE_KCAL,
                target*(1+R.TOLLERANZA_GIORNO) - R.MARGINE_KCAL)

    def fascia_calorica_pasto(self, pasto):
        obiettivo = self.kcal * self.calendario.quota_pasto(pasto)
        return obiettivo*4/5 + R.MARGINE_KCAL, obiettivo*6/5 - R.MARGINE_KCAL

    def minimo_proteico_giorno(self, g):
        quota = self.quote_giorni[g]
        return proteine_minime(self.profilo)*quota + R.MARGINE_G if quota else 0

    def pasti_con_fascia_calorica(self, g):
        return self.calendario.pasti_richiesti(g) if self.parziale else ()

    def giorno_intero(self, g):
        return not self.parziale

    def calorie_giorno(self, g, kcal):
        minimo, massimo = self.fascia_calorica_giorno(g)
        self.regola("calorie", kcal >= ceil(minimo*R.SCALA_NUTRIENTI))
        self.regola("calorie", kcal <= floor(massimo*R.SCALA_NUTRIENTI))

    def fascia_calorica_settimana(self):
        tolleranza = F(3,100) if self.parziale else R.TOLLERANZA_MEDIA
        return ((self.kcal*(1-tolleranza) + R.MARGINE_KCAL)*self.D,
                (self.kcal*(1+tolleranza) - R.MARGINE_KCAL)*self.D)

    def nutrizione(self):
        m=self.m;S=R.SCALA_NUTRIENTI;wk={k:[] for k in CAMPI}
        for g in self.giorni_attivi:
            quota = self.quote_giorni[g]
            target = self.kcal * quota
            for pasto in self.pasti_con_fascia_calorica(g):
                energia = lin([t for v in self.pasti[g,pasto] for t in v.nutrienti['kcal']])
                minimo, massimo = self.fascia_calorica_pasto(pasto)
                self.regola("calorie", energia >= ceil(minimo*S))
                self.regola("calorie", energia <= floor(massimo*S))
            vs=[v for v in self.voci if v.giorno==g]
            ns={k:[t for v in vs for t in v.nutrienti[k]] for k in CAMPI}
            for k in CAMPI:wk[k]+=ns[k]
            kcal=lin(ns['kcal']);sale=lin(ns['sale_g']);sat=lin(ns['saturi_g']);prot=lin(ns['proteine_g'])
            self.calorie_giorno(g, kcal)
            if self.giorno_intero(g):self.regola("sale",sale<=floor((R.SALE_GIORNO-R.MARGINE_G)*S))
            self.regola("proteine_minime",prot>=ceil(self.minimo_proteico_giorno(g)*S))
            if self.giorno_intero(g):self.regola("saturi",sat*9*R.SATURI_GIORNO.denominator<=kcal*R.SATURI_GIORNO.numerator-ceil(R.MARGINE_ENERGIA_SATURI*S*R.SATURI_GIORNO.denominator))
            self.regola("olio",lin([t for v in vs for t in v.olio])<=R.OLIO_GIORNO*R.SCALA_OLIO)
            pane=[t for v in vs for t in v.pane];den=lcm(*(c.denominator for _,c in pane)) if pane else 1
            self.regola("pane",lin([(q,int(c*den)) for q,c in pane])<=R.PANE_GIORNO*R.FATTORE_SCALA*den)
            if not self.diagnostica and self.preferenze:
                dev=m.new_int_var(0,ceil(target*S),f'dev{g}');self.vincoli_obiettivo.append(m.add_abs_equality(dev,kcal-round(target*S)).index)
                self.objective.append((1/S)*dev)
        if not self.D:return
        k=lin(wk['kcal']);sat=lin(wk['saturi_g'])
        self.calorie_media(k)
        self.regola("sale",lin(wk['sale_g'])<=floor((R.SALE_MEDIA-R.MARGINE_G)*self.D*S))
        self.regola("saturi",sat*9*R.SATURI_MEDIA.denominator<=k*R.SATURI_MEDIA.numerator-ceil(R.MARGINE_ENERGIA_SATURI*S*self.D*R.SATURI_MEDIA.denominator))

    def calorie_media(self,k):
        S=R.SCALA_NUTRIENTI
        minimo, massimo = self.fascia_calorica_settimana()
        return (
            self.regola("calorie",k>=ceil(minimo*S)),
            self.regola("calorie",k<=floor(massimo*S)),
        )

    def vincoli_blocco3(self):
        from .vincoli_settimana import aggiungi
        aggiungi(self)

    def risolvi(self):
        from .suggerimento import prepara
        from .certificato_energia import stima,certifica,affina,prepara as dati_limite
        superiore=stima(self)
        if superiore is not None:
            superiore,_=affina(self,dati_limite(self),set(R.GRUPPI_CONFLITTO),(2000,200000,110000),0)
        minimo=ceil((self.kcal*(1-R.TOLLERANZA_MEDIA)+R.MARGINE_KCAL)*R.GIORNI*1000)
        parziale=False;proiezione=None;metodo='aritmetico'
        if superiore is not None and minimo<=superiore<self.kcal*R.GIORNI*1000:
            from .suggerimento_sat import prepara as globale
            suggerimento,proiezione=globale(self,superiore);parziale=suggerimento is not None;metodo='proiezione_necessaria'
            self.suggerimento_debug={};self.suggerimento_ammissibile=False
        elif superiore is not None and superiore<minimo:
            suggerimento=None;self.suggerimento_debug={};self.suggerimento_ammissibile=False
        else:suggerimento=prepara(self)
        if suggerimento is None and getattr(self,'richiedi_suggerimento_globale',False) and not (superiore is not None and superiore<minimo):
            from .suggerimento_sat import prepara as globale
            suggerimento,proiezione=globale(self,superiore);parziale=suggerimento is not None;metodo='proiezione_necessaria'
            self.suggerimento_ammissibile=False
        self.valori_suggerimento=suggerimento
        if suggerimento is not None and not parziale:
            ii=sorted(suggerimento);self.m.proto.solution_hint.vars.extend(ii);self.m.proto.solution_hint.values.extend([suggerimento[i] for i in ii])
        self.certificato_energia=None
        if superiore is not None and superiore<minimo or suggerimento is not None and not parziale and not getattr(self,'suggerimento_ammissibile',True):
            self.certificato_energia=certifica(self)
            if self.certificato_energia:self.conseguenza(self.certificato_energia['gruppi'],False)
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=R.WORKERS
        solver.parameters.random_seed=self.seme%2147483648
        solver.parameters.max_deterministic_time=R.MAX_DETERMINISTIC_TIME
        solver.parameters.log_to_stdout=False
        solver.parameters.cp_model_probing_level=0
        solver.parameters.symmetry_level=0
        if parziale:
            from .suggerimento_sat import imposta_strategia
            imposta_strategia(self.m,suggerimento)
            solver.parameters.cp_model_presolve=False;solver.parameters.search_branching=cp_model.FIXED_SEARCH
            solver.parameters.linearization_level=0;solver.parameters.max_deterministic_time=3;solver.parameters.stop_after_first_solution=True
        elif suggerimento is not None:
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
        info={'metodo_suggerimento':metodo,'proiezione':proiezione,'certificato_energia':self.certificato_energia,'status':solver.status_name(status),'deterministic_time':round(solver.deterministic_time,R.DECIMALI_TEMPI_DIAGNOSTICI),'modello':'settimanale_unico','variabili':len(self.m.proto.variables),'suggerimento_completo':suggerimento is not None and not parziale,'suggerimento_ammissibile':getattr(self,'suggerimento_ammissibile',False),'suggerimento_debug':dict(self.suggerimento_debug)}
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
