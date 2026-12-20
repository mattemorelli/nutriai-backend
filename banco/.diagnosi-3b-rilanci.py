"""Verifiche complementari da eseguire dopo il replay in serie."""
from collections import defaultdict
from fractions import Fraction
import gzip
import json
from pathlib import Path
import runpy
import time

modulo = runpy.run_path('banco/diagnosi-3b.py')
banco = modulo['banco']
from quadrio_gen import ab, budget_ab, servizio_ab, testo_other
from quadrio_gen.calendario import FLAG_SPUNTINI_PASTI_SCELTI

base = Path('generatore-py/resoconti/blocco-3b-diagnosi')
originali = [json.loads(riga) for riga in (base / 'corse.jsonl').read_text().splitlines()]
profili = {p['id']: p for p in banco.leggi(banco.ROOT / 'banco/profili.json')}
proteine = banco.proteine_banco()
cat = banco.catalogo(banco.FOTO_LANCIO)
PASTI = modulo['PASTI']
SOLUZIONI = modulo['SOLUZIONI']
risolvi = modulo['risolvi']
suggerimento = modulo['suggerimento']
senza_regola = modulo['senza_regola']


def richiesta(profilo, seme, tipo, *, spuntini=False):
    p = {**profili[profilo], 'inizio_settimana': banco.DATA_BERSAGLI}
    if tipo == PASTI:
        p['calendario'] = banco.da_profilo_banco(p, scelta=tipo).come_dict()
        p[FLAG_SPUNTINI_PASTI_SCELTI] = spuntini
    else:
        p['budget_fascia'] = tipo
    req = banco.richiesta(p, seme, proteine[profilo], banco.FOTO_LANCIO)
    return testo_other.espandi_profilo(req)[0]


def dati(req):
    cat_ab, profilo, componenti = servizio_ab.prepara_richiesta(req, cat)
    passo = ab.ultimo_passo(req)
    return cat_ab, profilo, ab.contesto(profilo, passo, componenti), passo


def scrivi(oggetto):
    print(json.dumps(oggetto, ensure_ascii=False), flush=True)


def salva_piano(nome, piano):
    with gzip.open(base / nome, 'wt', encoding='utf-8') as flusso:
        json.dump(piano, flusso, ensure_ascii=False)


def rendi_piano(req, w, t0, sol):
    return servizio_ab.verifica_e_formatta(req, w, t0, [], ab.scelte_risolte(w, sol),
                                           sol, sol.response_proto.status)


impronte = defaultdict(dict)
for corsa in originali:
    if corsa['stato'] != 'INFEASIBLE' or corsa['tipo'] != PASTI:
        continue
    idp, seme = corsa['profilo'], corsa['seme']
    for s in (101, 202, 303):
        for spuntini in (False, True):
            req = richiesta(idp, s, PASTI, spuntini=spuntini)
            cat_ab, profilo, contesto, passo = dati(req)
            with contesto:
                w = modulo['ModelloTracciato'](cat_ab, profilo, s, req['protein_g_min'], step=passo)
                modo = 'con_spuntini' if spuntini else 'senza_spuntini'
                impronte[modo][s] = modulo['impronta_integrale'](w.m)
    req = richiesta(idp, seme, PASTI)
    risposta = modulo['risposta_integrale'](req, time.monotonic() - corsa['tempo_s'],
                                             PASTI, corsa['integrali'])
    giudizio = banco.valida_piano_bersaglio(req, risposta, PASTI, corsa['tempo_s'] * 1000)
    scrivi({'tipo': 'risposta_integrale_pasti_scelti', 'profilo': idp, 'seme': seme,
            'impronte': impronte, 'equivalenti': all(len(set(v.values())) == 1 for v in impronte.values()),
            'risposta': risposta, 'verifica': giudizio})
    impronte.clear()

pianipasti = {r['profilo']: r['piano'] for r in originali if r['stato'] == 'PIANO' and r['tipo'] == PASTI}
for corsa in originali:
    idp, seme, tipo = corsa['profilo'], corsa['seme'], corsa['tipo']
    if idp not in pianipasti or tipo != PASTI or corsa['stato'] != 'UNKNOWN':
        continue
    piano_archivio = banco.leggi(base / pianipasti[idp])
    con_spuntini = any(m['tipo'] == 'spuntino' for g in piano_archivio['giorni'] for m in g['pasti'])
    t0 = time.monotonic()
    req = richiesta(idp, seme, tipo, spuntini=con_spuntini)
    cat_ab, profilo, contesto, passo = dati(req)
    with contesto:
        w = modulo['ModelloTracciato'](cat_ab, profilo, seme, req['protein_g_min'], step=passo)
        h = suggerimento(w, piano_archivio)
        for i, v in h.items():
            w.m.add_hint(w.m.get_int_var_from_proto_index(i), v)
        sol, esito = risolvi(w.m, seme, t0 + 24, ordine_alternativo=True)
        risultato = {**esito, 'tipo': 'rilancio_integrale_pasti_scelti', 'profilo': idp, 'seme': seme,
                     'con_spuntini': con_spuntini, 'hint': len(h)}
        if esito['stato'] in SOLUZIONI:
            piano = rendi_piano(req, w, t0, sol)
            risultato['verifica'] = banco.valida_piano_bersaglio(req, piano, tipo, (time.monotonic()-t0)*1000)
            if risultato['verifica']['esito'] == 'PASSA':
                risultato['piano'] = f'{idp}-{seme}-{tipo}.json.gz'
                salva_piano(risultato['piano'], piano)
        scrivi({**risultato, 'tempo_s': round(time.monotonic() - t0, 3)})

archivi = modulo['storici']()
for idp in banco.PROFILI_BUDGET:
    aperte = [r for r in originali if r['profilo'] == idp and r['tipo'] != PASTI and r['stato'] == 'UNKNOWN']
    if not aperte or idp not in archivi:
        continue
    t0 = time.monotonic()
    req = richiesta(idp, 101, min(aperte, key=lambda x: x['tetto_eur'])['tipo'])
    cat_ab, profilo, contesto, passo = dati(req)
    with contesto:
        w = modulo['ModelloTracciato'](cat_ab, profilo, 101, req['protein_g_min'], step=passo)
        modello = senza_regola(w.m, w.gruppi['tetto_costo'])
        modello.minimize(w.budget.costo)
        h = suggerimento(w, archivi[idp]['con_tetto'])
        for i, v in h.items():
            modello.add_hint(modello.get_int_var_from_proto_index(i), v)
        sol, esito = risolvi(modello, 101, t0 + 19)
        risultato = {**esito, 'tipo': 'diagnosi_budget', 'profilo': idp, 'seme': 101,
                     'regola_tolta': 'tetto_costo', 'hint': len(h),
                     'fasce': [r['tipo'] for r in aperte]}
        h = {}
        if esito['stato'] in SOLUZIONI:
            piano = rendi_piano(req, w, t0, sol)
            valore = Fraction(sol.value(w.budget.costo), w.budget.scala)
            try:
                budget_ab._verifica_costo(piano, valore, budget_ab.prezzi(), atteso=valore)
                risultato['verifica'] = banco.valida_piano_bersaglio(req, piano, 'tutti', (time.monotonic()-t0)*1000)
            except budget_ab.RicontrolloBudget as exc:
                risultato['verifica'] = {'esito': 'FALLISCE', 'violazioni': [str(exc)]}
            if risultato['verifica']['esito'] == 'PASSA':
                risultato['costo_eur'] = float(valore)
                h = {i: sol.value(w.m.get_int_var_from_proto_index(i)) for i in range(len(w.m.proto.variables))}
        scrivi({**risultato, 'tempo_s': round(time.monotonic() - t0, 3)})
    for corsa in aperte:
        if not h or valore > Fraction(str(corsa['tetto_eur'])):
            continue
        tipo = corsa['tipo']
        t0 = time.monotonic()
        req = richiesta(idp, 101, tipo)
        cat_ab, profilo, contesto, passo = dati(req)
        with contesto:
            w = modulo['ModelloTracciato'](cat_ab, profilo, 101, req['protein_g_min'], step=passo)
            for i, v in h.items():
                w.m.add_hint(w.m.get_int_var_from_proto_index(i), v)
            sol, esito = risolvi(w.m, 101, t0 + 15)
            risultato = {**esito, 'tipo': 'rilancio_integrale_budget', 'profilo': idp, 'seme': 101,
                         'fascia': tipo, 'tetto_eur': corsa['tetto_eur'], 'hint': len(h)}
            if esito['stato'] in SOLUZIONI:
                piano = rendi_piano(req, w, t0, sol)
                budget_ab.annota_modello(piano, w)
                risultato['verifica'] = banco.valida_piano_bersaglio(req, piano, tipo, (time.monotonic()-t0)*1000)
                if risultato['verifica']['esito'] == 'PASSA':
                    risultato['costo_eur'] = piano['budget']['costo_eur']
                    risultato['piano'] = f'{idp}-101-{tipo}.json.gz'
                    salva_piano(risultato['piano'], piano)
            scrivi({**risultato, 'tempo_s': round(time.monotonic() - t0, 3)})

for idp, spuntini in (('P05', True), ('P33', False), ('P33', True)):
    t0 = time.monotonic()
    req = richiesta(idp, 101, PASTI, spuntini=spuntini)
    cat_ab, profilo, contesto, passo = dati(req)
    with contesto:
        w = modulo['ModelloTracciato'](cat_ab, profilo, 101, req['protein_g_min'], step=passo)
        gruppo = 'micronutriente_calcium_mg_100g'
        if gruppo not in w.gruppi:
            continue
        copia = senza_regola(w.m, w.gruppi[gruppo])
        _, esito = risolvi(copia, 101, t0 + 17)
        scrivi({**esito, 'tipo': 'diagnosi_calcio', 'profilo': idp, 'seme': 101,
                'regola_tolta': gruppo, 'con_spuntini': spuntini,
                'tempo_s': round(time.monotonic() - t0, 3)})

for idp in pianipasti:
    t0 = time.monotonic()
    req = richiesta(idp, 101, PASTI)
    verifica = banco.controllo(req, cat)
    scrivi({'tipo': 'precontrollo_pasti_scelti', 'profilo': idp, 'seme': 101,
            'prova': verifica, 'tempo_s': round(time.monotonic() - t0, 3)})
