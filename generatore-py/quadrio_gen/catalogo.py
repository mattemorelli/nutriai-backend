"""Fotografia locale verificata prima dell'uso; nessuna connessione al DB."""
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

CAMPI = {"kcal": "kcal_100g", "proteine_g": "protein_100g", "saturi_g": "sat_fat_100g", "sale_g": "salt_100g", "fibra_g": "fibre_100g"}


def numero(x, contesto):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0:
        raise ValueError(f"Numero mancante o non valido: {contesto}")
    return Fraction(str(x))


@dataclass(frozen=True)
class Ricetta:
    riga: dict
    ingredienti: tuple
    peso: Fraction
    kcal_grammo: Fraction


class Catalogo:
    def __init__(self, fotografia):
        self.fotografia = fotografia
        tab = fotografia["tabelle"]
        self.foods = {f["id"]: f for f in tab["foods"]["righe"]}
        self.categorie = {}
        for c in tab["categorie_alimenti"]["righe"]:
            self.categorie.setdefault(c["food_id"], []).append(c["categoria"])
        ingredienti = {}
        for i in tab["dish_ingredients"]["righe"]:
            ingredienti.setdefault(i["dish_id"], []).append(i)
        self.ricette = []
        for d in sorted(tab["dishes"]["righe"], key=lambda r: r["id"]):
            # Solo gli slot prescritti dal blocco: nessun filtro dietetico, geografico o di tempo/voto.
            if d["meal_slot"] not in {"colazione", "secondo", "contorno", "spuntino"}:
                continue
            righe = ingredienti.get(d["id"])
            if not righe:
                raise ValueError("Ricetta senza ingredienti: " + d["id"])
            peso = Fraction(0)
            kcal = Fraction(0)
            for i in righe:
                g = numero(i["grams"], i["food_id"] + ".grams")
                f = self.foods[i["food_id"]]
                for campo in CAMPI.values():
                    numero(f.get(campo), f["id"] + "." + campo)
                peso += g
                kcal += g * numero(f["kcal_100g"], f["id"]) / 100
            if peso <= 0:
                raise ValueError("Peso ricetta nullo: " + d["id"])
            numero(d.get("prep_min"), d["id"] + ".prep_min")
            self.ricette.append(Ricetta(d, tuple(righe), peso, kcal / peso))


def carica(percorso, sha256):
    if not isinstance(sha256, str) or len(sha256) != 64:
        raise ValueError("SHA-256 obbligatorio")
    raw = Path(percorso).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError("SHA-256 della fotografia non corrispondente")
    return Catalogo(json.loads(raw))
