"""Blocco 7 parte C: elenco degli alimenti e dei piatti esclusi da ogni vincolo, con controllo a campione.

Sola lettura sulla fotografia. Uso (dalla cartella generatore-py):
  .venv/bin/python -B strumenti/audit_vincoli.py FOTOGRAFIA SHA256 FILE_USCITA
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from quadrio_gen import regole as R  # noqa: E402
from quadrio_gen.catalogo import carica  # noqa: E402

# Attesa INDIPENDENTE dai tag di categorie_alimenti: parole nel nome dell'ingrediente (it o en).
# Serve solo a trovare ingredienti che per nome dovrebbero essere esclusi e non lo sono.
ATTESA = {
    'glutine': r'\b(grano|frumento|pasta (secca|integrale)|spaghett\w*|pane\b|pangrattato|orzo|farro|spelta|segale|couscous|avena|fiocchi di avena|seitan|cracker|biscott\w*|fette biscottate|savoiardi|sfoglia|friselle|cornflakes|semola|bulgur|kamut|wheat|barley|rye|oat\w*|farina 00|miso|soy sauce|salsa di soia)\b',
    'crostacei': r'\b(gamber\w*|scamp\w*|aragost\w*|granchi\w*|astice|crostace\w*|shrimp|prawn|crab|lobster)\b',
    'molluschi': r'\b(cozz\w*|vongol\w*|polp\w*|seppi\w*|calamar\w*|totan\w*|mollusc\w*|ostric\w*|squid|octopus|clam|mussel)\b',
    'uova': r'\b(uov\w*|egg\w*|maionese|savoiardi|gelato|sfoglia)\b',
    'pesce': r'\b(pesce|salmon\w*|tonno|merluzz\w*|nasello|branzino|orata|trota|sardin\w*|sgombro|baccal\w*|platessa|acciug\w*|alic\w*|fish|cod|tuna|trout|salsa di pesce)\b',
    'arachidi': r'\b(arachid\w*|nocciolin\w*|peanut\w*)\b',
    'soia': r'\b(soia|soy\w*|tofu|tempeh|edamame|miso)\b',
    'proteine_latte': r'\b(latte|milk|yogurt|formaggi\w*|mozzarella|ricotta|mascarpone|parmigiano|parmesan|pecorino|burro|panna|gelato|siero|whey|cheese|butter|cream)\b',
    'lattosio': r'\b(latte|milk|yogurt|formaggi\w*|mozzarella|ricotta|mascarpone|parmigiano|parmesan|pecorino|burro|panna|gelato|siero|whey|cheese|butter|cream)\b',
    'frutta_guscio': r'\b(noci|noce|mandorl\w*|nocciol\w*|anacard\w*|pistacchi\w*|pecan|macadamia|almond\w*|walnut\w*|hazelnut\w*|cashew\w*|pistachio\w*)\b',
    'sedano': r'\b(sedano|celery|celeriac)\b',
    'senape': r'\b(senape|mustard|mostarda)\b',
    'sesamo': r'\b(sesamo|sesame|tahin\w*|tahini)\b',
    'solfiti': r'\b(vino|aceto|uvetta|albicocche secche|fichi secchi|frutta secca essiccata|wine|vinegar|raisin\w*|sulphites?|sulfites?)\b',
    'lupini': r'\b(lupin\w*)\b',
    'carne_rossa': r'\b(manzo|vitello|maiale|agnello|cinghiale|fegato|beef|veal|pork|lamb|lonza|prosciutto|salame|pancetta)\b',
    'carne_bianca': r'\b(pollo|tacchino|coniglio|anatra|chicken|turkey|rabbit|duck)\b',
    'carne_processata': r'\b(prosciutto|salame|pancetta|mortadella|bresaola|wurstel|salsicc\w*|speck|insaccat\w*|bacon)\b',
    'maiale': r'\b(maiale|lonza|prosciutto|salame|pancetta|bacon|pork)\b',
    'legumi': r'\b(ceci|fagioli|lenticchie|piselli|fave|legumi|lupini|chickpea\w*|lentil\w*|beans?|peas?|soia)\b',
    'latticini': r'\b(latte|milk|yogurt|formaggi\w*|mozzarella|ricotta|mascarpone|parmigiano|parmesan|pecorino|burro|panna|gelato|siero|whey|cheese|butter|cream)\b',
}
# Parole che annullano l'attesa per nome (prodotti che il nome dichiara privi dell'allergene).
SENZA = re.compile(r'noce moscata|nutmeg|crema di riso|rice cream|senza glutine|gluten[- ]free|latte (di|vegetale)|latte d|yogurt di soia|yogurt soia|aceto balsamico di|latte di (mandorla|soia|avena|riso|cocco)', re.I)
VINCOLI = [(c, 'allergia') for c in R.ALLERGENI_UE] + [(c, 'intolleranza' if c == 'lattosio' else 'allergia') for c in R.ALTRI_VINCOLI]
DIETE = ['vegano', 'vegetariano', 'pescetariano']


def nome(cat, fid):
    f = cat.foods[fid]
    return f.get('name_it') or f['name']


def attesi_per_nome(cat, chiave):
    rx = re.compile(ATTESA[chiave], re.I)
    out = set()
    for fid, f in cat.foods.items():
        testi = [f.get('name_it') or '', f.get('name') or '']
        if any(rx.search(t) for t in testi) and not any(SENZA.search(t) for t in testi):
            out.add(fid)
    return out


def campione(lista, n=3, sale=''):
    """Tre elementi spaziati in modo deterministico; `sale` (il nome del vincolo) sposta il punto di partenza."""
    lista = sorted(lista)
    if len(lista) <= n:
        return lista
    passo = len(lista) / n
    inizio = sum(sale.encode()) % max(1, int(passo))
    return [lista[min(len(lista) - 1, int(inizio + i * passo))] for i in range(n)]


def righe_piatto(cat, r, vietati):
    parti = []
    for i in r.ingredienti:
        marca = '*' if i['food_id'] in vietati else ' '
        parti.append(f"{marca}{nome(cat, i['food_id'])}")
    return '; '.join(parti)


def audit(cat, uscita):
    out = []
    ricette = cat.ricette
    out.append(f'Ricette nel catalogo: {len(ricette)}; alimenti: {len(cat.foods)}; categorie note: {len(cat.categorie_note)}')
    out.append('Convenzione: nei piatti, * segna gli ingredienti esclusi dal vincolo.\n')
    sommario = []
    for chiave, tipo in VINCOLI:
        profilo = {'dieta': 'onnivoro', 'vincoli': [{'tipo': tipo, 'severita': 'assoluto', 'categoria': chiave}]}
        base = cat.vietati({'dieta': 'onnivoro', 'vincoli': []})  # tofu e tempeh: esclusi dalla sola dieta onnivora
        cats = {chiave, *R.CONTENUTE.get(chiave, [])}
        marcati = {fid for fid, cc in cat.categorie.items() if cats.intersection(cc)}
        vietati = cat.vietati(profilo) - (base - marcati)
        esclusi = [r for r in ricette if any(i['food_id'] in vietati for i in r.ingredienti)]
        ammessi_ita = len(cat.ammesse(profilo))
        base_ita = len(cat.ammesse({'dieta': 'onnivoro', 'vincoli': []}))
        vuota = chiave in cat.vincoli_senza_alimenti(profilo)
        out.append('=' * 100)
        out.append(f'VINCOLO {chiave} ({R.NOMI_CATEGORIE.get(chiave, chiave)}) - tipo {tipo}')
        out.append(f'Alimenti esclusi: {len(vietati)}. Piatti esclusi: {len(esclusi)} su {len(ricette)}. Ammessi per l\'Italia: {ammessi_ita} su {base_ita}.')
        if vuota:
            out.append('NOTA: la categoria esiste ma nessun alimento della fotografia la porta: il vincolo e\' valido e non toglie nulla (nessun piano puo\' violarlo).')
        for fid in sorted(vietati, key=lambda x: nome(cat, x).casefold()):
            tag = ','.join(cat.categorie.get(fid, [])) or 'dieta/contenuta'
            out.append(f'  - {fid} | {nome(cat, fid)} | tag: {tag}')
        attesi = attesi_per_nome(cat, chiave)
        mancati = sorted(a for a in attesi if a not in vietati)
        in_piu = sorted(v for v in vietati if v not in attesi)
        out.append(f'Controllo per nome (indipendente dai tag): attesi per nome {len(attesi)}, esclusi {len(attesi) - len(mancati)}, MANCATI {len(mancati)}, esclusi in piu\' rispetto al nome {len(in_piu)}.')
        for a in mancati:
            out.append(f'  MANCATO? {a} | {nome(cat, a)} | tag: {",".join(cat.categorie.get(a, [])) or "-"}')
        for a in in_piu:
            out.append(f'  in piu\' (tag dichiarato): {a} | {nome(cat, a)}')
        ids_escl = [r.riga['id'] for r in esclusi]
        ids_non = [r.riga['id'] for r in ricette if r.riga['id'] not in set(ids_escl)]
        by_id = {r.riga['id']: r for r in ricette}
        out.append('Campione 3 piatti ESCLUSI (devono contenere l\'allergene):')
        for pid in campione(ids_escl, sale=chiave):
            out.append(f"  [{pid[:8]}] {by_id[pid].riga['name']}: {righe_piatto(cat, by_id[pid], vietati)}")
        out.append('Campione 3 piatti NON esclusi (non devono contenerlo):')
        for pid in campione(ids_non, sale=chiave):
            out.append(f"  [{pid[:8]}] {by_id[pid].riga['name']}: {righe_piatto(cat, by_id[pid], vietati)}")
        sommario.append((chiave, len(vietati), len(esclusi), len(mancati), len(in_piu)))
    for d in DIETE:
        profilo = {'dieta': d, 'vincoli': []}
        vietati = cat.vietati(profilo)
        esclusi = [r for r in ricette if any(i['food_id'] in vietati for i in r.ingredienti)]
        out.append('=' * 100)
        out.append(f'DIETA {d}: alimenti esclusi {len(vietati)}, piatti esclusi {len(esclusi)} su {len(ricette)}.')
        ids_escl = [r.riga['id'] for r in esclusi]
        ids_non = [r.riga['id'] for r in ricette if r.riga['id'] not in set(ids_escl)]
        by_id = {r.riga['id']: r for r in ricette}
        for etich, ids in (('ESCLUSI', ids_escl), ('NON esclusi', ids_non)):
            out.append(f'Campione 3 piatti {etich}:')
            for pid in campione(ids, sale=d):
                out.append(f"  [{pid[:8]}] {by_id[pid].riga['name']}: {righe_piatto(cat, by_id[pid], vietati)}")
    # Seconda fonte indipendente: i flag dei piatti (dishes.contiene_*) contro l'esclusione calcolata dagli ingredienti.
    out.append('=' * 100)
    out.append('CONTROLLO INCROCIATO con i flag dei piatti (dishes.contiene_glutine / contiene_lattosio / contiene_frutta_secca)')
    for flag, chiave in (('contiene_glutine', 'glutine'), ('contiene_lattosio', 'lattosio'), ('contiene_frutta_secca', 'frutta_guscio')):
        vietati = cat.vietati({'dieta': 'onnivoro', 'vincoli': [{'tipo': 'allergia', 'severita': 'assoluto', 'categoria': chiave}]})
        con_flag = [r for r in ricette if r.riga.get(flag) is True]
        non_esclusi = [r for r in con_flag if not any(i['food_id'] in vietati for i in r.ingredienti)]
        esclusi_senza_flag = [r for r in ricette if r.riga.get(flag) is not True and any(i['food_id'] in vietati for i in r.ingredienti)]
        out.append(f'  {flag}: piatti con flag {len(con_flag)}; con flag ma NON esclusi dal vincolo {len(non_esclusi)}; esclusi dal vincolo ma senza flag {len(esclusi_senza_flag)}')
        for r in non_esclusi:
            out.append(f"    FLAG SENZA ESCLUSIONE: {r.riga['name']}")
        for r in esclusi_senza_flag[:10]:
            out.append(f"    esclusione senza flag: {r.riga['name']}")
    out.append('=' * 100)
    out.append('SOMMARIO (vincolo | alimenti esclusi | piatti esclusi | mancati per nome | esclusi in piu\')')
    for s in sommario:
        out.append('  ' + ' | '.join(str(x) for x in s))
    Path(uscita).write_text('\n'.join(out) + '\n')
    return sommario


if __name__ == '__main__':
    cat = carica(sys.argv[1], sys.argv[2])
    for r in audit(cat, sys.argv[3]):
        print(r)
