"""Confronti delle rappresentazioni e conteggi, separati dalle generazioni."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import re
from time import monotonic
from math import ceil
from threading import Event

from elastico import ab, servizio_ab
from quadrio_gen.catalogo import carica
from quadrio_gen import regole as R
from quadrio_gen.metadati import minuti_pasto
from gruppi_rigidi import costruisci_rigido, modello_gradino, GRUPPI
from scala_gruppi import leggi
from ortools.sat.python import cp_model as cp
from corse_elastiche import scrivi_atomico
from serie_elastica_300 import ambiente


def originale(req,step):
    cat,p,ids=servizio_ab.prepara_richiesta(req,carica(req['fotografia'],req['fotografia_sha256']))
    with ab.contesto(p,step,ids):
        w=ab.ModelloAB(cat,p,req['seme'],req['protein_g_min'],False,step)
    return w,ids


def vietate(m):
    no=set()
    for c in m.proto.constraints:
        if c.enforcement_literal or not c.has_linear():continue
        r=c.linear
        if len(r.vars)==1 and list(r.domain)==[0,0] and r.coeffs[0]!=0:
            no.add(r.vars[0])
    return no


def conta(meta):
    req=meta['richiesta'];w,ids=originale(req,meta['step']);no=vietate(w.m)
    candidati=[]
    for v in w.voci:
        if v.scelta.index in no:continue
        d=v.ricetta.riga
        tipo='spuntino' if v.pasto.startswith('spuntino') else v.pasto
        budget=w.profilo.get('tempi_pasti',{}).get(str(v.giorno),{}).get(tipo,minuti_pasto(tipo,v.giorno,w.profilo))
        minuti=0 if d.get('_ab_pronto_originale') or v.giorno not in w.cucina and not v.ricetta.pronto else d['prep_min']
        # Anche quando non è un prefiltro, una portata da sola non può
        # consumare più del budget positivo dell'intero pasto (ab:248).
        if minuti>budget or v.pasto=='colazione' and d['prep_min']>15:continue
        candidati.append(v)
    # Un avanzo senza alcuna preparazione precedente compatibile non è ammesso.
    freschi=defaultdict(list)
    for v in candidati:
        if v.giorno in w.cucina or v.ricetta.pronto:
            freschi[v.ricetta.riga['id']].append(v.giorno)
    candidati=[v for v in candidati if v.giorno in w.cucina or v.ricetta.pronto or
               any(0<v.giorno-g<=R.AVANZO_GIORNI for g in freschi[v.ricetta.riga['id']])]
    ruoli=defaultdict(set);gruppi=defaultdict(set);caselle=defaultdict(lambda:defaultdict(set));componenti=defaultdict(set)
    for v in candidati:
        d=v.ricetta.riga;rid=d['id'];slot=d['meal_slot'];ruolo='colazione' if v.pasto=='colazione' else 'spuntino' if v.pasto.startswith('spuntino') else slot
        if d.get('_ab_componente'):
            fid=v.ricetta.ingredienti[0]['food_id']
            gr=w.catalogo.classificazione[fid]['gruppo']
            kind='latte' if gr in ('latte','yogurt') else 'base' if gr in ('cereali_colazione','fette_biscottate','biscotti_secchi') else 'frutta'
            componenti[kind].add(rid)
            continue
        ruoli[ruolo].add(rid);caselle[f'{v.giorno}/{v.pasto}'][ruolo].add(rid)
        if v.pasto in ('pranzo','cena') and slot in ('primo','secondo'):
            if {'proteina_principale','base_amidacea'}<=set(d.get('ruoli_coperti') or []):
                ruoli['piatto_unico'].add(rid);caselle[f'{v.giorno}/{v.pasto}']['piatto_unico'].add(rid)
            if 'proteina_principale' in (d.get('ruoli_coperti') or []):
                gruppi[w.gruppi_quote[rid]].add(rid)
    with ab.contesto(w.profilo,w.step,ids):
        minsp=2 if ab.spuntini_da_correggere(w.profilo) else req['profilo'].get('numero_spuntini')
        if minsp is None:minsp=R.SPUNTINI_MIN
        maxsp=minsp if req['profilo'].get('numero_spuntini') is not None else R.SPUNTINI_MAX
        lim={'varieta_settimanale':R.VARIETA_SETTIMANALE,'ripetizioni_principali':R.RIPETIZIONI_PRINCIPALI,
             'ripetizioni_spuntini':R.RIPETIZIONI_SPUNTINI,'spuntini_min':minsp,'spuntini_max':maxsp,
             'quote_effettive':w.quote_limiti,
             'distinti_max2':{'colazioni':ceil(7/2),'principali':ceil(14/2),
                              'spuntini_min':ceil(7*minsp/2),'spuntini_max':ceil(7*maxsp/2)}}
    return {'caso':meta['caso'],'step':meta['step'],'profilo':req['profilo'],'kcal':req['kcal'],
            'variabili':len(w.m.proto.variables),'vincoli':len(w.m.proto.constraints),
            'ruoli':{r:len(ruoli[r]) for r in ['colazione','primo','secondo','contorno','piatto_unico','spuntino']},
            'gruppi_proteici':{str(k):len(v) for k,v in gruppi.items()},
            'componenti_colazione':{k:len(v) for k,v in componenti.items()},
            'caselle':{k:{r:len(v) for r,v in vv.items()} for k,vv in caselle.items()},'limiti':lim}


def audit(meta,base,folder):
    req=meta['richiesta'];step=meta['step'];nome=meta['caso']
    inizio=monotonic();w0,ids=originale(req,step)
    w,t,_=costruisci_rigido(req,step);m,_=modello_gradino(w,t,list(GRUPPI),{})
    steps=sorted((base/nome).glob('[0-9][0-9]-*'))
    ultimo=leggi(steps[-1]/'candidato.json');precedente=leggi(steps[-2]/'candidato.json')
    valori={v.name:ultimo['punti'][i] for i,v in enumerate(m.proto.variables)}
    h={v.name:precedente['punti'][i] for i,v in enumerate(m.proto.variables)}
    scrivi_atomico(folder/f'{nome}-hint-penultimo.json',h)
    chiave=lambda v:(v.giorno,v.pasto,v.ricetta.riga['id'])
    orig={chiave(v):v for v in w0.voci};diag={chiave(v):v for v in w.voci}
    extra=set(diag)-set(orig);mancanti=set(orig)-set(diag);no=vietate(m)
    if mancanti:raise ValueError(f'{nome}: voci originali assenti dalla copia: {len(mancanti)}')
    if non_esclusi:=[k for k in extra if diag[k].scelta.index not in no]:
        raise ValueError(f'{nome}: {len(non_esclusi)} voci aggiunte non escluse dal modello finale')
    differenze=[]
    for k,v in orig.items():
        d=diag[k]
        if tuple(v.fattore.proto.domain)!=tuple(d.fattore.proto.domain):differenze.append(k)
    if differenze:raise ValueError(f'{nome}: domini di porzione diversi: {differenze[:5]}')
    # Test di appartenenza della soluzione al modello ORIGINALE. Tutte le
    # decisioni sul menu sono fissate; CP-SAT deve solo completare gli ausiliari.
    test=w0.m.clone();test.clear_objective();test.clear_hints()
    fissate=0;scelte=0
    for v in w0.voci:
        for var in (v.scelta,v.fattore,*v.oli.values()):
            val=valori[var.name];test.add(test.get_int_var_from_proto_index(var.index)==val);fissate+=1
        scelte+=valori[v.scelta.name]
    s=cp.CpSolver();s.parameters.num_workers=10;s.parameters.random_seed=101;s.parameters.max_time_in_seconds=10
    t0=monotonic();st=s.solve(test);durata=monotonic()-t0
    if st not in (cp.FEASIBLE,cp.OPTIMAL):
        raise ValueError(f'{nome}: il piano diagnostico non è stato confermato nel modello originale: {s.status_name(st)}')
    return {'caso':nome,'gradino':step,'variabili_originale':len(w0.m.proto.variables),
            'vincoli_originale':len(w0.m.proto.constraints),'variabili_copia':len(m.proto.variables),
            'vincoli_copia':len(m.proto.constraints),'voci_originali':len(orig),'voci_extra_tutte_escluse':len(extra),
            'domini_comuni_identici':not differenze,'decisioni_fissate':fissate,'voci_scelte':scelte,
            'verifica_menu_originale':s.status_name(st),'verifica_menu_originale_s':durata,
            'costruzione_audit_s':t0-inizio,'ultimo':steps[-1].name,'penultimo':steps[-2].name}


def dettagli_hint(meta,folder):
    """Sola lettura: quali decisioni precedenti non hanno una voce originale."""
    w,_=originale(meta['richiesta'],meta['step'])
    h=leggi(folder/f'{meta["caso"]}-hint-penultimo.json')
    nomi={v.name for v in w.m.proto.variables}
    mancanti=[];presenti=0
    ricette={r.riga['id']:r.riga for r in w.catalogo.ricette}
    for n,v in h.items():
        if v!=1 or not (m:=re.fullmatch(r's_(\d+)_(colazione|pranzo|cena|spuntino_[123])_(.*)',n)):continue
        if n in nomi:presenti+=1;continue
        d=ricette.get(m[3],{})
        mancanti.append({'variabile':n,'giorno':int(m[1]),'pasto':m[2],'dish_id':m[3],
                         'nome':d.get('name'),'occasione':d.get('occasione'),'health_score':d.get('health_score')})
    return {'caso':meta['caso'],'scelte_precedenti_presenti':presenti,'scelte_precedenti_non_rappresentabili':mancanti,
            'variabili_hint_diagnostico':len(h),'nomi_condivisi':sum(n in nomi for n in h),
            'variabili_originali':len(nomi)}


if __name__=='__main__':
    base=Path(sys.argv[1]);out=Path(sys.argv[2]);modo=sys.argv[3];out.mkdir(exist_ok=True)
    manifest=leggi(base/'configurazione.json')['manifest'];ris=[]
    for meta in manifest:
        success=meta['caso'] in ('BR-A09','BR-A11','BR-A19','E05')
        if (modo=='audit' and success) or (modo=='conti' and not success):
            while True:
                ac,aperto,carico=ambiente()
                if ac and aperto and carico<4:break
                Event().wait(3)
        if modo=='audit' and success:ris.append(audit(meta,base,out))
        if modo=='conti' and not success:ris.append(conta(meta))
        if modo=='hint' and success:ris.append(dettagli_hint(meta,out))
        scrivi_atomico(out/f'{modo}.json',ris)
