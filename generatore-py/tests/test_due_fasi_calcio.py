import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from quadrio_gen import ab, due_fasi_calcio, servizio_ab
from quadrio_gen.catalogo import carica


GENERATORE = Path(__file__).resolve().parents[1]
BANCO = GENERATORE.parent / 'banco'
CALCIO = 'calcium_mg_100g'


@pytest.fixture(scope='module')
def richiesta():
    profili = json.loads((BANCO / 'profili.json').read_text())
    profilo = next(p for p in profili if p['id'] == 'P01')
    return {
        'profilo': {**profilo, 'inizio_settimana': '2026-11-09'},
        'kcal': profilo['kcal'],
        'protein_g_min': 66,
        'seme': 101,
        'fotografia': str(BANCO / 'catalogo/2026-11-06-2H.json'),
        'fotografia_sha256': '03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6',
    }


@pytest.fixture(scope='module')
def catalogo(richiesta):
    return carica(richiesta['fotografia'], richiesta['fotografia_sha256'])


def test_clone_disattiva_solo_il_vincolo_ar_del_calcio(richiesta, catalogo, tmp_path):
    cat, p, componenti = servizio_ab.prepara_richiesta(richiesta, catalogo)
    with ab.contesto(p, 0, componenti):
        w = ab.ModelloAB(cat, p, richiesta['seme'], richiesta['protein_g_min'])
    prima = tmp_path / 'prima.bin'
    dopo = tmp_path / 'dopo.bin'
    ripristinato = tmp_path / 'ripristinato.bin'
    assert w.m.export_to_file(str(prima))
    fase1 = due_fasi_calcio._clona_senza_ar_calcio(w)
    assert w.m.export_to_file(str(dopo))
    assert prima.read_bytes() == dopo.read_bytes()

    originale = w.m.proto.constraints[w.vincolo_ar_calcio]
    disattivato = fase1.m.proto.constraints[w.vincolo_ar_calcio]
    assert originale.has_linear()
    assert disattivato.has_bool_and() and not disattivato.bool_and.literals
    assert not w.m.proto.assumptions and not fase1.m.proto.assumptions
    assert fase1.m.validate() == ''
    disattivato.copy_from(originale)
    assert fase1.m.export_to_file(str(ripristinato))
    assert prima.read_bytes() == ripristinato.read_bytes()


def esegui_processo(richiesta):
    esecuzione = subprocess.run(
        [sys.executable, '-B', '-m', 'quadrio_gen.due_fasi_calcio'],
        cwd=GENERATORE,
        input=json.dumps(richiesta),
        text=True,
        capture_output=True,
        timeout=25,
    )
    assert esecuzione.returncode == 0, esecuzione.stderr
    out = json.loads(esecuzione.stdout)
    assert out['esito'] == 'piano', out['diagnostica']
    return out


@pytest.fixture(scope='module')
def piano(richiesta):
    return esegui_processo(richiesta)


def test_piano_due_fasi_rispetta_ar_calcio(piano, catalogo, richiesta):
    calcio = sum(
        Fraction(str(i['grammi'])) * Fraction(str(catalogo.foods[i['food_id']].get(CALCIO) or 0)) / 100
        for giorno in piano['giorni']
        for pasto in giorno['pasti']
        for piatto in pasto['piatti']
        for i in piatto['ingredienti']
    )
    assert calcio >= 7 * ab.target_micro(richiesta['profilo'])[CALCIO]


def test_stesso_seme_stesso_piano_in_due_processi(piano, richiesta):
    secondo = esegui_processo(richiesta)
    for campo in ('seme', 'giorni', 'inizio_settimana', 'gradino', 'concessioni'):
        assert piano[campo] == secondo[campo]


def test_ripartenza_riusa_modello_e_hint_cambiando_solo_il_seme(monkeypatch, richiesta, catalogo):
    modelli = []
    tentativi = []
    hint = {0: 1}

    def costruisci(*args):
        w = object()
        modelli.append(w)
        return w

    def risolvi(request, w, inizio, scadenza, prove, *, seme_solver, hint_integrale):
        tentativi.append((w, seme_solver, hint_integrale, scadenza - inizio))
        return {'esito': 'impossibile', 'stato_ricerca': 'ricerca_inconclusa'}

    monkeypatch.setattr(ab, 'ModelloAB', costruisci)
    monkeypatch.setattr(due_fasi_calcio, '_fase1', lambda w, scadenza: hint)
    monkeypatch.setattr(due_fasi_calcio, '_prepara_hint_integrale', lambda w, hint, scadenza: hint)
    monkeypatch.setattr(servizio_ab, 'esegui_modello', risolvi)

    out = due_fasi_calcio.genera_due_fasi(richiesta, catalogo)
    assert out['stato_ricerca'] == 'ricerca_inconclusa'
    assert len(modelli) == 1
    assert len(tentativi) == 2
    assert tentativi[0][:3] == (modelli[0], 101, hint)
    assert tentativi[1][:3] == (modelli[0], 1810080012, hint)
    assert tentativi[0][2] is tentativi[1][2]
    assert 0 < tentativi[0][3] <= 15 < tentativi[1][3] <= 20
