from quadrio_gen.catalogo import Catalogo
from quadrio_gen.modello import genera


def test_infeasible_reale_restituisce_ricerca_esaurita():
    # Senza slot obbligatori il modello CP-SAT deve dimostrare infeasibilità.
    foto = {"tabelle": {k: {"righe": []} for k in ["foods", "dishes", "dish_ingredients", "categorie_alimenti"]}}
    giorni, esaurita, motivo, diagnostica = genera(Catalogo(foto, {}), 1500, 101, {"dieta":"onnivoro","vincoli":[],"giorni_cucina":[1,2,3,4,5,6,7],"cena_min":40,"pranzo_fuori":False,"peso_kg":55,"altezza_cm":160})
    assert giorni is None
    assert esaurita is True
    assert motivo["status"] == "INFEASIBLE"
    assert diagnostica[0]["status"] == "INFEASIBLE"
