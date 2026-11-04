"""Scambi del solo punto iniziale; nessuna modifica al modello CP-SAT."""
from collections import Counter
from . import regole as R
from .modello import proteine_minime
from .metadati import minuti_pasto


def bilancia(w,giorni,cache,rcache):
    if w.cucina!=set(range(1,8)):return
    target=float(w.kcal);minimo=float(proteine_minime(w.profilo));esclusi=set(R.PANE_SEMPLICE_ESCLUSO)
    lookup={(v.giorno,v.pasto,v.ricetta.riga['id']):v for v in w.voci}
    def nut(d):return {k:sum(cache[v.scelta.index][1][k]*d['q'][v.scelta.index]+sum(cache[v.scelta.index][2][fid][k]*d['oli'][o.index] for fid,o in v.oli.items()) for v in d['vs']) for k in ('kcal','proteine_g','sale_g','saturi_g','fibra_g')}
    def punteggio(n):
        return (max(0,target*.901-n['kcal'])+max(0,n['kcal']-target*1.099),abs(n['kcal']-target))
    def somma(a,b):return tuple(x+y for x,y in zip(punteggio(a),punteggio(b)))
    def valido(d,n):
        if n['proteine_g']<minimo+float(R.MARGINE_G) or n['sale_g']>R.SALE_GIORNO-float(R.MARGINE_G) or n['saturi_g']*9>n['kcal']*float(R.SATURI_GIORNO)-float(R.MARGINE_ENERGIA_SATURI):return False
        food=Counter(f for v in d['vs'] for f in rcache[v.ricetta.riga['id']][2]);ids=Counter(v.ricetta.riga['id'] for v in d['vs'] if v.ricetta.riga['id'] not in esclusi)
        if any(n>R.INGREDIENTE_PORTATE_MAX for n in food.values()) or any(n>R.VARIETA_GIORNALIERA for n in ids.values()):return False
        if sum(d['oli'].values())>R.OLIO_GIORNO*R.SCALA_OLIO:return False
        if sum(float(c)*d['q'][v.scelta.index]/R.FATTORE_SCALA for v in d['vs'] for _,c in v.pane)>R.PANE_GIORNO:return False
        for p,pp in d['pasti'].items():
            tipo='spuntino' if p.startswith('spuntino') else p
            if sum(v.ricetta.riga['prep_min'] if not v.ricetta.pronto else 0 for v in pp)>minuti_pasto(tipo,d['g'],w.profilo):return False
            if sum(d['oli'][o.index] for v in pp for o in v.oli.values())>R.OLIO_PASTO*R.SCALA_OLIO:return False
        return True
    def sostituisci(d,old,new,origine):
        q=origine['q'];oli=origine['oli'];d['vs']=[new if v is old else v for v in d['vs']];d['pasti']={p:[new if v is old else v for v in pp] for p,pp in d['pasti'].items()}
        d['q']={k:x for k,x in d['q'].items() if k!=old.scelta.index};d['q'][new.scelta.index]=q
        d['oli']={k:x for k,x in d['oli'].items() if k not in {o.index for o in old.oli.values()}}
        for fid,o in new.oli.items():d['oli'][o.index]=oli[fid]
    for _ in range(R.HINT_RIPARAZIONI_MAX):
        migliorato=False;tot={d['g']:nut(d) for d in giorni}
        for a in sorted(giorni,key=lambda d:tot[d['g']]['kcal']):
            if migliorato:break
            for b in sorted(giorni,key=lambda d:-tot[d['g']]['kcal']):
                if migliorato:break
                if a is b:continue
                prima=somma(tot[a['g']],tot[b['g']])
                av=[v for v in a['vs'] if v.pasto=='colazione' or v.pasto.startswith('spuntino')]
                bv=[v for v in b['vs'] if v.pasto=='colazione' or v.pasto.startswith('spuntino')]
                for va in av:
                    if migliorato:break
                    for vb in bv:
                        if (va.pasto=='colazione')!=(vb.pasto=='colazione') or va.ricetta.riga['id']==vb.ricetta.riga['id']:continue
                        na=lookup.get((a['g'],va.pasto,vb.ricetta.riga['id']));nb=lookup.get((b['g'],vb.pasto,va.ricetta.riga['id']))
                        if na is None or nb is None:continue
                        ba={k:a[k] for k in ['vs','pasti','q','oli']};bb={k:b[k] for k in ['vs','pasti','q','oli']}
                        qa={'q':a['q'][va.scelta.index],'oli':{fid:a['oli'][o.index] for fid,o in va.oli.items()}};qb={'q':b['q'][vb.scelta.index],'oli':{fid:b['oli'][o.index] for fid,o in vb.oli.items()}}
                        sostituisci(a,va,na,qb);sostituisci(b,vb,nb,qa);an,bn=nut(a),nut(b)
                        if somma(an,bn)<prima and valido(a,an) and valido(b,bn):
                            migliorato=True;w.suggerimento_debug['scambi_tra_giorni']+=1;w.suggerimento_debug['riparazioni_due_portate']+=1;break
                        a.update(ba);b.update(bb)
        if not migliorato:break
