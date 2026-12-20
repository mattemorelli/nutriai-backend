"""Campo "Other" dei vincoli alimentari: testo libero -> esclusioni nel catalogo (Blocco 7, parte D).

Porta in Python il primo passo di interpreta-vincolo.js (catalogo: nomi, sinonimi, alias di
categoria, singolare/plurale, un errore di battitura). Il passo con un modello Claude NON
esiste qui: una parola che il catalogo non capisce torna come avviso, mai ignorata.

Correzioni rispetto al passo Node:
- la frase si spezza in parole e in pezzi: "olio di arachide" vale arachidi (un derivato si
  esclude con la sua fonte), "latte di cocco" NON vale latte (il cocco non e' nel catalogo:
  l'avviso nomina «cocco»);
- il testo uguale a un nome vince sulle sue varianti ("pesca" e' la pesca, non "pesce");
- il rumore della frase ("niente", "odio il", "allergico alle", "I hate") si toglie solo
  all'inizio e alla fine del pezzo;
- regola PRUDENTE: se l'esclusione e' piu' larga della parola ("cipolla cruda" toglie tutte le
  cipolle) la si applica e lo si dice con l'avviso TESTO_OTHER_ESCLUSIONE_PRUDENTE.
"""
import json
import re
import unicodedata
from pathlib import Path

from . import regole as R

DATI = json.loads((Path(__file__).parents[1] / 'dati' / 'testo-other.json').read_text())
MAX_TESTO = 200
MAX_TESTI = 10
CODICE_NON_RICONOSCIUTO = 'TESTO_OTHER_NON_RICONOSCIUTO'
CODICE_PRUDENTE = 'TESTO_OTHER_ESCLUSIONE_PRUDENTE'
CODICE_SENZA_ALIMENTI = 'VINCOLO_SENZA_ALIMENTI'
CURATI = DATI['sinonimi']
CONTENITORI = set(DATI['contenitori'])
QUALIFICATORI = set(DATI['qualificatori'])
RUMORE = set(DATI['rumore'])
PREPOSIZIONI = {'di', 'd', 'del', 'della', 'dei', 'delle', 'degli', 'dello', 'al', 'alla', 'allo', 'ai', 'alle', 'all', 'con',
                'in', 'a', 'il', 'la', 'lo', 'le', 'i', 'gli', 'un', 'uno', 'una', 'of', 'with', 'the', 'from', 'da', 'su'}
POSITIVI = [['adoro'], ['amo'], ['love'], ['like'], ['mi', 'piace'], ['mi', 'piacciono'], ['i', 'like'], ['i', 'love'], ['piace']]
SEPARATORI = re.compile(r'[,;/+&\n]+|\s+(?:e|ed|o|oppure|and|or|ne|ni|ma|but)\s+')
CONTENUTE_IN = {'carne_rossa': ['maiale'], 'latticini': ['lattosio']}  # genera.js:953
ALIMENTI_NOTI = {w for p in DATI.get('alimenti_noti', []) for w in [p]}  # cibi veri ma fuori catalogo: mai "corretti" in altri cibi
DIETE = {parola: dieta for dieta, parole in DATI.get('diete', {}).items() for parola in parole}
DIETA_NEUTRE = set(DATI.get('diete_parole_neutre', []))
NEGAZIONI = {'non', 'not', 'no', 'dont', 'don', 'isnt', 'isn', 'aren', 'arent', 'mai', 'never'}
SENZA = {'senza', 'without', 'free'}  # "senza glutine", "gluten free": il nome dice che la parola NON c'e'


def normalizza(s):
    s = unicodedata.normalize('NFD', str(s))
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').casefold()


def pulisci(s):
    s = re.sub(r"[_'’`\"().,;:!?/\\\-+&\[\]]+", ' ', normalizza(s))
    return ' '.join(s.split())


def varianti(p):
    """Singolare/plurale italiano e inglese di una parola (come interpreta-vincolo.js)."""
    v = {p}
    if len(p) < 3:
        return [p]
    radice, fine = p[:-1], p[-1]
    for f in {'a': 'ei', 'e': 'ai', 'o': 'i', 'i': 'oea'}.get(fine, ''):
        v.add(radice + f)
    if re.search(r'[cg]a$', p):
        v.add(p[:-1] + 'he')
    if re.search(r'[cg]o$', p):
        v.add(p[:-1] + 'hi')
    if re.search(r'[cg]he$', p):
        v.add(p[:-2] + 'a')
    if re.search(r'[cg]hi$', p):
        v.add(p[:-2] + 'o')
    if re.search(r'(cia|gia)$', p):
        v.add(p[:-2] + 'e')
    if p.endswith('ies'):
        v.add(p[:-3] + 'y')
    elif p.endswith('es'):
        v.update({p[:-2], p[:-1]})
    elif p.endswith('s'):
        v.add(p[:-1])
    else:
        v.add(p + 's')
        if p.endswith('y'):
            v.add(p[:-1] + 'ies')
    return [p] + sorted(v - {p})


def varianti_frase(testo):
    parole = testo.split(' ')
    out = [testo]
    visti = {testo}

    def aggiungi(x):
        if x not in visti:
            visti.add(x)
            out.append(x)
    for i, w in enumerate(parole):
        for alt in varianti(w):
            aggiungi(' '.join(parole[:i] + [alt] + parole[i + 1:]))
    tutte = [varianti(w) for w in parole]
    for k in range(1, 4):
        aggiungi(' '.join(a[min(k, len(a) - 1)] for a in tutte))
    return out


def distanza(a, b):
    """Distanza di modifica (inserimento, cancellazione, sostituzione): un refuso = 1, come interpreta-vincolo.js."""
    if abs(len(a) - len(b)) > 1:
        return 2
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            c = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c)
    return d[len(a)][len(b)]


class Trovato:
    def __init__(self, categorie=(), foods=(), prudente=False, nota=None, nessun_alimento=False):
        self.categorie = set(categorie)
        self.foods = set(foods)
        self.prudente = prudente
        self.note = [nota] if nota else []
        self.nessun_alimento = nessun_alimento
        self.incerti = set()

    def unisci(self, altro):
        self.categorie |= altro.categorie
        self.foods |= altro.foods
        self.prudente = self.prudente or altro.prudente
        self.note += [n for n in altro.note if n not in self.note]
        self.nessun_alimento = self.nessun_alimento and altro.nessun_alimento
        self.incerti |= altro.incerti
        return self

    def chiave(self):
        return (frozenset(self.categorie), frozenset(self.foods))


class Indice:
    """Nomi, sinonimi e categorie letti dalla fotografia (tabelle foods, categorie, alias_categoria, categorie_alimenti)."""

    def __init__(self, tabelle):
        self.foods = {f['id']: f for f in tabelle['foods']['righe']}
        self.categorie = {c['codice']: c for c in tabelle.get('categorie', {}).get('righe', [])}
        self.cat_per_food, self.foods_per_cat = {}, {}
        for r in tabelle['categorie_alimenti']['righe']:
            self.cat_per_food.setdefault(r['food_id'], set()).add(r['categoria'])
            self.foods_per_cat.setdefault(r['categoria'], set()).add(r['food_id'])
        self.nomi_categoria, self.alias_categoria, self.nomi_alimento = {}, {}, {}
        for codice, c in self.categorie.items():
            for nome in (codice, c.get('nome_it'), c.get('nome_en')):
                self._cat(self.nomi_categoria, nome, codice)
            for s in c.get('sinonimi') or []:
                self._cat(self.alias_categoria, s, codice)
        for a in tabelle.get('alias_categoria', {}).get('righe', []):
            self._cat(self.alias_categoria, a['alias'], a['codice'])
        for fid, f in self.foods.items():
            for nome in [f.get('name_it'), f.get('name'), f.get('name_en'), *(f.get('sinonimi') or []), *(f.get('aliases') or [])]:
                k = pulisci(nome or '')
                if k:
                    self.nomi_alimento.setdefault(k, set()).add(fid)
        self.curati = {pulisci(k): v for k, v in CURATI.items()}
        # I nomi (italiano e inglese) a parole, per "Petto di pollo" -> pollo.
        self.nomi_parole = {fid: [(lingua, pulisci(f.get(lingua) or '').split()) for lingua in ('name_it', 'name_en')] for fid, f in self.foods.items()}
        self._chiavi_refuso = None

    @property
    def chiavi_refuso(self):
        if self._chiavi_refuso is None:
            chiavi = set(self.nomi_categoria) | set(self.nomi_alimento) | set(self.alias_categoria) | set(self.curati)
            self._chiavi_refuso = set(chiavi)
            for k in chiavi:
                if ' ' not in k:
                    self._chiavi_refuso.update(varianti(k))
        return self._chiavi_refuso

    def _cat(self, mappa, nome, codice):
        k = pulisci(nome or '')
        if k and codice in self.categorie and k not in mappa:
            mappa[k] = codice

    def nome(self, fid):
        f = self.foods[fid]
        return f.get('name_it') or f.get('name')

    def cat_di(self, fid):
        return self.cat_per_food.get(fid, set())

    def contenenti(self, chiave):
        """Gli alimenti che CONTENGONO la parola nel nome, ovunque: "Petto di pollo" per "pollo", "Fegato di vitello".

        {id: certo}: certo se in un nome italiano la parola segue una preposizione ("di pollo", "alla vaniglia"),
        cioe' e' la fonte; incerto altrove ("Salt cod", "Kummel (cumino dei prati)"): si esclude lo stesso, con avviso.
        Non contano: il CONTENITORE ("Latte di mandorla" per "latte", "Almond milk" per "milk": la fonte e' un'altra),
        e il nome che dice di NON averla ("Pane senza glutine", "Gluten free bread").
        """
        k = chiave.split()
        if len(chiave) < 3 or chiave in PREPOSIZIONI or chiave in RUMORE or chiave in QUALIFICATORI or any(t in SENZA for t in k):
            return {}
        n = len(k)
        trovati = {}
        for fid, nomi in self.nomi_parole.items():
            for lingua, tk in nomi:
                for i in range(len(tk) - n + 1):
                    if tk[i:i + n] != k:
                        continue
                    if n == 1 and chiave in CONTENITORI and len(tk) > 1:
                        if (lingua == 'name_it' and i == 0 and tk[1] in PREPOSIZIONI) or (lingua == 'name_en' and i == len(tk) - 1):
                            continue
                    if (i > 0 and tk[i - 1] in SENZA) or (i + n < len(tk) and tk[i + n] == 'free'):
                        continue
                    certo = lingua == 'name_it' and i > 0 and tk[i - 1] in PREPOSIZIONI
                    trovati[fid] = trovati.get(fid, False) or certo
        return trovati

    def fratelli(self, chiave, ids, inclusivo=False):
        """I nomi che cominciano con la parola ("funghi" -> "Funghi porcini") e quelli che la contengono
        ("Petto di pollo"); "X di Y" in testa e' un'altra cosa ("latte di cocco"), salvo inclusivo."""
        tutti = set(ids)
        comuni = None
        for fid in ids:
            c = self.cat_di(fid)
            comuni = set(c) if comuni is None else comuni & c
        for nome, altri in self.nomi_alimento.items():
            if not nome.startswith(chiave + ' '):
                continue
            resto = nome[len(chiave) + 1:]
            if not inclusivo and re.match(r'^(di|d|del|della|dei|delle|al|alla|allo|ai|alle|con|in|e|ed)\b', resto):
                continue
            for fid in altri:
                if comuni and not (self.cat_di(fid) & comuni):
                    continue
                tutti.add(fid)
        return tutti

    def estendi(self, r, chiavi, incerti):
        """Aggiunge a un risultato gli alimenti che portano la parola (o una sua forma) nel nome."""
        for chiave in chiavi:
            for fid, certo in self.contenenti(chiave).items():
                if fid not in r.foods:
                    r.foods.add(fid)
                    if not certo:
                        incerti.add(fid)
        return r

    def coerenti(self, ids):
        insiemi = [self.cat_di(i) for i in ids]
        if all(not c for c in insiemi):
            return True
        primo, altri = insiemi[0], insiemi[1:]
        return any(all(x in c for c in altri) for x in primo)

    def esatto(self, chiave, livello, inclusivo=False):
        if livello == 'categoria':
            c = self.nomi_categoria.get(chiave)
            return Trovato(categorie=[c]) if c else None
        if livello == 'alias':
            c = self.alias_categoria.get(chiave)
            return Trovato(categorie=[c]) if c else None
        if livello in ('inizio', 'misto'):
            if len(chiave) < 3:
                return None
            fr = self.fratelli(chiave, [], inclusivo)
            if not fr or (livello == 'inizio' and not self.coerenti(fr)):
                return None
            return Trovato(foods=fr)
        ids = self.nomi_alimento.get(chiave)
        if not ids:
            return None
        categorie = set()
        for fid in ids:
            f = self.foods[fid]
            for nome in (f.get('name_it'), f.get('name')):
                c = self.nomi_categoria.get(pulisci(nome or ''))
                if c:
                    categorie.add(c)
        t = Trovato(categorie=categorie, foods=self.fratelli(chiave, ids, inclusivo))
        if categorie:
            t.prudente = True
            t.note.append(f'«{chiave}» e\' anche il nome di una categoria: esclusi tutti gli alimenti della categoria ({", ".join(sorted(categorie))})')
        return t

    def cerca_curato(self, chiave, incerti=None):
        v = self.curati.get(chiave)
        if v is None:
            return None
        t = Trovato(prudente=bool(v.get('prudente')), nota=v.get('nota'), nessun_alimento=bool(v.get('nessun_alimento')))
        for c in v.get('categorie', []):
            if c in self.categorie:
                t.categorie.add(c)
        for fid in v.get('alimenti', []):
            if fid in self.foods:
                t.foods.add(fid)
        for nome in v.get('cerca', []):
            r = self.cerca(pulisci(nome), curato=False, refuso=False, inclusivo=True, _inc=incerti, derivati=not v.get('senza_derivati'))
            if r:
                t.categorie |= r.categorie
                t.foods |= r.foods
        if not t.categorie and not t.foods and not t.nessun_alimento:
            return None
        if not v.get('senza_derivati'):
            self.estendi(t, varianti_frase(chiave), incerti if incerti is not None else set())
        return t

    def cerca(self, base, *, curato=True, refuso=True, inclusivo=False, _inc=None, derivati=True):
        """Cerca una frase gia' pulita. Il testo identico a un nome vince sulle sue varianti."""
        if not base:
            return None
        radice = _inc is None
        inc = set() if radice else _inc
        r = self._cerca(base, curato, refuso, inclusivo, inc, derivati)
        if r and radice:
            r.incerti |= inc & r.foods  # alimenti col la parola nel nome ma in modo non sicuro: esclusi, e lo si dice
        return r

    def _cerca(self, base, curato, refuso, inclusivo, inc, derivati):
        variantif = varianti_frase(base)
        for chiave in variantif:
            if curato:
                r = self.cerca_curato(chiave, inc)
                if r:
                    return r
            for livello in ('categoria', 'alimento', 'inizio', 'alias', 'misto'):
                r = self.esatto(chiave, livello, inclusivo)
                if r:
                    if livello == 'alimento':
                        # "cipolle" trova "Cipolle" e, con la variante "cipolla", anche "Cipolla rossa".
                        # Una variante che e' il nome di una categoria e' un altro concetto ("pesca" -> "pesce"): no.
                        for altra in variantif:
                            if altra not in self.nomi_categoria and altra not in self.alias_categoria:
                                r.foods |= self.fratelli(altra, r.foods, inclusivo)
                    # "Petto di pollo", "Succo di mela", "Fegato di vitello": la parola dentro il nome (anche per categoria).
                    self.estendi(r, [] if not derivati else [chiave, *(a for a in variantif if a not in self.nomi_categoria and a not in self.alias_categoria or _plurale_inglese(chiave, a))], inc)
                    return r
        # Nessun nome comincia con la parola: restano quelli che la contengono ("mais" -> "Farina di mais").
        r = self.estendi(Trovato(), variantif if derivati else [], inc)
        if r.foods:
            return r
        if refuso and len(base) >= 5 and ' ' not in base and not (set(varianti(base)) & ALIMENTI_NOTI):
            vicini = {n for n in self.chiavi_refuso if len(n) >= 5 and n[0] == base[0] and distanza(base, n) == 1}
            trovati = {}
            for n in sorted(vicini):
                r = self.cerca(n, curato=curato, refuso=False, inclusivo=inclusivo, _inc=inc)
                if r:
                    trovati[r.chiave()] = (n, r)
            # Un solo nome vicino: errore di battitura. Fino a tre nomi diversi: in dubbio si esclude tutto e lo si dice.
            if 1 <= len(trovati) <= 3:
                nomi = sorted(n for n, _ in trovati.values())
                unito = Trovato(nessun_alimento=True)
                for _, r in trovati.values():
                    unito.unisci(r)
                unito.prudente = True
                unito.note.append(f'«{base}» e\' stato letto come ' + ' o '.join(f'«{n}»' for n in nomi) + ' (un errore di battitura)')
                return unito
        return None


def _plurale_inglese(a, b):
    """b e' il singolare/plurale inglese di a ("almonds"/"almond"): non e' un altro concetto, anche se e' il nome di una categoria."""
    return a != b and (a + 's' == b or b + 's' == a or a + 'es' == b or b + 'es' == a
                       or (a.endswith('ies') and b == a[:-3] + 'y') or (b.endswith('ies') and a == b[:-3] + 'y'))


def _senza_rumore(tokens):
    i, j = 0, len(tokens)
    while i < j and tokens[i] in RUMORE:
        i += 1
    # "no more eggs", "non piu uova": "more" qui e' "ancora", non il frutto (che da solo resta "more").
    if 0 < i < j - 1 and tokens[i] in ('more', 'piu', 'anymore') and any(t in NEGAZIONI for t in tokens[:i]):
        i += 1
    while j > i and tokens[j - 1] in RUMORE:
        j -= 1
    return tokens[i:j]


def _positivo(tokens):
    return any(tokens[:len(p)] == p for p in POSITIVI)


def _dieta(tokens):
    """Il nome di una dieta se il pezzo e' solo quello ("sono vegano", "dieta vegana", "I am vegetarian"); altrimenti None.

    Una negazione ("non sono vegano") non e' una dieta: torna ('negata', dieta) e il pezzo resta non capito.
    """
    trovate = [DIETE[t] for t in tokens if t in DIETE]
    if len(set(trovate)) != 1 or any(t not in DIETE and t not in RUMORE and t not in DIETA_NEUTRE for t in tokens):
        return None
    return ('negata' if any(t in NEGAZIONI for t in tokens) else 'si'), trovate[0]


def _per_parola(util, indice):
    """Parola per parola, dal gruppo di parole piu' lungo. -> (Trovato|None, parole non capite)."""
    unite, non_capite, i = None, [], 0
    while i < len(util):
        for n in range(min(3, len(util) - i), 0, -1):
            r = indice.cerca(' '.join(util[i:i + n]), refuso=(n == 1))
            if r:
                if unite is None:
                    unite = Trovato(nessun_alimento=True)
                unite.unisci(r)
                i += n
                break
        else:
            non_capite.append(util[i])
            i += 1
    return unite, non_capite


def _risolvi_pezzo(pezzo, indice):
    """Un pezzo di frase -> (Trovato|None, parole non capite, note prudenti)."""
    originali = pezzo.split()
    if _positivo(originali):
        return None, [' '.join(originali)], ['sembra una cosa che ti piace, non una esclusione']
    dieta = _dieta(originali)
    if dieta and dieta[0] == 'negata':
        return None, [' '.join(originali)], []
    if dieta:
        nome = dieta[1]
        r = Trovato(categorie=R.DIETE[nome], foods=[f for f in R.FOOD_DIETA.get(nome, []) if f in indice.foods],
                    prudente=True, nota=f'interpretato come dieta {nome}: escluso quello che la dieta {nome} esclude nel profilo')
        return r, [], []
    tokens = _senza_rumore(originali)
    if not tokens:
        # Solo rumore ("nessun cibo", "no a", "niente"): non abbiamo capito nulla e lo diciamo, con la frase.
        return None, [' '.join(originali)], []
    base = ' '.join(tokens)
    r = indice.cerca(base)
    if r:
        return r, [], []
    note = []
    senza_q = [t for t in tokens if t not in QUALIFICATORI]
    if senza_q and len(senza_q) < len(tokens):
        r = indice.cerca(' '.join(senza_q))
        if r:
            tolti = ' '.join(t for t in tokens if t in QUALIFICATORI)
            r.prudente = True
            r.note.append(f'«{tolti}» non cambia l\'esclusione: abbiamo tolto tutto «{" ".join(senza_q)}», anche cotto o crudo')
            return r, [], []
        tokens = senza_q
    # "X di Y" e "Y X" (peanut oil, coconut milk): un derivato (olio, latte, farina...) si esclude con la
    # sua fonte, mai con il contenitore: "latte di cocco" non e' latte, "olio di arachide" e' arachidi.
    fonti = []
    for k in range(1, len(tokens) - 1):
        if tokens[k] in PREPOSIZIONI and ' '.join(tokens[:k]) in CONTENITORI:
            fonti.append(' '.join(t for t in tokens[k + 1:] if t not in QUALIFICATORI) or ' '.join(tokens[k + 1:]))
            break
    if not fonti and len(tokens) >= 2 and tokens[-1] in CONTENITORI and tokens[0] not in PREPOSIZIONI:
        fonti.append(' '.join(tokens[:-1]))
    for fonte in fonti:
        r = indice.cerca(fonte)
        if r:
            r.prudente = True
            r.note.append(f'«{base}» e\' stato letto come «{fonte}»: un derivato si esclude con la sua fonte')
            return r, [], []
        # "olio di semi di arachide": la fonte intera non e' un nome, ma le sue parole si'. I contenitori ("semi")
        # e le preposizioni si tolgono: ne restano le fonti vere ("arachide").
        util = [t for t in fonte.split() if t not in PREPOSIZIONI and t not in CONTENITORI and t not in RUMORE]
        unite, non_capite = _per_parola(util, indice)
        if unite is not None:
            unite.prudente = True
            unite.note.append(f'«{base}» e\' stato letto come «{" ".join(util)}»: un derivato si esclude con la sua fonte')
        return unite, non_capite or ([] if unite is not None else fonte.split()), []
    # Parola per parola, dal gruppo di parole piu' lungo ("torta di mele": torta non capita, mele si').
    util = [t for t in tokens if t not in PREPOSIZIONI and t not in RUMORE]
    unite, non_capite = _per_parola(util, indice)
    if unite is not None:
        unite.prudente = True
        unite.note.append(f'«{base}» e\' stato letto parola per parola')
    return unite, non_capite, note


def _lista_testi(testo):
    if testo is None:
        return []
    if isinstance(testo, str):
        testo = [testo]
    if not isinstance(testo, list) or any(not isinstance(t, str) for t in testo):
        raise ValueError('testo_other deve essere un testo o una lista di testi')
    testi = [t.strip() for t in testo if t.strip()]
    if len(testi) > MAX_TESTI or any(len(t) > MAX_TESTO for t in testi):
        raise ValueError(f'testo_other: al massimo {MAX_TESTI} testi di {MAX_TESTO} caratteri')
    return testi


def _semplifica(categorie, foods, indice):
    coperti = set()
    for c in categorie:
        coperti |= indice.foods_per_cat.get(c, set())
        for dentro in CONTENUTE_IN.get(c, []):
            coperti |= indice.foods_per_cat.get(dentro, set())
    return sorted(categorie), sorted(f for f in foods if f not in coperti)


def interpreta(testo, indice):
    """Testo libero -> {'categorie', 'alimenti', 'interpretazioni', 'avvisi'}; mai un errore per una parola non capita."""
    categorie, foods, interpretazioni, avvisi = set(), set(), [], []
    for originale in _lista_testi(testo):
        grezzo = normalizza(originale)
        pezzi = [p for p in (pulisci(x) for x in SEPARATORI.split(f' {grezzo} ')) if p]
        voci = []
        # Prima il testo intero, solo se e' un nome esatto: "ceci in scatola, scolati e sciacquati" non va spezzato.
        intero = indice.cerca(' '.join(_senza_rumore(pulisci(grezzo).split()))) if len(pezzi) > 1 else None
        if intero is not None and not intero.prudente:
            voci.append((pulisci(grezzo), intero, [], []))
        else:
            for p in pezzi:
                voci.append((p, *_risolvi_pezzo(p, indice)))
        for pezzo, r, non_capite, note_extra in voci:
            voce = {'testo': pezzo, 'categorie': [], 'alimenti': [], 'non_capite': non_capite, 'prudente': False}
            if r is not None:
                cs, fs = _semplifica(r.categorie, r.foods, indice)
                dubbi = sorted(indice.nome(f) for f in r.incerti & set(fs))
                if dubbi:
                    r.prudente = True
                    r.note.append(f'«{pezzo}» compare anche nel nome di: {", ".join(dubbi)} (esclusi per prudenza)')
                categorie |= set(cs)
                foods |= set(fs)
                voce.update(categorie=cs, alimenti=[{'id': f, 'nome_it': indice.nome(f)} for f in fs],
                            prudente=r.prudente, note=r.note, nessun_alimento=r.nessun_alimento and not cs and not fs)
                vuote = [c for c in cs if not indice.foods_per_cat.get(c)]
                if vuote:
                    voce['categorie_senza_alimenti'] = vuote
                    avvisi.append({'codice': CODICE_SENZA_ALIMENTI, 'testo': pezzo, 'categorie': vuote,
                                   'frase': f'Nel catalogo non ci sono alimenti con {", ".join(vuote)}: per questa scelta non c\'e\' niente da togliere.',
                                   'frase_en': f'The catalogue has no foods with {", ".join(vuote)}: there is nothing to remove for this choice.'})
                if r.prudente:
                    esclusi = [a['nome_it'] for a in voce['alimenti']]
                    avvisi.append({'codice': CODICE_PRUDENTE, 'testo': pezzo, 'categorie': cs, 'esclusi': esclusi, 'motivo': r.note,
                                   'frase': f'Per sicurezza, da «{pezzo}» abbiamo escluso: {", ".join(cs + esclusi) or "nessun alimento del catalogo"}. {" ".join(r.note)}.',
                                   'frase_en': f'To be safe, from "{pezzo}" we excluded: {", ".join(cs + esclusi) or "no food in the catalogue"}.'})
            for parola in non_capite:
                avvisi.append({'codice': CODICE_NON_RICONOSCIUTO, 'parola': parola, 'testo': pezzo,
                               'frase': f'Non abbiamo capito «{parola}»: per questa parola non abbiamo escluso nulla. Puoi sceglierla dall\'elenco.',
                               'frase_en': f'We did not understand "{parola}": nothing was excluded for this word. You can pick it from the list.'})
            interpretazioni.append(voce)
    cs, fs = _semplifica(categorie, foods, indice)
    return {'categorie': cs, 'alimenti': fs, 'interpretazioni': interpretazioni, 'avvisi': avvisi}


def indice_da_fotografia(percorso, sha256):
    import hashlib
    raw = Path(percorso).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError('SHA-256 della fotografia non corrispondente')
    return Indice(json.loads(raw)['tabelle'])


def espandi_profilo(request, indice=None):
    """Applica testo_other e i nomi alternativi dei vincoli al profilo della richiesta.

    Campo assente o vuoto e nessun vincolo con nome alternativo: la richiesta torna identica (stesso oggetto).
    Ritorna (richiesta, avvisi, interpretazioni).
    """
    from .catalogo import canonica_categoria
    profilo = request.get('profilo', {})
    testo = profilo.get('testo_other')
    vincoli = profilo.get('vincoli', [])
    canonici = [dict(v, categoria=canonica_categoria(v['categoria'])) if v.get('categoria') and canonica_categoria(v['categoria']) != v['categoria'] else v
                for v in vincoli]
    if not _lista_testi(testo) and canonici == vincoli and 'testo_other' not in profilo:
        return request, [], []
    nuovi = {k: v for k, v in profilo.items() if k != 'testo_other'}
    avvisi, interpretazioni = [], []
    if _lista_testi(testo):
        if indice is None:
            indice = indice_da_fotografia(request['fotografia'], request['fotografia_sha256'])
        esito = interpreta(testo, indice)
        avvisi, interpretazioni = esito['avvisi'], esito['interpretazioni']
        gia = {(v.get('categoria'), v.get('alimento')) for v in canonici if v.get('tipo') != 'non_gradito'}
        extra = [{'tipo': 'altro', 'severita': 'assoluto', 'origine': 'testo_other', 'categoria': c} for c in esito['categorie'] if (c, None) not in gia]
        extra += [{'tipo': 'altro', 'severita': 'assoluto', 'origine': 'testo_other', 'alimento': f} for f in esito['alimenti'] if (None, f) not in gia]
        canonici = canonici + extra
    if 'vincoli' in profilo or canonici:
        nuovi['vincoli'] = canonici
    return {**request, 'profilo': nuovi}, avvisi, interpretazioni


def avvisi_vincoli_vuoti(profilo, indice):
    """VINCOLO_SENZA_ALIMENTI per i vincoli espliciti su una categoria che la fotografia non usa (arachidi, lupini...)."""
    from .catalogo import canonica_categoria
    cs = sorted({canonica_categoria(v['categoria']) for v in profilo.get('vincoli', [])
                 if v.get('categoria') and not v.get('alimento') and v.get('origine') != 'testo_other'
                 and not (v.get('tipo') == 'non_gradito' and v.get('severita') == 'preferibile')}
                - {c for c in indice.foods_per_cat if indice.foods_per_cat[c]})
    cs = [c for c in cs if c in indice.categorie]
    return [{'codice': CODICE_SENZA_ALIMENTI, 'categorie': [c], 'testo': c,
             'frase': f'Nel catalogo non ci sono alimenti con {c}: per questa scelta non c\'e\' niente da togliere.',
             'frase_en': f'The catalogue has no foods with {c}: there is nothing to remove for this choice.'} for c in cs]
