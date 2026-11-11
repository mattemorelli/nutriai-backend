import copy
import json
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest

from quadrio_gen import ab, due_fasi_calcio, servizio_ab
from quadrio_gen.catalogo import carica


GENERATORE = Path(__file__).resolve().parents[1]
BANCO = GENERATORE.parent / 'banco'
CALCIO = 'calcium_mg_100g'


def richiesta_profilo(id_profilo, target):
    profili = json.loads((BANCO / 'profili.json').read_text())
    profilo = next(p for p in profili if p['id'] == id_profilo)
    return {
        'profilo': {**profilo, 'inizio_settimana': '2026-11-09'},
        'kcal': profilo['kcal'],
        'protein_g_min': target,
        'seme': 101,
        'fotografia': str(BANCO / 'catalogo/2026-11-06-2H.json'),
        'fotografia_sha256': '03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6',
    }


@pytest.fixture(scope='module')
def richiesta():
    return richiesta_profilo('P01', 66)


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
    inizio = time.monotonic()
    esecuzione = subprocess.run(
        [sys.executable, '-B', '-m', 'quadrio_gen.due_fasi_calcio'],
        cwd=GENERATORE,
        input=json.dumps(richiesta),
        text=True,
        capture_output=True,
        timeout=20.5,
    )
    assert time.monotonic() - inizio <= 20.5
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


def piano_senza_tempi(piano):
    out = copy.deepcopy(piano)
    out.pop('tempo_ms')
    diagnostica = out['diagnostica']
    diagnostica.pop('due_fasi_tempi')
    diagnostica['due_fasi_tentativi'] = [(seme, esito) for seme, esito, _ in diagnostica['due_fasi_tentativi']]
    for settimana in diagnostica['settimana']:
        settimana.pop('tempo_deterministico')
    return out


@pytest.mark.parametrize(('id_profilo', 'target'), [
    ('P01', 66), ('P10', 76), ('P14', 77), ('P20', 102), ('P30', 94),
])
def test_stesso_seme_stesso_piano_in_due_processi(id_profilo, target, request):
    richiesta = richiesta_profilo(id_profilo, target)
    primo = request.getfixturevalue('piano') if id_profilo == 'P01' else esegui_processo(richiesta)
    secondo = esegui_processo(richiesta)
    assert piano_senza_tempi(primo) == piano_senza_tempi(secondo)


def test_ripartenza_riusa_modello_e_calcola_un_nuovo_hint(monkeypatch, richiesta, catalogo):
    modelli = []
    fase1 = []
    fase2 = []
    istante = 100.0

    def costruisci(*args):
        nonlocal istante
        w = object()
        modelli.append(w)
        istante += 3
        return w

    def rilassa(w, seme, scadenza):
        nonlocal istante
        fase1.append((w, seme, istante, scadenza))
        istante += 2
        return {0: seme}

    def risolvi(request, w, inizio, scadenza, prove, *, seme_solver, hint_integrale):
        nonlocal istante
        fase2.append((w, seme_solver, istante, scadenza, hint_integrale))
        istante += 2
        return {'esito': 'impossibile', 'stato_ricerca': 'ricerca_inconclusa'}

    monkeypatch.setattr(due_fasi_calcio, 'time', SimpleNamespace(monotonic=lambda: istante))
    monkeypatch.setattr(ab, 'ModelloAB', costruisci)
    monkeypatch.setattr(due_fasi_calcio, '_fase1', rilassa)
    monkeypatch.setattr(due_fasi_calcio, '_prepara_hint_integrale', lambda w, hint, scadenza: hint)
    monkeypatch.setattr(servizio_ab, 'esegui_modello', risolvi)

    out = due_fasi_calcio._genera_due_fasi(richiesta, catalogo, t0=100, deadline=120)
    assert out['stato_ricerca'] == 'ricerca_inconclusa'
    assert len(modelli) == 1
    semi = [101, 1810080012, 1810120515, 1810161018]
    assert [s for _, s, _, _ in fase1] == semi
    assert [s for _, s, _, _, _ in fase2] == semi
    for w, seme, inizio, scadenza, hint in fase2:
        assert w is modelli[0] and hint == {0: seme}
        assert 0 < scadenza - inizio <= 5 and scadenza < 120
    for k, (w, _, inizio, scadenza) in enumerate(fase1):
        cap = 4 if k % 2 == 0 else 1.5
        assert w is modelli[0] and 0 < scadenza - inizio <= cap
        assert 120 - inizio >= 4
    assert [scadenza - inizio for _, _, inizio, scadenza in fase1[:3]] == pytest.approx([3.85, 1.35, 3.85])
    assert 120 - istante < 4


def test_generazione_bloccata_termina_entro_20_secondi_e_mezzo(monkeypatch, tmp_path):
    richiesta = richiesta_profilo('P25', 103)
    avvia = subprocess.Popen
    marcatore = tmp_path / 'solver-bloccato'
    processi = []

    codice = '''
import sys
import time
from pathlib import Path
from ortools.sat.python import cp_model
from quadrio_gen import due_fasi_calcio

marcatore = Path(sys.argv[1])
def blocca_solver(*args, **kwargs):
    marcatore.touch()
    time.sleep(32)

cp_model.CpSolver.solve = blocca_solver
sys.argv[1:] = ['--lavoratore']
raise SystemExit(due_fasi_calcio.main())
'''

    def lavoratore_bloccato(args, **kwargs):
        figlio = avvia([sys.executable, '-B', '-c', codice, str(marcatore)], **kwargs)
        processi.append(figlio)
        return figlio

    monkeypatch.setattr(subprocess, 'Popen', lavoratore_bloccato)
    inizio = time.monotonic()
    out = due_fasi_calcio.genera_due_fasi(richiesta, None)
    assert time.monotonic() - inizio <= 20.5
    assert marcatore.exists()
    assert len(processi) == 1 and processi[0].poll() is not None
    assert out['stato_ricerca'] == 'ricerca_inconclusa'
    assert out['diagnostica']['limite_tempo_raggiunto'] is True
    assert out['tempo_ms'] <= 20_000
