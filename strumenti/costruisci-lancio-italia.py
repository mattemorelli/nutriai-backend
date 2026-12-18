#!/usr/bin/env python3
"""Costruisce e verifica offline la fotografia del catalogo per il lancio in Italia."""

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
GENERATORE = ROOT / "generatore-py"
CRITERIO = "Piatti con mercati uguale a ['it']; alimenti dell'unione A–E."
# Formati degli ID del catalogo, utili anche per segnalare riferimenti obsoleti.
FORMATO_ID = re.compile(r"(?:[a-z0-9_]+_(?:it|us|crea)|[0-9]{6})")


def serializza(dati):
    return (json.dumps(dati, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def leggi_fotografia(percorso):
    raw = percorso.read_bytes()
    dati = json.loads(raw)
    if serializza(dati) != raw:
        raise ValueError(f"{percorso}: serializzazione diversa da quella del catalogo")
    return dati, hashlib.sha256(raw).hexdigest()


def stringhe_json(valore):
    if isinstance(valore, str):
        yield valore
    elif isinstance(valore, dict):
        for chiave, dato in valore.items():
            yield chiave
            yield from stringhe_json(dato)
    elif isinstance(valore, list):
        for dato in valore:
            yield from stringhe_json(dato)


def riferimenti_alimenti(tabella, generatore):
    ids = {riga["id"] for riga in tabella["righe"]}
    ruoli = json.loads((generatore / "dati/ruoli-colazione.json").read_bytes())
    letterali = set()
    for file in sorted((generatore / "quadrio_gen").glob("*.py")):
        for nodo in ast.walk(ast.parse(file.read_bytes(), filename=str(file))):
            if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
                letterali.add(nodo.value)

    # Le chiavi di "gruppi" sono ID anche se la base non li contiene più.
    colonne = set(tabella["colonne"])

    def id_citati(stringhe):
        return (stringhe & ids) | {s for s in stringhe - colonne if FORMATO_ID.fullmatch(s)}

    return set(ruoli.get("gruppi", {})) | id_citati(set(stringhe_json(ruoli))), id_citati(letterali)


def leggi_extra(percorso):
    if percorso is None:
        return set()
    dati = json.loads(percorso.read_bytes())
    if not isinstance(dati, (list, dict)) or any(not isinstance(id_, str) or not id_ for id_ in dati):
        raise ValueError(f"{percorso}: attesa una lista di ID o un oggetto con chiavi food_id")
    return set(dati)


def filtra(tabella, righe):
    return {
        **tabella,
        "conteggio": len(righe),
        "chiavi_distinte": len({tuple(riga[k] for k in tabella["ordine"]) for riga in righe}),
        "righe": righe,
    }


def costruisci(base, nome, sha256, extra, generatore=GENERATORE):
    tabelle = base["tabelle"]
    piatti = [r for r in tabelle["dishes"]["righe"] if r["mercati"] == ["it"]]
    dish_ids = {r["id"] for r in piatti}
    ingredienti = [r for r in tabelle["dish_ingredients"]["righe"] if r["dish_id"] in dish_ids]
    foods = tabelle["foods"]["righe"]
    ruolo_id, codice_id = riferimenti_alimenti(tabelle["foods"], generatore)
    gruppi = {
        "A": {r["food_id"] for r in ingredienti},
        "B": {r["id"] for r in foods if r.get("componente_colazione") is True},
        "C": ruolo_id,
        "D": codice_id,
        "E": extra,
    }
    richiesti = set.union(*gruppi.values())
    alimenti = [r for r in foods if r["id"] in richiesti]
    food_ids = {r["id"] for r in alimenti}
    categorie = [r for r in tabelle["categorie_alimenti"]["righe"] if r["food_id"] in food_ids]
    filtrate = {
        "dishes": piatti, "dish_ingredients": ingredienti,
        "foods": alimenti, "categorie_alimenti": categorie,
    }
    lancio = {
        **base,
        "tabelle": {k: filtra(v, filtrate[k]) if k in filtrate else v for k, v in tabelle.items()},
        "origine_offline": {
            **base["origine_offline"],
            "lancio_italia": {
                "base": nome, "base_sha256": sha256, "criterio": CRITERIO,
                "piatti": len(piatti), "alimenti": len(alimenti),
            },
        },
    }
    return lancio, gruppi


def statistiche(lancio, gruppi):
    tabelle = lancio["tabelle"]
    piatti = tabelle["dishes"]["righe"]
    slots = Counter(r["meal_slot"] for r in piatti)
    print(f"Piatti: {len(piatti)} ({', '.join(f'{k}={v}' for k, v in sorted(slots.items()))})")
    dish_ids = {r["id"] for r in piatti}
    alt_esterni = sum(r.get("alt_dish_id") is not None and r["alt_dish_id"] not in dish_ids for r in piatti)
    print(f"alt_dish_id verso piatti esterni: {alt_esterni}")
    alimenti = tabelle["foods"]["righe"]
    food_ids = {r["id"] for r in alimenti}
    conteggi = ", ".join(f"{k}={len(ids & food_ids)}" for k, ids in gruppi.items())
    print(f"Alimenti: {len(alimenti)} nell'unione ({conteggi}; gruppi sovrapposti)")
    for k, ids in gruppi.items():
        mancanti = ids - food_ids
        if mancanti:
            print(f"ID assenti dalla base, gruppo {k}: {', '.join(sorted(mancanti))}")

    usi = defaultdict(set)
    for riga in tabelle["dish_ingredients"]["righe"]:
        usi[riga["food_id"]].add(riga["dish_id"])
    nulli = [r for r in alimenti if r["calcium_mg_100g"] is None]
    print(f"Alimenti con calcium_mg_100g null: {len(nulli)}")
    for r in nulli:
        print(f"  {r['id']} | {r.get('name_it') or r['name']} | {len(usi[r['id']])} piatti")


def differenze_fotografia(attesa, lancio):
    errori = []
    if list(attesa) != list(lancio):
        errori.append("campi o ordine al livello principale")
    for campo in attesa.keys() - {"tabelle"}:
        if campo not in lancio or serializza(attesa[campo]) != serializza(lancio[campo]):
            errori.append(campo)

    tabelle = lancio.get("tabelle", {})
    if list(attesa["tabelle"]) != list(tabelle):
        errori.append("nomi o ordine delle tabelle")
    for nome, tabella in attesa["tabelle"].items():
        trovata = tabelle.get(nome, {})
        if list(tabella) != list(trovata):
            errori.append(f"{nome}: campi o ordine")
        for campo in tabella:
            if campo not in trovata or serializza(tabella[campo]) != serializza(trovata[campo]):
                errori.append(f"{nome}.{campo}")

    food_ids = {r["id"] for r in tabelle.get("foods", {}).get("righe", [])}
    ingredienti = tabelle.get("dish_ingredients", {}).get("righe", [])
    mancanti = {r["food_id"] for r in ingredienti} - food_ids
    if mancanti:
        errori.append(f"ingredienti senza alimento: {', '.join(sorted(mancanti))}")
    return errori


def risultati_profilo(cat, profilo):
    from quadrio_gen import ab, calendario, metadati, modello, nutrienti, quote

    ammesse = cat.ammesse(profilo)
    cal = calendario.da_profilo(profilo)
    return {
        "Catalogo.ammesse (ID)": {r.riga["id"] for r in ammesse},
        "Catalogo.vietati": cat.vietati(profilo),
        "quote.assetto": quote.assetto(profilo),
        "quote.sgraditi": quote.sgraditi(cat, profilo),
        "quote.gruppo": {r.riga["id"]: quote.gruppo(r, cat) for r in ammesse},
        "modello.proteine_minime": modello.proteine_minime(profilo),
        "ab.target_micro (AR e PRI)": (ab.target_micro(profilo), ab.target_micro(profilo, pri=True)),
        "calendario.da_profilo": cal,
        "Calendario.copertura": cal.copertura(profilo["kcal"]),
        "metadati.minuti_pasto": [
            metadati.minuti_pasto(pasto, giorno, profilo)
            for giorno in range(1, 8) for pasto in ("colazione", "pranzo", "cena", "spuntino")
        ],
        "ab.ricette_colazione_componenti (con prepara_catalogo)": list(
            ab.ricette_colazione_componenti(ab.prepara_catalogo(cat))
        ),
        "nutrienti.ricostruisci (porzione nominale)": {
            r.riga["id"]: nutrienti.ricostruisci(r, r.peso, cat) for r in ammesse
        },
    }


def confronta_profili(base, lancio, profili):
    print(f"Ricette caricate da Python: base={len(base.ricette)}, lancio={len(lancio.ricette)}")
    diversi = defaultdict(list)
    errori = []
    nomi = ()
    for profilo in profili:
        pid = profilo["id"]
        try:
            prima = risultati_profilo(base, profilo)
            dopo = risultati_profilo(lancio, profilo)
        except (KeyError, ValueError) as errore:
            errori.append(pid)
            print(f"  {pid}: errore Python: {errore}")
            continue
        nomi = prima.keys()
        for nome in nomi:
            a, b = prima[nome], dopo[nome]
            if a == b:
                continue
            diversi[nome].append(pid)
            if isinstance(a, set):
                messaggio = f"solo base={len(a-b)}, solo lancio={len(b-a)}"
                if nome in {"Catalogo.vietati", "quote.sgraditi"}:
                    messaggio += f", differenze sugli ID nel lancio={len((a ^ b) & lancio.foods.keys())}"
                print(f"  {pid} {nome}: {messaggio}")
            else:
                print(f"  {pid} {nome}: risultati diversi")
    print(f"Confronto Python su {len(profili)} profili:")
    for nome in nomi:
        scarti = diversi[nome]
        print(f"  {nome}: {len(profili) - len(scarti) - len(errori)}/{len(profili)} identici")
    return not any(diversi.values()) and not errori


def verifica_python(percorso_base, sha256, lancio):
    # Evita che anche un avvio senza -B crei cache nel codice del generatore.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(GENERATORE))
    from quadrio_gen import catalogo

    base = catalogo.carica(percorso_base, sha256)
    cat_lancio = catalogo.Catalogo(lancio, classificazione=base.classificazione)
    profili = json.loads((ROOT / "banco/profili.json").read_bytes())
    return confronta_profili(base, cat_lancio, profili)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    comandi = parser.add_subparsers(dest="comando", required=True)
    costruzione = comandi.add_parser("costruisci")
    costruzione.add_argument("--uscita", required=True, type=Path)
    verifica = comandi.add_parser("verifica")
    verifica.add_argument("--lancio", required=True, type=Path)
    for comando in (costruzione, verifica):
        comando.add_argument("--base", required=True, type=Path)
        comando.add_argument("--alimenti-extra", type=Path,
                             help="Lista JSON di ID o oggetto per ID, da usare in entrambi i comandi")
    args = parser.parse_args(argv)
    try:
        base, sha256 = leggi_fotografia(args.base)
        attesa, gruppi = costruisci(base, args.base.name, sha256, leggi_extra(args.alimenti_extra))
        if args.comando == "costruisci":
            raw = serializza(attesa)
            with args.uscita.open("xb") as file:
                file.write(raw)
            print(f"Fotografia scritta in {args.uscita}")
            statistiche(attesa, gruppi)
            return 0
        lancio, _ = leggi_fotografia(args.lancio)
        statistiche(attesa, gruppi)
        errori = differenze_fotografia(attesa, lancio)
        if errori:
            raise ValueError("fotografia diversa dall'attesa: " + "; ".join(errori))
        print("Struttura verificata: selezione, integrità degli ingredienti, metadati e byte JSON.")
        identici = verifica_python(args.base, sha256, lancio)
        print("Verifica riuscita." if identici else "Verifica fallita: differenze nel confronto Python.")
        return 0 if identici else 1
    except (OSError, ValueError, KeyError, ImportError) as errore:
        print(f"Verifica fallita: {errore}" if args.comando == "verifica" else f"Errore: {errore}",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
