"""Ricostruzione dai grammi effettivi, senza arrotondamenti o zeri impliciti."""
from .catalogo import CAMPI


def ricostruisci(ricetta, porzione, catalogo):
    if not isinstance(porzione, int) or isinstance(porzione, bool) or porzione <= 0:
        raise ValueError("Porzione non intera o non positiva")
    peso = sum(i["grams"] for i in ricetta.ingredienti)
    ingredienti = []
    totali = {k: 0.0 for k in CAMPI}
    for i in ricetta.ingredienti:
        f = catalogo.foods[i["food_id"]]
        grammi = i["grams"] * porzione / peso
        nutrienti = {k: f[v] for k, v in CAMPI.items()}
        for k in CAMPI:
            totali[k] += grammi * nutrienti[k] / 100
        ingredienti.append({"food_id": f["id"], "nome": f.get("name_it") or f["name"], "stato": f.get("stato"), "grammi": grammi, "gruppo": None, "categorie": catalogo.categorie.get(f["id"], []), "nutrienti_100g": nutrienti})
    d = ricetta.riga
    return {"dish_id": d["id"], "nome": d["name"], "slot": d["meal_slot"], "porzione_g": porzione, "minuti": d["prep_min"], "minuti_catalogo": d["prep_min"], "componente_pronto": False, "avanzo": False, "paese": d["paese"], "profilo": d["profilo"], "generico": d["paese"] in {"mediterraneo_generico", "asia_generico", "latino_generico", "centro_nord_generico"}, "ruoli_coperti": d.get("ruoli_coperti") or [], "gruppo_proteico": None, "ingredienti": ingredienti, "totali": totali}
