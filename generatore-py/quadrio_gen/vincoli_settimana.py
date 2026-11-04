"""Vincoli rigidi del blocco 3; nessun criterio esterno durante la generazione."""
from collections import defaultdict
from fractions import Fraction as F
from . import regole as R


def aggiungi(w):
    m=w.m;classi=w.catalogo.classificazione
    gruppi={r.riga['id']:{classi[i['food_id']]['gruppo'] for i in r.ingredienti} for r in w.ammessi}
    principali=defaultdict(list);spuntini=defaultdict(list);contati={}
    ingredienti=defaultdict(list);w.frequenze={}
    esclusi=set(R.INGREDIENTE_FOOD_ESCLUSI)
    for (g,p),vv in w.pasti.items():
        main=p in ('pranzo','cena')
        if main:
            amidacei=[]
            u=w.unici_reali[g,p]
        for v in vv:
            r=v.ricetta;d=r.riga;fid=d['id'];gr=gruppi[fid]
            avanzo=g not in w.cucina and not r.pronto
            if p.startswith('spuntino'):spuntini[fid].append(v.scelta)
            # Il banco conta ANCHE un contorno appartenente a un piatto_unico.
            principale=d['meal_slot'] in ('primo','secondo')
            conta=None
            if principale:
                conta=v.scelta
            elif main:
                conta=m.new_bool_var(f'principale_{g}_{p}_{fid}')
                m.add(conta<=v.scelta);m.add(conta<=u);m.add(conta>=v.scelta+u-1)
            if conta is not None:
                contati[v.scelta.index]=conta
                if not avanzo:principali[fid].append(conta)
            if main:
                amido='base_amidacea' in (d.get('ruoli_coperti') or []) or bool(gr.intersection(R.GRUPPI_PANE))
                if amido:
                    amidacei.append(v.scelta)
                    if p=='cena' and (d['meal_slot']=='contorno' or gr.intersection(R.GRUPPI_PANE)):
                        if not gr.intersection(R.GRUPPI_PANE+R.GRUPPI_PATATE) or gr.intersection(R.ALTRI_GRUPPI_AMIDACEI):w.regola('amido_unico',v.scelta==0)
            # Una sola occorrenza per food_id nella portata, anche con righe doppie.
            presenti={i['food_id'] for i in r.ingredienti if i['food_id'] not in esclusi and classi[i['food_id']]['gruppo'] not in R.INGREDIENTE_GRUPPI_ESCLUSI}
            for food in presenti:ingredienti[g,food].append(v.scelta)
            if r.oli and (w.gruppi_attivi is None or 'olio_minimo' in w.gruppi_attivi):
                proporzionale=sum((F(str(i['grams'])) for i in r.oli),F(0))
                den=proporzionale.denominator
                # Unità = milligrammi * denominatore. Minimo esatto anche
                # quando l'olio proporzionale alla porzione è inferiore a 5 g.
                minimo=m.new_int_var(0,R.OLIO_MINIMO_G*R.SCALA_OLIO*den,f'olio_minimo_{g}_{p}_{fid}')
                m.add_min_equality(minimo,[R.OLIO_MINIMO_G*R.SCALA_OLIO*den*v.scelta,proporzionale.numerator*v.fattore])
                w.regola('olio_minimo',sum(v.oli.values())*den>=minimo)
                # Inviluppo inferiore ridondante della funzione concava min.
                if not w.diagnostica:
                    dominio=v.fattore.proto.domain;hi=dominio[len(dominio)-1];lo=500
                    flo=min(5000*den,proporzionale.numerator*lo);fhi=min(5000*den,proporzionale.numerator*hi)
                    if hi>lo:m.add(sum(v.oli.values())*den*(hi-lo)>=flo*(hi-lo)*v.scelta+(fhi-flo)*(v.fattore-lo*v.scelta))
        if main:
            w.regola('amido_unico',sum(amidacei)<=R.AMIDO_PORTATE_MAX)
            for gruppo in R.QUOTE:
                scelte=[v.scelta for v in vv if v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []) and w.gruppi_quote[v.ricetta.riga['id']]==gruppo]
                usa=m.new_bool_var(f'quota_{g}_{p}_{gruppo}')
                if scelte:m.add(usa==sum(scelte))
                else:m.add(usa==0)
                w.frequenze.setdefault(gruppo,[]).append(usa)
    for ss in principali.values():w.regola('ripetizioni',sum(ss)<=R.RIPETIZIONI_PRINCIPALI)
    for ss in spuntini.values():w.regola('ripetizioni',sum(ss)<=R.RIPETIZIONI_SPUNTINI)
    for ss in ingredienti.values():w.regola('ingrediente_giornaliero',sum(ss)<=R.INGREDIENTE_PORTATE_MAX)
    # Il banco verifica che la portata principale avanzata sia già stata
    # contata come principale; prepararla prima come semplice contorno non basta.
    precedenti=defaultdict(list)
    for z in w.voci:
        if z.scelta.index in contati and (z.giorno in w.cucina or z.ricetta.pronto):precedenti[z.ricetta.riga['id']].append(z)
    for v in w.voci:
        if v.giorno in w.cucina or v.ricetta.pronto or v.scelta.index not in contati:continue
        prima=[contati[z.scelta.index] for z in precedenti[v.ricetta.riga['id']] if z.giorno<v.giorno]
        w.regola('ripetizioni',contati[v.scelta.index]<=sum(prima))
    for gruppo,(lo,hi) in w.quote_limiti.items():
        w.regola('quota_'+gruppo+'_min',sum(w.frequenze[gruppo])>=lo)
        if hi is not None:w.regola('quota_'+gruppo+'_max',sum(w.frequenze[gruppo])<=hi)

    if w.diagnostica:return
    # Conseguenza ridondante dei vincoli precedenti, per la propagazione:
    # 14 principali richiedono 14 pasti con gruppo soggetto a quota, oppure
    # altrettante portate principali con gruppo non soggetto a quota.
    # Non elimina candidati e non introduce una regola aggiuntiva.
    senza_quota=[v.scelta for v in w.voci if v.pasto in ('pranzo','cena') and v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []) and w.gruppi_quote[v.ricetta.riga['id']] not in R.QUOTE]
    m.add(2*R.GIORNI<=sum(x for ss in w.frequenze.values() for x in ss)+sum(senza_quota))
    # Stessa conseguenza, usando il limite di ripetizione delle ricette
    # senza quota. Con cucina tutti i giorni ciascuna copre al massimo un
    # pasto; negli altri giorni si mantiene un limite prudente per gli avanzi.
    limiti_senza_quota={}
    for v in w.voci:
        d=v.ricetta.riga
        if v.pasto in ('pranzo','cena') and d['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (d.get('ruoli_coperti') or []) and w.gruppi_quote[v.ricetta.riga['id']] not in R.QUOTE:
            limiti_senza_quota.setdefault(d['id'],R.RIPETIZIONI_PRINCIPALI)
            if v.giorno not in w.cucina and not v.ricetta.pronto:limiti_senza_quota[d['id']]+=1
    m.add(2*R.GIORNI<=sum(x for ss in w.frequenze.values() for x in ss)+sum(limiti_senza_quota.values()))

    # Conseguenza della varietà, non un nuovo massimo nutrizionale: quando
    # non ci sono avanzi, una ricetta principale distinta conta al più una volta.
    if w.cucina==set(range(1,R.GIORNI+1)):
        capacita=sum(limiti_senza_quota.values())
        for gr in R.QUOTE:
            ids={v.ricetta.riga['id'] for v in w.voci if v.pasto in ('pranzo','cena') and v.ricetta.riga['meal_slot'] in ('primo','secondo') and 'proteina_principale' in (v.ricetta.riga.get('ruoli_coperti') or []) and w.gruppi_quote[v.ricetta.riga['id']]==gr}
            massimo=len(ids)*R.RIPETIZIONI_PRINCIPALI
            m.add(sum(w.frequenze[gr])<=massimo)
            hi=w.quote_limiti[gr][1]
            capacita+=massimo if hi is None else min(massimo,hi)
        # Somma delle capacità precedenti: conseguenza necessaria delle quote
        # e delle ricette distinte, non diagnosi dichiarata dall'euristica.
        # Anche qui lo stato INFEASIBLE deve arrivare dal solve completo.
        m.add(2*R.GIORNI<=capacita)
