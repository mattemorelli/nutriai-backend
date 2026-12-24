#!/usr/bin/env python3
"""Applica banco/catalogo-overlay/<nome>.json alla fotografia del lancio e crea una nuova fotografia locale.

Uso: strumenti/costruisci-catalogo-notte.py <overlay.json> <nuova-fotografia.json>
Scrive anche la classificazione legata al nuovo SHA-256. Non tocca Supabase.
"""
import hashlib
import json
from pathlib import Path
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'banco/catalogo/2026-12-18-lancio-italia.json'
DATI = ROOT / 'generatore-py/dati'


def serializza(dati):
    return (json.dumps(dati, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()


SPAZIO_ID = uuid.UUID('5f0c1d5e-2412-4c0b-9a51-20261224a000')
# Presenti in ogni cucina: nel catalogo non si elencano (stessa lista di attrezziUtente in banco/criteri-ab.js).
ATTREZZI_DI_BASE = {'piano cottura', 'piano_cottura', 'padella', 'pentola'}
CAMPI_PIATTO = {'name', 'name_en', 'meal_slot', 'prep_min', 'tecnica', 'health_score', 'ruolo_primario', 'ruoli_coperti',
                'trasportabile', 'freddo', 'attrezzi', 'stagione_piatto', 'steps', 'steps_en', 'ingredienti', 'fonte'}


def piatto(p, alimenti, categorie, colonne, esistenti):
    """Riga di `dishes` e righe di `dish_ingredients`: allergeni letti dalle categorie degli alimenti, mai a mano."""
    if set(p) != CAMPI_PIATTO:
        raise ValueError(f"{p.get('name')}: campi {sorted(set(p) ^ CAMPI_PIATTO)}")
    if p['name'].casefold() in esistenti:
        raise ValueError('Piatto doppio: ' + p['name'])
    if not p['fonte'].startswith('https://') or len(p['steps']) != len(p['steps_en']) or not p['steps']:
        raise ValueError('Fonte o passaggi mancanti: ' + p['name'])
    if ATTREZZI_DI_BASE & set(p['attrezzi']):
        raise ValueError('Attrezzi di base da non elencare: ' + p['name'])
    ignoti = set(p['ingredienti']) - set(alimenti)
    if ignoti:
        raise ValueError(f"{p['name']}: alimenti inesistenti {sorted(ignoti)}")
    presenti = {c for fid in p['ingredienti'] for c in categorie.get(fid, ())}
    amido = 'base_amidacea' in p['ruoli_coperti']
    riga = dict.fromkeys(colonne)
    riga.update({k: v for k, v in p.items() if k not in ('ingredienti', 'fonte')})
    riga.update(
        id=str(uuid.uuid5(SPAZIO_ID, p['name'])), paese='italia', cucina='europea', mercati=['it'], profilo='neutro',
        famiglia='neutra', occasione='quotidiano', ha_amido=amido, ha_proteina='proteina_principale' in p['ruoli_coperti'],
        base_amidacea=False, salsa_industriale=False, contiene_glutine='glutine' in presenti,
        contiene_lattosio='lattosio' in presenti, contiene_frutta_secca='frutta_guscio' in presenti,
        attrezzi_stimato=False, freddo_stimato=False, attrezzi_da_controllare=False)
    return riga, [{'dish_id': riga['id'], 'food_id': fid, 'grams': g} for fid, g in p['ingredienti'].items()]


def alimento(fid, a, colonne, codici):
    """Riga di `foods` da una scheda ufficiale: l'id è il codice USDA e ogni numero viene da lì."""
    if not fid.isdigit() or a['fonte'] != f'https://fdc.nal.usda.gov/food-details/{fid}/nutrients':
        raise ValueError(f'{fid}: serve il codice e l\'indirizzo della scheda USDA')
    ignoti = set(a['campi']) - set(colonne) | set(a['categorie']) - codici
    if ignoti:
        raise ValueError(f'{fid}: campi o categorie sconosciuti {sorted(ignoti)}')
    riga = dict.fromkeys(colonne)
    riga.update({c: False for c in colonne if c.endswith('_stimato') or c == 'componente_colazione'})
    riga.update(a['campi'], id=fid, source='USDA', aliases=[], sinonimi=a['campi'].get('sinonimi', []),
                micronutrienti_fonti={c: {'fonte': 'USDA FDC ' + fid, 'codice_origine': fid, 'url': a['fonte'], 'stimato': False}
                                      for c in a['campi'] if c.endswith(('_mg_100g', '_ug_100g', '_dfe_100g'))})
    return riga


def applica(foto, classificazione, overlay):
    tab = foto['tabelle']
    alimenti = {r['id']: r for r in tab['foods']['righe']}
    codici = {c['codice'] for c in tab['categorie']['righe']}
    for fid, a in overlay.get('alimenti_nuovi', {}).items():
        if fid in alimenti:
            raise ValueError('Alimento già presente: ' + fid)
        alimenti[fid] = alimento(fid, a, tab['foods']['colonne'], codici)
        tab['foods']['righe'].append(alimenti[fid])
        tab['categorie_alimenti']['righe'] += [{'categoria': c, 'food_id': fid} for c in a['categorie']]
        classificazione['alimenti'][fid] = {'gruppo': a['gruppo'], 'gruppo_regex': None}
    for fid, campi in overlay.get('foods', {}).items():
        if fid not in alimenti:
            raise ValueError('Alimento inesistente: ' + fid)
        sconosciuti = set(campi) - set(tab['foods']['colonne'])
        if sconosciuti:
            raise ValueError(f'Campi sconosciuti per {fid}: {sorted(sconosciuti)}')
        alimenti[fid].update(campi)
    categorie = {}
    for r in tab['categorie_alimenti']['righe']:
        categorie.setdefault(r['food_id'], []).append(r['categoria'])
    esistenti = {d['name'].casefold() for d in tab['dishes']['righe']}
    for p in overlay.get('piatti', ()):
        riga, ingredienti = piatto(p, alimenti, categorie, tab['dishes']['colonne'], esistenti)
        esistenti.add(p['name'].casefold())
        tab['dishes']['righe'].append(riga)
        tab['dish_ingredients']['righe'] += ingredienti
    for nome in ('foods', 'categorie_alimenti', 'dishes', 'dish_ingredients'):
        if 'conteggio' in tab[nome]:
            tab[nome]['conteggio'] = len(tab[nome]['righe'])
    foto['origine_offline']['notte'] = {
        'base': str(BASE.relative_to(ROOT)), 'data': overlay['data'],
        'decisione': overlay['decisione'], 'database_modificato': False}
    return foto, classificazione


def main(overlay, uscita):
    raw = BASE.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    classificazione = json.loads((DATI / f'classificazione-{sha}.json').read_text())
    foto, classificazione = applica(json.loads(raw), classificazione, json.loads(Path(overlay).read_text()))
    nuovo = serializza(foto)
    Path(uscita).write_bytes(nuovo)
    digest = hashlib.sha256(nuovo).hexdigest()
    classificazione['fotografia_sha256'] = digest
    (DATI / f'classificazione-{digest}.json').write_bytes(serializza(classificazione))
    print(digest)


if __name__ == '__main__':
    main(*sys.argv[1:])
