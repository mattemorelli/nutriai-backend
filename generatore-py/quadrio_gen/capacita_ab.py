"""Capacità dei gradini A-B: limiti aritmetici e prove necessarie intere."""

import copy
from fractions import Fraction
from math import ceil, floor
from time import monotonic

from ortools.sat.python import cp_model, cp_model_helper

from . import ab, budget_ab, regole as R
from .calendario import da_profilo, normalizza, spuntini_pasti_scelti
from .metadati import minuti_pasto, pane_ammesso_a_colazione, pranzo_fuori_il
from .modello import lin


PROTEINA = 1
VERDURA = 2
BASE = 4
AMIDO = 8
PANE = 16
PASTA = 32
TEMPO_PROVA_S = 4.0
TEMPO_QUOTA_CENTRALE_S = 2.55


class _ModelloCapacita(ab.ModelloAB):
    """Conserva i vincoli necessari, con le stesse selezioni e porzioni di A-B."""

    GRUPPI = frozenset({
        'porzioni', 'tempo', 'modelli', 'scelte_utente', 'avanzi_giorni_senza_cucina',
        'proteine_minime', 'olio', 'pane', 'amido_unico', 'spuntini', 'ripetizioni',
    })

    def __init__(self, cat, profilo, proteine, step, *, costo):
        self.costo = costo
        # Le stesse esclusioni assolute del generatore, applicate prima di creare
        # le variabili. I componenti di colazione hanno attrezzi vuoti.
        attrezzi = set(profilo.get('attrezzi', ()))
        filtrato = copy.copy(cat)
        filtrato.ammesse = lambda p: [
            r for r in cat.ammesse(p)
            if isinstance(r.riga.get('attrezzi'), list) and attrezzi.issuperset(r.riga['attrezzi'])
            and all(cat.foods[i['food_id']].get('free_sugar_g_100g') is not None for i in r.ingredienti)
        ]
        super().__init__(filtrato, profilo, 0, proteine, step=step, preferenze=False)

    def regola(self, gruppo, expr):
        if gruppo in self.GRUPPI or gruppo.startswith('quota_'):
            return super().regola(gruppo, expr)
        if gruppo == 'calorie' and (self.costo or
                isinstance(expr, cp_model_helper.BoundedLinearExpression) and expr.bounds.max() < cp_model.INT_MAX):
            return super().regola(gruppo, expr)

    def piatto_in_stagione(self, ricetta, giorno):
        semplice = giorno > 5 or ricetta.riga.get('tecnica', 'semplice') == 'semplice'
        return semplice and super().piatto_in_stagione(ricetta, giorno)

    def aggiungi_ab(self):
        # Le regole nutrizionali aggiuntive sono rilassate.
        tutti = self.calendario.scelta == 'tutti'
        if tutti or spuntini_pasti_scelti(self.profilo, self.calendario):
            for giorno in self.giorni_attivi:
                scelti = sum(v.scelta for v in self.voci
                             if v.giorno == giorno and v.pasto.startswith('spuntino'))
                self.m.add(scelti >= R.SPUNTINI_MIN)
                numero = 2 if ab.spuntini_da_correggere(self.profilo) else self.profilo.get('numero_spuntini')
                if tutti and numero is not None:
                    self.m.add(scelti == numero)


def prova_limite(modello, quantita, soglia, scadenza, *, massimizza, thread=1, scarto=0):
    """Legge solo il limite intero del solutore, con gap zero e confronto esatto."""
    residuo = scadenza - monotonic()
    if residuo <= 0.02:
        return {'impossibile': False, 'stato': 'TEMPO_ESAURITO'}
    offset = quantita if isinstance(quantita, int) else cp_model_helper.FlatIntExpr(quantita).offset
    if massimizza:
        modello.maximize(quantita - offset)
    else:
        modello.minimize(quantita - offset)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = thread
    solver.parameters.max_time_in_seconds = residuo
    solver.parameters.absolute_gap_limit = 0
    if scarto:
        solver.parameters.relative_gap_limit = scarto   # il limite resta vero, solo meno stretto
    solver.parameters.cp_model_probing_level = 0
    solver.parameters.symmetry_level = 0
    solver.parameters.linearization_level = 2
    stato = solver.solve(modello)
    prova = {'impossibile': False, 'stato': stato.name}
    if stato in budget_ab.FATTIBILE:
        # Con OR-Tools fissato nei requisiti, il limite interno è sul modello
        # senza offset, in unità intere e orientato alla minimizzazione.
        limite = solver.response_proto.inner_objective_lower_bound
        if massimizza:
            limite = -limite
        limite += offset
        prova.update(limite_intero=limite, impossibile=limite < soglia if massimizza else limite > soglia)
    return prova


def minimo_costo_aritmetico(w, costo):
    """Usa il prezzo per kcal più basso fra le quantità ammesse dal modello."""
    if isinstance(costo, int):
        return costo
    costo_intero = cp_model_helper.FlatIntExpr(costo)
    prezzi = {v.index: c for v, c in zip(costo_intero.vars, costo_intero.coeffs)}
    energia = lin([termine for voce in w.voci for termine in voce.nutrienti['kcal']])
    if isinstance(energia, int):
        return costo_intero.offset
    energia_intera = cp_model_helper.FlatIntExpr(energia)
    rapporti = (Fraction(prezzi.get(var.index, 0), coefficiente)
                for var, coefficiente in zip(energia_intera.vars, energia_intera.coeffs)
                if coefficiente > 0)
    energia_minima = ceil(w.fascia_calorica_settimana()[0] * R.SCALA_NUTRIENTI)
    return costo_intero.offset + ceil(min(rapporti, default=Fraction(0)) * energia_minima)


def estesa(cat, profilo, proteine, step, scadenza):
    """Ottimizza un rilassamento comune ai gradini fino a step.

    Le concessioni pertinenti aumentano disponibilità, tetti e varietà
    oppure abbassano le quote minime. Il controllo usa il gradino più
    permissivo; non usa abbinamenti, preferenze o micronutrienti.
    """
    spec = budget_ab.richiesta(profilo)
    if monotonic() >= scadenza or not da_profilo(profilo).D:
        return {'impossibile': False, 'stato': 'NON_ESEGUITA'}
    w = _ModelloCapacita(cat, profilo, proteine, step, costo=spec is not None)
    if spec is not None:
        tetto = budget_ab.limite_persona(*spec, w.calendario, w.kcal)
        costo, scala = budget_ab.espressione_costo(w, budget_ab.prezzi(), ottimistico=True)
        soglia = floor(tetto * scala)
        minimo = minimo_costo_aritmetico(w, costo)
        prova = {'impossibile': True, 'stato': 'LIMITE_ARITMETICO', 'limite_intero': minimo}
        if minimo <= soglia:
            prova = prova_limite(w.m, costo, soglia, scadenza, massimizza=False)
            if prova['stato'] == 'INFEASIBLE':
                return {**prova, 'impossibile': True, 'criterio': 'nessun_menu_compatibile'}
            prova['limite_intero'] = max(minimo, prova.get('limite_intero', 0))
        return {**prova, 'criterio': 'budget', 'limite_eur': float(tetto), 'scala': scala}
    energia = lin([termine for v in w.voci for termine in v.nutrienti['kcal']])
    scala = R.SCALA_NUTRIENTI
    # Il margine interno del solutore non è parte della soglia pubblica.
    minimo = (w.fascia_calorica_settimana()[0] - R.MARGINE_KCAL * w.D) * scala
    prova = prova_limite(w.m, energia, ceil(minimo), scadenza, massimizza=True)
    if prova['stato'] == 'INFEASIBLE':
        return {**prova, 'impossibile': True, 'criterio': 'nessun_menu_compatibile'}
    return {**prova, 'criterio': 'media_settimanale', 'minimo_media_kcal': float(minimo / (7 * scala)),
            'limite_media_kcal': float(Fraction(prova['limite_intero'], 7 * scala))
            if 'limite_intero' in prova else None}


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
                if pasto != 'colazione' and not r.pronto and g in cucina and d['prep_min'] > standard:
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
