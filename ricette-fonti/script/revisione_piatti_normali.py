"""Prepara i gruppi e raccoglie la revisione del catalogo Italia in sola lettura."""
import argparse
import csv
import hashlib
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from math import ceil
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
DATI = ROOT / 'ricette-fonti/dati'
PRIMA = ROOT / 'banco/catalogo/2026-12-06-allergeni.json'
DOPO = ROOT / 'banco/catalogo/2026-12-10-dopo.json'
sys.path.insert(0, str(ROOT / 'generatore-py'))
from quadrio_gen import catalogo, regole  # noqa: E402

SITI = {
    'giallozafferano.it', 'cucchiaio.it', 'misya.info', 'fattoincasadabenedetta.it',
    'cookist.it', 'salepepe.it', 'ilclubdellericette.it',
}
ESC = {
    'crescione': r'\bcrescione\b', 'halibut': r'\b(?:halibut|ippoglosso)\b',
    'aringa': r'\baring(?:a|he)\b', 'anatra': r'\banatr[ae]\b',
    'quaglia': r'\bquagli[ae]\b', 'anguilla': r'\banguill[ae]\b',
    'capesante': r'\bcap[ae]sant[ae]\b', 'granchio': r'\bgranchi[oi]\b',
    'astice': r'\bastic[ei]\b', 'aneto': r'\baneto\b', 'senape': r'\bsenape\b',
    'cumino': r'\bcumino\b', 'avena salata': r'\bavena salata\b',
    'farro con hummus': r'\bfarro.*\bhummus\b', 'lupini': r'\blupin[oi]\b',
    'cocco fresco': r'\bcocco fresco\b', 'crepes': r'\b(?:crepes?|crespell[ae])\b',
}
AMIDI = {
    'Pasta integrale', 'Riso integrale', 'Couscous integrale', 'Farro perlato', 'Orzo perlato',
}


def jsonl(path):
    with path.open(encoding='utf-8') as file:
        return [json.loads(r) for r in file if r.strip()]


def scrivi_jsonl(path, righe):
    with path.open('w', encoding='utf-8') as file:
        for r in righe:
            file.write(json.dumps(r, ensure_ascii=False) + '\n')


def leggi_csv(path):
    with path.open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def scrivi_csv(path, righe):
    with path.open('w', encoding='utf-8', newline='') as file:
        out = csv.DictWriter(file, fieldnames=list(righe[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(righe)


def italia(d):
    return 'it' in (d['mercati'] or []) and (
        d['paese'] == 'italia' or (d['paese'] in regole.GENERICI and d['profilo'] == 'neutro')
    )


def dati_foto(path):
    t = json.loads(path.read_bytes())['tabelle']
    dd = {r['id']: r for r in t['dishes']['righe']}
    ff = {r['id']: r for r in t['foods']['righe']}
    ii = defaultdict(list)
    for r in t['dish_ingredients']['righe']:
        ii[r['dish_id']].append(r)
    return dd, ff, ii


def piatti():
    a, foods, ing = dati_foto(PRIMA)
    b, _, _ = dati_foto(DOPO)
    fase3 = {d['id']: d for d in leggi_csv(DATI / 'punteggio-piatti.csv')}
    prima_it = {ident for ident, d in a.items() if italia(d)}
    prior = {d['id']: d for d in leggi_csv(DATI / 'popolarita-piatti.csv')}
    if (len(prima_it), len(fase3), len(prima_it | fase3.keys())) != (515, 506, 520):
        raise ValueError('Perimetro diverso dai 520 ID concordati')
    dati = []
    for ident in prima_it | fase3.keys():
        r = a[ident]
        dati.append({
            'id': ident, 'nome': r['name'] if ident in prima_it else fase3[ident]['nome'],
            'slot': r['meal_slot'], 'ingredienti': [
                {'nome': foods[i['food_id']]['name_it'] or foods[i['food_id']]['name'],
                 'g': i['grams'], 'id': i['food_id']}
                for i in sorted(ing[ident], key=lambda v: -v['grams'])
            ],
            'fonte_precedente': prior[ident]['url_ricetta_vicina'],
            'nome_dopo': b.get(ident, {}).get('name'),
            'nel_filtro_prima': ident in prima_it, 'nel_csv': ident in fase3,
        })
    dati.sort(key=lambda r: (r['slot'], r['nome'].casefold(), r['id']))
    return [dict(n=n, **r) for n, r in enumerate(dati, 1)]


def prepara(directory):
    directory.mkdir(parents=True, exist_ok=True)
    dati = piatti()
    (directory / 'piatti.json').write_text(json.dumps(dati, ensure_ascii=False, indent=2))
    for k in range(0, len(dati), 48):
        scrivi_jsonl(directory / f'gruppo-{k//48+1:02}.jsonl', dati[k:k+48])


def dominio(url):
    p = urlparse(url)
    host = p.hostname or ''
    if p.scheme not in {'http', 'https'} or not p.path.strip('/'):
        return None
    return next((s for s in SITI if host == s or host.endswith('.' + s)), None)


def normalizza(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))


def audit_dicembre(output):
    overlay = json.loads((ROOT / 'banco/catalogo-overlay/fase1-2026-12-06.json').read_bytes())
    prove = []
    for path in (PRIMA, DOPO):
        dd, ff, ii = dati_foto(path)
        ca = caricata(path)
        caricate = {r.riga['id'] for r in ca.ricette}
        classificazione = ca.classificazione
        for ident, d in dd.items():
            if not italia(d):
                continue
            ingredienti = [(i['food_id'], ff[i['food_id']]['name_it'] or ff[i['food_id']]['name'])
                           for i in ii[ident] if i['grams'] > 0]
            testo = normalizza(d['name'] + ' ' + ' '.join(n for _, n in ingredienti))
            hits = [k for k, rx in ESC.items() if re.search(rx, testo)]
            nomi = normalizza(' '.join(n for _, n in ingredienti))
            pane = (d['meal_slot'] == 'colazione' and
                    (re.search(r'\b(?:pan[ei]|panin[oi]|frisell[ae])\b', testo)
                     or any(classificazione.get(fid, {}).get('gruppo') == 'pane' for fid, _ in ingredienti)))
            if pane:
                hits.append('pane a colazione, eccezione uova strapazzate' if
                            'uova strapazzate' in testo else 'pane a colazione')
            if 'yogurt' in testo and any(classificazione.get(fid, {}).get('gruppo') == 'olio'
                                        for fid, _ in ingredienti):
                hits.append('olio nello yogurt')
            if d['meal_slot'] == 'contorno' and d['name'] in AMIDI:
                hits.append('amido scondito, elenco della migrazione')
            modifica = overlay['piatti'].get(ident, {})
            for tema in hits:
                prove.append({
                    'fotografia': path.name, 'tema': tema, 'id': ident, 'piatto': d['name'],
                    'slot': d['meal_slot'], 'ingredienti': nomi,
                    'caricato_python': 'si' if ident in caricate else 'no',
                    'escluso_dalla_colazione_ab_per_pane': 'si' if pane and any(
                        classificazione.get(fid, {}).get('gruppo') == 'pane' for fid, _ in ingredienti) else 'no',
                    'punti_overlay': ','.join(map(str, modifica.get('punti', []))),
                    'campi_overlay': json.dumps(modifica.get('campi', {}), ensure_ascii=False),
                })
    scrivi_csv(output, prove)
    return prove


def caricata(path):
    return catalogo.carica(path, hashlib.sha256(path.read_bytes()).hexdigest())


def importa(directory):
    dati = {r['id']: r for r in piatti()}
    esiti = {}
    for path in sorted(directory.glob('esito-*.jsonl')):
        for r in jsonl(path):
            ident = r['id']
            if ident in esiti or ident not in dati or r['n'] != dati[ident]['n']:
                raise ValueError(f'ID duplicato o inatteso in {path.name}: {ident}')
            esiti[ident] = r
    mancanti = sorted(dati.keys() - esiti.keys())
    if mancanti:
        raise ValueError(f'{len(mancanti)} ID senza esito')
    for path in sorted(directory.glob('integrazioni-*.jsonl')):
        for r in jsonl(path):
            ident = r['id']
            if ident not in dati or r['n'] != dati[ident]['n']:
                raise ValueError(f'ID inatteso in {path.name}: {ident}')
            esiti[ident].update(r)
    return dati, esiti


def esiti_validati(dati, esiti):
    righe = []
    for ident, p in dati.items():
        r = dict(esiti[ident])
        link = list(dict.fromkeys(r['link']))
        link_proposta = list(dict.fromkeys(r['link_proposta']))
        siti = sorted({s for u in link if (s := dominio(u))})
        if r['gruppo'] == 'DUBBIO':
            r['gruppo'] = 'D'
            r['approfondire'] = True
        if r['gruppo'] not in 'ABCD' or len(r['gruppo']) != 1:
            raise ValueError(f'Gruppo non valido: {ident}')
        incompleto = any(t in normalizza(r['ricerca']) for t in
                         ('incomplet', 'non completat', 'parziale', 'non verificat',
                          'non confermat', 'non valutabil', 'da verificare'))
        approfondire = r.get('approfondire', incompleto and r['casa'] != 'no')
        if r['gruppo'] in 'AB' and (len(siti) < 3 or r['casa'] != 'si'
                                    or (r['gruppo']=='A' and r['nome']!='si')):
            r['gruppo'] = 'D'
            approfondire = True
            r['motivo'] = 'Criteri di passaggio non tutti verificati. ' + r['motivo']
        righe.append(dict(
            n=p['n'], id=ident, nome=p['nome'], slot=p['slot'], gruppo=r['gruppo'],
            ingredienti='; '.join(f"{i['nome']} ({i['g']} g)" for i in p['ingredienti']),
            casa=r['casa'], nome_comune=r['nome'], siti_equivalenti=len(siti),
            siti=' | '.join(siti), proposta=r['proposta'], motivo=r['motivo'],
            ricerca=r['ricerca'], link=' | '.join(link), link_proposta=' | '.join(link_proposta),
            link_indiretto=' | '.join(r.get('link_indiretto',[])),
            da_approfondire='si' if r['gruppo']=='D' and approfondire else 'no',
            revisione=r.get('revisione',''), nel_filtro_prima=p['nel_filtro_prima'],
        ))
    return righe


def prepara_revisione(directory):
    dati, esiti = importa(directory)
    righe = esiti_validati(dati, esiti)
    ok = [r for r in righe if r['gruppo']=='A']
    campione = random.Random(101).sample(ok, ceil(len(ok)*0.1))
    review = [r for r in righe if r['gruppo'] in 'BCD'] + campione
    scrivi_jsonl(directory/'da-ricontrollare.jsonl', review)
    return {r['id'] for r in review}


def disponibilita(righe):
    out = []
    for path in (PRIMA, DOPO):
        ca = caricata(path)
        a = {r.riga['id']: r for r in ca.ricette if italia(r.riga)}
        scenari = {
            'attuale': a,
            'senza tutti i D': {r['id']: a[r['id']] for r in righe if
                              r['gruppo']!='D' and r['id'] in a},
            'senza i D con motivazione concreta': {r['id']: a[r['id']] for r in righe if
                (r['gruppo']!='D' or r['da_approfondire']=='si') and r['id'] in a},
        }
        def aggiungi(scenario, tipo, gruppo, quanti):
            out.append(dict(fotografia=path.name, scenario=scenario, tipo=tipo,
                            gruppo=gruppo, quanti=quanti))
        for scenario, pool in scenari.items():
            pasti = Counter(x.riga['meal_slot'] for x in pool.values())
            proteine = Counter(x.gruppo_proteico for x in pool.values())
            quote = Counter(x.gruppo_proteico for x in pool.values()
                            if x.riga['meal_slot'] in ('primo','secondo')
                            and 'proteina_principale' in (x.riga['ruoli_coperti'] or []))
            for s in ('carne_rossa','carne_bianca','pesce','uova','legumi','formaggio'):
                aggiungi(scenario,'gruppo proteico',s,proteine[s])
                aggiungi(scenario,'principali con ruolo proteina',s,quote[s])
            for s in ('colazione','pranzo','cena','spuntino'):
                n=sum(pasti[k] for k in ('primo','secondo','contorno')) if s in ('pranzo','cena') else pasti[s]
                aggiungi(scenario,'pasto',s,n)
            for s in ('primo','secondo','contorno'):
                aggiungi(scenario,'portata',s,pasti[s])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('azione',choices=('prepara','audit','revisione','finalizza'))
    parser.add_argument('directory',type=Path)
    p=parser.parse_args()
    if p.azione=='prepara':
        prepara(p.directory)
    elif p.azione=='audit':
        audit_dicembre(p.directory/'audit-6-dicembre.csv')
    elif p.azione=='revisione':
        ids=prepara_revisione(p.directory)
        print(len(ids))
    else:
        dati, esiti=importa(p.directory)
        attesi=prepara_revisione(p.directory)
        r=jsonl(p.directory/'revisione-finale.jsonl')
        if len(r)!=len(attesi) or {i['id'] for i in r}!=attesi:
            raise ValueError('Il revisore non ha coperto il campione richiesto')
        for v in r:
            esiti[v['id']].update(v.get('modifiche',{}))
            esiti[v['id']]['revisione']=v['verifica']
        righe=esiti_validati(dati,esiti)
        scrivi_csv(p.directory/'revisione-piatti-normali.csv',righe)
        scrivi_csv(p.directory/'revisione-disponibilita.csv',disponibilita(righe))
        print(Counter(r['gruppo'] for r in righe))


if __name__=='__main__':
    main()
