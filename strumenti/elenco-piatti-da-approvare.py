#!/usr/bin/env python3
"""Riscrive dati/notte/PIATTI-DA-APPROVARE.md dal registro dei piatti nuovi (REGOLE-PIATTI.md, parte G)."""
import json
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
FOTOGRAFIA = RADICE / 'banco/catalogo/2026-12-24-piatti-nuovi.json'
NUOVI = RADICE / 'banco/catalogo-overlay/2026-12-24-notte.json'
REGISTRO = RADICE / 'banco/piatti-nuovi-registro.json'
NOTA = RADICE / 'dati/notte/PIATTI-DA-APPROVARE.md'
PER_CHI = RADICE / 'generatore-py/dati/piatti-per-chi.json'
EVITA = {'latte': 'latte o lattosio'}
TITOLI = {'colazione': 'Colazioni', 'spuntino': 'Spuntini', 'primo': 'Primi', 'secondo': 'Secondi', 'contorno': 'Contorni'}


def main():
    tabelle = {k: v['righe'] for k, v in json.loads(FOTOGRAFIA.read_text())['tabelle'].items()}
    cibi = {f['id']: f for f in tabelle['foods']}
    allergeni = {c['codice']: c['nome_it'].lower() for c in tabelle['categorie'] if c['tipo'] == 'allergene'}
    di_cibo = {}
    for r in tabelle['categorie_alimenti']:
        if r['categoria'] in allergeni:
            di_cibo.setdefault(r['food_id'], []).append(r['categoria'])
    overlay = json.loads(NUOVI.read_text())
    piatti = overlay['piatti']
    registro = {r['nome']: r for r in json.loads(REGISTRO.read_text())}
    tolti = [r for r in registro.values() if r['esito'] == 'tolto']
    righe = ['# Piatti nuovi da approvare', '',
             f'{len(piatti)} piatti, solo nella copia locale del catalogo. Su Supabase non è stato scritto niente.',
             'Per ognuno ho aperto e letto le ricette dei link. I passaggi sono riscritti da noi.',
             'Le dosi sono quelle della ricetta base per una persona: il generatore le adatta entro i limiti.', '']
    righe += [f"## Alimenti nuovi ({len(overlay.get('alimenti_nuovi', {}))})", '']
    righe += [f"- [ ] **{cibi[i]['name_it']}** — {cibi[i]['kcal_100g']:g} kcal ogni 100 g, valori ufficiali USDA. [Scheda]({a['fonte']})"
              for i, a in overlay.get('alimenti_nuovi', {}).items()] + ['']
    per = {r['nome']: r['per'] for r in json.loads(PER_CHI.read_text())['piatti'].values()}

    def solo(p):
        v = per[p['name']]
        return '' if v == 'tutti' else 'Solo per chi evita ' + ' e '.join(EVITA.get(x, x) for x in v) + '. '

    for titolo_gruppo, gruppo in (('Per tutti', [p for p in piatti if per[p['name']] == 'tutti']),
                                  ('Solo per chi evita qualcosa', [p for p in piatti if per[p['name']] != 'tutti'])):
        righe += [f'## {titolo_gruppo} ({len(gruppo)})', '']
        for pasto, titolo in TITOLI.items():
            if not any(p['meal_slot'] == pasto for p in gruppo):
                continue
            righe += [f'### {titolo}', '']
            for p in (p for p in gruppo if p['meal_slot'] == pasto):
                r = registro[p['name']]
                kcal = sum(g * cibi[i]['kcal_100g'] / 100 for i, g in p['ingredienti'].items())
                nomi = ', '.join(f"{cibi[i]['name_it']} {g:g} g" for i, g in p['ingredienti'].items())
                presenti = sorted({allergeni[c] for i in p['ingredienti'] for c in di_cibo.get(i, [])})
                link = ', '.join(f"[{f['titolo'][:50].replace('[', '').replace(']', '')}]({f['indirizzo']})" for f in r['fonti'])
                serve = f" Usato in {sum(r['casi'].values())} piani di prova ({', '.join(list(r['casi'])[:4])})." if r['casi'] else ''
                righe.append(f"- [ ] **{p['name']}** — {kcal:.0f} kcal, {p['prep_min']} min. {nomi}. {solo(p)}"
                             f"Allergeni: {', '.join(presenti) or 'nessuno'}. Differenze: {r['differenze']}{serve} Lette: {link}")
            righe.append('')
    assert sum(r.startswith('- [ ]') for r in righe) == len(piatti) + len(overlay.get('alimenti_nuovi', {})), 'Pasto senza titolo'
    righe += [f'## Tolti ({len(tolti)})', '']
    righe += [f"- {r['nome']}: {r['motivo'][0].lower()}{r['motivo'][1:]}" + (f" Al suo posto: {r['al_suo_posto']}." if r.get('al_suo_posto') else '') for r in tolti]
    NOTA.write_text('\n'.join(righe) + '\n')


if __name__ == '__main__':
    main()
