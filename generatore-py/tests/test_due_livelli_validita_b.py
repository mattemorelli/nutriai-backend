"""BLOCCO R8: controllo di validità su Livello B e sui tagli, usando i
7 piani veri. Nessuna variante nuova - solo verifica di quello che c'è.

Punto2/3: il piano vero (piatti esatti, con olio a livelli il livello
più vicino all'olio reale) fissato nel Livello A, poi SOLO il Livello B
- deve trovare i grammi, sulla settimana intera e su ogni giornata
separatamente. Se "impossibile" su una giornata che il verificatore
esatto accetta, è un difetto (il verificatore ha già accettato questo
stesso piano prima di essere usato qui - vedi _piani_veri).
"""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import pytest
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.livello_a import LivelloA
from quadrio_gen.due_livelli.livello_b import LivelloB, nucleo_minimo, vincoli_del_nucleo
from quadrio_gen.due_livelli.ciclo import _olio_fisso_risolto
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


def fissa_piano_vero(a, giorni_veri, olio_a_livelli):
    """Fissa le scelte del Livello A al piano vero esatto; con olio a
    livelli, fissa anche i livelli (ridotto/normale) più vicini
    all'olio reale - ma scelti INSIEME per ogni pasto, non piatto per
    piatto: "normale" è fisso al fattore1 (livello_b.py, _aggiungi -
    "l'olio non scala con la porzione"), compatibile solo se il fattore
    reale >=1; e la somma dei livelli scelti in un pasto deve restare
    sotto OLIO_PASTO (15g) - un vincolo che lega i piatti dello STESSO
    pasto fra loro, quindi il livello più vicino per un piatto preso da
    solo può essere incompatibile col livello più vicino di un altro
    piatto nello stesso pasto anche se ENTRAMBI singolarmente ammissibili
    (misurato: P05/P06, due piatti nello stesso pasto, 12+5=17g>15g
    scegliendo ognuno il proprio livello più vicino indipendentemente,
    mentre Livello A lasciato libero trova subito una combinazione
    valida - vedi notte.md BLOCCO R8 punto2). Si enumerano le
    combinazioni ammesse (2^n, n piccolo per pasto) e si tiene quella
    più vicina in somma di distanza assoluta, fra quelle sotto
    OLIO_PASTO. Ritorna le chiavi (giorno,pasto,ricetta_id) del piano
    vero non ammissibili nel Livello A - vuota se tutto torna (atteso,
    già provato dal test permanente di BLOCCO R2/R5)."""
    scelti_reali = {}
    fattori_reali = {}
    for gi, giorno in enumerate(giorni_veri, 1):
        for pasto, r, fattore, oli, avanzo in giorno:
            chiave = (gi, pasto, r.riga["id"])
            scelti_reali[chiave] = sum(oli.values()) if oli else F(0)
            fattori_reali[chiave] = fattore
    indice = {(v.giorno, v.pasto, v.ricetta.riga["id"]): v for v in a.voci}
    mancanti = [k for k in scelti_reali if k not in indice]
    if mancanti:
        return mancanti
    for k, v in indice.items():
        a.m.add(v.scelta == (1 if k in scelti_reali else 0))
    if not olio_a_livelli:
        return []
    per_pasto = {}
    fisso_per_pasto = {}
    for k, v in indice.items():
        if k not in scelti_reali or v.olio_livelli is None:
            continue
        chiave_pasto = (k[0], k[1])
        if v.olio_livelli[2] is None:
            fisso_per_pasto[chiave_pasto] = fisso_per_pasto.get(chiave_pasto, 0) + v.olio_livelli[0]
            continue
        per_pasto.setdefault(chiave_pasto, []).append((k, v))
    import itertools
    for chiave_pasto, voci_olio in per_pasto.items():
        base = fisso_per_pasto.get(chiave_pasto, 0)
        opzioni = []
        for k, v in voci_olio:
            ridotto, normale, extra = v.olio_livelli
            reale = float(scelti_reali[k])
            compat_normale = fattori_reali[k] >= 1
            scelte = [(ridotto, 0)] + ([(normale, 1)] if compat_normale else [])
            opzioni.append((v, reale, scelte))
        migliore = None
        for combinazione in itertools.product(*(o[2] for o in opzioni)):
            totale = base + sum(val for val, _ in combinazione)
            if totale > R.OLIO_PASTO:
                continue
            distanza = sum(abs(opzioni[i][1] - combinazione[i][0]) for i in range(len(opzioni)))
            if migliore is None or distanza < migliore[0]:
                migliore = (distanza, combinazione)
        if migliore is None:
            # Nessuna combinazione sta sotto OLIO_PASTO neppure al minimo:
            # non dovrebbe succedere (il piano vero è verificato valido),
            # si tiene comunque quella di somma minima per non bloccare
            # il resto del test - verrà segnalato come INFEASIBLE a valle.
            migliore = (None, min(itertools.product(*(o[2] for o in opzioni)), key=lambda c: sum(v for v, _ in c)))
        for (v, _, _), (_, extra_val) in zip(opzioni, migliore[1]):
            a.m.add(v.olio_livelli[2] == extra_val)
    return []


def costruisci_e_fissa(cat, profilo, giorni_veri, olio_a_livelli, informato=True):
    """LivelloA con il piano vero fissato, già risolto (banale: tutto è
    fissato, resta solo verificare SAT) - ritorna (scelti, unico_per_
    pasto, olio_fisso) pronti per il Livello B, o None se il piano vero
    non è ammissibile (mancanti non vuoto, o il fissaggio stesso risulta
    INFEASIBLE - entrambi difetti da riportare, non da correggere qui)."""
    a = LivelloA(cat, profilo["kcal"], profilo, 101, olio_a_livelli=olio_a_livelli, informato=informato)
    mancanti = fissa_piano_vero(a, giorni_veri, olio_a_livelli)
    if mancanti:
        return None, f"piatti del piano vero non ammissibili nel Livello A: {mancanti}"
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    status = solver.solve(a.m)
    if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return None, f"il fissaggio del piano vero rende il Livello A {solver.status_name(status)}"
    scelti = [v for v in a.voci if solver.boolean_value(v.scelta)]
    unico_per_pasto = {(g, p): bool(solver.boolean_value(m["unico"])) for (g, p), m in a.modelli.items()}
    olio_fisso = _olio_fisso_risolto(scelti, solver) if olio_a_livelli else None
    return (scelti, unico_per_pasto, olio_fisso), None


def _controlla_livello_b(cat, profilo, scelti, unico_per_pasto, olio_fisso):
    """(esito_settimana, {giorno: esito_giorno}) - True/False FEASIBLE o no."""
    kcal = profilo["kcal"]
    b = LivelloB(cat, profilo, kcal, None, scelti, unico_per_pasto, olio_fisso=olio_fisso)
    _, status_sett = b.risolvi(deadline_s=30)
    esito_sett = status_sett in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE)
    per_giorno = {}
    for g in range(1, R.GIORNI + 1):
        voci_g = [v for v in scelti if v.giorno == g]
        if not voci_g:
            per_giorno[g] = None
            continue
        bg = LivelloB(cat, profilo, kcal, None, voci_g, unico_per_pasto, giorni=[g], olio_fisso=olio_fisso)
        _, status_g = bg.risolvi(deadline_s=30)
        per_giorno[g] = status_g in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE)
    return esito_sett, per_giorno


@pytest.mark.parametrize("olio_a_livelli", [True, False], ids=["olio_a_livelli", "olio_continuo"])
def test_livello_b_accetta_i_piani_veri_fissati(olio_a_livelli):
    """BLOCCO R8 punto2/3: deve risultare FEASIBLE (settimana e ogni
    giornata) per tutti i piani veri. Se non lo è: FERMARSI, non
    correggere - è un difetto di Livello B o della variante olio a
    livelli, da descrivere e proporre, non da aggiustare qui."""
    cat = _catalogo()
    problemi = []
    profili_verificati = 0
    for pid, profilo, giorni_veri in _piani_veri(cat):
        profili_verificati += 1
        estratto, errore = costruisci_e_fissa(cat, profilo, giorni_veri, olio_a_livelli)
        if errore:
            problemi.append((pid, "fissaggio_livello_a", errore))
            continue
        scelti, unico_per_pasto, olio_fisso = estratto
        esito_sett, per_giorno = _controlla_livello_b(cat, profilo, scelti, unico_per_pasto, olio_fisso)
        if not esito_sett:
            problemi.append((pid, "settimana_infeasible", per_giorno))
        for g, ok in per_giorno.items():
            if ok is False:
                problemi.append((pid, f"giorno_{g}_infeasible", None))
    assert profili_verificati >= 5
    assert problemi == [], f"{len(problemi)} violazioni ({'olio_a_livelli' if olio_a_livelli else 'olio_continuo'}): {problemi}"


def test_nessun_taglio_esclude_un_piano_vero():
    """BLOCCO R9 PARTE1 punto3: base(c) sui 7 piani veri a 300s, con
    `ciclo._decidi_taglio` tracciato (ogni chiamata registra il taglio
    esatto deciso - tipo, giorno, insieme). Due condizioni di invalidità
    diverse per tipo (brief R9 punto3):
    - 'nucleo'/'combinazione': invalido se le chiavi (giorno,pasto,
      ricetta_id) dell'insieme tagliato sono TUTTE nel piano vero (il
      piano vero le ha tutte scelte=1, il taglio sum(insieme)<=len-1
      le escluderebbe).
    - 'copertura': invalido se il piano vero di QUEL GIORNO ha tutti i
      piatti dentro l'insieme S tagliato (il piano vero sceglie 0
      piatti fuori da S quel giorno, il taglio sum(fuori_da_S)>=1 lo
      escluderebbe).
    Deve dare 0 tagli invalidi (non più xfail da BLOCCO R9: il difetto
    di BLOCCO R8 PUNTO4 è corretto dalla classificazione per tipo di
    causa - vedi decisioni-notte.md).
    """
    from quadrio_gen.due_livelli import ciclo

    cat = _catalogo()
    profili_verificati = 0
    tagli_invalidi = []
    _originale = ciclo._decidi_taglio
    catture = []

    def _wrapper(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza):
        taglio = _originale(catalogo, profilo, kcal, protein_g_min, scelti, unico_per_pasto, log, olio_fisso, scadenza)
        if taglio is not None:
            catture.append({
                "tipo": taglio["tipo"], "giorno": taglio["giorno"],
                "chiavi": [(v.giorno, v.pasto, v.ricetta.riga["id"]) for v in taglio["insieme"]],
            })
        return taglio

    ciclo._decidi_taglio = _wrapper
    try:
        for pid, profilo, giorni_veri in _piani_veri(cat):
            profili_verificati += 1
            reali = {(gi, pasto, r.riga["id"]) for gi, giorno in enumerate(giorni_veri, 1) for pasto, r, f, o, av in giorno}
            reali_per_giorno = {}
            for gi, giorno in enumerate(giorni_veri, 1):
                reali_per_giorno[gi] = {(pasto, r.riga["id"]) for pasto, r, f, o, av in giorno}
            catture.clear()
            ciclo.genera(cat, profilo["kcal"], 101, profilo, deadline_s=300, olio_a_livelli=True, informato=True, usa_suggerimento=True)
            for taglio in catture:
                chiavi = set(taglio["chiavi"])
                if taglio["tipo"] == "copertura":
                    reali_giorno = reali_per_giorno.get(taglio["giorno"], set())
                    insieme_giorno = {(p, rid) for (_, p, rid) in chiavi}
                    if reali_giorno and reali_giorno <= insieme_giorno:
                        tagli_invalidi.append((pid, taglio))
                else:
                    if chiavi and chiavi <= reali:
                        tagli_invalidi.append((pid, taglio))
    finally:
        ciclo._decidi_taglio = _originale
    assert profili_verificati >= 5
    assert tagli_invalidi == [], f"{len(tagli_invalidi)} tagli invalidi: {tagli_invalidi[:3]}"
