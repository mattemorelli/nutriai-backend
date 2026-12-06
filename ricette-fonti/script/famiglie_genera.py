# -*- coding: utf-8 -*-
"""Genera dati/famiglie-ingredienti.csv: ogni food_id -> famiglia (+ se e' un ingrediente "principale"
o un condimento/aroma escluso dalle coppie). Il CSV e' la fonte unica usata da punteggio.py:
dopo la prima generazione si puo' correggere a mano il CSV (non rilanciare questo script se lo si e' modificato).
Uso: python3 -I famiglie_genera.py <radice-repo> <foods.json con [{id,name_it}]>
Un food_id assente dal CSV viene trattato da punteggio.py come famiglia a se' (id) e principale.
"""
import csv, json, os, sys

# famiglia -> lista di food_id (tutte le voci si riferiscono a food_id Quadrio)
FAM = {
 "pollame": ["171077", "pollo_coscia_it", "171098", "tacchino_macinato_it"],
 "uccelli_cortile_selvaggina": ["anatra_it", "anatra_petto_it", "172413", "169905", "quaglia_it", "172417"],
 "bovino": ["vitello_it", "vitello_magro_it", "manzo_magro_arg_it", "171796", "170196"],
 "fegato": ["fegato_vitello_it", "171060"],
 "maiale": ["maiale_lonza_it", "168249"],
 "salumi": ["171631", "167871", "salame_it", "pancetta_it", "mortadella_it"],
 "agnello": ["agnello_it"],
 "pesce_bianco": ["171955", "nasello_it", "platessa_it", "sogliola_it", "branzino_it", "175142", "orata_it",
                  "173698", "rombo_it", "175154", "baccala_it"],
 "tonno": ["tonno_fresco_it", "171988", "173703"],
 "salmone": ["173686", "salmone_selvaggio_it"],
 "pesce_azzurro": ["sgombro_it", "sardine_it"],
 "crostacei": ["gamberetti_it", "scampi_it", "174208", "granchio_it", "granchio_polpa_it"],
 "bivalvi": ["vongole_it", "cozze_it", "capesante_it"],
 "cefalopodi": ["calamari_it", "seppie_it", "polpo_it"],
 "latte": ["latte_ps_it"],
 "latte_vegetale": ["latte_mandorla_it", "latte_soia_it"],
 "yogurt": ["171284", "yogurt_magro_it", "yogurt_soia_it"],
 "formaggio_stagionato": ["parmigiano_it", "170848", "formaggio_stagionato_it", "pecorino_it"],
 "formaggio_molle": ["170845", "scamorza_it", "stracchino_it", "fontina_it", "emmental_it", "caciocavallo_it", "gorgonzola_it"],
 "panna_mascarpone": ["panna_it", "mascarpone_it"],
 "pasta": ["pasta_it", "169736", "pasta_integrale_it"],
 "farina": ["farina_00_it", "semola_it"],
 "polenta": ["polenta_cruda_it", "polenta_it", "polenta_taragna_it", "farina_mais_it"],
 "riso": ["168877", "riso_integrale_cotto_it", "riso_basmati_it", "riso_venere_it", "crema_riso_it", "farina_riso_it"],
 "cereali_chicco": ["orzo_it", "169745", "farro_perlato_it", "miglio_it", "grano_saraceno_it", "couscous_integrale_it"],
 "cereali_colazione": ["cornflakes_it", "fiocchi_mais_sg_it", "avena_it"],
 "biscotti": ["biscotti_secchi_it", "savoiardi_it", "fette_biscottate_it"],
 "gallette": ["gallette_riso_it", "167557"],
 "pane": ["pane_comune_crea", "pane_integrale_it", "pane_segale_it", "pane_senza_glutine_it", "pane_carasau_it", "friselle_it"],
 "pasta_sfoglia": ["172791", "172738"],
 "patata": ["170028"],
 "pomodoro": ["170457", "pomodorini_it", "passata_pomodoro_it"],
 "fagioli": ["fagioli_cannellini_it", "fagioli_borlotti_it", "174285", "fagioli_rossi_scatola_sciacquati_it"],
 "lenticchie": ["172420", "lenticchie_cotte_it", "lenticchie_rosse_cotte_it"],
 "ceci": ["175206", "ceci_scatola_sciacquati_it", "farina_ceci_it", "hummus_it"],
 "fave": ["fave_it", "fave_secche_it"],
 "piselli": ["170419", "piselli_surgelati_it"],
 "fagiolini": ["fagiolini_it", "taccole_it"],
 "zucca": ["168448", "zucca_delicata_it"],
 "peperone": ["peperone_rosso_it", "peperone_giallo_it"],
 "funghi": ["funghi_it", "168434", "funghi_champignon_it", "funghi_porcini_it"],
 "cavolo": ["169975", "cavolo_verza_it", "kale_it", "cavolini_bruxelles_it", "cavolo_rapa_it"],
 "cavolfiore_broccoli": ["cavolfiore_it", "170379"],
 "spinaci_bietola": ["spinaci_it", "bietola_it"],
 "cicorie": ["cicoria_it", "scarola_it", "indivia_it", "radicchio_it"],
 "insalata": ["lattuga_it", "rucola_it", "valeriana_it", "crescione_it"],
 "carciofo": ["carciofi_it", "169205"],
 "finocchio": ["finocchi_it", "finocchio_it"],
 "rapa": ["rapa_it", "rape_it"],
 "barbabietola": ["barbabietola_it", "barbabietole_it", "rape_rosse_it"],
 "radici": ["pastinaca_it", "topinambur_it", "ravanelli_it"],
 "porro": ["porri_it", "porro_it"],
 "cipolla": ["170000", "cipolla_rossa_it", "cipollotto_it", "scalogno_it"],
 "agrumi": ["arancia_it", "clementine_it"],
 "frutti_bosco": ["lamponi_it", "fragole_it", "mirtilli_it", "more_it", "frutti_bosco_it"],
 "uva": ["uva_it", "uvetta_it"],
 "frutta_nocciolo": ["pesche_it", "albicocche_it", "prugne_it", "ciliegie_it", "albicocche_secche_it"],
 "fichi": ["fichi_it", "fichi_secchi_it"],
 "melone_anguria": ["melone_it", "anguria_it"],
 "frutta_secca": ["mandorle_it", "noci_it", "nocciole_it", "pinoli_it", "pistacchi_it", "anacardi_it", "arachidi_crude_it"],
 "cioccolato": ["cioccolato_fondente_it", "cacao_it"],
}
# escluso -> motivo (ingredienti che non contano come "principali" di un piatto)
ESCLUSI = {
 "sale": ["173468"], "olio": ["171413"], "burro": ["burro_it"], "grasso": ["167811"], "pepe": ["pepe_nero_it"],
 "aglio": ["169230"], "acqua": ["acqua_it"], "zucchero": ["zucchero_it", "miele_it"],
 "aceto": ["aceto_vino_it", "aceto_balsamico_it", "172240"], "vino": ["vino_bianco_it", "vino_rosso_it"],
 "limone_condimento": ["limone_it", "succo_limone_it", "scorza_limone_it"],
 "spezia": ["cannella_it", "noce_moscata_it", "171321", "peperoncino_it", "zenzero_it", "senape_it", "vaniglia_it"],
 "erba": ["prezzemolo_it", "basilico_it", "rosmarino_it", "salvia_it", "170917", "timo_it", "maggiorana_it",
          "171328", "erba_cipollina_it", "menta_it"],
 "lievito": ["lievito_birra_it", "175040", "172803"], "salsa": ["salsa_soia_it"],
}

def main(radice, foods_json):
    foods = {x["id"]: x["name_it"] for x in json.load(open(foods_json, encoding="utf-8"))}
    righe = {}
    for fam, ids in FAM.items():
        for i in ids:
            righe[i] = (fam, "principale", "")
    for motivo, ids in ESCLUSI.items():
        for i in ids:
            righe[i] = (motivo, "escluso", motivo)
    # tutti gli altri alimenti: famiglia a se' col proprio nome (es. "zucchina"), principali
    import re, unicodedata
    def slug(t):
        t = unicodedata.normalize("NFD", t.lower()); t = "".join(c for c in t if unicodedata.category(c) != "Mn")
        return re.sub(r"[^a-z0-9]+", "_", t).strip("_")
    for i, n in foods.items():
        if i not in righe:
            righe[i] = (slug(n), "principale", "")
    mancanti = [i for i in righe if i not in foods]
    if mancanti:
        print("ATTENZIONE: food_id non presenti in foods:", mancanti)
    out = os.path.join(radice, "ricette-fonti/dati/famiglie-ingredienti.csv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["food_id", "nome", "famiglia", "ruolo", "motivo_esclusione"])
        for i, (fam, ruolo, mot) in sorted(righe.items(), key=lambda x: (x[1][1], x[1][0], x[0])):
            w.writerow([i, foods.get(i, ""), fam, ruolo, mot])
    print("scritto", out, len(righe), "voci")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
