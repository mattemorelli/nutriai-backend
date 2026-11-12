import copy
import json
import subprocess
import sys
import time
from collections import Counter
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


def test_ripartenza_e_scala_senza_prove(monkeypatch, richiesta, catalogo):
    modelli = []
    gradini = []
    fase1 = []
    fase2 = []
    istante = 100.0

    def passa(w, step, concesse):
        w.step = step
        w.concesse = concesse
        gradini.append((step, concesse))

    def costruisci(cat, p, seme, target, diagnostica, step, *, concesse):
        nonlocal istante
        w = SimpleNamespace(step=step, concesse=concesse, voci=[])
        w.passa_a_calorie_e_varieta = lambda step, concesse: passa(w, step, concesse)
        modelli.append(w)
        gradini.append((step, concesse))
        istante += 1
        return w

    def rilassa(w, seme, scadenza):
        nonlocal istante
        fase1.append((w, seme, scadenza - istante))
        istante += min(.5, scadenza - istante)
        return {0: seme}

    def risolvi(request, w, inizio, scadenza, prove, *, seme_solver, hint_integrale):
        nonlocal istante
        assert prove == []
        assert hint_integrale == {0: seme_solver} or hint_integrale == {}
        fase2.append((w.step, seme_solver, scadenza))
        istante += min(2, scadenza - istante)
        return {'esito': 'impossibile', 'stato_ricerca': 'ricerca_inconclusa'}

    monkeypatch.setattr(due_fasi_calcio, 'time', SimpleNamespace(monotonic=lambda: istante))
    monkeypatch.setattr(ab, 'ModelloAB', costruisci)
    monkeypatch.setattr(due_fasi_calcio, '_fase1', rilassa)
    monkeypatch.setattr(due_fasi_calcio, '_prepara_hint_integrale', lambda w, hint, scadenza: hint)
    monkeypatch.setattr(servizio_ab, 'esegui_modello', risolvi)

    out = due_fasi_calcio._genera_due_fasi(richiesta, catalogo, t0=100, deadline=120)
    assert out['stato_ricerca'] == 'ricerca_inconclusa'
    assert len(modelli) == 2
    assert gradini == [
        (0, set()), (2, {'calorie_media', 'varieta_settimanale'}),
        (ab.ULTIMO_PASSO, set(ab.RELAX) - {'spuntini'}),
    ]
    assert fase1[0][0] is fase1[1][0] is modelli[0]
    assert [s for _, s, _ in fase2] == [due_fasi_calcio._deriva_seme(101, k) for k in range(len(fase2))]
    assert fase1[0][2] == pytest.approx(3.85)
    assert fase1[1][2] == pytest.approx(1.35)
    for step, _, scadenza in fase2:
        assert scadenza <= 100 + dict(due_fasi_calcio.SCALA)[step]
    assert istante <= 119.5


def test_gradino_b_equivale_a_ricostruire_il_modello(catalogo):
    richiesta = richiesta_profilo('P34', 90)
    cat, p, componenti = servizio_ab.prepara_richiesta(richiesta, catalogo)
    with ab.contesto(p, 0, componenti):
        w = ab.ModelloAB(cat, p, 101, 90)
    with ab.contesto(p, 2, componenti):
        w.passa_a_calorie_e_varieta(2, ab.concessioni_attive(p, 2))
        ricostruito = ab.ModelloAB(cat, p, 101, 90, step=2)

    assert w.m.validate() == ''
    assert len(w.m.proto.variables) == len(ricostruito.m.proto.variables)
    assert all(str(a) == str(b) for a, b in zip(w.m.proto.variables, ricostruito.m.proto.variables))

    def vincoli_attivi(modello):
        return Counter(str(c) for c in modello.m.proto.constraints if not (c.has_bool_and() and not c.bool_and.literals))

    assert vincoli_attivi(w) == vincoli_attivi(ricostruito)


def test_terzo_spuntino_anticipato_da_un_limite_energetico(monkeypatch, richiesta, catalogo):
    richiesta = {**richiesta, 'kcal': 3200}
    costruiti = []

    def costruisci(cat, p, seme, target, diagnostica, step, *, concesse):
        w = SimpleNamespace(step=step, concesse=concesse, voci=[])
        costruiti.append(w)
        return w

    def serve(w):
        assert w.concesse == set()
        return True

    def risolvi(request, w, inizio, scadenza, prove, **kwargs):
        assert w.concesse == {'spuntini'}
        return {'esito': 'piano', 'diagnostica': {}}

    monkeypatch.setattr(ab, 'ModelloAB', costruisci)
    monkeypatch.setattr(due_fasi_calcio, 'serve_terzo_spuntino', serve)
    monkeypatch.setattr(due_fasi_calcio, '_fase1', lambda *args: {})
    monkeypatch.setattr(due_fasi_calcio, '_prepara_hint_integrale', lambda w, hint, scadenza: hint)
    monkeypatch.setattr(due_fasi_calcio, '_rispetta_ar_calcio', lambda *args: True)
    monkeypatch.setattr(servizio_ab, 'esegui_modello', risolvi)
    inizio = time.monotonic()
    out = due_fasi_calcio._genera_due_fasi(richiesta, catalogo, inizio, inizio + 20)
    assert out['diagnostica']['spuntino_iniziale'] is True
    assert [(w.step, w.concesse) for w in costruiti] == [(0, set()), (0, {'spuntini'})]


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
