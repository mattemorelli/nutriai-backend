# -*- coding: utf-8 -*-
"""Abbinamenti fra piatti dello stesso pasto (fase 3, punto 12), sui piani veri del banco.
Uso: python3 -I ricette-fonti/script/pasti.py   (legge banco/risultati/*/risultati.json, scrive dati/pasti-*.csv e stampa i conteggi)
Per ogni pranzo/cena con almeno 2 piatti fra primo/secondo/contorno guarda ogni coppia di piatti.
Segnali (tutti calcolati con le famiglie di dati/famiglie-ingredienti.csv e con punteggio.Base):
  stessa_famiglia   i due piatti hanno la stessa famiglia "portante" (>= 25% dei grammi principali; cipolla/carota/sedano escluse: sono soffritto)
  stesso_gruppo     stesso gruppo proteico (legumi+legumi, pesce+pesce, ...) nei due piatti
  due_amidi         entrambi i piatti hanno >= 50 g di amido pesante (pasta, riso, patata, polenta, cereali in chicco), pane escluso
  pane_amido        un piatto e' pane (>= 50 g) e l'altro ha un amido pesante (solo informativo)
  pesce_formaggio   un piatto e' pesce e l'altro ha >= 20 g di formaggio/ricotta/panna
  coppia_rara       una coppia di famiglie portanti fra i due piatti e' RARA (atteso >= 2, osservato 0 nelle ricette)
                    e non compare nemmeno nei menu dell'Artusi (menu-coppie-ingredienti.csv)
"""
import csv, glob, hashlib, itertools, json, os, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punteggio as P

FONDO = {"cipolla", "carota", "sedano", "porro"}
AMIDI = {"pasta", "riso", "patata", "polenta", "cereali_chicco"}
FORMAGGI = {"formaggio_stagionato", "formaggio_molle", "ricotta", "panna_mascarpone"}
SLOT = {"primo", "secondo", "contorno"}


def carica_menu(base):
    m = {}
    with open(os.path.join(P.DATI, "menu-coppie-ingredienti.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            a, b = base.famiglia(r["food_a"])[0], base.famiglia(r["food_b"])[0]
            if a != b:
                k = tuple(sorted((a, b)))
                m[k] = max(m.get(k, 0), int(r["n_menu"]))
    return m


def profilo(base, piatto):
    ing = [(i["food_id"], i["grammi"]) for i in piatto["ingredienti"]]
    fam = base.famiglie_piatto(ing)
    tot = sum(fam.values()) or 1.0
    portanti = {f for f, g in fam.items() if g / tot >= 0.25 and f not in FONDO}
    return {"fam": fam, "portanti": portanti, "gruppo": piatto.get("gruppo_proteico"),
            "amido": sum(g for f, g in fam.items() if f in AMIDI), "pane": fam.get("pane", 0.0),
            "formaggio": sum(g for f, g in fam.items() if f in FORMAGGI)}


def segnali(base, menu, X, Y, sl=''):
    s = []
    com = X["portanti"] & Y["portanti"]
    if com:
        s.append(("stessa_famiglia", "|".join(sorted(com))))
    if X["gruppo"] and X["gruppo"] == Y["gruppo"]:
        # un contorno col gruppo 'legumi' e' quasi sempre 'Patate e fagiolini' (fagiolini = categoria legumi nel DB): solo informativo
        s.append(("stesso_gruppo" if "contorno" not in sl else "gruppo_da_contorno", X["gruppo"]))
    if X["amido"] >= 50 and Y["amido"] >= 50:
        s.append(("due_amidi", ""))
    if (X["pane"] >= 50 and Y["amido"] >= 50) or (Y["pane"] >= 50 and X["amido"] >= 50):
        s.append(("pane_amido", ""))
    if (X["gruppo"] == "pesce" and Y["formaggio"] >= 20) or (Y["gruppo"] == "pesce" and X["formaggio"] >= 20):
        s.append(("pesce_formaggio", ""))
    rare = []
    for a in X["portanti"]:
        for b in Y["portanti"]:
            if a != b:
                c = base.valuta_coppia(a, b)
                if c["classe"] == "rara" and menu.get(tuple(sorted((a, b))), 0) == 0:
                    rare.append("%s+%s (atteso %.1f)" % (c["a"], c["b"], c["atteso"]))
    if rare:
        s.append(("coppia_rara", "; ".join(sorted(rare))))
    return s


def piani(cartelle):
    visti = set()
    for d in cartelle:
        r = json.load(open(os.path.join(P.RADICE, "banco", "risultati", d, "risultati.json"), encoding="utf-8"))
        for g in r["generazioni"]:
            giorni = g["piano"].get("giorni")
            if not giorni:
                continue
            h = hashlib.md5(json.dumps([g["profilo"]] + [[[y["dish_id"] for y in pa["piatti"]] for pa in dd["pasti"]]
                                                           for dd in giorni]).encode()).hexdigest()
            if h in visti:
                continue
            visti.add(h)
            yield d, g["profilo"], g["seme"], giorni


def analizza(nome, cartelle, base, menu):
    pasti_tot = 0
    n_piani = 0
    comb = defaultdict(lambda: Counter())     # (segnale, slotcoppia, descrizione) -> {"pasti": n, "piani": set}
    piani_con = defaultdict(set)
    pasti_con = defaultdict(int)
    viol_pasto = Counter()                    # n pasti con almeno un segnale (per segnale)
    esempi = defaultdict(Counter)
    pasti_per_segnale = defaultdict(set)
    pasti_scope = 0
    pasti_almeno_uno = set()
    for d, prof, seme, giorni in piani(cartelle):
        n_piani += 1
        for dd in giorni:
            for pa in dd["pasti"]:
                if pa["tipo"] not in ("pranzo", "cena"):
                    continue
                dishes = [p for p in pa["piatti"] if p["slot"] in SLOT]
                if len(dishes) < 2:
                    continue
                pasti_scope += 1
                chiave_pasto = (d, prof, seme, dd["giorno"], pa["id"])
                pr = [profilo(base, p) for p in dishes]
                for (i, X), (j, Y) in itertools.combinations(list(enumerate(dishes)), 2):
                    sl = "+".join(sorted((X["slot"], Y["slot"]), key=["primo", "secondo", "contorno"].index))
                    for sig, det in segnali(base, menu, pr[i], pr[j], sl):
                        nomi = " / ".join(sorted((X["nome"], Y["nome"])))
                        esempi[(sig, sl)][(nomi, det)] += 1
                        pasti_per_segnale[(sig, sl)].add(chiave_pasto)
                        pasti_per_segnale[(sig, "tutte")].add(chiave_pasto)
                        piani_con[(sig, sl)].add((d, prof, seme))
                        piani_con[(sig, "tutte")].add((d, prof, seme))
                        if sig not in ("pane_amido", "gruppo_da_contorno"):
                            pasti_almeno_uno.add(chiave_pasto)
    return {"nome": nome, "n_piani": n_piani, "pasti_scope": pasti_scope, "esempi": esempi,
            "pasti": {k: len(v) for k, v in pasti_per_segnale.items()},
            "piani": {k: len(v) for k, v in piani_con.items()}, "almeno_uno": len(pasti_almeno_uno),
            "pasti_set": pasti_per_segnale, "almeno_uno_set": pasti_almeno_uno}


def main():
    base = P.Base(); menu = carica_menu(base)
    rdir = os.path.join(P.RADICE, "banco", "risultati")
    attuali = ["2026-12-06-1152", "2026-12-06-1204", "2026-12-06-1215"]
    novembre = [os.path.basename(x) for x in sorted(glob.glob(rdir + "/2026-11-0[56]-*")) if
                os.path.exists(x + "/risultati.json") and os.path.basename(x) in
                ("2026-11-05-2223", "2026-11-06-0033", "2026-11-06-0057", "2026-11-06-1141")]
    ris = [analizza("attuale (12-06, generatore due fasi)", attuali, base, menu),
           analizza("novembre (2H, generatore precedente)", novembre, base, menu)]
    righe = []
    for R in ris:
        print("==", R["nome"], "| piani distinti", R["n_piani"], "| pranzi/cene con >=2 piatti", R["pasti_scope"],
              "| con almeno un segnale (pane_amido escluso)", R["almeno_uno"])
        for sig in ("stessa_famiglia", "stesso_gruppo", "gruppo_da_contorno", "due_amidi", "pane_amido", "pesce_formaggio", "coppia_rara"):
            for sl in ("primo+secondo", "secondo+contorno", "primo+contorno", "contorno+contorno", "tutte"):
                n = R["pasti"].get((sig, sl), 0)
                if n:
                    print("  %-16s %-18s pasti %4d  piani %3d" % (sig, sl, n, R["piani"].get((sig, sl), 0)))
        for (sig, sl), c in R["esempi"].items():
            for (nomi, det), n in c.items():
                righe.append({"set": R["nome"].split(" ")[0], "segnale": sig, "coppia_slot": sl, "piatti": nomi,
                              "dettaglio": det, "pasti": n})
    righe.sort(key=lambda r: (r["set"], r["segnale"], -r["pasti"]))
    out = os.path.join(P.DATI, "pasti-combinazioni.csv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["set", "segnale", "coppia_slot", "piatti", "dettaglio", "pasti"])
        w.writeheader(); w.writerows(righe)
    print("scritto", out, len(righe), "righe")
    return ris


if __name__ == "__main__":
    main()
