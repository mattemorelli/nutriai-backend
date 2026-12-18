"""Fotografia offline del 10 dicembre, con verifica delle modifiche per ID."""
import copy
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from quadrio_gen.catalogo import carica

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'banco/catalogo/2026-12-06-allergeni.json'
DEST = ROOT / 'banco/catalogo/2026-12-10-dopo.json'
SHA = 'b3c5e82c6a631b3b61fe23ddfc412b10e3c19c0c761b1b269f1f33a16b008df5'
DATI = ROOT / 'generatore-py/dati'
RIMOSSI = {'c1000001-0000-0000-0000-000000000018', 'a1900001-0000-0000-0000-000000000007'}
TACCHINO = '0a141969-42b0-4997-9d3d-ed96e0f9252d'
VITELLO = '73c7002a-06e5-4b00-851c-896758095572'
INSALATA = 'c3000001-0000-0000-0000-000000000003'
SOSTITUZIONI = {TACCHINO: ('melanzana_it', '169291', 200), VITELLO: ('170379', 'spinaci_it', 150)}
NOMI = {
    TACCHINO: ('Tacchino e zucchine in padella', 'Pan-cooked turkey and zucchini'),
    INSALATA: ('Insalata con noci', 'Salad with walnuts'),
}
PASSI = {
    TACCHINO: (
        ['Taglia le zucchine a cubetti di 2 cm, così cuociono uniformemente.',
         'Taglia il tacchino a striscioline, così cuoce rapidamente.',
         'Rosola il tacchino nell’olio per 5 min, così prende colore.',
         'Trasferisci il tacchino su un piatto, così resta tenero.',
         'Cuoci le zucchine con aglio e pomodoro per 8 min, così il fondo si restringe.',
         'Rimetti il tacchino in padella fino a 74 °C al cuore, così completa la cottura.',
         'Aggiungi il basilico a fuoco spento, così conserva il profumo.'],
        ['Dice the zucchini into 2 cm cubes so they cook evenly.',
         'Cut the turkey into strips so it cooks quickly.',
         'Brown the turkey in the oil for 5 min to develop color.',
         'Transfer the turkey to a plate so it stays tender.',
         'Cook the zucchini with garlic and tomato for 8 min to reduce the juices.',
         'Return the turkey to the pan until it reaches 74 °C internally to finish cooking.',
         'Add the basil off the heat so it keeps its aroma.'],
    ),
}


def indice(tabella, chiavi):
    return {tuple(r[k] for k in chiavi): r for r in tabella['righe']}


def verifica(prima, dopo):
    a, b = prima['tabelle'], dopo['tabelle']
    ricostruita = copy.deepcopy(dopo)
    for nome, chiavi in {'dishes': ('id',), 'dish_ingredients': ('dish_id', 'food_id')}.items():
        vecchie, nuove = indice(a[nome], chiavi), indice(b[nome], chiavi)
        tolte, aggiunte = vecchie.keys() - nuove.keys(), nuove.keys() - vecchie.keys()
        if nome == 'dishes':
            assert tolte == {(i,) for i in RIMOSSI} and not aggiunte
            diff = {k[0]: {c for c in vecchie[k] | nuove[k] if vecchie[k].get(c) != nuove[k].get(c)}
                    for k in vecchie.keys() & nuove.keys() if vecchie[k] != nuove[k]}
            assert diff == {TACCHINO: {'name', 'name_en', 'steps', 'steps_en'},
                            INSALATA: {'name', 'name_en'}}
            print('Campi ricette cambiati:', diff)
        else:
            assert tolte == {k for k in vecchie if k[0] in RIMOSSI} | {
                (i, old) for i, (old, _, _) in SOSTITUZIONI.items()}
            assert aggiunte == {(i, new) for i, (_, new, _) in SOSTITUZIONI.items()}
            assert all(vecchie[k] == nuove[k] for k in vecchie.keys() & nuove.keys())
            for i, (old, new, g) in SOSTITUZIONI.items():
                assert vecchie[i, old]['grams'] == nuove[i, new]['grams'] == g
        target = ricostruita['tabelle'][nome]
        assert target['conteggio'] == target['chiavi_distinte'] == len(nuove) == len(target['righe'])
        for campo in ('conteggio', 'chiavi_distinte', 'righe'):
            target[campo] = a[nome][campo]
    assert ricostruita == prima, 'Differenze fuori dalle tabelle e dai campi approvati'


def main():
    raw = BASE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA
    prima = json.loads(raw)
    dopo = copy.deepcopy(prima)
    t = dopo['tabelle']
    for d in t['dishes']['righe']:
        if d['id'] in NOMI:
            d['name'], d['name_en'] = NOMI[d['id']]
        if d['id'] in PASSI:
            d['steps'], d['steps_en'] = PASSI[d['id']]
    t['dishes']['righe'] = [d for d in t['dishes']['righe'] if d['id'] not in RIMOSSI]
    ingredienti = []
    foods = {f['id'] for f in t['foods']['righe']}
    for r in t['dish_ingredients']['righe']:
        ident = r['dish_id']
        if ident in RIMOSSI:
            continue
        if ident in SOSTITUZIONI:
            old, new, grams = SOSTITUZIONI[ident]
            if r['food_id'] == old:
                assert new in foods and r['grams'] == grams
                r['food_id'] = new
        ingredienti.append(r)
    t['dish_ingredients']['righe'] = sorted(ingredienti, key=lambda r: (r['dish_id'], r['food_id']))
    for nome in ('dishes', 'dish_ingredients'):
        t[nome]['conteggio'] = t[nome]['chiavi_distinte'] = len(t[nome]['righe'])
    verifica(prima, dopo)
    finale = (json.dumps(dopo, ensure_ascii=False, indent=2) + '\n').encode()
    digest = hashlib.sha256(finale).hexdigest()
    classe = carica(BASE, SHA).documento_classificazione
    classe['fotografia_sha256'] = digest
    affiancata = DATI / f'classificazione-{digest}.json'
    if DEST.exists() or affiancata.exists():
        raise FileExistsError('Destinazione già presente')
    with affiancata.open('x') as out:
        json.dump(classe, out, ensure_ascii=False, indent=2)
        out.write('\n')
    with DEST.open('xb') as out:
        out.write(finale)
    print(DEST.name, digest)


if __name__ == '__main__':
    main()
