"""Confronta tutti i 520 ID con le fonti moderne autorizzate."""
import csv
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from lessico import CANON, estrai_ingredienti, normalizza

ROOT = Path(__file__).resolve().parents[2]
DATI = ROOT / 'ricette-fonti/dati'
GREZZI = ROOT / 'ricette-fonti/grezzi/moderni'
PRIMA = ROOT / 'banco/catalogo/2026-12-06-allergeni.json'
DOPO = ROOT / 'banco/catalogo/2026-12-10-dopo.json'
FONDO = {'cipolla', 'carota', 'sedano', 'porro'}
GENERICI = {'mediterraneo_generico', 'centro_nord_generico', 'latino_generico', 'asia_generico'}

REGIONALI = [
    (r'olio (?:extra ?vergine )?(?:d|di) oliva', 'olio', 'escluso'),
    (r'burro salato|noce di burro', 'burro', 'escluso'),
    (r'vino|barolo|barbaresco|nebbiolo|raboso', 'vino', 'escluso'),
    (r'vanillina', 'spezia', 'escluso'),
    (r'grano duro cotto', 'cereali_chicco', 'principale'),
    (r'fegato del coniglio|fegatini di pollo', 'fegato', 'principale'),
    (r'fagioli cannellini', 'fagioli', 'principale'),
    (r'nduja|salsiccia di maiale', 'salumi', 'principale'),
    (r'crescenza', 'crescenza', 'principale'),
    (r'ferricelli|fileja', 'pasta', 'principale'),
    (r'rana pescatrice|coda di rospo|pesce sanpietro|palombo|triglia|gallinella', 'pesce_bianco', 'principale'),
    (r'cicale di mare', 'crostacei', 'principale'),
    (r'acciugh[ae]', 'acciughe', 'principale'),
    (r'speck', 'speck', 'principale'),
    (r'pancetta|lucanich[ae]', 'salumi', 'principale'),
    (r'sbrinz', 'formaggio_stagionato', 'principale'),
    (r'asiago fresco', 'asiago', 'principale'),
    (r'caprino trentino', 'formaggio_caprino', 'principale'),
    (r'polpa di pomodoro', 'pomodoro', 'principale'),
    (r'album[ei]|chiar[ae] d uov[ao]', 'albume', 'principale'),
    (r'tuorl[io]', 'tuorlo_d_uovo', 'principale'),
    (r'pomodori pelati', 'pomodori_pelati', 'principale'),
    (r'olive nere in salamoia|olive piccanti', 'olive', 'principale'),
    (r'tosela', 'formaggio_fresco', 'principale'),
    (r'capperi', 'capperi', 'principale'),
    (r'chicchi di melagrana', 'melograno', 'principale'),
    (r'granchi|crostacei', 'crostacei', 'principale'),
    (r'tahin[ai]', 'tahini', 'principale'),
    (r'pesci bianchi|scorfani|tracine', 'pesce_bianco', 'principale'),
    (r'mazzetto di rucola', 'insalata', 'principale'),
    (r'pugnetto d orzo', 'cereali_chicco', 'principale'),
]

TIPI = [
    ('polpette', r'polpett\w*'),
    ('hamburger', r'hamburger|burger'),
    ('frittata', r'frittat\w*|omelette'),
    ('torta salata', r'tort[ae] salat[ae]|quiche'),
    ('zuppa', r'zupp\w*|minestr\w*|vellutat\w*|crema di|passat[oa] di'),
    ('sushi', r'sushi|maki|nigiri'),
    ('arancini', r'arancin\w*|suppli'),
    ('risotto', r'risott\w*'),
    ('riso', r'ris[oi]|basmati|riso venere'),
    ('pasta', r'pasta|spaghett\w*|linguine|penne|fusilli|lasagn\w*|tagliatell\w*|gnocchi|bucatini|orecchiette|rigatoni|paccheri'),
    ('insalata', r'insalat\w*|valerian\w*|songino|misticanza'),
    ('pane', r'pane|panin\w*|tost\w*|bruschett\w*|crostin\w*'),
    ('dolce da forno', r'tort\w*|crostat\w*|biscott\w*|muffin|pancake'),
    ('dolce al cucchiaio', r'budin\w*|coppett\w*|tiramis[uù]|savoiard\w*|panna cotta'),
    ('stufato', r'spezzatin\w*|stufat\w*|brasat\w*|umido'),
    ('arrosto', r'arrost\w*|al forno|gratin\w*'),
    ('padella', r'padella|saltat\w*|scaloppin\w*|trifolat\w*'),
    ('griglia', r'grigli\w*|piastra|ai ferri'),
    ('bollito', r'less\w*|bollit\w*|vapore'),
]


def leggi_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def normalizza_nome(testo):
    return ' '.join(re.findall(r'[a-z0-9]+', normalizza(testo)))


def nome_ingrediente(testo):
    return normalizza_nome(re.sub(r'\([^)]*\)', ' ', testo))


def lessico(foods, famiglie):
    alias = defaultdict(set)
    for f in foods:
        for nome in (f.get('name_it'), f['name']):
            if nome:
                alias[nome_ingrediente(nome)].add(famiglie.get(f['id'], (f['id'], 'principale')))
    for r in leggi_csv(DATI / 'collegamento-ingredienti.csv'):
        if not r['food_id']:
            continue
        classificazione = famiglie.get(r['food_id'], (r['food_id'], 'principale'))
        for nome in [r['ingrediente'], *r['nomi_inglesi_granita'].split('|')]:
            if nome:
                alias[nome_ingrediente(nome)].add(classificazione)
    univoci = {k: next(iter(v)) for k, v in alias.items() if k and len(v) == 1}
    for nome, fid in {'cardamom': 'cardamomo_it', 'cumin': '170923',
                      'sesame': 'semi_sesamo_it', 'turmeric': 'curcuma_it',
                      'couscous': 'couscous_integrale_it', 'broccoli': '170379'}.items():
        univoci[nome] = famiglie[fid]
    univoci.update({'wine': ('vino', 'escluso'), 'saffron': ('spezia', 'escluso')})
    return univoci


def associa(testo, alias, famiglie):
    semplice = nome_ingrediente(testo)
    if semplice in alias:
        return alias[semplice]
    pulito = re.sub(r'^\d+(?:\s+\d+)?\s*(?:kg|g|ml|l|cucchiai[oi]|tazz[ae])?\s*(?:di\s+)?', '', semplice)
    if pulito in alias:
        return alias[pulito]
    risultati = {(famiglia, ruolo) for regex, famiglia, ruolo in REGIONALI
                 if re.search(r'\b(?:' + regex + r')\b', pulito)}
    if not risultati:
        risultati = {famiglie[fid] for c in estrai_ingredienti(pulito)
                     if (fid := CANON[c][0]) in famiglie}
    if len(risultati) == 1:
        return risultati.pop()
    return None


def tipo(nome, fam):
    nome = normalizza_nome(nome)
    for categoria, regex in TIPI:
        if re.search(r'\b(?:' + regex + r')\b', nome):
            if categoria in {'arrosto', 'padella', 'griglia', 'bollito', 'frittata', 'stufato'} and fam:
                return categoria + ': ' + fam[0]
            return categoria
    if 'pasta' in fam:
        return 'pasta'
    if 'riso' in fam:
        return 'riso'
    return ''


def spezza(ingredienti):
    for testo in ingredienti:
        if '(peso relativo,' in testo:
            yield testo
        else:
            for pezzo in re.split(r';|,(?!\d)(?![^()]*\))|\n', testo):
                singolo = pezzo.strip()
                if singolo and normalizza_nome(singolo) not in {
                    'a fette', 'in aggiunta', 'meglio se del giorno prima',
                    'per la panatura', 'salate e pepate in una ciotola', 'spago da cucina', 'una cassetta',
                }:
                    yield singolo


def peso_indicativo(testo):
    classe_peso = re.search(r'peso relativo, classe (\d+)', testo)
    if classe_peso:
        return int(classe_peso[1])
    grammi = re.search(r'\b(\d+(?:[.,]\d+)?)(?:/(\d+))?\s*(kg|hg|gr|grammi|g)\b', testo)
    if grammi:
        numero, denominatore, unita = grammi.groups()
        return (float(numero.replace(',', '.')) / int(denominatore or 1)
                * {'kg': 1000, 'hg': 100}.get(unita, 1))
    return 1


def classifica_fonti(alias, famiglie):
    ricette = {}
    audit = Counter()
    fonti = Counter()
    with (DATI / 'ricette-moderne.jsonl').open(encoding='utf-8') as file:
        for r in map(json.loads, file):
            fonti[r['fonte']] += 1
            pesi = Counter()
            for testo in spezza(r['ingredienti']):
                codice = associa(testo, alias, famiglie)
                if normalizza_nome(r['nome']) == 'salmone croccante' and nome_ingrediente(testo) == 'pepper':
                    codice = ('pepe', 'escluso')
                audit[(testo, codice)] += 1
                if codice and codice[1] == 'principale' and codice[0] not in FONDO:
                    pesi[codice[0]] += peso_indicativo(testo)
            fam = [f for f, _ in pesi.most_common(3)]
            # Un titolo normalizzato con le stesse famiglie identifica una ricetta.
            chiave = (normalizza_nome(r['nome']), frozenset(pesi))
            d = ricette.setdefault(chiave, {'nome': r['nome'], 'famiglie': set(fam),
                                            'tipo': tipo(r['nome'], fam), 'fonti': {}})
            fonti_ricetta = d['fonti']
            precedente = fonti_ricetta.get(r['fonte'])
            if precedente is None or (r['voti'] or 0) > (precedente['voti'] or 0):
                fonti_ricetta[r['fonte']] = {'voti': r['voti'], 'url': r['url']}
    return list(ricette.values()), audit, fonti


def catalogo():
    b = json.loads(PRIMA.read_bytes())['tabelle']
    d = json.loads(DOPO.read_bytes())['tabelle']
    famiglie = {r['food_id']: (r['famiglia'], r['ruolo'])
                for r in leggi_csv(DATI / 'famiglie-ingredienti.csv')}
    solo_it = {r['id'] for r in b['dishes']['righe'] if 'it' in r['mercati'] and (
        r['paese'] == 'italia' or (r['paese'] in GENERICI and r['profilo'] == 'neutro'))}
    csv_origine = {r['id']: r for r in leggi_csv(DATI / 'punteggio-piatti.csv')}
    ids = solo_it | csv_origine.keys()
    prima = {r['id']: r for r in b['dishes']['righe']}
    dopo = {r['id']: r for r in d['dishes']['righe']}
    assert (len(solo_it), len(csv_origine), len(ids)) == (515, 506, 520)
    g = defaultdict(list)
    for i in d['dish_ingredients']['righe']:
        g[i['dish_id']].append(i)
    for i in b['dish_ingredients']['righe']:
        if i['dish_id'] not in dopo:
            g[i['dish_id']].append(i)
    foods = {r['id']: r for r in b['foods']['righe']}
    alias = lessico(foods.values(), famiglie)
    for ident in sorted(ids):
        r = dopo.get(ident, prima[ident])
        if ident not in solo_it:
            r = {**r, 'name': csv_origine[ident]['nome']}
        yield r, g[ident], foods, famiglie, alias, (
            'dolce — oggi non usato dal generatore' if r['meal_slot'] == 'dolce' else
            'tolto il 10 dicembre' if ident not in dopo else
            'solo CSV al filtro Italia' if ident not in solo_it else
            'dati nutrizionali non verificabili' if any(
                foods[i['food_id']].get('escluso_dati_non_verificabili') for i in g[ident]) else 'nel catalogo Italia')


def principali(ing, famiglie):
    peso = sum(i['grams'] for i in ing)
    fam = Counter()
    for i in ing:
        fid = i['food_id']
        famiglia, ruolo = famiglie.get(fid, (fid, 'principale'))
        if ruolo == 'principale' and famiglia not in FONDO and i['grams'] >= min(15, peso / 10):
            fam[famiglia] += i['grams']
    return [f for f, _ in fam.most_common(3)]


def componibile(nome, slot, ing, foods):
    if slot not in {'colazione', 'spuntino'}:
        return False
    if len(ing) == 1:
        return bool(foods[ing[0]['food_id']].get('componente_colazione'))
    titolo = normalizza_nome(nome)
    pronto = r'latte|yogurt|pane|fette biscottate|biscotti|cereali con latte|gallette di riso|macedonia|cornflakes'
    porzione_frutta = all(
        foods[i['food_id']].get('componente_colazione') or
        re.match(r'^(?:mandorl|noc[ie]|pistacch|uvetta)', normalizza_nome(foods[i['food_id']].get('name_it') or ''))
        for i in ing
    )
    return bool((porzione_frutta or re.match(r'^(?:\d+ )?(?:' + pronto + r')\b', titolo))
                and not re.search(r'\b(?:forno|cotto|torta|fritt|pancake)\w*\b', titolo))


def confronta(r, ing, foods, famiglie, fonti, stato):
    nome = r['name']
    ordinate = principali(ing, famiglie)
    categoria = tipo(nome, ordinate)
    fam = set(ordinate)
    soglia = min(2, len(fam))
    matches = [
        f for f in fonti if soglia and len(fam & f['famiglie']) >= soglia
        and ((categoria and categoria == f['tipo']) or normalizza_nome(nome) == normalizza_nome(f['nome']))
        and not (fam == {categoria} and len(f['famiglie']) > 1
                 and not re.search(r'\b(?:con|al|alla|alle|ai)\b', normalizza_nome(nome)))
    ]
    per_titolo = {}
    for match in matches:
        chiave = normalizza_nome(match['nome'])
        if chiave not in per_titolo:
            per_titolo[chiave] = {**match, 'fonti': dict(match['fonti'])}
            continue
        d = per_titolo[chiave]
        if len(fam & match['famiglie']) > len(fam & d['famiglie']):
            d['famiglie'] = match['famiglie']
        for k, dato in match['fonti'].items():
            if k not in d['fonti'] or (dato['voti'] or 0) > (d['fonti'][k]['voti'] or 0):
                d['fonti'][k] = dato
    matches = list(per_titolo.values())
    n_votate = sum(any((x['voti'] or 0) > 0 for x in f['fonti'].values()) for f in matches)
    if componibile(nome, r['meal_slot'], ing, foods):
        classe = 'COMUNE'
        criterio = 'componibile'
    elif n_votate:
        classe = 'COMUNE' if n_votate >= 3 else 'POCO COMUNE'
        criterio = 'ricette votate'
    elif matches:
        classe, criterio = 'NON VALUTABILE', 'corrispondenze senza conteggio voti'
    else:
        classe, criterio = 'NON TROVATO', 'nessuna corrispondenza nel campione'
    nfonti = {s for f in matches for s in f['fonti']}
    voti = sum(x['voti'] or 0 for f in matches for x in f['fonti'].values()) if n_votate else ''
    piu_vicina = max(matches, key=lambda f: (
        len(fam & f['famiglie']),
        sum(3 - i for i, famiglia in enumerate(ordinate) if famiglia in f['famiglie']),
        sum(x['voti'] or 0 for x in f['fonti'].values()),
        -len(f['famiglie'] - fam)), default=None)
    fonte_vicina = max(piu_vicina['fonti'].values(), key=lambda x: x['voti'] or 0) if piu_vicina else {}
    nomi = [foods[i['food_id']].get('name_it') or foods[i['food_id']]['name']
            for i in sorted(ing, key=lambda i: -i['grams'])
            if famiglie.get(i['food_id'], (i['food_id'], 'principale'))[0] in fam]
    return dict(id=r['id'], nome=nome, paese=r['paese'], pasto=r['meal_slot'],
                stato_generatore=stato, tipo=categoria, ingredienti_principali='; '.join(nomi),
                famiglie='; '.join(sorted(fam)), classe=classe, criterio=criterio,
                ricette_corrispondenti=len(matches), ricette_votate=n_votate,
                numero_fonti=len(nfonti), fonti='; '.join(sorted(nfonti)), voti_totali=voti,
                ricetta_piu_vicina=piu_vicina['nome'] if piu_vicina else '',
                voti_ricetta_vicina=fonte_vicina.get('voti'), url_ricetta_vicina=fonte_vicina.get('url', ''))


def scrivi_csv(path, righe):
    with path.open('w', encoding='utf-8', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(righe[0]))
        out.writeheader()
        out.writerows(righe)


def main():
    piatti = list(catalogo())
    ricette, audit, fonti = classifica_fonti(piatti[0][4], piatti[0][3])
    righe = [confronta(r, ing, foods, famiglie, ricette, stato)
             for r, ing, foods, famiglie, _, stato in piatti]
    scrivi_csv(DATI / 'popolarita-piatti.csv', righe)
    GREZZI.mkdir(parents=True, exist_ok=True)
    campionatore = random.Random(101)
    abbinati = sorted((testo, fam, ruolo, n) for (testo, codice), n in audit.items()
                      if codice for fam, ruolo in [codice])
    campionati = campionatore.sample(abbinati, min(100, len(abbinati)))
    scrivi_csv(GREZZI / 'campione-abbinamenti.csv', [
        dict(ingrediente=t, famiglia=f, ruolo=r, occorrenze=n) for t, f, r, n in campionati])
    non_risolti = [(testo, n) for (testo, codice), n in audit.items() if not codice]
    if non_risolti:
        scrivi_csv(GREZZI / 'ingredienti-non-riconosciuti.csv', [
            dict(ingrediente=t, occorrenze=n) for t, n in sorted(non_risolti)])
    print(json.dumps(dict(fonti=dict(fonti),
                          ricette_distinte=len({normalizza_nome(r['nome']) for r in ricette}),
                          con_ingredienti_riconosciuti=len({normalizza_nome(r['nome']) for r in ricette if r['famiglie']}),
                          con_voti=len({normalizza_nome(r['nome']) for r in ricette if any(
                              (f['voti'] or 0) > 0 for f in r['fonti'].values())}),
                          classi=dict(Counter(r['classe'] for r in righe)),
                          dolci=sum(r['pasto'] == 'dolce' for r in righe),
                          ingredienti_non_riconosciuti=len(non_risolti)), ensure_ascii=False))


if __name__ == '__main__':
    main()
