"""Trasformazione diagnostica delle righe del proto del gradino C/D."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil, floor, gcd

from ortools.sat.python import cp_model as cp
from quadrio_gen import regole as R
from quadrio_gen.modello import proteine_minime
from rimozione_vincoli import DEFINIZIONI, letterale, rispetta

# 10.000 unità intere per punto percentuale. La stessa scala permette di
# rappresentare esattamente i margini energetici calibrati al milionesimo.
SCALA = 10**6
LIMITE_INTERO = 1 << 61
S = R.SCALA_NUTRIENTI
RIGIDI = {'scelte_utente', 'attrezzi', 'trasportabili'}
ENERGIA = {('ab.py', 256): (4, 2), ('modello.py', 234): (9, 8), ('modello.py', 244): (9, 8)}
PREFERENZE = {('modello.py', 239), ('ab.py', 270), ('ab.py', 274), ('ab.py', 278),
              ('obiettivo.py', 11), ('obiettivo.py', 24), ('obiettivo.py', 33), ('storico_ab.py', 57)}
PROPAGAZIONE = {('modello.py', 109), ('olio_minimo.py', 14),
                *(('vincoli_settimana.py', n) for n in (85, 95, 104, 110))}


@dataclass(frozen=True)
class Scarto:
    indice: int
    guardie: tuple
    termini: dict
    costante: int
    riferimento: int | dict
    riferimento_min: int
    unita: str
    divisore: int | F


class Elastico:
    def __init__(self, w, traccia, porzioni):
        self.w = w
        self.orig = w.m.proto
        self.m = w.m.clone()
        self.m.clear_objective()
        self.x = [self.m.get_int_var_from_proto_index(i) for i in range(len(self.orig.variables))]
        self.d = [(d[0], d[-1]) for p in self.orig.variables if (d := tuple(p.domain))]
        self.traccia = traccia
        self.porzioni = porzioni
        self.scores = []
        self.massimo = 0
        self.righe = []
        self.derivazioni = []
        self.preferenze = PREFERENZE
        self.ausiliari_preferenze = {j for i,o in traccia.items() if (o.file,o.linea) in PREFERENZE
                                     for j in self._ausiliario(self.orig.constraints[i],o.linea)}
        self.slack_famiglia = defaultdict(list)
        famiglie = {f for o in traccia.values() for f in o.famiglie} - RIGIDI - {DEFINIZIONI}
        self.fam = {f: self.m.new_bool_var('viola_' + f) for f in sorted(famiglie)}
        self.voci = {i: v for v in w.voci for i in (v.fattore.index, *(o.index for o in v.oli.values()))}
        self.nutrienti = defaultdict(Counter)
        self._domini_quantita()
        self.limiti = {('ab.py', 254): (F(25), 40, 1),
                       ('modello.py', 233): (proteine_minime(w.profilo), 15, 1),
                       ('modello.py', 232): (F(R.SALE_GIORNO), 200, -1),
                       ('modello.py', 243): (F(R.SALE_MEDIA * R.GIORNI), 200, -1)}
        if R.SALE_GIORNO != 5 or R.SALE_MEDIA != 5:
            raise ValueError('Sale giornaliero e medio attesi di 5 g nel contesto A–B')
        for i, o in traccia.items():
            self._riga(i, o)
        for famiglia in self.fam.values():
            self.m.add(sum(self.slack_famiglia[famiglia.index]) >= 1).only_enforce_if(famiglia)
        self.peso = self.massimo + 1
        if self.peso * len(self.fam) + self.massimo >= LIMITE_INTERO:
            raise ValueError('Obiettivo lessicografico oltre il dominio intero')
        self.m.minimize(self.peso * sum(self.fam.values()) + sum(self.scores))
        if errore := self.m.validate():
            raise ValueError(errore)

    def _deriva(self, target, calcolo):
        def assegna(punti):
            valore = calcolo(punti)
            if type(valore) is not int:
                raise ValueError(f'Ausiliario diagnostico non intero: {target.name}: {valore}')
            punti[target.index] = valore
        self.derivazioni.append(assegna)

    def _valuta(self, expr):
        flat = cp.FlatIntExpr(expr)
        termini = [(v.index,a) for v,a in zip(flat.vars,flat.coeffs,strict=True)]
        offset = flat.offset
        return lambda p: offset + sum(p[j]*a for j,a in termini)

    def _domini_quantita(self):
        for v in self.w.voci:
            q, s = self.x[v.fattore.index], self.x[v.scelta.index]
            cap = R.DIAGNOSI_FATTORE_DOMINIO
            self._dominio(q.index, cap)
            self.m.add(q <= cap * s)
            self.m.add(q >= s)
            for item in v.ricetta.oli:
                o = v.oli[item['food_id']]
                cap_o = ceil(F(str(item['grams'])) * cap * R.SCALA_OLIO / R.FATTORE_SCALA)
                self._dominio(o.index, cap_o)
            campi = {'kcal': v.nutrienti['kcal'], 'saturi_g': v.nutrienti['saturi_g'],
                     'zuccheri': self.w.quantita(v, 'free_sugar_g_100g')}
            for campo, termini in campi.items():
                for var, coeff in termini:
                    self.nutrienti[v.giorno, campo][var.index] += coeff
                    self.nutrienti[None, campo][var.index] += coeff

    def _dominio(self, i, cap):
        if tuple(self.orig.variables[i].domain) != self.d[i] or self.d[i][0] != 0 or cap < self.d[i][1]:
            raise ValueError(f'Dominio quantitativo inatteso per {self.x[i].name}')
        self.m.proto.variables[i].domain[1] = cap
        self.d[i] = (0, cap)

    def _variabile(self, limite, nome):
        if not 0 <= limite < LIMITE_INTERO:
            raise ValueError(f'Dominio CP-SAT non rappresentabile per {nome}: {limite}')
        return self.m.new_int_var(0, limite, nome)

    def _expr(self, t):
        return t.get(-1, 0) + cp.LinearExpr.weighted_sum([self.x[i] for i in t if i != -1], [a for i,a in t.items() if i != -1])

    def _max(self, t):
        return sum((a if i == -1 else max(a * self.d[i][0], a * self.d[i][1])) for i, a in t.items())

    def _togli(self, i):
        v = self.m.proto.constraints[i]
        if v.has_linear():
            v.clear_linear()
        elif v.has_lin_max():
            v.clear_lin_max()
        elif v.has_bool_or():
            v.clear_bool_or()
        else:
            raise ValueError(f'Tipo non riconosciuto nella riga {i}')
        v.enforcement_literal.clear()

    def _score(self, limite):
        s = self._variabile(limite, 'percentuale')
        self.massimo += limite
        self.scores.append(s)
        return s

    def _slack(self, diff, massimo, attivo, guardie):
        e = self._variabile(massimo, 'eccesso')
        if guardie:
            grezzo = self._variabile(massimo, 'eccesso_condizionale')
            self.m.add_max_equality(grezzo, [0, diff])
            self.m.add(e == grezzo).only_enforce_if(guardie)
        else:
            self.m.add_max_equality(e, [0, diff])
        val = self._valuta(diff)
        if guardie:
            self._deriva(grezzo, lambda p: max(0,val(p)))
        self._deriva(e, lambda p: max(0,val(p)) if all(letterale(g.index,p) for g in guardie) else 0)
        self.slack_famiglia[attivo.index].append(e)
        self.m.add(e == 0).only_enforce_if(attivo.Not())
        for g in guardie:
            self.m.add(e == 0).only_enforce_if(g.Not())
        return e

    def _statico(self, e, massimo, ref):
        if not isinstance(ref, int) or ref <= 0:
            raise ValueError(f'Denominatore statico inatteso: {ref}')
        g = gcd(SCALA, ref)
        a, b = SCALA // g, ref // g
        s = self._score(ceil(F(a * massimo, b)))
        self._deriva(s, lambda p: ceil(F(a*p[e.index],b)))
        if 2 * a * massimo + b < LIMITE_INTERO:
            self.m.add_linear_constraint(s * b - a * e, 0, b - 1)
            return
        # Si spezza lo scarto in quoziente e resto per tenere le moltiplicazioni esatte.
        q = self._variabile(massimo // b, 'quoziente')
        r = self._variabile(b - 1, 'resto')
        t = self._variabile(a, 'percentuale_resto')
        self._deriva(q, lambda p: p[e.index]//b)
        self._deriva(r, lambda p: p[e.index]%b)
        self._deriva(t, lambda p: ceil(F(a*p[r.index],b)))
        self.m.add(e == b * q + r)
        self.m.add_linear_constraint(t * b - a * r, 0, b - 1)
        self.m.add(s == a * q + t)

    def _misura(self, i, termini, costante, ref, rmin, unita, divisore, attivo, lit):
        massimo = self._max(termini) + costante
        if massimo <= 0:
            return
        e = self._slack(self._expr(termini) + costante, massimo, attivo, lit)
        if isinstance(ref, dict):
            cap_r = max(rmin, self._max(ref))
            denom = self._variabile(cap_r, 'riferimento')
            self.m.add_max_equality(denom, [rmin, self._expr(ref)])
            val_ref = self._valuta(self._expr(ref))
            self._deriva(denom, lambda p: max(rmin,val_ref(p)))
            cap_s = ceil(F(SCALA * massimo, rmin))
            if cap_s * cap_r >= LIMITE_INTERO:
                raise ValueError('Denominatore dinamico oltre la precisione intera')
            s = self._score(cap_s)
            prodotto = self._variabile(cap_s * cap_r, 'scarto_normalizzato')
            self._deriva(s, lambda p: ceil(F(SCALA*p[e.index],p[denom.index])))
            self._deriva(prodotto, lambda p: p[s.index]*p[denom.index])
            self.m.add_multiplication_equality(prodotto, [s, denom])
            self.m.add(prodotto >= SCALA * e)
            self.m.add(prodotto < SCALA * e + denom)
        else:
            self._statico(e, massimo, ref)
        self.righe.append(Scarto(i, tuple(g.index for g in lit), termini, costante, ref, rmin, unita, divisore))

    def _riga(self, i, o):
        fonte = (o.file, o.linea)
        c = self.orig.constraints[i]
        if fonte in PREFERENZE:
            self._togli(i)
            return
        if set(o.famiglie) <= RIGIDI | {DEFINIZIONI}:
            return
        if fonte in PROPAGAZIONE or len(o.famiglie) > 1:
            self.m.proto.constraints[i].enforcement_literal.extend(
                self.fam[f].Not().index for f in o.famiglie if f in self.fam)
            return
        a = self.fam[o.famiglie[0]]
        lit = [self.x[g] if g >= 0 else self.x[-g - 1].Not() for g in c.enforcement_literal]
        if fonte in ENERGIA:
            self._togli(i)
            self._energia(i, o, a, lit)
            return
        if c.has_bool_or():
            valori = {self.d[g if g >= 0 else -g-1] for g in c.bool_or.literals}
            if any(p != q for p, q in valori):
                raise ValueError(f'OR non costante nella famiglia {o.famiglie}: {fonte}')
            if any(letterale(g, [p for p, _ in self.d]) for g in c.bool_or.literals):
                return
            self._togli(i)
            self._misura(i, {}, 1, 1, 1, 'volte', 1, a, lit)
            return
        if not c.has_linear() or len(c.linear.domain) != 2:
            raise ValueError(f'Vincolo elastico non rappresentato: {fonte} {str(c)[:180]}')
        self._togli(i)
        t = dict(zip(c.linear.vars, c.linear.coeffs, strict=True))
        for segno, limite in zip((-1, 1), c.linear.domain):
            if limite in (cp.INT_MIN, cp.INT_MAX):
                continue
            if fonte in self.limiti:
                L, m, verso = self.limiti[fonte]
                if L <= 0:
                    raise ValueError(f'Limite nutrizionale non positivo a {fonte}: {L}')
                ref, unita, scala = int(L*S), 'g', S
                nuovo = L * F(S * (SCALA + verso * m), SCALA)
                nuovo = ceil(nuovo) if verso > 0 else floor(nuovo)
                if verso != -segno or (nuovo - limite) * segno > 0:
                    raise ValueError(f'Margine ridotto a {fonte}: {limite} -> {nuovo}')
                limite = nuovo
            else:
                ref, unita, scala = self._riferimento(o, fonte, t, limite, segno)
            self._misura(i, {j: segno*b for j,b in t.items()}, -segno*limite,
                         ref, 1, unita, scala, a, lit)

    def _riferimento(self, o, fonte, t, limite, segno):
        f = o.famiglie[0]
        if f in ('calorie', 'calorie_media', 'tempo', 'micronutrienti'):
            if limite <= 0:
                raise ValueError(f'Limite {f} non positivo a {fonte}: {limite}')
            unita = {'calorie':'kcal', 'calorie_media':'kcal', 'tempo':'min', 'micronutrienti':'mg'}[f]
            return limite, unita, 1 if f == 'tempo' else S
        if f == 'frutta_verdura':
            return max(limite, 200*S), 'g', S
        if f in ('olio', 'pane', 'sicurezza_lino'):
            if f == 'olio':
                scala, gruppo = R.SCALA_OLIO, 'olio'
            elif f == 'pane':
                scala, gruppo = limite // R.PANE_GIORNO, 'pane'
            else:
                scala, gruppo = limite // 15, 'frutta_secca'
            ref = max(limite, ceil(F(str(self.porzioni[gruppo]['grammi'])) * scala))
            return ref, 'g', scala
        if f == 'olio_minimo':
            v = next(self.voci[i] for i in t if i in self.voci)
            den = sum(F(str(x['grams'])) for x in v.ricetta.oli).denominator
            scala = R.SCALA_OLIO * den
            return ceil(F(str(self.porzioni['olio']['grammi'])) * scala), 'g', scala
        if f == 'porzioni' and fonte[1] != 98:
            v = next(self.voci[i] for i in t if i in self.voci)
            if fonte[1] in (143, 144):
                _, den, lo, hi = self.w._massa_cache[v.ricetta.riga['id']]
                ref = lo if segno < 0 else hi
                return ref, 'g', R.FATTORE_SCALA * den
            if fonte[1] == 128:
                return max(limite, ceil(F(str(self.porzioni['olio']['grammi'])) * R.SCALA_OLIO)), 'g', R.SCALA_OLIO
            if fonte[1] == 135:
                a = t[v.fattore.index]
                pasta = next(F(str(x['grams'])) for x in v.ricetta.ingredienti
                             if self.w.catalogo.classificazione[x['food_id']]['gruppo'] == 'pasta_riso')
                scala = F(a * R.FATTORE_SCALA, 1) / pasta
                return max(limite, ceil(F(str(self.porzioni['pasta_riso']['grammi'])) * scala)), 'g', scala
            if fonte[1] in (96, 97, 113):
                # Il fattore è convertito in g della medesima portata. Nella
                # percentuale il fattore di conversione si semplifica.
                scala = F(R.FATTORE_SCALA, 1) / v.ricetta.peso
                if fonte[1] == 113:
                    ref = {j: int(-a) for j,a in t.items() if a < 0}
                else:
                    ref = abs(t.get(v.scelta.index, 0))
                    if not ref:
                        raise ValueError(f'Porzione con tetto zero a {fonte}: {v.ricetta.riga["id"]}')
                return ref, 'g', scala
            raise ValueError(f'Riga di porzione inattesa: {fonte}')
        conteggi = {'amido_unico','avanzi_giorni_senza_cucina','carni_trasformate',
                    'ingrediente_giornaliero','modelli','porzioni','quote','ripetizioni',
                    'spuntini','tecnica_feriali','varieta_giornaliera','varieta_settimanale',
                    'zuccheri_liberi','piatti_occasionali','voto_salute'}
        if f not in conteggi:
            raise ValueError(f'Unità non classificata a {fonte}: {f}')
        if segno > 0 and fonte in {('vincoli_settimana.py', 53), ('vincoli_settimana.py', 54), ('modello.py', 204)}:
            ref = {j: -a for j,a in t.items() if a < 0}
            if limite > 0:
                ref[-1] = limite
            return ref, 'portate', 1
        return max(abs(limite), 1), 'volte' if f in ('quote','ripetizioni','varieta_settimanale','varieta_giornaliera') else 'portate', 1

    def _energia(self, i, o, fam, lit):
        if lit:
            raise ValueError(f'Guardie inattese per il limite di energia: {o.file}:{o.linea}')
        fattore, ppm = ENERGIA[o.file, o.linea]
        giorno = None if o.linea == 244 else o.giorno
        if giorno is None and o.linea != 244:
            raise ValueError('Giorno mancante nel limite energetico')
        e = dict(self.nutrienti[giorno, 'kcal'])
        x = {j: fattore*a for j,a in self.nutrienti[giorno, 'zuccheri' if fattore == 4 else 'saturi_g'].items()}
        if any(a < 0 or a and not e.get(j) for j,a in x.items()) or min(e.values()) < 0:
            raise ValueError('Contributi incompatibili con la normalizzazione a energia zero')
        massimo = self._max(e)
        limite, margine = 100000 - ppm, F(100000 - ppm, SCALA)
        quota = self._variabile(self._max(x), 'kcal_nutriente')
        self.m.add(quota == self._expr(x))
        hi = self._variabile(massimo // SCALA, 'energia_quoziente')
        lo = self._variabile(SCALA - 1, 'energia_resto')
        self.m.add(self._expr(e) == SCALA*hi + lo)
        quota_lo = self._variabile(limite, 'soglia_resto')
        self.m.add_division_equality(quota_lo, limite*lo, SCALA)
        self._slack(quota - limite*hi - quota_lo, self._max(x), fam, [])
        massimo_pct = max(0, ceil(max(F(a,e[j]) for j,a in x.items() if a) * SCALA) - limite)
        punteggio = self._score(massimo_pct)
        rapporto = self.m.new_int_var(limite, limite+massimo_pct, 'rapporto_nutriente_energia')
        self.m.add(rapporto == limite+punteggio)
        prod_hi = self._variabile((limite+massimo_pct) * (massimo // SCALA), 'prodotto_energia_quoziente')
        prod_lo = self._variabile((limite+massimo_pct) * (SCALA-1), 'prodotto_energia_resto')
        prod_lo_q = self._variabile(limite+massimo_pct, 'prodotto_energia_riporto')
        self.m.add_multiplication_equality(prod_hi, [rapporto, hi])
        self.m.add_multiplication_equality(prod_lo, [rapporto, lo])
        self.m.add_division_equality(prod_lo_q, prod_lo, SCALA)
        self.m.add(prod_hi + prod_lo_q >= quota)
        scarto = self.m.new_bool_var('scarto_energetico_positivo')
        self.m.add(punteggio == 0).only_enforce_if(scarto.Not())
        self.m.add(punteggio > 0).only_enforce_if(scarto)
        # (rapporto - 1) * E < SCALA * quota se si paga una unità in più.
        prev_q = self.m.new_int_var(-1, limite+massimo_pct, 'prodotto_precedente_riporto')
        prev_r = self._variabile(SCALA-1, 'prodotto_precedente_resto')
        self.m.add(prod_lo - lo == SCALA*prev_q + prev_r)
        self.m.add(prod_hi - hi + prev_q < quota).only_enforce_if(scarto)
        ev = self._valuta(self._expr(e))
        xv = self._valuta(self._expr(x))
        # La derivazione dello slack, già registrata, richiede quota/hi/lo.
        self.derivazioni.insert(len(self.derivazioni)-1, lambda p: p.__setitem__(quota.index,xv(p)))
        self.derivazioni.insert(len(self.derivazioni)-1, lambda p: p.__setitem__(hi.index,ev(p)//SCALA))
        self.derivazioni.insert(len(self.derivazioni)-1, lambda p: p.__setitem__(lo.index,ev(p)%SCALA))
        self.derivazioni.insert(len(self.derivazioni)-1, lambda p: p.__setitem__(quota_lo.index,limite*p[lo.index]//SCALA))
        self._deriva(punteggio, lambda p: max(0,ceil(F(SCALA*xv(p),ev(p)))-limite) if ev(p)>0 else 0)
        self._deriva(rapporto, lambda p: limite+p[punteggio.index])
        self._deriva(prod_hi, lambda p: p[rapporto.index]*p[hi.index])
        self._deriva(prod_lo, lambda p: p[rapporto.index]*p[lo.index])
        self._deriva(prod_lo_q, lambda p: p[prod_lo.index]//SCALA)
        self._deriva(scarto, lambda p: int(p[punteggio.index]>0))
        self._deriva(prev_q, lambda p: (p[prod_lo.index]-p[lo.index])//SCALA)
        self._deriva(prev_r, lambda p: (p[prod_lo.index]-p[lo.index])%SCALA)
        # Con E=0 anche X=0 e il ramo scarto positivo non può attivarsi.
        diff = {j: x.get(j, 0) * margine.denominator - e.get(j, 0) * margine.numerator for j in x.keys() | e.keys()}
        self.righe.append(Scarto(i, (), diff, 0, {j:a*margine.denominator for j,a in e.items()}, 1,
                                 'kcal', S * margine.denominator))

    def risultato(self, punti):
        val = lambda t: sum((1 if j == -1 else punti[j])*a for j,a in t.items())
        gruppi = defaultdict(list)
        for r in self.righe:
            if not all(letterale(g, punti) for g in r.guardie):
                continue
            e = val(r.termini) + r.costante
            if e <= 0:
                continue
            ref = max(r.riferimento_min, val(r.riferimento)) if isinstance(r.riferimento, dict) else r.riferimento
            o = self.traccia[r.indice]
            gruppi[o.famiglie[0]].append({'fonte': f'{o.file}:{o.linea}', 'tipo': 'b', 'indice_proto': r.indice, 'regola': list(o.regole),
                                         'giorno': o.giorno, 'pasto': o.pasto, 'piatto': o.piatto,
                                         'unita': r.unita, 'assoluto': float(F(e)/r.divisore),
                                         'percento': float(F(100*e, ref))})
        fam_attive = {k for k,b in self.fam.items() if punti[b.index]}
        if fam_attive != set(gruppi):
            raise ValueError(f'Famiglie dichiarate e ricalcolate diverse: {fam_attive ^ set(gruppi)}')
        score = sum(punti[s.index] for s in self.scores)
        return dict(gruppi), score, len(fam_attive)*self.peso+score

    def hint_originale(self, punti):
        # La trasformazione rimuove alcune righe usate solo per le preferenze.
        # I valori delle variabili di decisione costituiscono l'hint; CP-SAT
        # inizializza gli ausiliari delle preferenze dal modello originale.
        omesse = {i for k,o in self.traccia.items() if (o.file,o.linea) in PREFERENZE
                  for i in self._ausiliario(self.orig.constraints[k], o.linea)}
        residui = [k for k,o in self.traccia.items() if (o.file,o.linea) not in PREFERENZE
                   and not rispetta(self.orig.constraints[k], punti)]
        fuori = [i for i,d in enumerate(self.orig.variables) if i not in omesse
                 and not any(lo <= punti[i] <= hi for lo,hi in zip(d.domain[::2],d.domain[1::2]))]
        if residui or fuori:
            raise ValueError(f'Scarto zero ma candidato divergente dal proto originale: righe {residui[:5]}, domini {fuori[:5]}')
        original = self.w.m.clone()
        original.clear_objective()
        for i,v in enumerate(self.orig.variables):
            if i not in omesse and len(v.domain) == 2 and v.domain[0] != v.domain[1]:
                original.add_hint(original.get_int_var_from_proto_index(i), punti[i])
        return original

    def _ausiliario(self, c, linea):
        if c.has_lin_max():
            return tuple(c.lin_max.target.vars)
        if c.has_linear():
            return [j for j in c.linear.vars if self.orig.variables[j].name.startswith(('deficit_', 'AI_', 'zuccheri5_'))]
        raise ValueError(f'Ausiliario di preferenza inatteso alla riga {linea}')
