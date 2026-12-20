"""Blocco 7 parte D: per ogni frase vera, cosa viene escluso, quali avvisi, quanti alimenti in piu', quanti mancano.

Uso (dalla cartella generatore-py):
  .venv/bin/python -B strumenti/frasi_other.py FOTOGRAFIA SHA256 FILE_USCITA

`DEVONO` e' scritto a mano, frase per frase, da chi legge il catalogo e NON dall'uscita del generatore: sono gli
alimenti (per nome) o le categorie che la persona si aspetta fuori. Un elemento di DEVONO non escluso e' un MANCATO.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
sys.path.insert(0, str(Path(__file__).parents[1] / 'tests'))
from quadrio_gen import testo_other as T  # noqa: E402
from test_testo_other import FRASI  # noqa: E402

FUNGHI = {'Funghi champignon', 'Funghi cremini', 'Funghi porcini'}
CIPOLLE = {'Cipolle', 'Cipolla rossa'}
POMODORO = {'Pomodoro', 'Pomodorini', 'Passata di pomodoro'}
DEVONO = {
    'niente funghi': FUNGHI, 'odio il coriandolo': {'Coriandolo fresco'}, 'allergico alle pesche': {'Pesche', 'Pesche gialle'},
    'no peperoni e cipolla cruda': {'Peperone giallo', 'Peperone rosso'} | CIPOLLE, 'Niente PEPERONI!': {'Peperone giallo', 'Peperone rosso'},
    'NO CIPOLLE': CIPOLLE, 'non mi piacciono le melanzane': {'Melanzane'}, 'senza glutine e lattosio': {'@glutine', '@lattosio'},
    'allergico alle arachidi': {'@arachidi'}, 'no noccioline': {'@arachidi'}, 'non mangio il pesce spada': {'@pesce'},
    'olio di arachide': {'@arachidi'}, 'latte di cocco': set(), 'no latte': {'@proteine_latte'}, 'evito il latte di mandorla': {'Latte di mandorla'},
    'non sopporto il tofu': {'Tofu', 'Tofu sodo'}, 'no uova': {'@uova'}, 'odio i broccoli': {'Broccoli'}, 'zucchine no grazie': {'Zucchina'},
    'niente pomodoro': POMODORO, 'no pomodori': POMODORO, 'non voglio il sedano': {'@sedano'}, 'allergia al sesamo': {'@sesamo'},
    'intollerante alle noci': {'Noci'}, 'pomodro': POMODORO, 'brocoli': {'Broccoli'}, 'spinnaci': {'Spinaci'},
    'cioccolatto': {'Cioccolato fondente'}, 'fungi': FUNGHI, 'cipola': CIPOLLE, 'no mushrooms': FUNGHI, 'I hate cilantro': {'Coriandolo fresco'},
    'no onions': CIPOLLE, "I don't like eggplant": {'Melanzane'}, 'allergic to peanuts': {'@arachidi'}, 'no shellfish': {'@crostacei', '@molluschi'},
    'peanut oil': {'@arachidi'}, 'coconut milk': set(), 'no pork': {'@maiale'}, 'avoid fish': {'@pesce'}, "I can't eat gluten": {'@glutine'},
    'no spicy food': {'Peperoncino fresco'}, 'niente piccante': {'Peperoncino fresco'}, 'no frutta secca': {'@frutta_guscio'},
    'niente carne rossa': {'@carne_rossa'}, 'non mangio carne': {'@carne_rossa', '@carne_bianca'}, 'no kimchi': set(), 'niente burro': set(),
    'mi piace il pesce': set(), 'no sushi e tofu': {'Tofu', 'Tofu sodo'}, 'pesca': {'Pesche', 'Pesche gialle'}, 'pere': {'Pera'}, 'carote e sedano': {'Carota', '@sedano'},
    'ceci, lenticchie e fagioli': {'@legumi'}, 'no alcol': {'Vino bianco'}, 'farina di frumento': {'@glutine'}, 'succo di limone': {'Succo di limone'},
    'olio di oliva': {'Olio di oliva'}, 'aceto balsamico': {'Aceto balsamico'}, 'no pane': {'Pane'}, 'niente avena': {'Fiocchi di avena'},
    'nessun cavolo': {'Cavolo', 'Cavolo verza', 'Cavolo riccio'}, 'uvetta e fichi secchi': {'Uvetta', 'Fichi secchi'},
}


def parole_frase(frase):
    t = T.pulisci(frase)
    out = set()
    for w in t.split():
        if len(w) >= 4 and w not in T.RUMORE and w not in T.QUALIFICATORI:
            out |= {v for v in T.varianti(w) if len(v) >= 4}
    return out


def scrivi(ix, uscita):
    righe = ['Frasi del campo Other: cosa viene escluso, avvisi, alimenti in piu\' (motivati) e alimenti mancati.',
             f'Frasi: {len(FRASI)}. Catalogo: {len(ix.foods)} alimenti, {len(ix.categorie)} categorie.', '']
    mancati_tot = 0
    piu_tot = 0
    senza_attesa = [f[0] for f in FRASI if f[0] not in DEVONO]
    assert not senza_attesa, senza_attesa
    for frase, *_ in FRASI:
        r = T.interpreta(frase, ix)
        esclusi_cat = {c: sorted(ix.foods_per_cat.get(c, set())) for c in r['categorie']}
        tutti = set(r['alimenti']) | {f for fs in esclusi_cat.values() for f in fs}
        nomi = {ix.nome(f) for f in tutti}
        mancati = sorted(a for a in DEVONO[frase] if (a[1:] not in r['categorie'] if a.startswith('@') else a not in nomi))
        attesi_nomi = {a for a in DEVONO[frase] if not a.startswith('@')}
        for a in DEVONO[frase]:
            if a.startswith('@'):
                attesi_nomi |= {ix.nome(f) for f in ix.foods_per_cat.get(a[1:], set())}
        in_piu = sorted(nomi - attesi_nomi)
        mancati_tot += len(mancati)
        piu_tot += len(in_piu)
        righe.append(f'FRASE: {frase}')
        righe.append(f'  categorie escluse: {", ".join(r["categorie"]) or "-"}')
        righe.append(f'  alimenti esclusi direttamente: {", ".join(sorted(ix.nome(f) for f in r["alimenti"])) or "-"}')
        for c, fs in esclusi_cat.items():
            righe.append(f'  la categoria {c} copre {len(fs)} alimenti: {", ".join(sorted(ix.nome(f) for f in fs)) or "nessuno nella fotografia"}')
        for a in r['avvisi']:
            dettaglio = a.get('parola') or ', '.join(a.get('categorie', []) + a.get('esclusi', []))
            righe.append(f'  avviso {a["codice"]}: {dettaglio}')
        righe.append(f'  attesi dalla persona: {", ".join(sorted(DEVONO[frase])) or "nessuno (cosa non presente nel catalogo)"}')
        righe.append(f'  MANCATI: {len(mancati)}' + (f' -> {", ".join(mancati)}' if mancati else ''))
        motivo = {'prudente': 'esclusione prudente dichiarata dall\'avviso',
                  'categoria': 'la parola e\' il nome di una categoria: si escludono tutti i suoi alimenti (tag di categorie_alimenti)'}
        if in_piu:
            nota = [n for v in r['interpretazioni'] for n in v.get('note', [])]
            da_categoria = sorted({ix.nome(f) for fs in esclusi_cat.values() for f in fs} & set(in_piu))  # categorie piu' larghe dell'atteso
            altri = sorted(set(in_piu) - set(da_categoria))
            righe.append(f'  esclusi in piu\' dell\'atteso ({len(in_piu)}): {", ".join(in_piu)}')
            if da_categoria:
                righe.append(f'    motivo ({len(da_categoria)}): fanno parte della categoria nominata ({", ".join(r["categorie"])}): si esclude tutta la categoria, come per un allergene')
            if altri:
                perche = '; '.join(nota) if nota else 'sinonimo o nome della stessa famiglia nella fotografia (sinonimi di foods o dati/testo-other.json)'
                righe.append(f'    motivo ({len(altri)}: {", ".join(altri)}): {perche}')
        else:
            righe.append('  esclusi in piu\' dell\'atteso: 0')
        righe.append('')
    righe.append(f'TOTALE alimenti mancati: {mancati_tot}')
    righe.append(f'TOTALE alimenti esclusi in piu\' dell\'atteso (tutti motivati sopra): {piu_tot}')
    Path(uscita).write_text('\n'.join(righe) + '\n')
    return mancati_tot, piu_tot


if __name__ == '__main__':
    ix = T.indice_da_fotografia(sys.argv[1], sys.argv[2])
    print(scrivi(ix, sys.argv[3]))
