import copy
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import pytest
from ortools.sat.python import cp_model
from quadrio_gen.catalogo import Catalogo, carica
from quadrio_gen.nutrienti import ricostruisci
from quadrio_gen.modello import differenza_nonnegativa
from quadrio_gen import regole


def fotografia_piccola():
    def food(id, kcal, prot, sat, sale, fibra):
        return dict(id=id, name=id, name_it=id, stato="crudo", kcal_100g=kcal, protein_100g=prot, sat_fat_100g=sat, salt_100g=sale, fibre_100g=fibra)
    foods = [food("base_test", 200, 10, 1, 0.1, 2), food("olio_test", 884, 0, 14, 0, 0), food("verdura_test", 30, 2, 0, 0.02, 3)]
    d = dict(id="ricetta_test", name="Ricetta test", meal_slot="secondo", prep_min=20, paese="italia", profilo="mediterraneo", ruoli_coperti=["proteina_principale", "verdura"])
    ii = [dict(dish_id=d["id"], food_id=f, grams=g) for f, g in [("base_test", 100), ("olio_test", 20), ("verdura_test", 120)]]
    return {"tabelle": {k: {"righe": v} for k, v in {"foods": foods, "dishes": [d], "dish_ingredients": ii, "categorie_alimenti": []}.items()}}


def test_hash_fotografia_e_dati_mancanti(tmp_path):
    data = json.dumps(fotografia_piccola()).encode()
    p = tmp_path / "foto.json"
    p.write_bytes(data)
    cat = carica(p, hashlib.sha256(data).hexdigest())
    assert len(cat.ricette) == 1
    with pytest.raises(ValueError, match="SHA-256"):
        carica(p, "0" * 64)
    invalid = fotografia_piccola()
    del invalid["tabelle"]["foods"]["righe"][0]["protein_100g"]
    with pytest.raises(ValueError, match="protein_100g"):
        Catalogo(invalid)


def test_formula_calcolata_a_mano_senza_arrotondamenti():
    cat = Catalogo(fotografia_piccola())
    d = ricostruisci(cat.ricette[0], 360, cat)
    # Peso base 240 g: a 360 g gli ingredienti diventano 150, 30, 180 g.
    # kcal: 150*200/100 + 30*884/100 + 180*30/100 = 619.2.
    assert [i["grammi"] for i in d["ingredienti"]] == [150, 30, 180]
    assert d["totali"]["kcal"] == pytest.approx(619.2, abs=1e-10)
    assert d["totali"]["proteine_g"] == pytest.approx(18.6, abs=1e-10)
    assert d["totali"]["fibra_g"] == pytest.approx(8.4, abs=1e-10)
    assert cat.ricette[0].kcal_grammo == Fraction("412.8") / 240


def test_vincoli_a_cifre_con_riporti_sono_esatti():
    m = cp_model.CpModel()
    e = [m.new_int_var(0, regole.BASE_INTERI - 1, "basso"), m.new_int_var(0, 2, "alto")]
    differenza_nonnegativa(m, e, regole.BASE_INTERI + 7, "min")
    differenza_nonnegativa(m, e, regole.BASE_INTERI + 9, "max", True)
    m.minimize(e[0] + regole.BASE_INTERI * e[1])
    s = cp_model.CpSolver()
    s.parameters.num_search_workers = 1
    assert s.solve(m) == cp_model.OPTIMAL
    assert s.value(e[0]) == 7 and s.value(e[1]) == 1
