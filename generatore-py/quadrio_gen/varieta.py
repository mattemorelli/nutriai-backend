"""Varietà del menu: decisione di progetto, 3 novembre 2026."""
from collections import defaultdict,Counter
from . import regole as R


def chiave(ricetta):
    condiviso = ricetta.get('id_varieta')
    return (condiviso,) if condiviso else ricetta['id']


def limite_settimanale(identificativo):
    return min(2, R.VARIETA_SETTIMANALE) if isinstance(identificativo, tuple) else R.VARIETA_SETTIMANALE


def aggiungi(w):
    settimana=defaultdict(list);giorni=defaultdict(list);esclusi=set(R.PANE_SEMPLICE_ESCLUSO)
    for v in w.voci:
        rid=chiave(v.ricetta.riga)
        if rid in esclusi:continue
        giorni[v.giorno,rid].append(v.scelta)
        if v.giorno in w.cucina or v.ricetta.pronto:settimana[rid].append(v.scelta)
    for rid,vv in settimana.items():w.regola('varieta_settimanale',sum(vv)<=limite_settimanale(rid))
    for vv in giorni.values():w.regola('varieta_giornaliera',sum(vv)<=R.VARIETA_GIORNALIERA)


def verifica(out, id_condivisi=None):
    id_condivisi = id_condivisi or {}
    settimana=Counter();esclusi=set(R.PANE_SEMPLICE_ESCLUSO)
    for g in out['giorni']:
        giorno=Counter()
        for m in g['pasti']:
            for d in m['piatti']:
                rid=id_condivisi.get(d['dish_id'],d['dish_id'])
                if rid in esclusi:continue
                giorno[rid]+=1
                if not d['avanzo']:settimana[rid]+=1
        if any(n>R.VARIETA_GIORNALIERA for n in giorno.values()):raise ValueError('Ricontrollo esatto: varietà giornaliera')
    if any(n>limite_settimanale(rid) for rid,n in settimana.items()):raise ValueError('Ricontrollo esatto: varietà settimanale')
