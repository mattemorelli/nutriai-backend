# -*- coding: utf-8 -*-
"""Estrae le ricette dai file scaricati (grezzi/) in dati/ricette.json.
Uso: python3 -I estrai.py <cartella ricette-fonti>
Fonti: granita (CSV Zenodo), artusi (Gutenberg 59047), focolare (65179), genovese (51857).
Le ricette in prosa passano per lessico.estrai_ingredienti (nomi canonici).
"""
import csv, glob, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessico as L

SNIP = {}  # id ricetta -> {canonico: contesto}  (solo in grezzi/, non committato)


def ing_(idr, testo):
    sn = {}
    r = L.estrai_ingredienti(testo, sn)
    SNIP[idr] = sn
    return r

BASE = sys.argv[1]
G = os.path.join(BASE, "grezzi")


def granita():
    f = glob.glob(os.path.join(G, "zen-granita/x/*/foods/CSV/recipes.csv"))[0]
    cats = {"First Course": "primo", "Second Course": "secondo", "Starter": "antipasto",
            "Complete Meal": "piatto unico", "Savoury Cake": "torta salata"}
    prep = {}
    pf = glob.glob(os.path.join(G, "zen-granita/x/*/foods/CSV/preparations.csv"))[0]
    for r in list(csv.reader(open(pf, encoding="utf-8-sig"), delimiter=";"))[1:]:
        prep[r[0]] = r[0]
    rows = list(csv.reader(open(f, encoding="utf-8-sig"), delimiter=";"))[1:]
    out = []
    for x in rows:
        if not x[0]:
            continue
        ing, ing_raw = [], []
        for k in range(18):
            n = x[8 + 3 * k].strip()
            if n:
                ing_raw.append(n)
                c = L.ENG.get(n) or L.ENG.get(n + " ") or L.ENG.get(n.title()) or L.ENG.get(n.capitalize())
                ing.append(c if c else "?" + n)
        metodi = [x[62 + 3 * k].strip() for k in range(5) if len(x) > 62 + 3 * k and x[62 + 3 * k].strip()]
        out.append({"fonte": "granita", "id": "granita-%s" % x[1], "numero": int(x[1]), "titolo": x[0],
                    "categoria": cats.get(x[3], x[3]), "costo": x[5], "difficolta": x[6],
                    "tempo_min": int(x[7]) if x[7].isdigit() else None, "metodi_cottura": metodi,
                    "ingredienti_originali": ing_raw, "ingredienti": list(dict.fromkeys(ing))})
    return out


SEZ_ARTUSI = {  # intestazione -> categoria (usata per i menu e per la classificazione)
    "BRODI, GELATINA E SUGHI": "brodo", "MINESTRE IN BRODO": "minestra in brodo",
    "MINESTRE ASCIUTTE E DI MAGRO": "minestra asciutta", "PRINCIPII": "antipasto", "SALSE": "salsa",
    "UOVA": "uova", "PASTE E PASTELLE": "pasta/pastella", "RIPIENI": "ripieno", "FRITTI": "fritto",
    "LESSO": "lesso", "TRAMESSI": "tramesso", "UMIDI": "umido", "RIFREDDI": "rifreddo",
    "ERBAGGI E LEGUMI": "erbaggi", "PASTA FROLLA": "dolce", "PIATTI DI PESCE": "pesce",
    "ARROSTI": "arrosto", "PASTICCERIA": "dolce", "TORTE E DOLCI AL CUCCHIAIO": "dolce",
    "SIROPPI": "bevanda/sciroppo", "CONSERVE": "conserva", "LIQUORI": "liquore", "GELATI": "gelato",
    "COSE DIVERSE": "varie",
}


def artusi(path):
    L_ = open(path, encoding="utf-8").read().split("\n")
    a = next(i for i, l in enumerate(L_) if l.strip() == "BRODI, GELATINA E SUGHI")
    b = next(i for i, l in enumerate(L_) if l.strip() == "APPENDICE" and i > a)
    # intestazioni di sezione
    sez = {}
    for i in range(a, b):
        s = L_[i].strip()
        if s in SEZ_ARTUSI and (s != "PRINCIPII" or True):
            sez[i] = SEZ_ARTUSI[s]
    heads = []
    exp = 1
    for i in range(a, b):
        m = re.match(r"^(\d{1,3})\. (\S.*)$", L_[i])
        if m and int(m[1]) == exp and len(m[2]) < 90:
            heads.append((i, exp, m[2].strip()))
            exp += 1
    out = []
    corr = None
    sezioni_ord = sorted(sez.items())
    for k, (i, n, t) in enumerate(heads):
        fine = heads[k + 1][0] if k + 1 < len(heads) else b
        # taglia a eventuale intestazione di sezione dentro il corpo
        for si, _ in sezioni_ord:
            if i < si < fine:
                fine = si
                break
        cat = None
        for si, c in sezioni_ord:
            if si < i:
                cat = c
        corpo = "\n".join(L_[i + 1:fine])
        ing = ing_("artusi-%d" % n, t + " . " + corpo)
        out.append({"fonte": "artusi", "id": "artusi-%d" % n, "numero": n, "titolo": t, "categoria": cat,
                    "ingredienti": ing, "n_caratteri": len(corpo)})
    return out


def focolare(path):
    L_ = open(path, encoding="utf-8").read().split("\n")
    fine_gen = next(i for i, l in enumerate(L_) if l.strip() == "INDICE ALFABETICO")
    cap = None
    heads = []
    caps = {}
    for i, l in enumerate(L_[:fine_gen]):
        s = l.strip()
        if s.startswith("CAPITOLO"):
            cap = s
        m = re.match(r"^(\d{1,3})\. =(.+?)\.?=\s*(.*)$", l)
        if m:
            heads.append((i, int(m[1]), m[2].strip(), cap))
    out = []
    for k, (i, n, t, cp) in enumerate(heads):
        f = heads[k + 1][0] if k + 1 < len(heads) else fine_gen
        # il capitolo seguente non fa parte del corpo
        for j in range(i + 1, f):
            if L_[j].strip().startswith("CAPITOLO"):
                f = j
                break
        corpo = "\n".join(L_[i:f])
        rid = "focolare-%03d" % (k + 1)
        out.append({"fonte": "focolare", "id": rid,
                    "numero": n, "titolo": t, "categoria": None, "capitolo": cp,
                    "ingredienti": ing_(rid, t + " . " + corpo)})
    return out


def genovese(path):
    L_ = open(path, encoding="utf-8").read().split("\n")
    a = next(i for i, l in enumerate(L_) if l.strip() == "PREPARAZIONI")
    fine_gen = next(i for i, l in enumerate(L_) if l.strip() == "INDICE" and i > a)
    sezioni = {i: L_[i].strip() for i in range(a, fine_gen)
               if re.match(r"^[A-ZÀ-Ü ,\.']{6,}$", L_[i].strip()) and L_[i].strip().endswith(".")}
    heads = []
    for i in range(a, fine_gen):
        m = re.match(r"^=(\d{1,3})\. (.+?)\.?=\s*(.*)$", L_[i])
        if m:
            heads.append((i, int(m[1]), m[2].strip()))
    out = []
    for k, (i, n, t) in enumerate(heads):
        f = heads[k + 1][0] if k + 1 < len(heads) else fine_gen
        sec = None
        for si, s in sorted(sezioni.items()):
            if si < i:
                sec = s
            elif si < f:
                f = si
                break
        corpo = "\n".join(L_[i:f])
        out.append({"fonte": "genovese", "id": "genovese-%d" % n, "numero": n, "titolo": t,
                    "categoria": sec, "ingredienti": ing_("genovese-%d" % n, t + " . " + corpo)})
    return out


if __name__ == "__main__":
    tutte = granita()
    tutte += artusi(os.path.join(G, "gut-59047/artusi.txt"))
    tutte += focolare(os.path.join(G, "gut-65179/t.txt"))
    tutte += genovese(os.path.join(G, "gut-51857/t.txt"))
    os.makedirs(os.path.join(BASE, "dati"), exist_ok=True)
    json.dump(tutte, open(os.path.join(BASE, "dati/ricette.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(SNIP, open(os.path.join(BASE, "grezzi/snippets.json"), "w", encoding="utf-8"), ensure_ascii=False)
    from collections import Counter
    print(Counter(r["fonte"] for r in tutte))
    print("senza ingredienti:", Counter(r["fonte"] for r in tutte if not r["ingredienti"]))
