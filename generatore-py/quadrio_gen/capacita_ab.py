"""Limite aritmetico giornaliero dei gradini A-B, senza CP-SAT."""

from fractions import Fraction
from math import ceil, floor

from . import ab, regole as R
from .calendario import da_profilo, normalizza, spuntini_pasti_scelti
from .metadati import minuti_pasto, pane_ammesso_a_colazione, pranzo_fuori_il


PROTEINA = 1
VERDURA = 2
BASE = 4
AMIDO = 8
PANE = 16
PASTA = 32


def _portata(cat, ricetta, unico):
    scala = R.SCALA_NUTRIENTI
    fattore = R.PORZIONE_MAX * R.FATTORE_SCALA
    kcal = Fraction()
    olio = []
    gruppo_colazione = ricetta.riga.get('_ab_gruppo_colazione')
    for ingrediente in ricetta.ingredienti:
        fid = ingrediente['food_id']
        alimento = cat.foods[fid]
        gruppo = cat.classificazione[fid]['gruppo']
        g = Fraction(str(ingrediente['grams']))
        densita = Fraction(str(alimento['kcal_100g'])) / 100
        if gruppo == 'olio':
            coeff = densita * scala / R.SCALA_OLIO
            olio.append((g, ceil(coeff)))
        else:
            kcal += g * densita
            if (gruppo is not None or gruppo_colazione) and g:
                fattore = min(fattore, floor(R.tetto_porzione(gruppo, alimento, unico, gruppo_colazione=gruppo_colazione) * R.FATTORE_SCALA / g))
    if fattore < R.PORZIONE_MIN * R.FATTORE_SCALA:
        return 0, 0
    coeff = ceil(kcal * scala / R.FATTORE_SCALA)
    energia_olio = sum(
        c * min(g * fattore, R.TETTI['olio'] * R.SCALA_OLIO) for g, c in olio
    )
    return coeff * fattore, ceil(energia_olio)


def _ruoli(cat, ricetta):
    d = ricetta.riga
    roles = d.get('ruoli_coperti') or ()
    gruppi = {cat.classificazione[i['food_id']]['gruppo'] for i in ricetta.ingredienti}
    pane = bool(gruppi.intersection(R.GRUPPI_PANE))
    base = 'base_amidacea' in roles
    pasta = d['meal_slot'] in ('primo', 'secondo') and any(
        cat.classificazione[i['food_id']]['gruppo'] == 'pasta_riso' and R.e_pasta(cat.foods[i['food_id']])
        for i in ricetta.ingredienti
    )
    maschera = (PROTEINA * ('proteina_principale' in roles) | VERDURA * ('verdura' in roles)
                | BASE * base | AMIDO * (pane or base)
                | PANE * R.pane_di_accompagnamento(d['meal_slot'], gruppi) | PASTA * pasta)
    esclusa_cena = bool(maschera & AMIDO) and (d['meal_slot'] == 'contorno' or pane) and (
        not gruppi.intersection(R.GRUPPI_PANE + R.GRUPPI_PATATE)
        or bool(gruppi.intersection(R.ALTRI_GRUPPI_AMIDACEI))
    )
    return maschera, pane, esclusa_cena


def _massimo_principale(portate, budget, modello):
    # Conserva solo il massimo per tempo e ruoli equivalenti. Ogni pasto
    # ha una principale, al più un contorno per tipo e il primo nei completi.
    unico = modello == 'piatto_unico'
    completo = modello == 'completo'
    stati = {(0, 0, 0): 0}
    for slot in ('principale', 'primo', 'verdura', 'base', 'pane'):
        if slot == 'primo' and not completo or slot == 'base' and modello != 'secondo_contorno':
            continue
        dati = portate.get(slot, {})
        obbligatorio = slot in ('principale', 'primo')
        successivi = {} if obbligatorio else stati.copy()
        for (minuti, ruoli, amidi), energia in stati.items():
            for (t, r, solo_secondo), valori in dati.items():
                if minuti + t > budget or slot == 'principale' and (
                    unico and not r & BASE or not unico and not solo_secondo
                    or modello == 'secondo_contorno' and r & BASE
                ):
                    continue
                n_amidi = amidi + bool(r & AMIDO)
                if n_amidi > 1 + R.PANE_ACCANTO:
                    continue
                chiave = (minuti + t, ruoli | r, n_amidi)
                successivi[chiave] = max(successivi.get(chiave, 0), energia + valori[unico])
        stati = successivi
    return max((
        energia for (_, ruoli, amidi), energia in stati.items()
        if ruoli & VERDURA and (not completo or ruoli & BASE)
        and (amidi <= 1 or ruoli & PANE and (unico or ruoli & PASTA))
    ), default=0)


def _budget(profilo, giorno, pasto):
    standard = minuti_pasto(pasto, giorno, profilo)
    return min(standard, profilo.get('tempi_pasti', {}).get(str(giorno), {}).get(pasto, standard))


def _occasioni(pranzo_fuori, ricetta, slot, esclusa_cena):
    if slot in ('colazione', 'spuntino'):
        return (slot,)
    return tuple(p for p in ('pranzo', 'cena') if
                 (p != 'pranzo' or not pranzo_fuori or ricetta.riga.get('trasportabile') is True)
                 and (p != 'cena' or not esclusa_cena))


def limite(cat, profilo):
    """Applica le regole del contesto A-B e rilassa i legami fra ricette e giorni."""
    profilo = normalizza(profilo)
    cal = da_profilo(profilo)
    attivi = {g: set(cal.pasti_richiesti(g)) for g in range(1,8)}
    if not cal.D:
        return {'impossibile': False, 'minimo_kcal': 0, 'minimo_media_kcal': 0}
    attrezzi = set(profilo.get('attrezzi', ()))
    cucina = set(profilo['giorni_cucina'])
    vietati = cat.vietati(profilo)
    candidati = []
    componenti = {kind: None for kind in ('latte', 'base', 'frutta')}
    for fid, kind, ricetta in ab.ricette_colazione_componenti(cat):
        if fid not in vietati and cat.foods[fid].get('free_sugar_g_100g') is not None:
            componenti[kind] = max(componenti[kind] or 0, _portata(cat, ricetta, False)[0])
    for r in cat.ammesse(profilo):
        d = r.riga
        strumenti = d.get('attrezzi')
        if not isinstance(strumenti, list) or not attrezzi.issuperset(strumenti) or any(
            cat.foods[i['food_id']].get('free_sugar_g_100g') is None for i in r.ingredienti
        ):
            continue
        ruoli, pane, esclusa_cena = _ruoli(cat, r)
        slot = d['meal_slot']
        secondo = slot == 'secondo'
        if slot == 'primo':
            if ruoli & PROTEINA and not ruoli & BASE:
                continue
            if ruoli & PROTEINA:
                slot = 'principale'
        elif secondo:
            if not ruoli & PROTEINA:
                continue
            slot = 'principale'
        elif slot == 'contorno':
            slot = r.gruppo_contorno
        elif slot == 'colazione' and pane and not pane_ammesso_a_colazione(d['id']):
            continue
        if slot is None:
            continue
        normale = _portata(cat, r, False)
        unico = _portata(cat, r, True) if slot in ('principale', 'verdura', 'pane') else normale
        # L'olio è contato a parte con un tetto giornaliero. La densità
        # massima comprende anche gli arrotondamenti del modello.
        candidati.append((r, slot, ruoli, secondo, esclusa_cena, (normale[0], unico[0]),
                          max(normale[1], unico[1])))

    scala = R.SCALA_NUTRIENTI
    densita_olio = max((
        ceil(Fraction(str(f['kcal_100g'])) * scala / (100 * R.SCALA_OLIO))
        for fid, f in cat.foods.items()
        if fid not in vietati and cat.classificazione.get(fid, {}).get('gruppo') == 'olio'
        and f.get('kcal_100g') is not None
    ), default=0)
    olio_giorno = densita_olio * R.OLIO_GIORNO * R.SCALA_OLIO
    scelti = 2 if ab.spuntini_da_correggere(profilo) else profilo.get('numero_spuntini')
    spuntini = R.SPUNTINI_MAX if scelti is None else min(scelti, R.SPUNTINI_MAX)
    aggiunti = spuntini_pasti_scelti(profilo, cal)
    if aggiunti:
        spuntini = R.SPUNTINI_MAX
    if (cal.scelta == 'tutti' or aggiunti) and spuntini:
        for pasti in attivi.values():
            if pasti:
                pasti.add('spuntino')
    giorni = []
    extra = []
    tipi = ('colazione', 'pranzo', 'cena', 'spuntino')
    budgets = {(g, p): _budget(profilo, g, p) for g in range(1, R.GIORNI + 1) for p in tipi}
    preparazioni = {
        r.riga['id']: {
            g for g in cucina if (g > 5 or r.riga.get('tecnica', 'semplice') == 'semplice')
            and any(p in attivi[g] and r.riga['prep_min'] <= budgets[g, p]
                    for p in _occasioni(pranzo_fuori_il(profilo, g), r, slot, esclusa_cena))
        }
        for r, slot, _, _, esclusa_cena, _, _ in candidati if not r.pronto and len(cucina) < R.GIORNI
    }
    for g in range(1, R.GIORNI + 1):
        fuori = pranzo_fuori_il(profilo, g)
        precedenti = [d for d in cucina if 0 < g - d <= R.AVANZO_GIORNI]
        base = {}
        olio_pasti = 0
        for pasto in tipi:
            if pasto not in attivi[g]:
                continue
            standard = minuti_pasto(pasto, g, profilo)
            budget = budgets[g, pasto]
            portate = {}
            oli = {}
            for r, slot, ruoli, secondo, esclusa_cena, valori, olio in candidati:
                d = r.riga
                principale = pasto in ('pranzo', 'cena')
                if (principale and slot in ('colazione', 'spuntino') or not principale and slot != pasto
                    or g <= 5 and d.get('tecnica', 'semplice') != 'semplice'
                    or pasto == 'pranzo' and fuori and d.get('trasportabile') is not True
                    or pasto == 'cena' and esclusa_cena):
                    continue
                if not r.pronto and g not in cucina and not preparazioni[d['id']].intersection(precedenti):
                    continue
                if pasto != 'colazione' and not r.pronto and d['prep_min'] > standard:
                    continue
                t = 0 if r.pronto or g not in cucina else d['prep_min']
                if t > budget:
                    continue
                gruppo = portate.setdefault(slot, {})
                chiave = (t, ruoli, secondo)
                prima = gruppo.get(chiave, (0, 0))
                gruppo[chiave] = (max(prima[0], valori[0]), max(prima[1], valori[1]))
                oli[slot] = max(oli.get(slot, 0), olio)
            if pasto in ('pranzo', 'cena'):
                senza_completo = max(_massimo_principale(portate, budget, m)
                                     for m in ('piatto_unico', 'secondo_contorno'))
                completo = _massimo_principale(portate, budget, 'completo')
                base[pasto] = senza_completo
                extra.append((max(0, completo - senza_completo), g, pasto))
                olio_pasti += min(sum(oli.values()), densita_olio * R.OLIO_PASTO * R.SCALA_OLIO)
            else:
                valore = max((v[0] for v in portate.get(pasto, {}).values()), default=0)
                if pasto == 'colazione' and all(v is not None for v in componenti.values()):
                    valore = max(valore, sum(componenti.values()))
                n = spuntini if pasto == 'spuntino' else 1
                base[pasto] = n * valore
                olio_pasti += n * min(oli.get(pasto, 0), densita_olio * R.OLIO_PASTO * R.SCALA_OLIO)
        base['olio'] = min(olio_pasti, olio_giorno)
        giorni.append(base)
    totale_base = sum(sum(g.values()) for g in giorni)
    limite_settimana = totale_base + sum(v for v, _, _ in sorted(extra, reverse=True)[:R.COMPLETI_MAX])
    for v, g, pasto in extra:
        giorni[g - 1][pasto] += v
    fabbisogno = Fraction(str(profilo['kcal']))
    minimo = fabbisogno * (1 - R.TOLLERANZA_GIORNO)
    minimo_medio = fabbisogno * (1 - R.TOLLERANZA_MEDIA)
    g = min((i for i in range(R.GIORNI) if attivi[i+1]),
            key=lambda i: sum(giorni[i].values()) - minimo * cal.quota(i+1) * scala)
    minimo *= cal.quota(g+1)
    minimo_medio *= cal.D / R.GIORNI
    valori = giorni[g]
    bound = sum(valori.values())
    pasto = max((p for p in valori if p != 'olio'), key=valori.get)
    blocca_giorno = bound < minimo * scala
    blocca_settimana = limite_settimana < minimo_medio * R.GIORNI * scala
    return {
        'impossibile': blocca_giorno or blocca_settimana,
        'giorno': g + 1,
        'limite_kcal': ceil(bound * 100 / scala) / 100,
        'minimo_kcal': float(minimo),
        'limiti_giorno_kcal': [ceil(sum(p.values()) * 100 / scala) / 100 for p in giorni],
        'limite_media_kcal': ceil(limite_settimana * 100 / (R.GIORNI * scala)) / 100,
        'minimo_media_kcal': float(minimo_medio),
        'criterio': 'giorno' if blocca_giorno else 'media_settimanale' if blocca_settimana else None,
        'pasto_maggiore': pasto,
        'pasto_maggiore_kcal': ceil(valori[pasto] * 100 / scala) / 100,
    }
