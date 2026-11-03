"""Formato v1; metadati descrittivi completati dall'adattatore comune Node."""
from .catalogo import CAMPI
from .nutrienti import ricostruisci


def piano(catalogo, scelte, seme, protein_g_min, esaurita, motivo, diagnostica):
    out = {"versione_formato": 1, "esito": "piano" if scelte is not None else "impossibile", "ricerca_esaurita": esaurita, "motivo": motivo, "gradino": {"id": "nessun_allentamento", "soglia_salute": None} if scelte is not None else None, "concessioni": [], "tempo_ms": 0, "seme": seme, "protein_g_min": protein_g_min, "giorni": [], "diagnostica": {"risolutore": "OR-Tools CP-SAT 9.15.6755", "giorni": diagnostica}}
    if scelte is None:
        out["motivo"] = {"codice": motivo["status"], "dettaglio": motivo["status"]}
        return out
    for n, righe in enumerate(scelte, 1):
        pasti = {}
        totali = {k: 0.0 for k in CAMPI}
        for id_pasto, r, porzione in righe:
            tipo = "spuntino" if id_pasto.startswith("spuntino_") else id_pasto
            m = pasti.setdefault(id_pasto, {"id": id_pasto, "tipo": tipo, "modello": None if tipo in {"pranzo", "cena"} else tipo, "piatti": []})
            d = ricostruisci(r, porzione, catalogo)
            m["piatti"].append(d)
            for k in CAMPI:
                totali[k] += d["totali"][k]
        out["giorni"].append({"giorno": n, "pasti": list(pasti.values()), "totali": totali})
    return out
