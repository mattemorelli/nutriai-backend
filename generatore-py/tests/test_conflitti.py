"""I3: sei conflitti veri; ogni rimozione produce un testimone controllato."""
import copy,gc,hashlib,json,os,time
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import pytest
from ortools.sat.python import cp_model
from quadrio_gen.catalogo import Catalogo,CAMPI
from quadrio_gen.modello import Settimana,proteine_minime
from quadrio_gen.conflitti import riduci,controlla
from quadrio_gen.quote import assetto
from quadrio_gen import regole as R
ROOT=Path(__file__).parents[2]
PROFILI={p['id']:p for p in json.loads((ROOT/'banco/profili.json').read_text())}

def scelta(c,t='allergia'):return {'categoria':c,'tipo':t,'severita':'assoluto'}
def casi():
    b=copy.deepcopy(PROFILI['P01']);p31=copy.deepcopy(PROFILI['P31']);p31['vincoli'][0]['severita']='assoluto'
    return [('P17_vecchia_quota',PROFILI['P17'],True),('P31_legumi_assoluti',p31,False),('cena_5_minuti',{**b,'cena_min':5},False),('200_kcal_120_kg',{**b,'kcal':200,'peso_kg':120},False),('vegetariano_multi_allergie',{**b,'dieta':'vegetariano','kcal':2000,'vincoli':[scelta('glutine'),scelta('lattosio','intolleranza'),scelta('frutta_guscio'),scelta('legumi')]},False),('fuori_7_giorni_cucina_1',{**b,'pranzo_fuori':True,'pranzo_fuori_giorni':[1,2,3,4,5,6,7],'giorni_cucina':[1]},False)]

@pytest.fixture(scope='module')
def catalogo():return Catalogo(json.loads((ROOT/'banco/catalogo/2026-11-03-2F.json').read_text()))

def leggi(v):return [v[i] for i in range(len(v))]

def verifica_testimone(w,s,attivi):
    # Controllo indipendente dell'intero assegnamento, non soltanto dello stato.
    valori=list(s.response_proto.solution)
    assert len(valori)==len(w.m.proto.variables)
    def lit(i):return bool(valori[i]) if i>=0 else not valori[-i-1]
    def expr(e):return sum(valori[v]*c for v,c in zip(leggi(e.vars),leggi(e.coeffs)))+e.offset
    def in_dom(x,d):return any(d[i]<=x<=d[i+1] for i in range(0,len(d),2))
    for x,v in zip(valori,w.m.proto.variables):assert in_dom(x,leggi(v.domain))
    for c in w.m.proto.constraints:
        if not all(lit(i) for i in leggi(c.enforcement_literal)):continue
        if c.has_linear():assert in_dom(sum(valori[i]*a for i,a in zip(leggi(c.linear.vars),leggi(c.linear.coeffs))),leggi(c.linear.domain))
        elif c.has_lin_max():assert expr(c.lin_max.target)==max(expr(e) for e in leggi(c.lin_max.exprs))
        elif c.has_bool_or():assert any(lit(i) for i in leggi(c.bool_or.literals))
        else:pytest.fail('Tipo di vincolo non controllato nel testimone: '+str(c))
    # Anche i nutrienti delle controprove vengono ricalcolati dalla fotografia.
    totals={g:{k:F(0) for k in CAMPI} for g in range(1,8)};freq=Counter();seen=set();righe=[];pasti={};porzioni=[]
    for v in w.voci:
        if not valori[v.scelta.index]:continue
        f=F(valori[v.fattore.index],R.FATTORE_SCALA);d=v.ricetta.riga;oli={fid:F(valori[o.index],R.SCALA_OLIO) for fid,o in v.oli.items()}
        pasti.setdefault((v.giorno,v.pasto),[]).append(v)
        for i in v.ricetta.ingredienti:
            q=oli[i['food_id']] if i['food_id'] in oli else F(str(i['grams']))*f
            for k,c in CAMPI.items():totals[v.giorno][k]+=q*F(str(w.catalogo.foods[i['food_id']][c]))/100
        gr=w.gruppi_quote[d['id']];key=(v.giorno,v.pasto,gr)
        if v.pasto in ('pranzo','cena') and d['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (d.get('ruoli_coperti') or []) and gr and key not in seen:freq[gr]+=1;seen.add(key)
        righe.append({'giorno':v.giorno,'pasto':v.pasto,'dish_id':d['id'],'fattore':str(f),'oli':{k:str(x) for k,x in oli.items()}})
    # La composizione effettiva resta significativa anche con modelli spento.
    from quadrio_gen.metadati import modello
    usi=Counter();snack=Counter();varieta=Counter();giornalieri=Counter()
    for (g,p),vv in sorted(pasti.items()):
        mt=modello([{'slot':v.ricetta.riga['meal_slot'],'ruoli_coperti':v.ricetta.riga.get('ruoli_coperti') or []} for v in vv]) if p in ('pranzo','cena') else p
        for v in vv:
            d=v.ricetta.riga
            if d['id'] not in R.PANE_SEMPLICE_ESCLUSO:
                giornalieri[g,d['id']]+=1
                if g in w.cucina or v.ricetta.pronto:varieta[d['id']]+=1
            if 'scelte_utente' in attivi:assert not any(i['food_id'] in w.vietati for i in v.ricetta.ingredienti)
            if 'solo_italia' in attivi:assert 'it' in (d.get('mercati') or []) and (d['paese']=='italia' or d['paese'] in R.GENERICI and d['profilo']=='neutro')
            if 'ripetizioni' in attivi:
                if p.startswith('spuntino'):snack[d['id']]+=1;assert snack[d['id']]<=3
                if d['meal_slot'] in ('primo','secondo') or mt=='piatto_unico':
                    if g not in w.cucina and not v.ricetta.pronto:assert usi[d['id']]>0
                    else:usi[d['id']]+=1;assert usi[d['id']]<=1
            if 'porzioni' in attivi:
                mass=F(0)
                for i in v.ricetta.ingredienti:
                    gr=w.catalogo.classificazione[i['food_id']]['gruppo'];q=F(valori[v.oli[i['food_id']].index],R.SCALA_OLIO) if gr=='olio' else F(str(i['grams']))*F(valori[v.fattore.index],R.FATTORE_SCALA);mass+=q
                    if gr is not None:assert q<=(R.PASTA_RISO['piatto_unico' if mt=='piatto_unico' else 'primo_con_secondo'] if gr=='pasta_riso' else R.TETTI[gr])
                assert v.ricetta.peso/2<=mass<=2*v.ricetta.peso
    if 'varieta_settimanale' in attivi:assert all(n<=R.VARIETA_SETTIMANALE for n in varieta.values())
    if 'varieta_giornaliera' in attivi:assert all(n<=R.VARIETA_GIORNALIERA for n in giornalieri.values())
    if 'calorie' in attivi:
        assert all(w.kcal*(1-R.TOLLERANZA_GIORNO)<=t['kcal']<=w.kcal*(1+R.TOLLERANZA_GIORNO) for t in totals.values())
        assert w.kcal*(1-R.TOLLERANZA_MEDIA)<=sum(t['kcal'] for t in totals.values())/7<=w.kcal*(1+R.TOLLERANZA_MEDIA)
    if 'proteine_minime' in attivi:assert all(t['proteine_g']>=proteine_minime(w.profilo) for t in totals.values())
    for gr,(lo,hi) in w.quote_limiti.items():
        if 'quota_'+gr+'_min' in attivi:assert freq[gr]>=lo
        if 'quota_'+gr+'_max' in attivi and hi is not None:assert freq[gr]<=hi
    return {'assegnamento_intero_verificato':True,'portate':righe,'sha256_assegnamento':hashlib.sha256(json.dumps(valori).encode()).hexdigest()}

@pytest.mark.parametrize('nome,profilo,vecchia',casi(),ids=[c[0] for c in casi()])
def test_insieme_minimo_con_testimoni_per_ogni_rimozione(catalogo,nome,profilo,vecchia):
    q=assetto(profilo)[0]
    if vecchia:q['uova']=(1,2)
    start=time.perf_counter();w=Settimana(catalogo,profilo['kcal'],profilo,101,diagnostica=True,quote_limiti=q)
    motivo,prova=riduci(w);tempo=time.perf_counter()-start
    assert tempo<=30
    assert motivo['codice']=='vincoli_in_conflitto' and motivo['minimo_dimostrato'] is True
    assert motivo['gruppi'] and len(motivo['spiegazione'])==len(motivo['gruppi'])
    assert all('CP-SAT' not in f and 'assumption' not in f and 'UNKNOWN' not in f for f in motivo['spiegazione'])
    testimoni=[]
    for g in motivo['gruppi']:
        attivi=set(motivo['gruppi'])-{g};s,status=controlla(w,attivi)
        assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE),(nome,g,s.status_name(status))
        testimoni.append({'tolto':g,'gruppi_attivi':sorted(attivi),**verifica_testimone(w,s,attivi)})
    if os.environ.get('QUADRIO_PROVE_I3'):
        p=Path(os.environ['QUADRIO_PROVE_I3']);out=json.loads(p.read_text()) if p.exists() else []
        out=[x for x in out if x['caso']!=nome];out.append({'caso':nome,'profilo':profilo,'vecchia_quota_uova':vecchia,'motivo':motivo,'prova':prova,'tempo_spiegazione_s':tempo,'testimoni':testimoni});p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    del w;gc.collect()

def test_unknown_conserva_gruppo_e_non_dichiara_minimalita(monkeypatch):
    from types import SimpleNamespace
    import quadrio_gen.conflitti as cf
    dummy=SimpleNamespace(assunzioni={'tempo':SimpleNamespace(index=0)},profilo=PROFILI['P01'],kcal=F(1500),cucina=set(range(1,8)),quote_limiti={},m=SimpleNamespace(proto=SimpleNamespace(variables=[])))
    class Solver:
        deterministic_time=0
        def sufficient_assumptions_for_infeasibility(self):return [0]
        def status_name(self,s):return 'UNKNOWN' if s==cp_model.UNKNOWN else 'INFEASIBLE'
    it=iter([cp_model.INFEASIBLE,cp_model.UNKNOWN]);monkeypatch.setattr(cf,'controlla',lambda *a:(Solver(),next(it)))
    motivo,_=cf.riduci(dummy);assert motivo['gruppi']==['tempo'];assert motivo['minimo_dimostrato'] is False;assert 'Insieme non dimostrato minimo' in motivo['spiegazione'][-1]

@pytest.mark.parametrize('nome,profilo',[
 ('1200_kcal_120_kg',{**PROFILI['P01'],'kcal':1200,'peso_kg':120}),
 ('vegetariano_tre_restrizioni',{**PROFILI['P01'],'dieta':'vegetariano','kcal':2000,'vincoli':[scelta('glutine'),scelta('lattosio','intolleranza'),scelta('frutta_guscio')]})])
def test_due_casi_richiesti_fattibili_sostituiti_senza_cambiare_regole(catalogo,nome,profilo):
    from quadrio_gen.formato import piano
    w=Settimana(catalogo,profilo['kcal'],profilo,101);scelte,esaurita,motivo,diag=w.risolvi()
    assert scelte is not None and esaurita is False
    out=piano(catalogo,scelte,101,float(w.protein_target),esaurita,motivo,diag,profilo,profilo['kcal'])
    assert out['esito']=='piano'
    if os.environ.get('QUADRIO_PROVE_I3'):
        p=Path(os.environ['QUADRIO_PROVE_I3']).with_name('prove-fattibili-I3.json');data=json.loads(p.read_text()) if p.exists() else []
        data=[d for d in data if d['caso']!=nome];data.append({'caso':nome,'profilo':profilo,'piano':out});p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
