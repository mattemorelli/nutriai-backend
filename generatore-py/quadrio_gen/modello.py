"""CP-SAT su tutti i piatti degli slot prescritti, con calorie razionali esatte.

Il denominatore comune del catalogo supera int64. Lo rappresentiamo a cifre
con riporti: i vincoli sono uguaglianze intere esatte, senza kcal arrotondate.
"""
from fractions import Fraction
from math import lcm, ceil, floor
import random
from ortools.sat.python import cp_model
from . import regole as R


def cifre(n, lunghezza):
    if n < 0:
        raise ValueError("Intero negativo nella rappresentazione a cifre")
    out = []
    for _ in range(lunghezza):
        n, resto = divmod(n, R.BASE_INTERI)
        out.append(resto)
    if n:
        raise OverflowError("Lunghezza insufficiente")
    return out


def differenza_nonnegativa(m, energia, costante, nome, inverti=False):
    costanti = cifre(costante, len(energia))
    riporto = 0
    for j, (e, c) in enumerate(zip(energia, costanti)):
        resto = m.new_int_var(0, R.BASE_INTERI - 1, f"{nome}_r{j}")
        successivo = m.new_int_var(-2, 2, f"{nome}_c{j}") if j + 1 < len(energia) else 0
        delta = c - e if inverti else e - c
        m.add(delta + riporto == resto + R.BASE_INTERI * successivo)
        riporto = successivo


class Giornata:
    def __init__(self, catalogo, kcal):
        self.target = Fraction(str(kcal))
        self.scala = self.target.denominator * 20
        for r in catalogo.ricette:
            self.scala = lcm(self.scala, r.kcal_grammo.denominator)
        self.target_intero = int(self.target * self.scala)
        self.base = cp_model.CpModel()
        self.voci = []
        self.per_slot = {slot: [r for r in catalogo.ricette if r.riga["meal_slot"] == slot] for _, slot, _ in R.SLOT}
        for posizione, (pasto, slot, obbligatorio) in enumerate(R.SLOT):
            scelte = []
            for r in catalogo.ricette:
                if r.riga["meal_slot"] != slot:
                    continue
                massimo = floor(r.peso * R.PORZIONE_MAX)
                minimo = ceil(r.peso * R.PORZIONE_MIN)
                s = self.base.new_bool_var(f"s{posizione}_{r.riga['id']}")
                q = self.base.new_int_var(0, massimo, f"g{posizione}_{r.riga['id']}")
                self.base.add(q >= minimo).only_enforce_if(s)
                self.base.add(q == 0).only_enforce_if(s.Not())
                scelte.append(s)
                self.voci.append((pasto, r, s, q, int(r.kcal_grammo * self.scala), massimo))
            if obbligatorio:
                self.base.add(sum(scelte) == 1)
            else:
                self.base.add(sum(scelte) <= 1)
        massimo_numeratore = sum(a * massimo for _, _, _, _, a, massimo in self.voci)
        limite = max(massimo_numeratore, 10 * self.target_intero)
        lunghezza = 1
        while R.BASE_INTERI ** lunghezza <= limite:
            lunghezza += 1
        self.energia = [self.base.new_int_var(0, R.BASE_INTERI - 1, f"energia{j}") for j in range(lunghezza)]
        coefficienti = [cifre(v[4], lunghezza) for v in self.voci]
        limite_riporto = 2 * sum(v[5] for v in self.voci) + 1
        riporto = 0
        for j, e in enumerate(self.energia):
            variabili = [v[3] for v, cs in zip(self.voci, coefficienti) if cs[j]]
            pesi = [cs[j] for cs in coefficienti if cs[j]]
            successivo = self.base.new_int_var(0, limite_riporto, f"riporto{j}") if j + 1 < lunghezza else 0
            self.base.add(cp_model.LinearExpr.weighted_sum(variabili, pesi) + riporto == e + R.BASE_INTERI * successivo)
            riporto = successivo
        self.dev = [self.base.new_int_var(0, R.BASE_INTERI - 1, f"dev{j}") for j in range(lunghezza)]
        segno = self.base.new_bool_var("sopra_target")
        tc = cifre(self.target_intero, lunghezza)
        for positivo in [True, False]:
            riporto = 0
            for j, (e, c, d) in enumerate(zip(self.energia, tc, self.dev)):
                successivo = self.base.new_int_var(-2, 2, f"dev_c{positivo}_{j}") if j + 1 < lunghezza else 0
                delta = e - c if positivo else c - e
                self.base.add(delta + riporto == d + R.BASE_INTERI * successivo).only_enforce_if(segno if positivo else segno.Not())
                riporto = successivo

    def suggerisci(self, rng, minimo, massimo):
        """Warm start energetico, non una restrizione dei candidati del modello.

        CP-SAT deve comunque validarlo; il risultato non viene mai restituito
        come piano senza uno status FEASIBLE/OPTIMAL del risolutore.
        """
        obiettivo = min(massimo, max(minimo, self.target_intero))
        for _ in range(500):
            spuntini = rng.randrange(3)
            scelti = []
            for posizione, (pasto, slot, obbligatorio) in enumerate(R.SLOT):
                if obbligatorio and not self.per_slot[slot]:
                    return None
                if (obbligatorio or posizione - 5 < spuntini) and self.per_slot[slot]:
                    scelti.append((pasto, rng.choice(self.per_slot[slot])))
            base = sum((r.peso * r.kcal_grammo for _, r in scelti), Fraction(0))
            if base <= 0:
                continue
            fattore = Fraction(obiettivo, self.scala) / base
            if not R.PORZIONE_MIN <= fattore <= R.PORZIONE_MAX:
                continue
            quantita = {(pasto, r.riga["id"]): max(ceil(r.peso * R.PORZIONE_MIN), min(floor(r.peso * R.PORZIONE_MAX), round(r.peso * fattore))) for pasto, r in scelti}
            energia = sum(a * quantita.get((pasto, r.riga["id"]), 0) for pasto, r, _, _, a, _ in self.voci)
            if minimo <= energia <= massimo:
                return [(int((pasto, r.riga["id"]) in quantita), quantita.get((pasto, r.riga["id"]), 0)) for pasto, r, _, _, _, _ in self.voci]
        return None

    def completa_suggerimento(self, m, suggerimento, minimo, massimo):
        """Completa anche riporti e cifre: il hint non lascia ricerca aritmetica."""
        valori = {}
        for v, (scelta, quantita) in zip(self.voci, suggerimento):
            valori[v[2].name] = scelta
            valori[v[3].name] = quantita
        n = sum(v[4] * q for v, (_, q) in zip(self.voci, suggerimento))
        lunghezza = len(self.energia)
        ec = cifre(n, lunghezza)
        dc = cifre(abs(n - self.target_intero), lunghezza)
        tc = cifre(self.target_intero, lunghezza)
        valori['sopra_target'] = int(n >= self.target_intero)
        riporto = 0
        coeff = [cifre(v[4], lunghezza) for v in self.voci]
        for j in range(lunghezza):
            valori[f'energia{j}'] = ec[j]
            valori[f'dev{j}'] = dc[j]
            totale = riporto + sum(cs[j] * q for cs, (_, q) in zip(coeff, suggerimento))
            riporto, resto = divmod(totale, R.BASE_INTERI)
            if resto != ec[j]:
                raise ArithmeticError('Hint energia incoerente')
            if j + 1 < lunghezza:
                valori[f'riporto{j}'] = riporto
        for positivo in [True, False]:
            riporto = 0
            attivo = positivo == bool(valori['sopra_target'])
            for j in range(lunghezza):
                delta = ec[j] - tc[j] if positivo else tc[j] - ec[j]
                nuovo = (delta + riporto - dc[j]) // R.BASE_INTERI if attivo else 0
                if j + 1 < lunghezza:
                    valori[f'dev_c{positivo}_{j}'] = nuovo
                riporto = nuovo
        for nome, costante, inverti in [('minimo', minimo, False), ('massimo', massimo, True)]:
            costanti = cifre(costante, lunghezza)
            residui = cifre(costante - n if inverti else n - costante, lunghezza)
            riporto = 0
            for j in range(lunghezza):
                valori[f'{nome}_r{j}'] = residui[j]
                delta = costanti[j] - ec[j] if inverti else ec[j] - costanti[j]
                riporto = (delta + riporto - residui[j]) // R.BASE_INTERI
                if j + 1 < lunghezza:
                    valori[f'{nome}_c{j}'] = riporto
        for indice, v in enumerate(m.proto.variables):
            if v.name not in valori:
                raise ArithmeticError('Variabile del hint mancante: ' + v.name)
            m.add_hint(m.get_int_var_from_proto_index(indice), valori[v.name])

    def risolvi(self, seme, rng, prefisso, giorno, suggerimento):
        m = self.base.clone()
        t = self.target_intero
        minimo_g = ceil(t * (1 - R.TOLLERANZA_GIORNO))
        massimo_g = floor(t * (1 + R.TOLLERANZA_GIORNO))
        restanti = R.GIORNI - giorno
        minimo = max(minimo_g, ceil(t * R.GIORNI * (1 - R.TOLLERANZA_MEDIA)) - prefisso - restanti * massimo_g)
        massimo = min(massimo_g, floor(t * R.GIORNI * (1 + R.TOLLERANZA_MEDIA)) - prefisso - restanti * minimo_g)
        if minimo > massimo:
            m.add(0 == 1)
        else:
            differenza_nonnegativa(m, self.energia, minimo, "minimo")
            differenza_nonnegativa(m, self.energia, massimo, "massimo", True)
        # L'obiettivo CP-SAT ammette coefficienti floating point. Solo l'obiettivo
        # li usa: tutti i vincoli e i confronti calorici restano interi esatti.
        obiettivo = cp_model.LinearExpr.weighted_sum(self.dev, [float(Fraction(R.BASE_INTERI ** j, self.scala)) for j in range(len(self.dev))])
        obiettivo -= cp_model.LinearExpr.weighted_sum([v[2] for v in self.voci], [rng.random() * R.PESO_CASUALE for _ in self.voci])
        m.minimize(obiettivo)
        nuovo = self.suggerisci(rng, minimo, massimo)
        if nuovo is not None:
            suggerimento = nuovo
        elif suggerimento is not None:
            energia_hint = sum(v[4] * q for v, (_, q) in zip(self.voci, suggerimento))
            if not minimo <= energia_hint <= massimo:
                suggerimento = None
        if suggerimento:
            self.completa_suggerimento(m, suggerimento, minimo, massimo)
        solver = cp_model.CpSolver()
        solver.parameters.cp_model_presolve = False
        solver.parameters.search_branching = cp_model.HINT_SEARCH
        solver.parameters.linearization_level = 0
        solver.parameters.num_search_workers = R.WORKERS
        solver.parameters.random_seed = seme
        solver.parameters.max_deterministic_time = R.MAX_DETERMINISTIC_TIME
        solver.parameters.log_to_stdout = False
        status = solver.solve(m)
        info = {"giorno": giorno, "status": solver.status_name(status), "deterministic_time": solver.deterministic_time}
        if status == cp_model.MODEL_INVALID:
            raise ValueError("CP-SAT MODEL_INVALID: " + solver.solution_info())
        if status not in [cp_model.FEASIBLE, cp_model.OPTIMAL]:
            return None, status == cp_model.INFEASIBLE, info, None, 0
        scelte = [(pasto, r, solver.value(q)) for pasto, r, s, q, _, _ in self.voci if solver.boolean_value(s)]
        hint = [(int(solver.boolean_value(v[2])), solver.value(v[3])) for v in self.voci]
        energia = sum(a * solver.value(q) for _, _, _, q, a, _ in self.voci)
        return scelte, False, info, hint, energia


def genera(catalogo, kcal, seme):
    rng = random.Random(seme)
    modello = Giornata(catalogo, kcal)
    giorni, diagnostica, suggerimento, prefisso = [], [], None, 0
    for giorno in range(1, R.GIORNI + 1):
        scelte, esaurita, info, suggerimento, energia = modello.risolvi(seme, rng, prefisso, giorno, suggerimento)
        diagnostica.append(info)
        if scelte is None:
            return None, esaurita, info, diagnostica
        giorni.append(scelte)
        prefisso += energia
    return giorni, False, None, diagnostica
