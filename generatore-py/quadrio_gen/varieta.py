"""Varietà del menu: decisione di progetto, 3 novembre 2026."""
from collections import defaultdict,Counter
from . import regole as R


def aggiungi(w):
    settimana=defaultdict(list);giorni=defaultdict(list);esclusi=set(R.PANE_SEMPLICE_ESCLUSO)
    for v in w.voci:
        rid=v.ricetta.riga['id']
        if rid in esclusi:continue
        giorni[v.giorno,rid].append(v.scelta)
        if v.giorno in w.cucina or v.ricetta.pronto:settimana[rid].append(v.scelta)
    for vv in settimana.values():w.regola('varieta_settimanale',sum(vv)<=R.VARIETA_SETTIMANALE)
    for vv in giorni.values():w.regola('varieta_giornaliera',sum(vv)<=R.VARIETA_GIORNALIERA)


def verifica(out):
    settimana=Counter();esclusi=set(R.PANE_SEMPLICE_ESCLUSO)
    for g in out['giorni']:
        giorno=Counter()
        for m in g['pasti']:
            for d in m['piatti']:
                if d['dish_id'] in esclusi:continue
                giorno[d['dish_id']]+=1
                if not d['avanzo']:settimana[d['dish_id']]+=1
        if any(n>R.VARIETA_GIORNALIERA for n in giorno.values()):raise ValueError('Ricontrollo esatto: varietà giornaliera')
    if any(n>R.VARIETA_SETTIMANALE for n in settimana.values()):raise ValueError('Ricontrollo esatto: varietà settimanale')
