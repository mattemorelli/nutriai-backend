"""Punto iniziale per una controprova: stessa fotografia, nessun dato archiviato.

Solo i filtri delle regole attive restringono la vista del suggerimento.
Il modello integrale non cambia; sarà CP-SAT a confermare o rifiutare il punto.
"""
from copy import copy
from fractions import Fraction as F
from math import floor
from . import regole as R
from .metadati import minuti_pasto,pranzo_fuori_il


def prepara(w,attivi):
    if attivi==set(w.assunzioni):return dict(w.valori_suggerimento)
    h=copy(w);h.gruppi_hint=set(attivi);h.voci=[];h.pasti={};h.hint_hi={}
    if 'calorie' not in attivi:h.kcal=w.kcal*R.PORZIONE_MIN
    h.quote_limiti={g:(lo if f'quota_{g}_min' in attivi else 0,hi if f'quota_{g}_max' in attivi else None) for g,(lo,hi) in w.quote_limiti.items()}
    for (g,p),vv in w.pasti.items():
        h.pasti[g,p]=[]
        for v in vv:
            r=v.ricetta;d=r.riga
            if 'scelte_utente' in attivi and any(i['food_id'] in w.vietati for i in r.ingredienti):continue
            if 'solo_italia' in attivi and not ('it' in (d.get('mercati') or []) and (d['paese']=='italia' or d['paese'] in R.GENERICI and d['profilo']=='neutro')):continue
            if 'pane' in attivi and p=='colazione' and any(w.catalogo.classificazione[i['food_id']]['gruppo']=='pane' and i['grams']>0 for i in r.ingredienti):continue
            if 'tempo' in attivi and (0 if r.pronto else d['prep_min'])>minuti_pasto('spuntino' if p.startswith('spuntino') else p,g,w.profilo):continue
            if 'trasportabili' in attivi and p=='pranzo' and pranzo_fuori_il(w.profilo,g) and d.get('trasportabile') is not True:continue
            massimo=R.PORZIONE_MAX
            for i in r.ingredienti:
                gr=w.catalogo.classificazione[i['food_id']]['gruppo'];grammi=F(str(i['grams']))
                gruppo_colazione=d.get('_ab_gruppo_colazione')
                if (gr is None and not gruppo_colazione) or gr=='olio' or not grammi:continue
                cap=R.tetto_porzione(gr,w.catalogo.foods[i['food_id']],p in ('pranzo','cena'),gruppo_colazione=gruppo_colazione)
                massimo=min(massimo,F(str(cap))/grammi)
            h.hint_hi[v.scelta.index]=floor(massimo*R.FATTORE_SCALA) if 'porzioni' in attivi else R.DIAGNOSI_FATTORE_DOMINIO
            h.voci.append(v);h.pasti[g,p].append(v)
    h.ammessi=list({v.ricetta.riga['id']:v.ricetta for v in h.voci}.values())
    from .suggerimento import prepara as suggerisci
    valori=suggerisci(h)
    w.ultimo_hint_conflitto={'completo':valori is not None,'calorie_ammissibili':getattr(h,'suggerimento_ammissibile',False),'debug':dict(h.suggerimento_debug)}
    if valori is None:return dict(w.valori_suggerimento)
    nomi={v.name:i for i,v in enumerate(w.m.proto.variables)}
    for (g,p),vv in w.pasti.items():
        if p not in ('pranzo','cena'):continue
        scelte=[v for v in vv if valori[v.scelta.index]]
        uno=int(not any(v.ricetta.riga['meal_slot']=='primo' and 'proteina_principale' not in (v.ricetta.riga.get('ruoli_coperti') or []) for v in scelte))
        base=int(any(v.ricetta.riga['meal_slot'] in ('primo','secondo') and {'base_amidacea','proteina_principale'}<=set(v.ricetta.riga.get('ruoli_coperti') or []) for v in scelte))
        verd=int(any('verdura' in (v.ricetta.riga.get('ruoli_coperti') or []) for v in scelte))
        for nome,val in [('una_principale',uno),('base_principale',base),('verdura_reale',verd),('unico_reale',uno*base*verd)]:valori[nomi[f'{nome}_{g}_{p}']]=val
    return valori
