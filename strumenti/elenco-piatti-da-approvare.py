#!/usr/bin/env python3
"""Riscrive dati/notte/PIATTI-DA-APPROVARE.md leggendo la fotografia e l'elenco dei piatti nuovi."""
import json
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
FOTOGRAFIA = RADICE / 'banco/catalogo/2026-12-24-piatti-nuovi.json'
NUOVI = RADICE / 'banco/catalogo-overlay/2026-12-24-notte.json'
NOTA = RADICE / 'dati/notte/PIATTI-DA-APPROVARE.md'
TITOLI = {'colazione': 'Colazioni', 'spuntino': 'Spuntini', 'primo': 'Primi', 'contorno': 'Contorni'}
DA_SAPERE = """## Da sapere
- Le quantità sono state bilanciate da noi: porzioni normali, ma abbastanza energia per chi mangia molto.
- «Riso e lenticchie»: la passata è una nostra aggiunta.
- Le colazioni e gli spuntini con fiocchi di mais vengono dalla coppa di yogurt e cereali: banana e frutta secca sono la nostra variante.
- «Yogurt di soia con fiocchi di mais» e i pancake di riso usano la ricetta della fonte con ingredienti adatti a chi evita lattosio o glutine.
- «Pancake di riso con banana, uvetta e fichi secchi» e «Frittelle di mele»: senza uova, la pastella la legano banana o semi di lino macinati. La farina di riso è un nostro adattamento.
- «Pinza veneta»: è un dolce da forno; qui è una versione veloce in padella, senza scorza di limone.
- «Crespelle di riso con ricotta e uvetta»: l'uvetta sostituisce la marmellata della fonte.
- «Pane con fichi secchi e noci»: la fonte è un pane impastato con fichi e noci; qui sono messi sopra al pane.
- «Pane senza glutine con ricotta e miele» viene proposto solo a chi esclude il glutine.
- «Pane, olio e pomodoro» è stato tolto: il controllo di buon senso non vuole pomodoro e basilico a merenda.
- Le fonti sono state trovate con una ricerca: non ho aperto ogni pagina per intero, quindi le dosi sono le nostre.
"""


def main():
    tabelle = {k: v['righe'] for k, v in json.loads(FOTOGRAFIA.read_text())['tabelle'].items()}
    cibi = {f['id']: f for f in tabelle['foods']}
    allergeni = {c['codice']: c['nome_it'].lower() for c in tabelle['categorie'] if c['tipo'] == 'allergene'}
    di_cibo = {}
    for r in tabelle['categorie_alimenti']:
        if r['categoria'] in allergeni:
            di_cibo.setdefault(r['food_id'], []).append(r['categoria'])
    piatti = json.loads(NUOVI.read_text())['piatti']
    righe = ['# Piatti nuovi da approvare', '',
             f'{len(piatti)} piatti, solo nella copia locale del catalogo. Su Supabase non è stato scritto niente.',
             'Servono a chi mangia molto e a chi ha più allergie insieme: mancavano colazioni e primi veloci abbastanza completi.',
             'Le quantità sono quelle della ricetta base; il generatore le adatta entro i limiti normali delle porzioni.',
             "Le ricette sono riscritte da noi. Il link dice da dove viene l'idea; dove ho cambiato qualcosa c'è scritto sotto.", '']
    for pasto, titolo in TITOLI.items():
        righe += [f'## {titolo}', '']
        for p in (p for p in piatti if p['meal_slot'] == pasto):
            kcal = sum(g * cibi[i]['kcal_100g'] / 100 for i, g in p['ingredienti'].items())
            nomi = ', '.join(f"{cibi[i]['name_it']} {g:g} g" for i, g in p['ingredienti'].items())
            presenti = sorted({allergeni[c] for i in p['ingredienti'] for c in di_cibo.get(i, [])})
            righe.append(f"- [ ] **{p['name']}** — {kcal:.0f} kcal, {p['prep_min']} min. {nomi}. "
                         f"Allergeni: {', '.join(presenti) or 'nessuno'}. [Fonte]({p['fonte']})")
        righe.append('')
    assert sum(r.startswith('- [ ]') for r in righe) == len(piatti), 'Pasto senza titolo'
    NOTA.write_text('\n'.join(righe) + '\n' + DA_SAPERE)


if __name__ == '__main__':
    main()
