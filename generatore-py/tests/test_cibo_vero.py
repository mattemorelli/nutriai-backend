"""Solo cibo vero: nessuna polvere, tetti per pasto, pasti non minuscoli, proteine del giorno."""
import hashlib
import json
from pathlib import Path

import pytest

from quadrio_gen import cibo_vero, regole as R
from quadrio_gen.ab import prepara_catalogo, ricette_colazione_componenti
from quadrio_gen.catalogo import carica

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())['file']
PROFILO = {'peso_kg': 70, 'altezza_cm': 175, 'kcal': 2200}


@pytest.fixture(scope='module')
def cat():
    return prepara_catalogo(carica(FOTO, hashlib.sha256(FOTO.read_bytes()).hexdigest()))


def test_componenti_colazione_senza_polveri_aceti_e_friselle(cat):
    componenti = {fid for fid, _, _ in ricette_colazione_componenti(cat)}
    assert not componenti & {'173177', '173469', 'crema_riso_it', 'friselle_it'}
    assert {'latte_ps_it', '171284', 'mela_it', 'avena_it', 'fette_biscottate_sg_it'} <= componenti
    assert componenti <= set(R.RUOLI_COLAZIONE['gruppi'])


def piano(tipo, *piatti):
    return {'giorni': [{'giorno': 1, 'pasti': [{'tipo': tipo, 'piatti': [
        {'ingredienti': [{'food_id': f, 'grammi': g} for f, g in p.items()]} for p in piatti]}]}]}


def test_ricontrollo(cat):
    cena = {'uovo_grande_it': 100, 'pane_comune_crea': 60, '171413': 15}
    cibo_vero.verifica(piano('cena', cena, {'170393': 200}), cat, PROFILO)
    with pytest.raises(ValueError, match='troppo 170393'):
        cibo_vero.verifica(piano('cena', {**cena, '170393': 200}, {'170393': 200}), cat, PROFILO)
    with pytest.raises(ValueError, match='troppo 169230'):
        cibo_vero.verifica(piano('cena', {**cena, '169230': 12}), cat, PROFILO)
    with pytest.raises(ValueError, match='troppo piccolo'):
        cibo_vero.verifica(piano('colazione', {'mela_it': 150}), cat, PROFILO)
    cibo_vero.verifica(piano('colazione', {'mela_it': 150}), cat, PROFILO, pasti_minimi=False)


def test_proteine_massime():
    assert float(cibo_vero.proteine_massime(PROFILO)) == pytest.approx(154)
    assert float(cibo_vero.proteine_massime({**PROFILO, 'kcal': 3500})) == pytest.approx(236.25)
