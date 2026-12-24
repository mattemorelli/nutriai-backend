"""Maggiorazioni necessarie della proiezione; nessun criterio viene cambiato.

Si conservano i tipi d'olio effettivi per pasto, con disponibilità e budget
ricavati dalle ricette. Gli altri ingredienti sono maggiorati alla loro scala
massima. Il modello completo rimane libero di scegliere tutti i piatti.
"""
from fractions import Fraction as F
from math import floor,ceil
from . import regole as R


def aggiungi(w,m,idx,attivi=None,zeri=()):
    def regola(gruppi,expr):
        if attivi is not None and not set(gruppi)<=attivi:return None
        c=m.add(expr)
        if w.diagnostica and attivi is None:c.only_enforce_if([idx[w.assunzioni[g].index] for g in gruppi])
        return c
    dati={};en={g:[[],[]] for g in range(1,8)};pr={g:[[],[]] for g in range(1,8)};pasti={};U=1_000_000
    per_pasto = w.parziale or getattr(w, 'fasce_di_tabella', False)
    energia_pasti = {chiave: [[], [], []] for chiave in w.pasti} if per_pasto else {}
    porzioni = getattr(w, '_porzioni_pasto', {}) if not w.diagnostica else {}
    for v in w.voci:
        if v.scelta.index in zeri:continue
        r=v.ricetta;d=r.riga;rid=d['id'],'spuntino' if v.pasto.startswith('spuntino') else v.pasto;s=idx[v.scelta.index]
        if rid not in dati:
            hi=R.PORZIONE_MAX;hn=R.PORZIONE_MAX;main=v.pasto in ('pranzo','cena')
            for i in r.ingredienti:
                gr=w.catalogo.classificazione[i['food_id']]['gruppo'];g=F(str(i['grams']))
                gruppo_colazione=d.get('_ab_gruppo_colazione')
                if (gr is None and not gruppo_colazione) or gr=='olio' or not g:continue
                cap=R.tetto_porzione(gr,w.catalogo.foods[i['food_id']],main,gruppo_colazione=gruppo_colazione)
                cap_non_unico=R.tetto_porzione(gr,w.catalogo.foods[i['food_id']],gruppo_colazione=gruppo_colazione)
                hi=min(hi,F(str(cap))/g);hn=min(hn,F(str(cap_non_unico))/g)
            hi=floor(hi*R.FATTORE_SCALA)
            if rid in porzioni:hi=min(hi,porzioni[rid][1])
            hn=min(hi,floor(hn*R.FATTORE_SCALA)) if d['meal_slot']=='primo' and 'proteina_principale' not in (d.get('ruoli_coperti') or []) or d['meal_slot']=='contorno' and r.gruppo_contorno=='base' else hi
            raw=sum((F(str(i['grams'])) for i in r.oli),F(0));dati[rid]=(hi,hn,raw,r.peso-raw)
        hi,hn,raw,nonolio=dati[rid]
        for campo,store in [('kcal',en),('proteine_g',pr)]:
            coeff=sum(c for x,c in v.nutrienti[campo] if x.index==v.fattore.index)
            store[v.giorno][0].append((s,ceil(F(coeff*hi*U,R.SCALA_NUTRIENTI))))
            store[v.giorno][1].append((s,ceil(F(coeff*hn*U,R.SCALA_NUTRIENTI))))
        if per_pasto:
            energia = energia_pasti[v.giorno,v.pasto]
            energia[0].append(en[v.giorno][0][-1])
            energia[1].append(en[v.giorno][1][-1])
        z=pasti.setdefault((v.giorno,v.pasto),{'tipi':{},'massa':[[],[]],'minimo':[]})
        mass=[max(0,ceil((r.peso*R.PORZIONE_MIN-nonolio*F(h,R.FATTORE_SCALA))*R.SCALA_OLIO)) for h in (hi,hn)]
        minimo=ceil(min(F(R.OLIO_MINIMO_G),raw*R.PORZIONE_MIN)*R.SCALA_OLIO)
        if v.oli:
            for j in (0,1):z['massa'][j].append((s,mass[j]))
            z['minimo'].append((s,minimo))
        singolo=len(v.oli)==1
        for fid,o in v.oli.items():
            grammi=F(str(next(i['grams'] for i in r.oli if i['food_id']==fid)))
            co={k:ceil(F(sum(c for x,c in v.nutrienti[k] if x.index==o.index)*U,R.SCALA_NUTRIENTI)) for k in ('kcal','proteine_g')}
            t=z['tipi'].setdefault(fid,{'hi':[],'hn':[],'massa':[[],[]],'minimo':[],'ub':0,'co':co})
            t['hi'].append((s,min(R.TETTI['olio']*R.SCALA_OLIO,ceil(grammi*hi*R.SCALA_OLIO/R.FATTORE_SCALA))))
            t['hn'].append((s,min(R.TETTI['olio']*R.SCALA_OLIO,ceil(grammi*hn*R.SCALA_OLIO/R.FATTORE_SCALA))))
            dom=o.proto.domain;t['ub']+=dom[len(dom)-1]
            if singolo:
                for j in (0,1):t['massa'][j].append((s,mass[j]))
                t['minimo'].append((s,minimo))
    somma=lambda tt:sum(x*c for x,c in tt)
    oli_giorno={g:[] for g in range(1,8)};olio_en={g:[] for g in range(1,8)};olio_pr={g:[] for g in range(1,8)}
    for (g,p),z in pasti.items():
        vv=[]
        for fid,t in z['tipi'].items():
            o=m.new_int_var(0,t['ub'],f'olio_disponibile_{g}_{p}_{fid}');vv.append(o);oli_giorno[g].append(o)
            regola(['porzioni'],o<=somma(t['hi']));regola(['porzioni','modelli'],o<=somma(t['hn']))
            for j,gruppi in [(0,['porzioni']),(1,['porzioni','modelli'])]:regola(gruppi,o>=somma(t['massa'][j]))
            regola(['porzioni','olio_minimo'],o>=somma(t['minimo']))
            olio_en[g].append((o,t['co']['kcal']));olio_pr[g].append((o,t['co']['proteine_g']))
            if per_pasto:
                energia_pasti[g,p][2].append((o,t['co']['kcal']))
        regola(['olio'],sum(vv)<=R.OLIO_PASTO*R.SCALA_OLIO)
        for j,gruppi in [(0,['porzioni']),(1,['porzioni','modelli'])]:regola(gruppi,sum(vv)>=somma(z['massa'][j]))
        regola(['porzioni','olio_minimo'],sum(vv)>=somma(z['minimo']))
    ee=[]
    for g in range(1,8):
        regola(['olio'],sum(oli_giorno[g])<=R.OLIO_GIORNO*R.SCALA_OLIO)
        minimo, massimo = w.fascia_calorica_giorno(g)
        e=m.new_int_var(0,ceil(massimo*1000),f'energia_disponibile_{g}')
        ee.append(e)
        if not w.quote_giorni[g]:
            continue
        regola(['porzioni'],e*1000<=somma(en[g][0])+somma(olio_en[g])+999)
        regola(['porzioni','modelli'],e*1000<=somma(en[g][1])+somma(olio_en[g])+999)
        regola(['calorie'],e>=ceil(minimo*1000))
        pmin=ceil(w.minimo_proteico_giorno(g)*U)
        regola(['porzioni','proteine_minime'],somma(pr[g][0])+somma(olio_pr[g])>=pmin)
        regola(['porzioni','modelli','proteine_minime'],somma(pr[g][1])+somma(olio_pr[g])>=pmin)
        if per_pasto:
            richiesti = w.calendario.pasti_richiesti(g)
            ep = []
            for (giorno, pasto), (en_hi, en_hn, en_olio) in energia_pasti.items():
                if giorno != g:
                    continue
                # Gli spuntini contribuiscono al giorno senza una fascia propria.
                lo, hi = w.fascia_calorica_pasto(pasto) if pasto in richiesti else (
                    0, w.fascia_calorica_pasto(pasto)[1] if hasattr(w, 'fasce_di_tabella') else massimo)
                x = m.new_int_var(0,ceil(hi*1000),f'energia_pasto_disponibile_{g}_{pasto}')
                ep.append(x)
                regola(['porzioni'],x*1000<=somma(en_hi)+somma(en_olio)+999)
                regola(['porzioni','modelli'],x*1000<=somma(en_hn)+somma(en_olio)+999)
                if pasto in richiesti:
                    regola(['calorie'],x>=ceil(lo*1000))
            regola(['calorie'],e<=sum(ep))
    if w.D:
        minimo, massimo = w.fascia_calorica_settimana()
        regola(['calorie'],sum(ee)>=ceil(minimo*1000))
        # Ogni giorno attivo può arrotondare al millesimo superiore.
        regola(['calorie'],sum(ee)<=ceil(massimo*1000)+len(w.giorni_attivi))
    return ee


def limite_due_spuntini(w):
    """Limiti superiori per giorno e settimana, nella scala del modello A-B."""
    base_giorno = {g: 0 for g in range(1, R.GIORNI + 1)}
    extra_completo = []
    coeff_olio = 0
    for (g, pasto), voci in w.pasti.items():
        if pasto == 'spuntino_3':
            continue
        massimi = {}
        for v in voci:
            ricetta = v.ricetta.riga
            ruoli = ricetta.get('ruoli_coperti') or ()
            dominio = v.fattore.proto.domain
            hi = dominio[len(dominio) - 1]
            energia = 0
            for var, coeff in v.nutrienti['kcal']:
                if var.index == v.fattore.index:
                    energia += max(0, coeff * hi)
                else:
                    coeff_olio = max(coeff_olio, coeff)
            if pasto in ('pranzo', 'cena'):
                slot = ricetta['meal_slot']
                categoria = ('contorno', v.ricetta.gruppo_contorno) if slot == 'contorno' else (
                    'principale' if 'proteina_principale' in ruoli else 'primo',
                )
            else:
                categoria = tuple(ruoli) if ricetta.get('_ab_componente') else ('ricetta',)
            massimi[categoria] = max(massimi.get(categoria, 0), energia)
        if pasto in ('pranzo', 'cena'):
            # Il contorno di base è ammesso solo nel secondo con contorno.
            # Il pane è contato anche quando un'altra portata lo escluderebbe.
            base = massimi.get(('contorno', 'base'), 0)
            base_giorno[g] += (
                massimi.get(('principale',), 0) + massimi.get(('contorno', 'verdura'), 0)
                + massimi.get(('contorno', 'pane'), 0) + base
            )
            extra_completo.append((g, max(0, massimi.get(('primo',), 0) - base)))
        else:
            composto = sum(v for k, v in massimi.items() if k != ('ricetta',))
            base_giorno[g] += max(composto, massimi.get(('ricetta',), 0))
    olio = coeff_olio * R.OLIO_GIORNO * R.SCALA_OLIO
    extra_giorno = {g: 0 for g in base_giorno}
    for g, extra in extra_completo:
        extra_giorno[g] += extra
    giorni = {g: base + olio + extra_giorno[g] for g, base in base_giorno.items()}
    settimana = sum(base_giorno.values()) + len(giorni) * olio + sum(
        sorted((extra for _, extra in extra_completo), reverse=True)[:R.COMPLETI_MAX]
    )
    return giorni, settimana


def serve_terzo_spuntino(w):
    giorni, settimana = limite_due_spuntini(w)
    scala = R.SCALA_NUTRIENTI
    minimo_giorno = w.kcal * (1 - R.TOLLERANZA_GIORNO) * scala
    minimo_settimana = w.kcal * (1 - R.TOLLERANZA_MEDIA) * R.GIORNI * scala
    return min(giorni.values()) < minimo_giorno or settimana < minimo_settimana
