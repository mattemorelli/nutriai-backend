"""Verifica le prove di riuso e sostenibilità salvate dal banco standard."""
import argparse
import gzip
import json
import os
from fractions import Fraction
from pathlib import Path
from statistics import mean
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CARTELLA = ROOT / 'banco/risultati/2026-12-20-blocco7'
FOTO = ROOT / 'banco/catalogo/2026-12-18-lancio-italia.json'
DATI = ROOT / 'generatore-py/dati'
STANDARD = ('tutti-spento-101', 'tutti-spento-202-303')
A_ON = 'tutti-riuso-101'
NON_SICURE = {('P15', 101), ('P34', 202)}  # banco/risultati/2026-12-19-blocco6-budget/regressione.txt
sys.path.insert(0, str(ROOT / 'generatore-py'))


def leggi(file):
    return json.loads(gzip.decompress(file.read_bytes()) if file.suffix == '.gz' else file.read_bytes())


def risultati(cartella):
    for nome in ('risultati.json', 'risultati.json.gz', 'checkpoint.json'):
        file = cartella / nome
        if file.exists():
            return leggi(file)
    return {}


def corse(cartella):
    return {(r['profilo'], r['seme']): r for r in risultati(cartella).get('generazioni', [])}


def piano(corsa):
    return corsa.get('piano') or {}


def valido(corsa):
    return piano(corsa).get('esito') == 'piano' and corsa['valutazione']['esito'] == 'PASSA'


def casella(chiave):
    return f'{chiave[0]}/{chiave[1]}'


def piatti(p):
    for giorno in p.get('giorni', []):
        for pasto in giorno['pasti']:
            yield from pasto['piatti']


def repliche(cartella, banco, chiave):
    idp, seme = chiave
    for numero in range(1, 4):
        nome = f'{idp}-{seme}-{numero}'
        riga = corse(cartella / f'q3-{banco}' / nome).get(chiave)
        if riga:
            yield riga


def rilancia(cartella):
    spento = {k: v for nome in STANDARD for k, v in corse(cartella / nome).items()}
    acceso = corse(cartella / A_ON)
    assert len(spento) == 108 and len(acceso) == 36
    for tipo, perdite, on in (
        ('spento', [k for k, v in spento.items() if not valido(v)], False),
        ('riuso', [k for k, v in acceso.items() if valido(spento[k]) and not valido(v)], True),
    ):
        for idp, seme in perdite:
            for n in range(1, 4):
                dir_corsa = cartella / f'q3-{tipo}' / f'{idp}-{seme}-{n}'
                dir_corsa.parent.mkdir(parents=True, exist_ok=True)
                file = dir_corsa.with_suffix('.txt')
                if (dir_corsa / 'risultati.json').is_file():
                    continue
                args = ['caffeinate', '-dimsu', 'node', 'banco/esegui.js',
                        '--adattatore', 'python-due-fasi', '--profili', idp, '--semi', str(seme),
                        '--cartella-risultati', str(dir_corsa), '--riuso-ingredienti', str(on).lower(),
                        '--sostenibili', 'false']
                with file.open('w') as log:
                    esito = subprocess.run(args, cwd=ROOT, env={**os.environ, 'QUADRIO_CALENDARIO_SCELTA': 'tutti'},
                                           stdout=log, stderr=subprocess.STDOUT, check=False)
                print(tipo, casella((idp, seme)), n, esito.returncode, flush=True)


def misura_qualita(p, cat, confezioni):
    from quadrio_gen.riuso_ab import misure
    r = misure(p, cat, confezioni=confezioni)
    righe = {campo: r[campo] for campo in (
        'ingredienti_diversi', 'avanzi_confezioni_g', 'avanzi_confezioni_per_alimento_g',
        'alimenti_senza_confezione', 'varieta_per_slot', 'ripetizioni',
        'piatti_ripetuti', 'massimo_ripetizioni_piatto',
    )}
    for k in ('fibra_g', 'fv_g'):
        righe[k] = [d[k] for d in r['giorni']]
    return righe


def peggioramenti(prima, dopo):
    esiti = []
    for k in ('fibra_g', 'fv_g'):
        esiti.extend(f'{k} giorno {g}' for g, (a, b) in enumerate(zip(prima[k], dopo[k], strict=True), 1)
                     if b + 1e-7 < a)
    esiti.extend(f'varietà {s}' for s, n in prima['varieta_per_slot'].items()
                 if dopo['varieta_per_slot'].get(s, 0) < n)
    esiti.extend(k for k in ('ripetizioni', 'piatti_ripetuti', 'massimo_ripetizioni_piatto')
                 if dopo[k] > prima[k])
    return esiti


def descrivi(casi):
    v = list(casi.values())
    if not v:
        return '0 corse'
    eseguiti = sum(valido(r) for r in v)
    violazioni = sum(len(r['valutazione']['violazioni']) for r in v)
    errori = sum(bool(r.get('errore')) for r in v)
    tempi = [r['tempi']['parete_ms'] for r in v]
    oltre = sum(ms >= 60000 for ms in tempi)
    return (f'{eseguiti}/{len(v)} piani validi, {violazioni} violazioni, {errori} errori, '
            f'media a parete {mean(tempi):.3f} ms, max {max(tempi):.3f} ms, {oltre} corse da 60 s in su')


def misura_budget(cartella, output):
    base = leggi(DATI / 'budget/prezzi-alimenti.json')['prezzi']
    variazioni = leggi(DATI / 'budget/aggiornamenti.json')
    prezzi = {f: Fraction(str(d['eur_per_g'])) for f, d in base.items() if not d['stimato']}
    for f, dato in variazioni.items():
        prezzi.pop(f, None)
        if 'eur_per_g' in dato:
            prezzi[f] = Fraction(str(dato['eur_per_g']))
    fascia = leggi(DATI / 'budget/fasce.json')['soglie']['media']
    euro = Fraction(str(fascia))
    for nome in ('budget-spento', 'budget-riuso'):
        result = risultati(cartella / nome)
        profili = {p['id']: p for p in result.get('profili', [])}
        campione = corse(cartella / nome)
        if not campione:
            continue
        controllati = sconfinati = mancanti = 0
        output.append(f'{nome}, {fascia} €/1.000 kcal. {descrivi(campione)}.')
        for (idp, seme), corsa in campione.items():
            p = piano(corsa)
            if p.get('esito') != 'piano' or idp not in profili:
                output.append(f'  {idp}/{seme} senza piano valutabile ({p.get("motivo", {}).get("chiusura")})')
                continue
            ingredienti = [i for d in piatti(p) for i in d['ingredienti'] if i['grammi'] > 0]
            scoperti = sorted({i['food_id'] for i in ingredienti} - prezzi.keys())
            costo = sum((Fraction(str(i['grammi'])) * prezzi[i['food_id']]
                         for i in ingredienti if i['food_id'] in prezzi), Fraction())
            tetto = euro * Fraction(str(profili[idp]['kcal'])) * 7 / 1000
            campi = p.get('budget', {})
            limite_coincide = campi.get('limite_eur') == float(tetto) and campi.get('fascia') == 'media'
            sfora = costo > tetto or not limite_coincide or campi.get('costo_eur') != float(costo)
            controllati += 1
            sconfinati += sfora
            mancanti += bool(scoperti)
            output.append(f'  {idp}/{seme} {float(costo):.10f} € / {float(tetto):.10f} €'
                          f' | {"FALLISCE" if sfora or scoperti else "PASSA"} | prezzi mancanti {scoperti}')
        output.append(f'  Ricontrollo esatto: {controllati} piani, {sconfinati} incompatibili col tetto o con i dati dichiarati, '
                      f'{mancanti} con prezzi mancanti.')


def rapporto(cartella):
    from quadrio_gen.catalogo import carica
    import hashlib

    foto = leggi(FOTO)['tabelle']
    cat = carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest())
    confezioni = {f: d['grammi'] for f, d in leggi(DATI / 'confezioni-riuso.json').items()}
    spento = {k: v for nome in STANDARD for k, v in corse(cartella / nome).items()}
    prima = {k: v for k, v in spento.items() if k[1] == 101}
    acceso = corse(cartella / A_ON)
    output = ['Blocco 7 A e B · 20 dicembre 2026', '',
              'Fotografia banco/catalogo/2026-12-18-lancio-italia.json e soglie congelate del banco.',
              'Calendario «tutti», caffeinate -dimsu, una corsa alla volta.',
              'La prova esplorativa legacy, avviata senza QUADRIO_CALENDARIO_SCELTA, è fuori dai conteggi.',
              '']

    output += ['A · RIUSO, PREDEFINITO SPENTO', f'Seme 101, spento: {descrivi(prima)}.',
               f'Seme 101, acceso: {descrivi(acceso)}.']
    coppie = []
    for k, a in sorted(prima.items()):
        if not valido(a) or k not in acceso:
            continue
        b = acceso[k]
        if not valido(b):
            rilanci = list(repliche(cartella, 'riuso', k))
            n = sum(valido(c) for c in rilanci)
            output.append(f'Q3 riuso {casella(k)}: {n}/{len(rilanci)} piani validi; '
                          f'{"rumore" if len(rilanci) == 3 and n >= 2 else "perdita o rilanci pendenti"}.')
            if len(rilanci) != 3 or n < 2:
                continue
            b = next(c for c in rilanci if valido(c))
        a_misure = misura_qualita(piano(a), cat, confezioni)
        b_misure = misura_qualita(piano(b), cat, confezioni)
        coppie.append({'profilo': k[0], 'seme': k[1], 'spento': a_misure, 'acceso': b_misure,
                       'peggioramenti': peggioramenti(a_misure, b_misure),
                       'tentativo': piano(b)['diagnostica'].get('riuso_ingredienti')})

    if coppie:
        for modo in ('spento', 'acceso'):
            distinti = sum(r[modo]['ingredienti_diversi'] for r in coppie)
            avanzi = sum(r[modo]['avanzi_confezioni_g'] for r in coppie)
            mancanti = sorted({f for r in coppie for f in r[modo]['alimenti_senza_confezione']})
            output.append(f'{modo}: {len(coppie)} coppie, {distinti} ingredienti distinti sommati tra profili, '
                          f'{avanzi:.3f} g di avanzi documentabili, {len(mancanti)} food_id fuori dalla stima.')
            output.append('  Senza formato documentato: ' + ', '.join(f'{cat.foods[f]["name_it"]} ({f})' for f in mancanti))
        n_peggiorati = sum(bool(r['peggioramenti']) for r in coppie)
        output.append(f'Confronto qualità: {n_peggiorati}/{len(coppie)} profili con almeno un peggioramento.')
        applicati = sum(bool((r['tentativo'] or {}).get('applicato')) for r in coppie)
        output.append(f'Riuso applicato in {applicati}/{len(coppie)} coppie con piano in entrambe le configurazioni.')
        for r in coppie:
            a, b = r['spento'], r['acceso']
            output.append(f'  {r["profilo"]} | {a["ingredienti_diversi"]} → {b["ingredienti_diversi"]} ingredienti'
                          f' | {a["avanzi_confezioni_g"]:.3f} → {b["avanzi_confezioni_g"]:.3f} g '
                          '| ' + (', '.join(r['peggioramenti']) or 'qualità conservata'))
        (cartella / 'confronto-riuso-profili.json').write_text(json.dumps(coppie, ensure_ascii=False, indent=2) + '\n')
    output.append('')
    misura_budget(cartella, output)

    lista = leggi(DATI / 'sostenibili.json')
    esclusi = {r['food_id']: r['nome'] for r in lista}
    piatti_vietati = {}
    for i in foto['dish_ingredients']['righe']:
        if i['food_id'] in esclusi:
            piatti_vietati.setdefault(i['dish_id'], set()).add(i['food_id'])
    nomi_piatti = {p['id']: p['name'] for p in foto['dishes']['righe']}
    output += ['', 'B · SOSTENIBILI, PREDEFINITO SPENTO',
               'Alimenti esclusi: ' + ', '.join(f'{f} {n}' for f, n in sorted(esclusi.items()))]
    output += [f'  {rid} {nomi_piatti[rid]} [{", ".join(sorted(ids))}]' for rid, ids in sorted(piatti_vietati.items())]
    sostenibili = corse(cartella / 'sostenibili-mini')
    output.append(f'Mini-banco: {descrivi(sostenibili)}.')
    violazioni = 0
    for k, corsa in sostenibili.items():
        p = piano(corsa)
        presenti = {i['food_id'] for d in piatti(p) for i in d['ingredienti']} & esclusi.keys()
        dichiarati = p.get('sostenibili', {})
        cibo = {a['food_id']: a['nome'] for a in dichiarati.get('alimenti_esclusi', [])}
        ricette = {d['dish_id']: set(d['food_id']) for d in dichiarati.get('piatti_esclusi', [])}
        corretta = not presenti and cibo == esclusi and ricette == piatti_vietati and (
            valido(corsa) or p.get('esito') == 'impossibile' and p['motivo'].get('frase') and not p['giorni'])
        violazioni += not corretta
        output.append(f'  {casella(k)} | {p.get("esito")} | {corsa["tempi"]["parete_ms"]:.3f} ms'
                      f' | {"PASSA" if corretta else "FALLISCE"} | alimenti vietati {sorted(presenti)}')
    output.append(f'Violazioni e riepiloghi errati: {violazioni} su {len(sostenibili)} corse.')

    output += ['', 'BANCO «TUTTI» OPZIONI SPENTE', descrivi(spento) + '.']
    sicure = {k: v for k, v in spento.items() if k not in NON_SICURE}
    extra = 0
    perdite = []
    for k, v in sorted(sicure.items()):
        if valido(v):
            continue
        ripetizioni = list(repliche(cartella, 'spento', k))
        n = sum(valido(r) for r in ripetizioni)
        promosso = len(ripetizioni) == 3 and n >= 2
        extra += promosso
        output.append(f'Q3 opzioni spente {casella(k)}: {n}/{len(ripetizioni)} piani validi, '
                      f'{"rumore" if promosso else "perdita o rilanci pendenti"}.')
        if not promosso:
            perdite.append(casella(k))
    if sicure:
        n = sum(valido(v) for v in sicure.values()) + extra
        media = mean(v['tempi']['parete_ms'] for v in sicure.values())
        output.append(f'Sicure: {n}/{len(sicure)} confermate dopo Q3, riferimento 106, perdite: {", ".join(perdite) or "nessuna"}.')
        output.append(f'Media sicure {media:.3f} ms; limite 30176,3 ms (27.433 × 1,10).')

    output += ['', 'EXTRA P20-102 · STESSO TEST, 5 REPLICHE ISOLATE PER COMMIT']
    for commit in ('0712b1f', '7a95319'):
        esiti = []
        for n in range(1, 6):
            file = cartella / 'p20-102' / f'{commit}-{n}.exit'
            if file.is_file():
                esito = file.read_text().strip()
                log = file.with_suffix('.txt').read_text()
                ultimo = next((r.strip('= ') for r in reversed(log.splitlines())
                               if ' passed in ' in r or ' failed in ' in r), 'vedi log')
                esiti.append((esito == '0', ultimo))
        output.append(f'{commit}: {sum(ok for ok, _ in esiti)}/{len(esiti)} passate, '
                      f'{sum(not ok for ok, _ in esiti)} fallite; richieste 5 repliche.')
        output.extend(f'  {n}: {testo}' for n, (_, testo) in enumerate(esiti, 1))
    return '\n'.join(output) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cartella', type=Path, default=CARTELLA)
    parser.add_argument('--rilancia', action='store_true')
    args = parser.parse_args()
    if args.rilancia:
        rilancia(args.cartella)
    else:
        print(rapporto(args.cartella), end='')
