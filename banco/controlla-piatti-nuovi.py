#!/usr/bin/env python3
"""Controllo dei piatti nuovi (REGOLE-PIATTI.md, parti B e C). Esce con 1 se c'è anche un solo errore.

Le voci «da spiegare» (minuti o calorie lontani dalla fonte) passano solo se il registro ha una spiegazione scritta.
"""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

RADICE = Path(__file__).resolve().parents[1]


def leggi(p):
    return json.loads((RADICE / p).read_text())


FOTO = leggi(leggi('banco/catalogo-corrente.json')['file'])['tabelle']
BASE = leggi('banco/catalogo/2026-12-18-lancio-italia.json')['tabelle']
OVERLAY = leggi('banco/catalogo-overlay/2026-12-24-notte.json')['piatti']
REGISTRO = {r['nome']: r for r in leggi('banco/piatti-nuovi-registro.json')}
LETTE = leggi('banco/fonti-lette.json')
SENSO = leggi('banco/buon-senso.json')['alimenti']
QUANTITA = leggi('generatore-py/dati/regole-pasti.json')['quantita_pasto_g']['adattamento']
CIBI = {f['id']: f for f in FOTO['foods']['righe']}
CATEGORIE = defaultdict(set)
PER_CHI = leggi('generatore-py/dati/piatti-per-chi.json')['piatti']
for r in FOTO['categorie_alimenti']['righe']:
    CATEGORIE[r['food_id']].add(r['categoria'])
ALLERGENI = {c['codice'] for c in FOTO['categorie']['righe'] if c['tipo'] == 'allergene'} | {'lattosio'}
# Allergene atteso dal nome dell'alimento: serve a trovare un'etichetta mancante, non a sostituirla.
ATTESI = {'glutine': r'^(pasta secca|couscous|farro|pane$|pangrattato|farina 00|fiocchi di avena)', 'uova': r'^uovo',
          'latte': r'latte p|yogurt (greco|bianco)|ricotta|mozzarella|parmigiano|pecorino', 'frutta_guscio': r'^(noci|mandorle|nocciole)',
          'pesce': r'tonno|salmone|sgombro|sardin', 'molluschi': r'cozze', 'soia': r'di soia', 'sedano': r'^sedano'}
CRUDI = re.compile(r'^(pasta|riso bianco|couscous|farro|farina)', re.I)
VERDURE = re.compile(r'^(zucchin|carot|cipoll|pomodorin|passata|spinac|zucca|peperon|sedano|radicchio|finocchi|barbab|piselli)', re.I)
LEGUMI = re.compile(r'^(ceci|fagioli|lenticchie)', re.I)
FRUTTA = re.compile(r'^(mela|pera|banana|arancia|kiwi)$', re.I)
SECCA = re.compile(r'^(noci|mandorle|nocciole)$', re.I)
MINUTI_MAX = 30
# Parole con cui i passaggi chiamano un alimento, quando non basta l'inizio del suo nome.
ALTRI_NOMI = {'171413': 'olio|ungi', 'avena_it': 'avena|fiocchi', 'cannella_it': 'cannella', 'passata_pomodoro_it': 'passata|pomodoro',
              '171077': 'pollo', '171988': 'tonno', 'sardine_it': 'sard', '173686': 'salmone', 'uovo_grande_it': 'uov',
              'fagioli_borlotti_it': 'borlotti|fagioli', 'fagioli_cannellini_it': 'cannellini|fagioli', 'pane_comune_crea': 'pane|fett',
              'pangrattato_it': 'pangrattato|pane', 'succo_limone_it': 'limone', 'polenta_taragna_it': 'farina|polenta',
              'cioccolato_fondente_it': 'cioccolato', 'fiocchi_mais_sg_it': 'fiocchi', 'cacao_it': 'cacao', 'yogurt_soia_it': 'yogurt',
              'latte_soia_it': 'latte', 'latte_ps_it': 'latte', '170000': 'cipoll|trito', 'aceto_vino_it': 'aceto',
              'peperone_rosso_it': 'peperone|verdure', '169291': 'zucchin|verdure', '170393': 'carot|verdure|trito'}


DOLCI = {'uvetta_it', 'fichi_secchi_it', 'avena_it', 'cioccolato_fondente_it'}   # pochi grammi, ma fanno il piatto


def nome(f):
    return CIBI[f]['name_it']


def principali(ingredienti, cibi):
    """Gli ingredienti che fanno il piatto: senza condimenti, con nomi unificati fra alimenti equivalenti."""
    fuori = set()
    for f, g in ingredienti.items():
        n = re.sub(r'^(ceci|fagioli|lenticchie|parmigiano|funghi|tonno|salmone|yogurt)\b.*', r'\1', (cibi[f]['name_it'] or '').lower())
        n = {'arance': 'arancia', 'pasta integrale': 'pasta', 'pasta secca': 'pasta', 'pomodorini': 'pomodoro', 'passata di pomodoro': 'pomodoro',
             'lenticchie rosse cotte': 'lenticchie'}.get(n, n)
        if n.startswith('fagioli') or (n not in ('olio di oliva',) and (g >= 35 or SECCA.match(n) or f in DOLCI or n in ('cacao in polvere', 'miele', 'marmellata'))):
            fuori.add(n)
    return frozenset(fuori)


def controlla(p):
    errori, spiegare = [], []
    ing, r = p['ingredienti'], REGISTRO.get(p['name'])
    if not r or r['esito'] == 'tolto' or not r['motivo'] or not r['differenze']:
        return ['riga del registro mancante o incompleta'], []
    minime = 1 if p['meal_slot'] in ('colazione', 'spuntino') and len([i for i in p['steps'] if re.search(r'cuoc|cott', i.lower())]) == 0 else 2
    siti = {f['indirizzo'] for f in r['fonti']}
    if len(siti) < minime and not (p['meal_slot'] in ('colazione', 'spuntino') and len(siti) == 1):
        errori.append(f'{len(siti)} fonti, ne servono {minime}')
    for f in r['fonti']:
        letta = LETTE.get(f['indirizzo'])
        if not letta or letta['titolo'] != f['titolo'] or not (f.get('ingredienti_letti') or f.get('frasi_lette')):
            errori.append('fonte non letta: ' + f['indirizzo'])
    # 1. alimenti e porzioni di buon senso
    pasti = [p['meal_slot']] if p['meal_slot'] in ('colazione', 'spuntino') else ['pranzo', 'cena']
    for f, g in ing.items():
        if f not in CIBI:
            errori.append('alimento inesistente ' + f)
            continue
        s = SENSO.get(f)
        if not s or not set(pasti) <= set(s['pasti']):
            errori.append(f'{nome(f)} non ammesso a {pasti}')
        elif g > s['max_g']:
            errori.append(f"{nome(f)} {g} g oltre {s['max_g']}")
    # 4. somme del pasto già nella ricetta base
    for chiave, gruppo in (('cereali_crudi', CRUDI), ('verdura', VERDURE), ('legumi_pronti', LEGUMI), ('frutta_fresca', FRUTTA)):
        somma = sum(g for f, g in ing.items() if gruppo.match(nome(f)))
        if somma > QUANTITA[chiave]:
            errori.append(f'{chiave} {somma} g oltre {QUANTITA[chiave]}')
    if sum(g for f, g in ing.items() if SECCA.match(nome(f))) > 30:
        errori.append('frutta secca oltre 30 g')
    # 3. allergeni ricavati dagli ingredienti
    d = next(x for x in FOTO['dishes']['righe'] if x['name'] == p['name'])
    trovati = set().union(*(CATEGORIE[f] for f in ing)) & (ALLERGENI | {'glutine', 'frutta_guscio'})
    for campo, codice in (('contiene_glutine', 'glutine'), ('contiene_lattosio', 'lattosio'), ('contiene_frutta_secca', 'frutta_guscio')):
        if d[campo] != (codice in trovati):
            errori.append(f'{campo} sbagliato')
    for f in ing:
        for codice, regola in ATTESI.items():
            if re.search(regola, nome(f).lower()) and codice in ALLERGENI and codice not in CATEGORIE[f]:
                errori.append(f'{nome(f)}: manca l\'allergene {codice}')
    # 2. calorie e proteine confrontate con la fonte, 5. minuti confrontati con la fonte
    kcal = sum(g * CIBI[f]['kcal_100g'] / 100 for f, g in ing.items())
    prot = sum(g * CIBI[f]['protein_100g'] / 100 for f, g in ing.items())
    dichiarate = [LETTE[u]['kcal_dichiarate'] for u in siti if 150 <= LETTE.get(u, {}).get('kcal_dichiarate', 0) <= 1200]
    if dichiarate and min(abs(kcal - k) / k for k in dichiarate) > .3:
        spiegare.append(f'kcal {kcal:.0f}, fonte {dichiarate}')
    minuti = [LETTE[u]['minuti'] for u in siti if LETTE.get(u, {}).get('minuti')]
    if minuti and p['prep_min'] < .75 * min(minuti):
        spiegare.append(f"minuti {p['prep_min']}, fonti {sorted(minuti)}")
    if p['prep_min'] > MINUTI_MAX:
        errori.append(f"{p['prep_min']} minuti")
    attivi = sum(int(m.group(2) or m.group(1)) for s in p['steps'] if not s.startswith('Mentre') for m in re.finditer(r'(\d+)(?:-(\d+))? min', s))
    if attivi > p['prep_min'] + 1:
        errori.append(f"i passaggi durano {attivi} min, il piatto ne dichiara {p['prep_min']}")
    if spiegare and r.get('spiegazione'):
        spiegare = []
    # 6. un piatto freddo di pasta o riso non si mangia tutto l'anno; ogni piatto dice per chi è
    if p['meal_slot'] == 'primo' and p['stagione_piatto'] == 'sempre' and (p['freddo'] or re.search(r'fredd|^insalata di (riso|pasta)', p['name'], re.I)):
        errori.append('primo freddo segnato «sempre»')
    if d['id'] not in PER_CHI:
        errori.append('manca in piatti-per-chi.json')
    # 7. ogni ingrediente nei passaggi, passaggi nelle due lingue
    testo = ' '.join(p['steps']).lower()
    for f in ing:
        chiave = ALTRI_NOMI.get(f) or re.escape(nome(f).lower().split()[0][:-1])
        if not re.search(chiave, testo):
            errori.append(f'{nome(f)} non compare nei passaggi')
    if len(p['steps']) != len(p['steps_en']) or not 5 <= len(p['steps']) <= 8:
        errori.append('passaggi diversi nelle due lingue')
    return errori + ['da spiegare: ' + s for s in spiegare], [round(kcal), round(prot)]


def doppioni():
    di_piatto = defaultdict(dict)
    for r in BASE['dish_ingredients']['righe']:
        di_piatto[r['dish_id']][r['food_id']] = r['grams']
    base_cibi = {f['id']: f for f in BASE['foods']['righe']}
    chiavi = defaultdict(list)
    for d in BASE['dishes']['righe']:
        if d['meal_slot'] in ('primo', 'secondo', 'colazione', 'spuntino', 'contorno'):
            chiavi[(d['meal_slot'], principali(di_piatto[d['id']], base_cibi))].append(d['name'])
    fuori = []
    for p in OVERLAY:
        k = (p['meal_slot'], principali(p['ingredienti'], CIBI))
        if chiavi[k] and not REGISTRO[p['name']].get('non_doppione'):
            fuori.append(f"{p['name']} ~ {', '.join(chiavi[k])} {sorted(k[1])}")
        chiavi[k].append(p['name'])
    return fuori


def main():
    errori = 0
    for p in OVERLAY:
        trovati, valori = controlla(p)
        if trovati:
            errori += len(trovati)
            print(f"{p['name']} {valori}: {'; '.join(trovati)}")
    for d in doppioni():
        errori += 1
        print('Doppione:', d)
    print(f'{len(OVERLAY)} piatti, {errori} errori')
    return errori > 0


if __name__ == '__main__':
    sys.exit(main())
