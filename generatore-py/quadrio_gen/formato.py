"""Formato v1 con eccezione olio approvata da Matteo; metadati tutti Python."""
from fractions import Fraction as F
from .alimenti_ab import frutta_fresca
from .catalogo import CAMPI,ricette_riservate
from .nutrienti import ricostruisci
from .metadati import UOVA_STRAPAZZATE_CON_PANE,modello,minuti_pasto,pranzo_fuori_il
from .modello import proteine_minime
from . import regole as R


def piano(catalogo,scelte,seme,protein_g_min,esaurita,motivo,diagnostica,profilo,kcal):
    out={'versione_formato':1,'esito':'piano' if scelte is not None else 'impossibile','ricerca_esaurita':esaurita,'motivo':None,'gradino':{'id':'nessun_allentamento','soglia_salute':None} if scelte is not None else None,'concessioni':[],'tempo_ms':0,'seme':seme,'protein_g_min':protein_g_min,'giorni':[],'diagnostica':{'risolutore':'OR-Tools CP-SAT 9.15.6755','settimana':diagnostica,'olio':[]}}
    if scelte is None:
        out['motivo']=motivo.get('conflitto',{'codice':motivo['status'],'dettaglio':motivo['status']});return out
    completi=0;week={k:F(0) for k in CAMPI};preparati={};cucina=set(profilo['giorni_cucina']);vietati=catalogo.vietati(profilo)
    riservate=ricette_riservate(profilo)
    for n,righe in enumerate(scelte,1):
        pasti={};tot={k:0. for k in CAMPI};exact={k:F(0) for k in CAMPI};olio_g=F(0);pane_g=F(0)
        for id_pasto,r,fattore,oli,avanzo in righe:
            if r.riga['id'] in riservate:
                raise ValueError('Ricontrollo esatto: pane senza glutine riservato a chi esclude il glutine')
            tipo='spuntino' if id_pasto.startswith('spuntino_') else id_pasto
            m=pasti.setdefault(id_pasto,{'id':id_pasto,'tipo':tipo,'modello':None,'piatti':[]})
            d,ns=ricostruisci(r,r.peso*fattore,catalogo,oli,avanzo)
            massa=F(0)
            for i,originale in zip(d['ingredienti'],r.ingredienti):
                g=oli[i['food_id']] if i['gruppo']=='olio' else F(str(originale['grams']))*fattore
                massa+=g
                if i['food_id'] in vietati:raise ValueError('Ricontrollo esatto: ingrediente escluso')
                if i['gruppo']=='olio':olio_g+=g
                if i['gruppo']=='pane':pane_g+=g
            if not R.PORZIONE_MIN*r.peso<=massa<=R.PORZIONE_MAX*r.peso:raise ValueError('Ricontrollo esatto: recinto porzione')
            if not (r.riga['paese']=='italia' or r.riga['paese'] in R.GENERICI and r.riga['profilo']=='neutro') or 'it' not in r.riga['mercati']:raise ValueError('Ricontrollo esatto: Italia')
            if n not in cucina and not r.pronto:
                if not avanzo or not any(0<n-g<=R.AVANZO_GIORNI and g in cucina for g in preparati.get(r.riga['id'],[])):raise ValueError('Ricontrollo esatto: avanzo senza preparazione')
            elif avanzo:raise ValueError('Ricontrollo esatto: avanzo spurio')
            if n in cucina:preparati.setdefault(r.riga['id'],[]).append(n)
            if tipo=='pranzo' and pranzo_fuori_il(profilo,n) and r.riga['trasportabile'] is not True:raise ValueError('Ricontrollo esatto: pranzo non trasportabile')
            for k in CAMPI:tot[k]+=d['totali'][k];exact[k]+=ns[k]
            m['piatti'].append(d)
            for i in r.oli:
                previsto=F(str(i['grams']))*fattore;effettivo=oli[i['food_id']]
                out['diagnostica']['olio'].append({'giorno':n,'pasto':id_pasto,'dish_id':r.riga['id'],'food_id':i['food_id'],'fattore_numeratore':fattore.numerator,'fattore_denominatore':fattore.denominator,'proporzionale_g':float(previsto),'reale_g':float(effettivo),'riduzione_g':float(previsto-effettivo)})
            d['fattore_scala']={'numeratore':fattore.numerator,'denominatore':fattore.denominator}
        for m in pasti.values():
            m['modello']=modello(m['piatti']) if m['tipo'] in ('pranzo','cena') else m['tipo']
            if m['tipo'] in ('pranzo','cena') and m['modello'] not in ('piatto_unico','completo','secondo_contorno'):raise ValueError('Ricontrollo esatto: modello')
            completi+=m['modello']=='completo'
            if sum(d['minuti'] for d in m['piatti'])>minuti_pasto(m['tipo'],n,profilo):raise ValueError('Ricontrollo esatto: minuti')
            olio_p=F(0);pane_p=F(0);frutta_p=F(0)
            for d in m['piatti']:
                fattore=F(d['fattore_scala']['numeratore'],d['fattore_scala']['denominatore'])
                r=next(r for _,r,_,_,_ in righe if r.riga['id']==d['dish_id'])
                for i,originale in zip(d['ingredienti'],r.ingredienti):
                    g=F(str(i['grammi'])) if i['gruppo']=='olio' else F(str(originale['grams']))*fattore
                    gr=i['gruppo']
                    if R.FRUTTA_FRESCA_PASTO is not None and frutta_fresca(catalogo.foods[i['food_id']],gr):
                        frutta_p+=g
                    gruppo_colazione=r.riga.get('_ab_gruppo_colazione')
                    if gr is not None or gruppo_colazione:
                        tetto=R.tetto_porzione(gr,catalogo.foods[i['food_id']],m['modello']=='piatto_unico',gruppo_colazione=gruppo_colazione)
                        if g>tetto:raise ValueError('Ricontrollo esatto: tetto '+gr)
                    if gr=='olio':olio_p+=g
                    if gr=='pane':
                        pane_p+=g
                        if m['tipo']=='colazione' and g>0 and d['dish_id']!=UOVA_STRAPAZZATE_CON_PANE:raise ValueError('Ricontrollo esatto: pane colazione')
            if R.FRUTTA_FRESCA_PASTO is not None and frutta_p>R.FRUTTA_FRESCA_PASTO:raise ValueError('Ricontrollo esatto: frutta fresca pasto')
            if R.PANE_PASTO is not None and pane_p>R.PANE_PASTO:raise ValueError('Ricontrollo esatto: pane pasto')
            if olio_p>R.OLIO_PASTO:raise ValueError('Ricontrollo esatto: olio pasto')
        if olio_g>R.OLIO_GIORNO or pane_g>R.PANE_GIORNO:raise ValueError('Ricontrollo esatto: olio/pane giorno')
        if not F(str(kcal))*(1-R.TOLLERANZA_GIORNO)<=exact['kcal']<=F(str(kcal))*(1+R.TOLLERANZA_GIORNO):raise ValueError('Ricontrollo esatto: calorie giorno')
        if exact['proteine_g']<proteine_minime(profilo) or exact['sale_g']>R.SALE_GIORNO or exact['saturi_g']*9>exact['kcal']*R.SATURI_GIORNO:raise ValueError('Ricontrollo esatto: proteine/sale/saturi')
        if not R.SPUNTINI_MIN<=sum(m['tipo']=='spuntino' for m in pasti.values())<=R.SPUNTINI_MAX:raise ValueError('Ricontrollo esatto: spuntini')
        if not all(any(m['tipo']==t for m in pasti.values()) for t in ('colazione','pranzo','cena')):raise ValueError('Ricontrollo esatto: pasto assente')
        for k in CAMPI:week[k]+=exact[k]
        out['giorni'].append({'giorno':n,'pasti':list(pasti.values()),'totali':tot})
    if completi>R.COMPLETI_MAX:raise ValueError('Ricontrollo esatto: completi')
    if not F(str(kcal))*(1-R.TOLLERANZA_MEDIA)<=week['kcal']/R.GIORNI<=F(str(kcal))*(1+R.TOLLERANZA_MEDIA):raise ValueError('Ricontrollo esatto: calorie settimana')
    if week['sale_g']>R.SALE_MEDIA*R.GIORNI or week['saturi_g']*9>week['kcal']*R.SATURI_MEDIA:raise ValueError('Ricontrollo esatto: sale/saturi settimana')
    from .verifica_settimana import verifica
    out['quote_minimi']=verifica(catalogo,out,scelte,profilo)  # BLOCCO R12: metrica (gruppo->{atteso,nel_piano}), non più una bocciatura.
    return out
