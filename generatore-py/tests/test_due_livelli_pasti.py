"""BLOCCO R7 PARTE2 punto7: test permanente di validità per "ancora
precomposta" (pasti.py/genera_ancore, livello_a.py elastica=ancora_
precomposta - in realtà parametro `ancora_precomposta`).

Per ognuno dei 7 piani veri: ogni pasto di colazione/spuntino deve
comparire nell'elenco generato da genera_pasti() per quel profilo/
casella; per pranzo/cena, il piatto "ancora" (il primo proteico con
base_amidacea, o il secondo) deve comparire nell'elenco di
genera_ancore(), e ogni accompagnamento (primo non proteico, contorno
base/pane/verdura) deve essere ammesso dalla tabella CATEGORIA_ANCORA
per quell'ancora. Deve dare 0 mancanti. Se ne manca anche uno:
FERMARSI e scrivere il caso in notte.md, non correggere da solo.
"""
import hashlib
import json
from pathlib import Path
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli import pasti
from quadrio_gen.due_livelli.livello_a import _livelli_olio
from quadrio_gen.metadati import minuti_pasto, pranzo_fuori_il
from quadrio_gen.modello import genera as genera_vecchio
from quadrio_gen.formato import piano as formato_piano
from quadrio_gen import regole as R

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / "banco/catalogo/2026-11-03-2F.json"
PROFILI_PROVA = ["P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08"]


def _catalogo():
    return carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest())


def _piani_veri(cat):
    profili = json.loads((ROOT / "banco/profili.json").read_text())
    for pid in PROFILI_PROVA:
        p = next(x for x in profili if x["id"] == pid)
        giorni, esaurita, motivo, diagnostica = genera_vecchio(cat, p["kcal"], 101, p)
        if giorni is None:
            continue
        try:
            formato_piano(cat, giorni, 101, None, esaurita, motivo, diagnostica, p, p["kcal"])
        except Exception:
            continue
        yield pid, p, giorni


def test_ogni_pasto_vero_compare_nell_elenco_generato():
    cat = _catalogo()
    problemi = []
    profili_verificati = 0
    for pid, profilo, giorni in _piani_veri(cat):
        profili_verificati += 1
        cache_semplice = {}
        cache_ancore = {}
        for gi, giorno in enumerate(giorni, 1):
            per_pasto = {}
            for pasto, r, fattore, oli, avanzo in giorno:
                per_pasto.setdefault(pasto, []).append(r)
            for pasto, piatti in per_pasto.items():
                tipo = 'spuntino' if pasto.startswith('spuntino') else pasto
                if tipo in ('colazione', 'spuntino'):
                    budget = minuti_pasto(tipo, gi, profilo)
                    chiave = (tipo, budget)
                    if chiave not in cache_semplice:
                        cache_semplice[chiave] = pasti.genera_pasti(cat, profilo, profilo["kcal"], tipo, budget, olio_a_livelli=True)
                    elenco = cache_semplice[chiave]
                    dish_ids = {tuple(sorted(p.dish_ids)) for p in elenco}
                    reale = tuple(sorted(r.riga["id"] for r in piatti))
                    if reale not in dish_ids:
                        problemi.append((pid, gi, pasto, "pasto_semplice_non_in_elenco", reale))
                    continue
                # pranzo/cena: trova l'ancora (primo con proteina_principale+base_amidacea, o secondo).
                ancora = None
                for r in piatti:
                    ruoli = set(r.riga.get("ruoli_coperti") or [])
                    if r.riga["meal_slot"] == "secondo" or (r.riga["meal_slot"] == "primo" and "proteina_principale" in ruoli and "base_amidacea" in ruoli):
                        ancora = r
                        break
                if ancora is None:
                    problemi.append((pid, gi, pasto, "nessuna_ancora_trovata_nel_piano_vero", [r.riga["id"] for r in piatti]))
                    continue
                budget = minuti_pasto(tipo, gi, profilo)
                trasp = tipo == "pranzo" and pranzo_fuori_il(profilo, gi)
                chiave = (tipo, budget, trasp)
                if chiave not in cache_ancore:
                    cache_ancore[chiave] = pasti.genera_ancore(cat, profilo, profilo["kcal"], tipo, budget, olio_a_livelli=True, trasportabile_richiesto=trasp)
                elenco = cache_ancore[chiave]
                ancora_ids = {a.dish_id for a in elenco}
                if ancora.riga["id"] not in ancora_ids:
                    problemi.append((pid, gi, pasto, "ancora_non_in_elenco", ancora.riga["id"]))
                    continue
                amido_ancora = next(a.amido for a in elenco if a.dish_id == ancora.riga["id"])
                categoria = pasti.CATEGORIA_ANCORA[amido_ancora]
                for r in piatti:
                    if r is ancora:
                        continue
                    ruoli = set(r.riga.get("ruoli_coperti") or [])
                    if r.riga["meal_slot"] == "primo":
                        if not categoria["primo_non_proteico"]:
                            problemi.append((pid, gi, pasto, "primo_non_proteico_non_ammesso_dalla_tabella", r.riga["id"], amido_ancora))
                    elif r.riga["meal_slot"] == "contorno":
                        cat_contorno = r.gruppo_contorno
                        chiave_tab = {"verdura": "verdura", "base": "contorno_base", "pane": "contorno_pane"}.get(cat_contorno)
                        if chiave_tab is None or not categoria[chiave_tab]:
                            problemi.append((pid, gi, pasto, "contorno_non_ammesso_dalla_tabella", r.riga["id"], cat_contorno, amido_ancora))
    assert profili_verificati >= 5, "troppi pochi piani veri per una prova significativa"
    assert problemi == [], f"{len(problemi)} mancanti su {profili_verificati} piani veri: {problemi[:10]}"
