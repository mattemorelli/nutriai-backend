"""Quantità da persona normale: tetti per pasto, pasti non minuscoli, proteine del giorno.

Istruzioni v5 (24/12/2026), Fase 1. Copie offline: il generatore non legge i file del giudice.
"""
from collections import defaultdict
from fractions import Fraction as F
from math import ceil, floor, lcm

from . import regole as R

KCAL_MINIME = {'colazione': 200, 'pranzo': 300, 'cena': 300}
# AFSSA (oggi ANSES) 2007, «Apport en protéines»: 0,83-2,2 g/kg al giorno, cioè 10-27% dell'energia.
PROTEINE_KG_MAX = F(22, 10)
PROTEINE_ENERGIA_MAX = F(27, 100)
# Porzioni credibili di singoli alimenti, più strette del loro gruppo.
TETTI_ALIMENTO = {'fave_secche_it': 80, 'rucola_it': 100, 'valeriana_it': 100,
                  '170000': 200, 'cipolla_rossa_it': 200, 'polenta_it': 350,
                  '171705': 100, 'peperoncino_it': 10}
# Un ingrediente in due portate dello stesso pasto resta una porzione sola.
# Aglio (169230, circa tre spicchi), erbe, spezie, limone e aceti: stessi numeri del giudice, un test lo controlla.
TETTI_SENZA_GRUPPO = {
    '169230': 10, 'aceto_balsamico_it': 25, 'aceto_vino_it': 25, 'basilico_it': 15, 'limone_it': 60,
    'maggiorana_it': 8, 'menta_it': 10, 'pepe_nero_it': 8, 'prezzemolo_it': 20, 'rosmarino_it': 8, 'salvia_it': 8,
    'succo_limone_it': 30, 'timo_it': 8, 'vino_bianco_it': 60,
}


def proteine_massime(profilo):
    from .modello import proteine_minime
    peso = proteine_minime(profilo) / R.PROTEINE_KG  # stessa correzione per BMI oltre 30
    return max(peso * PROTEINE_KG_MAX, F(str(profilo['kcal'])) * PROTEINE_ENERGIA_MAX / 4)


def tetto_pasto(catalogo, fid):
    gruppo = catalogo.classificazione[fid]['gruppo']
    if gruppo in (None, 'olio', 'pane'):  # olio e pane hanno già il loro tetto di pasto
        return TETTI_SENZA_GRUPPO.get(fid)
    return R.tetto_porzione(gruppo, catalogo.foods[fid], True)


def aggiungi(w):
    from .modello import lin
    S = R.SCALA_NUTRIENTI
    tetti = {}
    for (g, pasto), voci in w.pasti.items():
        termini = defaultdict(list)
        for v in voci:
            if pasto not in ('pranzo', 'cena'):
                break
            for i in v.ricetta.ingredienti:
                fid = i['food_id']
                if fid not in tetti:
                    tetti[fid] = tetto_pasto(w.catalogo, fid)
                if tetti[fid] is not None and i['grams']:
                    termini[fid].append((v, F(str(i['grams']))))
        for fid, righe in termini.items():
            tetto = F(str(tetti[fid]))
            massimi = defaultdict(F)  # per posto nel pasto: al più una portata di ogni tipo
            for v, grammi in righe:
                posto = v.ricetta.riga['meal_slot'], v.ricetta.gruppo_contorno
                massimi[posto] = max(massimi[posto], grammi * w._limiti_cache[v.ricetta.riga['id'], False] / R.FATTORE_SCALA)
            if sum(massimi.values()) <= tetto:
                continue
            den = lcm(tetto.denominator, *(x.denominator for _, x in righe))
            w.regola('porzioni', lin([(v.fattore, int(x * den)) for v, x in righe]) <= int(tetto * den) * R.FATTORE_SCALA)
        if pasto in KCAL_MINIME:
            energia = lin([t for v in voci for t in v.nutrienti['kcal']])
            w.regola('calorie', energia >= ceil((KCAL_MINIME[pasto] + R.MARGINE_KCAL) * S))
    massimo = floor((proteine_massime(w.profilo) - R.MARGINE_G) * S)
    for g in w.giorni_attivi:
        w.regola('proteine_minime', lin([t for v in w.voci if v.giorno == g for t in v.nutrienti['proteine_g']]) <= massimo)


def verifica(piano, catalogo, profilo, *, pasti_minimi=True):
    """Ricontrollo sui grammi veri del piano già formattato."""
    limite = float(proteine_massime(profilo))
    for giorno in piano['giorni']:
        proteine = 0
        for pasto in giorno['pasti']:
            grammi = defaultdict(float)
            for piatto in pasto['piatti']:
                for i in piatto['ingredienti']:
                    grammi[i['food_id']] += i['grammi']
            kcal = 0
            for fid, g in grammi.items():
                food = catalogo.foods[fid]
                kcal += g * food['kcal_100g'] / 100
                proteine += g * food['protein_100g'] / 100
                tetto = tetto_pasto(catalogo, fid) if pasto['tipo'] in ('pranzo', 'cena') else None
                if tetto is not None and g > float(tetto) + 1e-6:
                    raise ValueError('Ricontrollo esatto: troppo ' + fid + ' nello stesso pasto')
            if pasti_minimi and kcal < KCAL_MINIME.get(pasto['tipo'], 0) - 1e-6:
                raise ValueError('Ricontrollo esatto: pasto troppo piccolo')
        if proteine > limite + 1e-6:
            raise ValueError('Ricontrollo esatto: troppe proteine nel giorno')
