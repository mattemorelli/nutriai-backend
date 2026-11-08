"""BLOCCO R11 PARTE3 punto8 (test permanente): i piani veri (stesso
fixture di BLOCCO R8/R10, _piani_veri), presi come una scelta di
giornate GIÀ FATTA (solo i piatti, i grammi reali scartati), devono
passare il punto5 - un LP unico di settimana (LivelloBMargineSaturi,
giorni=None) deve trovare grammi che passano il verificatore esatto -
0 violazioni. Se non fosse così, l'idea stessa di R11 ("i grammi si
decidono alla fine su tutta la settimana") avrebbe un difetto reale,
non solo il meccanismo di generazione/selezione dei pool."""
import hashlib
import json
from pathlib import Path
from quadrio_gen.catalogo import carica
from quadrio_gen.due_livelli.settimana_lp import LivelloBMargineSaturi, _voci_e_unico_settimana
from quadrio_gen.metadati import modello as modello_pasto
from quadrio_gen.modello import genera as genera_vecchio
from quadrio_gen.formato import piano as formato_piano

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


def test_lp_settimanale_sui_piani_veri():
    cat = _catalogo()
    piani = list(_piani_veri(cat))
    assert len(piani) >= 1, "nessun piano vero disponibile - vedi _piani_veri"
    falliti = []
    for pid, profilo, giorni_veri in piani:
        scelta = {}
        for g, righe in enumerate(giorni_veri, 1):
            dishes = {}
            for pasto, r, fattore, oli, avanzo in righe:
                dishes.setdefault((g, pasto), []).append(r)
            unico_per_pasto = {}
            for (gg, pasto), ricette in dishes.items():
                if pasto not in ('pranzo', 'cena'):
                    continue
                piatti_dict = [{'slot': r.riga['meal_slot'], 'ruoli_coperti': r.riga.get('ruoli_coperti') or []} for r in ricette]
                unico_per_pasto[gg, pasto] = modello_pasto(piatti_dict) == 'piatto_unico'
            scelta[g] = {'dishes': dishes, 'unico_per_pasto': unico_per_pasto}
        voci_tot, unico_per_pasto = _voci_e_unico_settimana(None, None, scelta)
        b = LivelloBMargineSaturi(cat, profilo, profilo['kcal'], None, voci_tot, unico_per_pasto, giorni=None, olio_fisso=None)
        out, status = b.risolvi(deadline_s=30)
        if out is None:
            falliti.append((pid, 'LP settimanale impossibile'))
            continue
        try:
            formato_piano(cat, out, 101, None, False, None, None, profilo, profilo['kcal'])
        except ValueError as e:
            falliti.append((pid, str(e)))
    assert falliti == [], f"piani veri che non passano il punto5 di PARTE3: {falliti}"
