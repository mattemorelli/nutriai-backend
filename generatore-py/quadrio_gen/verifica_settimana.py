"""Ricontrollo indipendente dei vincoli del blocco 3 sui grammi reali."""
from collections import Counter
from fractions import Fraction as F
from . import regole as R
from .quote import assetto,gruppo


def verifica(catalogo,out,scelte,profilo):
    from .varieta import chiave, verifica as verifica_varieta

    principali=Counter();snack=Counter();freq=Counter()
    id_condivisi={}
    for giorno,righe in zip(out['giorni'],scelte):
        fonti={(p,r.riga['id']):(r,fattore,oli,avanzo) for p,r,fattore,oli,avanzo in righe}
        usi=Counter()
        for m in giorno['pasti']:
            amidi=0;gruppi=set();pane_lato=False;pasta=False
            for d in m['piatti']:
                r,fattore,oli,avanzo=fonti[m['id'],d['dish_id']]
                if r.riga.get('id_varieta'):
                    id_condivisi[d['dish_id']]=chiave(r.riga)
                if len(d['ingredienti'])!=len(r.ingredienti):raise ValueError('Ricontrollo esatto: elenco ingredienti')
                gruppi_ricetta=set();presenti=set();olio=F(0);nominale=F(0)
                for i,base in zip(d['ingredienti'],r.ingredienti):
                    fid=base['food_id'];gr=catalogo.classificazione[fid]['gruppo'];gruppi_ricetta.add(gr)
                    if i['food_id']!=fid or i['gruppo']!=gr:raise ValueError('Ricontrollo esatto: metadati ingrediente')
                    quantita=F(str(base['grams']))*fattore
                    if gr=='olio':
                        nominale+=quantita;quantita=oli[fid];olio+=quantita
                        if quantita<0 or quantita>F(str(base['grams']))*fattore:raise ValueError('Ricontrollo esatto: olio proporzionale')
                    if i['grammi']!=float(quantita):raise ValueError('Ricontrollo esatto: ingredienti non proporzionali')
                    if gr not in R.INGREDIENTE_GRUPPI_ESCLUSI and fid not in R.INGREDIENTE_FOOD_ESCLUSI:presenti.add(fid)
                if r.oli and olio<min(F(R.OLIO_MINIMO_G),nominale):raise ValueError('Ricontrollo esatto: olio minimo')
                if d['porzione_g']!=sum(i['grammi'] for i in d['ingredienti']):raise ValueError('Ricontrollo esatto: somma grammi')
                usi.update(presenti)
                if m['tipo']=='spuntino':snack[d['dish_id']]+=1
                if d['slot'] in ('primo','secondo') or m['modello']=='piatto_unico':
                    if avanzo:
                        if not principali[d['dish_id']]:raise ValueError('Ricontrollo esatto: principale avanzata senza precedente')
                    else:principali[d['dish_id']]+=1
                if m['tipo'] in ('pranzo','cena'):
                    if d['slot'] in ('primo','secondo') and 'proteina_principale' in (r.riga.get('ruoli_coperti') or []):
                        grq=gruppo(r,catalogo)
                        if grq:gruppi.add(grq)
                    amido='base_amidacea' in (r.riga.get('ruoli_coperti') or []) or bool(gruppi_ricetta.intersection(R.GRUPPI_PANE))
                    amidi+=amido
                    if R.PANE_ACCANTO and amido:
                        pane_lato|=R.pane_di_accompagnamento(d['slot'],gruppi_ricetta)
                        pasta|=d['slot'] in ('primo','secondo') and 'pasta_riso' in gruppi_ricetta and any(
                            catalogo.classificazione[i['food_id']]['gruppo']=='pasta_riso' and R.e_pasta(catalogo.foods[i['food_id']])
                            for i in r.ingredienti
                        )
                    if amido and m['tipo']=='cena' and (d['slot']=='contorno' or gruppi_ricetta.intersection(R.GRUPPI_PANE)):
                        if not gruppi_ricetta.intersection(R.GRUPPI_PANE+R.GRUPPI_PATATE) or gruppi_ricetta.intersection(R.ALTRI_GRUPPI_AMIDACEI):raise ValueError('Ricontrollo esatto: amido cena')
            if amidi>R.AMIDO_PORTATE_MAX and not (
                R.PANE_ACCANTO and amidi==2 and pane_lato and (pasta or m['modello']=='piatto_unico')
            ):raise ValueError('Ricontrollo esatto: amido unico')
            freq.update(gruppi)
        if any(n>R.INGREDIENTE_PORTATE_MAX for n in usi.values()):raise ValueError('Ricontrollo esatto: ingrediente giornaliero')
    if any(n>R.RIPETIZIONI_PRINCIPALI for n in principali.values()):raise ValueError('Ricontrollo esatto: ripetizioni principali')
    if any(n>R.RIPETIZIONI_SPUNTINI for n in snack.values()):raise ValueError('Ricontrollo esatto: ripetizioni spuntini')
    limiti,_,_,_=assetto(profilo)
    for gr,(lo,hi) in limiti.items():
        # BLOCCO R12 (decisione di Matteo, 8novembre2026): il MASSIMO resta
        # una bocciatura (vincolo rigido, sicurezza - es. carne rossa);
        # il MINIMO (frequenza CREA consigliata, non un obbligo) non
        # boccia più da qui - diventa una metrica riportata dal chiamante
        # (vedi il valore di ritorno, sotto), non un ValueError.
        if hi is not None and freq[gr]>hi:raise ValueError('Ricontrollo esatto: quote '+gr)

    verifica_varieta(out,id_condivisi)
    return {gr:{'atteso':lo,'nel_piano':freq[gr]} for gr,(lo,hi) in limiti.items() if lo>0}
