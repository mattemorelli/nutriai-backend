import hashlib
import json

import pytest

from _catalogo import ROOT, carica_fotografia
from quadrio_gen import catalogo


@pytest.fixture
def foto_vuota():
    return {'tabelle': {nome: {'righe': []} for nome in
                        ('foods', 'dishes', 'dish_ingredients', 'categorie_alimenti')}}


def test_catalogo_richiede_la_classificazione(foto_vuota):
    with pytest.raises(TypeError, match='classificazione'):
        catalogo.Catalogo(foto_vuota)


def test_carica_richiede_il_file_legato_allo_sha(tmp_path, monkeypatch, foto_vuota):
    percorso = tmp_path / 'fotografia.json'
    raw = json.dumps(foto_vuota).encode()
    percorso.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    dati = tmp_path / 'dati'
    dati.mkdir()
    (dati / 'classificazione.json').write_text(json.dumps({
        'fotografia_sha256': digest, 'alimenti': {},
    }))
    monkeypatch.setattr(catalogo, '__file__', str(tmp_path / 'quadrio_gen/catalogo.py'))

    with pytest.raises(FileNotFoundError, match=rf'Classificazione mancante.*{digest}'):
        catalogo.carica(percorso, digest)


def test_carica_il_catalogo_corrente_con_tutti_i_piatti():
    corrente = json.loads((ROOT / 'banco/catalogo-corrente.json').read_text())
    assert len(carica_fotografia(ROOT / corrente['file']).ricette) == 362 + len(json.loads(
        (ROOT / 'banco/catalogo-overlay/2026-12-24-notte.json').read_text())['piatti'])
