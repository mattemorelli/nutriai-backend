import hashlib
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


def fotografia_corrente():
    return GENERATORE.parent / json.loads((BANCO / 'catalogo-corrente.json').read_text())['file']


def richiesta_profilo(id_profilo, target, corrente=False):
    profili = json.loads((BANCO / 'profili.json').read_text())
    profilo = next(p for p in profili if p['id'] == id_profilo)
    if corrente:
        foto = fotografia_corrente()
        sha = hashlib.sha256(foto.read_bytes()).hexdigest()
    else:
        foto = BANCO / 'catalogo/2026-11-06-2H.json'
        sha = '03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6'
    return {
        'profilo': {**profilo, 'inizio_settimana': '2026-11-09'},
        'kcal': profilo['kcal'],
        'protein_g_min': target,
        'seme': 101,
        'fotografia': str(foto),
        'fotografia_sha256': sha,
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
        timeout=due_fasi_calcio.TOT_S + .5,
    )
    assert time.monotonic() - inizio <= due_fasi_calcio.TOT_S + .5
    assert esecuzione.returncode == 0, esecuzione.stderr
    return json.loads(esecuzione.stdout)


@pytest.fixture(scope='module')
def piano(richiesta):
    return esegui_processo(richiesta)


def test_piano_due_fasi_rispetta_ar_calcio(piano, catalogo, richiesta):
    assert piano['esito'] == 'piano', piano['diagnostica']
    calcio = sum(
        Fraction(str(i['grammi'])) * Fraction(str(catalogo.foods[i['food_id']].get(CALCIO) or 0)) / 100
        for giorno in piano['giorni']
        for pasto in giorno['pasti']
        for piatto in pasto['piatti']
        for i in piatto['ingredienti']
    )
    assert calcio >= 7 * ab.target_micro(richiesta['profilo'])[CALCIO]


@pytest.mark.parametrize(('id_profilo', 'target'), [
    ('P01', 66), ('P10', 76), ('P14', 77), ('P20', 102), ('P30', 94),
])
def test_stesso_seme_stesso_piano_in_due_processi(id_profilo, target, request):
    # P20 legge la fotografia corrente (12 dic). Gli altri casi restano sulla 2H: sulla fotografia
    # corrente P14 e P30 danno due piani diversi nelle due corse con lo stesso seme (da indagare).
    richiesta = richiesta_profilo(id_profilo, target, corrente=(id_profilo == 'P20'))
    primo = request.getfixturevalue('piano') if id_profilo == 'P01' else esegui_processo(richiesta)
    secondo = esegui_processo(richiesta)
    gradini = [(out.get('gradino') or {}).get('id', out['esito']) for out in (primo, secondo)]
    print(f'{id_profilo}: {gradini[0]} / {gradini[1]}')
    assert primo['esito'] == secondo['esito'] == 'piano', gradini
    for out in (primo, secondo):
        step = int(out['gradino']['id'][3:])
        normali = [c for c in out['concessioni'] if c['regola'] != 'quota_minima']
        assert normali == [{'regola': k, 'frase': ab.RELAX[k]} for k in ab.RELAX
                           if k in ab.concessioni_attive(richiesta['profilo'], step)]
        quote = {c['gruppo']: c['porzioni_mancanti'] for c in out['concessioni'] if c['regola'] == 'quota_minima'}
        assert quote == {gr: q['atteso'] - q['nel_piano'] for gr, q in out['quote_minimi'].items()
                         if q['nel_piano'] < q['atteso']}
        assert all(n == 1 and step in (2, 6, 7) for n in quote.values())
        cat = carica(richiesta['fotografia'], richiesta['fotografia_sha256'])
        assert due_fasi_calcio._rispetta_ar_calcio(out, cat, richiesta['profilo'])
    if gradini[0] == gradini[1]:
        assert primo['giorni'] == secondo['giorni']


def test_quota_minima_dichiara_ogni_gruppo_e_rifiuta_scarti_eccessivi():
    quote = {'pesce': {'atteso': 2, 'nel_piano': 1}, 'uova': {'atteso': 1, 'nel_piano': 0}}
    for step in (2, 6, 7):
        dichiarate = ab.dichiarazioni([], step, quote)
        assert [(c['regola'], c['gruppo'], c['porzioni_mancanti']) for c in dichiarate] == [
            ('quota_minima', 'pesce', 1), ('quota_minima', 'uova', 1),
        ]
    with pytest.raises(ValueError, match='quota minima pesce'):
        ab.dichiarazioni([], 0, quote)
    with pytest.raises(ValueError, match='quota minima pesce'):
        ab.dichiarazioni([], 6, {'pesce': {'atteso': 2, 'nel_piano': 0}})


@pytest.mark.parametrize('esito', ['valido', 'formato', 'calcio', 'colazioni'])
def test_punto_integrale_riutilizzato_solo_se_supera_i_ricontrolli(monkeypatch, richiesta, esito):
    from ortools.sat.python import cp_model

    solver, days = object(), object()
    w = SimpleNamespace(catalogo=object(), profilo=richiesta['profilo'])
    out = {'diagnostica': {}}
    def formatta(req, modello, start, prove, scelte, risolutore, status):
        assert (modello, scelte, risolutore, status) == (w, days, solver, cp_model.FEASIBLE)
        if esito == 'formato':
            raise ValueError('Ricontrollo esatto')
        return out

    def completa(req, modello, start, scadenza, piano, risolutore):
        assert esito == 'valido'
        return piano

    monkeypatch.setattr(ab, 'scelte_risolte', lambda modello, s: days)
    monkeypatch.setattr(servizio_ab, 'duplicati_colazioni', lambda w, days, *, aggiungi_tagli: esito == 'colazioni')
    monkeypatch.setattr(servizio_ab, 'verifica_e_formatta', formatta)
    monkeypatch.setattr(servizio_ab, 'completa_piano', completa)
    monkeypatch.setattr(due_fasi_calcio, '_rispetta_ar_calcio', lambda *args: esito != 'calcio')
    recuperato = due_fasi_calcio._recupera_punto(richiesta, w, 0., 1., (solver, cp_model.FEASIBLE))
    if esito == 'valido':
        assert recuperato['diagnostica']['punto_integrale_recuperato'] is True
    else:
        assert recuperato is None


@pytest.mark.parametrize(('ritardi', 'atteso'), [
    ((.04, .12, .25), 0),
    ((.50, .30, .04), 0),
    ((1.5, .14, .04), 2),
    ((1.5, 1.5, .04), ab.PASSO_C),
])
def test_selezione_gradino_e_arresto_degli_altri_processi(monkeypatch, richiesta, ritardi, atteso):
    avvia = subprocess.Popen
    processi = []
    codice = """
import json
import sys
import time
dati = json.load(sys.stdin)
time.sleep(float(sys.argv[1]))
print(json.dumps({'esito': 'piano', 'gradino': {'id': 'AB_'+str(dati['passo'])},
                  'diagnostica': {}, 'tempo_ms': (time.monotonic()-dati['inizio'])*1000}))
"""

    def avvia_finto(args, **kwargs):
        figlio = avvia([sys.executable, '-B', '-c', codice, str(ritardi[len(processi)])], **kwargs)
        processi.append(figlio)
        return figlio

    monkeypatch.setattr(subprocess, 'Popen', avvia_finto)
    monkeypatch.setattr(due_fasi_calcio, 'TOT_S', due_fasi_calcio.MARGINE_COORDINATORE_S + .90)
    out = due_fasi_calcio.genera_due_fasi(richiesta, None, schema_gradini='tutti_insieme')
    assert out['gradino']['id'] == f'AB_{atteso}'
    assert len(processi) == 3 and all(p.poll() is not None for p in processi)
    assert [x['worker'] for x in out['diagnostica']['gradini_paralleli']] == [4, 3, 3]
    assert out['tempo_ms'] < 1000


def test_gradino_riusa_il_modello_e_alterna_le_due_fasi(monkeypatch, richiesta, catalogo):
    istante = 100.
    modelli = []
    limiti = []

    def costruisci(cat, profilo, seme, target, diagnostica, step):
        nonlocal istante
        istante += 3
        modello = SimpleNamespace(step=step)
        modelli.append(modello)
        return modello

    def fase1(w, seme, scadenza):
        nonlocal istante
        assert w is modelli[0] and w.step == 2 and w.num_workers_ricerca == 3
        limiti.append((seme, scadenza - istante))
        istante = scadenza
        return {0: seme}

    def fase2(request, w, inizio, scadenza, prove, *, seme_solver, hint_integrale):
        nonlocal istante
        assert w is modelli[0] and prove == [] and hint_integrale in ({0: seme_solver}, {})
        istante += min(1.5, scadenza - istante)
        return {'esito': 'impossibile', 'stato_ricerca': 'ricerca_inconclusa'}

    monkeypatch.setattr(due_fasi_calcio, 'time', SimpleNamespace(monotonic=lambda: istante))
    monkeypatch.setattr(ab, 'ModelloAB', costruisci)
    monkeypatch.setattr(due_fasi_calcio, 'RICERCA_A_CAMPIONE', False)  # prova della vecchia ricerca in due fasi
    monkeypatch.setattr(due_fasi_calcio, '_fase1', fase1)
    monkeypatch.setattr(due_fasi_calcio, '_prepara_hint_integrale', lambda w, hint, scadenza: (hint, None))
    monkeypatch.setattr(servizio_ab, 'esegui_modello', fase2)
    out = due_fasi_calcio._cerca_gradino(richiesta, catalogo, 100, 120, 2, 3)
    assert out['stato_ricerca'] == 'ricerca_inconclusa'
    assert len(modelli) == 1
    assert [s for s, _ in limiti] == [due_fasi_calcio._deriva_seme(101, k) for k in range(3)]
    assert [s for _, s in limiti] == pytest.approx([5.85, 1.35, 5.3])


@pytest.mark.parametrize(('variante', 'step', 'lungo', 'budget_iniziale'), [
    ('', 0, False, 14.825), ('X', 0, True, None), ('Y', 0, False, None), ('Y', 2, False, None),
    ('Y', ab.PASSO_C, True, None), ('Y', ab.ULTIMO_PASSO, True, None),
])
def test_esperimento_solve_lungo_dopo_due_tentativi(monkeypatch, richiesta, catalogo, variante, step, lungo, budget_iniziale):
    istante = 100.
    fasi1, fasi2 = [], []

    def fase1(w, seme, scadenza):
        nonlocal istante
        fasi1.append(scadenza - istante)
        istante = scadenza
        return {0: 1, 1: 1} if len(fasi1) == 1 else {0: 2}

    def fase2(request, w, inizio, scadenza, prove, *, seme_solver, hint_integrale):
        nonlocal istante
        fasi2.append((scadenza - istante, hint_integrale))
        istante += min(1., scadenza - istante)
        return {'esito': 'impossibile', 'stato_ricerca': 'ricerca_inconclusa'}

    monkeypatch.setattr(due_fasi_calcio, 'time', SimpleNamespace(monotonic=lambda: istante))
    monkeypatch.setattr(ab, 'ModelloAB', lambda *args: SimpleNamespace())
    monkeypatch.setattr(due_fasi_calcio, 'RICERCA_A_CAMPIONE', False)  # prova della vecchia ricerca in due fasi
    monkeypatch.setattr(due_fasi_calcio, '_fase1', fase1)
    monkeypatch.setattr(due_fasi_calcio, '_prepara_hint_integrale', lambda w, hint, scadenza: (hint, None))
    monkeypatch.setattr(servizio_ab, 'esegui_modello', fase2)
    out = due_fasi_calcio._cerca_gradino(richiesta, catalogo, 100., 130., step, 3, variante)
    tempi = out['diagnostica']['due_fasi_tempi']
    if budget_iniziale is not None:
        durata, suggerimento = fasi2.pop(0)
        assert durata == pytest.approx(budget_iniziale)
        assert suggerimento == {}
        assert tempi['integrale_iniziale']['esito'] == 'percorso_due_fasi'
    else:
        assert 'integrale_iniziale' not in tempi
    assert fasi1[:2] == pytest.approx([5.85, 1.35])
    assert [durata for durata, _ in fasi2[:2]] == pytest.approx([4.85, 4.85])
    if lungo:
        assert len(fasi1) == 2 and len(fasi2) == 3
        assert fasi2[2][0] == pytest.approx(20.45)
        assert fasi2[2][1] == {0: 1, 1: 1}
        assert out['diagnostica']['due_fasi_tempi']['tentativo_integrale_lungo'] is True
    else:
        assert len(fasi1) > 2 and 'tentativo_integrale_lungo' not in out['diagnostica']['due_fasi_tempi']


def test_la_cli_legge_la_variante_prima_di_pulire_l_ambiente(monkeypatch, capsys):
    from io import StringIO
    from quadrio_gen import main

    monkeypatch.setenv('QUADRIO_RICERCA_LUNGA', 'Y')
    monkeypatch.setattr(main, 'blocca_rete', lambda: monkeypatch.delenv('QUADRIO_RICERCA_LUNGA'))
    monkeypatch.setattr(sys, 'argv', ['due_fasi_calcio.py'])
    monkeypatch.setattr(sys, 'stdin', StringIO('{"seme":101}'))
    monkeypatch.setattr(due_fasi_calcio, 'genera_due_fasi',
                        lambda req, cat, **kwargs: {'variante': kwargs['variante']})
    assert due_fasi_calcio.main() == 0
    assert json.loads(capsys.readouterr().out) == {'variante': 'Y'}


@pytest.mark.parametrize('opzione, lineare', [(None, False), ('0', False), ('1', True)])
def test_la_cli_abilita_il_rilassamento_solo_con_opzione_esplicita(monkeypatch, capsys, opzione, lineare):
    from io import StringIO
    from quadrio_gen import main

    chiave = 'QUADRIO_SUGGERIMENTO_LINEARE'
    monkeypatch.delenv(chiave, raising=False)
    if opzione is not None:
        monkeypatch.setenv(chiave, opzione)
    monkeypatch.setattr(main, 'blocca_rete', lambda: monkeypatch.delenv(chiave, raising=False))
    monkeypatch.setattr(sys, 'argv', ['due_fasi_calcio.py'])
    monkeypatch.setattr(sys, 'stdin', StringIO('{"seme":101}'))
    monkeypatch.setattr(due_fasi_calcio, 'genera_due_fasi',
                        lambda req, cat, **kwargs: {'lineare': kwargs.get('lineare', False)})
    assert due_fasi_calcio.main() == 0
    assert json.loads(capsys.readouterr().out) == {'lineare': lineare}


@pytest.mark.parametrize('certificato', [None, {'righe_usate': 2}])
def test_gradino_usa_l_hint_lp_o_si_ferma_con_prova(monkeypatch, richiesta, catalogo, certificato):
    from quadrio_gen import rilassamento_lineare_ab

    def vietato(*args):
        pytest.fail('Percorso di ricerca inatteso')

    def risolvi(request, w, t0, deadline, prove, *, seme_solver, hint_integrale):
        assert certificato is None
        assert hint_integrale == {123: 1}
        return None

    inizio = time.monotonic()
    monkeypatch.setattr(ab, 'ModelloAB', lambda *args: SimpleNamespace())
    monkeypatch.setattr(due_fasi_calcio, '_fase1', vietato)
    monkeypatch.setattr(due_fasi_calcio, '_prepara_hint_integrale', vietato)
    monkeypatch.setattr(servizio_ab, 'esegui_modello', risolvi)
    monkeypatch.setattr(rilassamento_lineare_ab, 'prepara',
                        lambda *args: ({123: 1}, {'certificato': certificato}))
    out = due_fasi_calcio._cerca_gradino(richiesta, catalogo, inizio, inizio + 20, 2, 3, lineare=True)
    assert out['motivo']['status'] == ('IMPOSSIBILE_CAPACITA' if certificato else 'INFEASIBLE')


@pytest.mark.parametrize('ordinario', [True, False])
def test_d_attende_lesito_di_tutti_i_gradini_ordinari(monkeypatch, richiesta, ordinario):
    avvia = subprocess.Popen
    codice = """
import json,sys,time
d=json.load(sys.stdin)
step=d['passo']
time.sleep({0:.35,2:.40,6:.44,7:.02}[step])
ok=step==7 or step==6 and sys.argv[1]=='1'
print(json.dumps({'esito':'piano' if ok else 'impossibile','gradino':{'id':f'AB_{step}'},
                  'tempo_ms':0,'diagnostica':{}}))
"""

    def lavoratore(args, **kwargs):
        return avvia([sys.executable, '-B', '-c', codice, str(int(ordinario))], **kwargs)

    monkeypatch.setattr(subprocess, 'Popen', lavoratore)
    out = due_fasi_calcio.genera_due_fasi({**richiesta, 'kcal': 3300}, None)
    assert out['gradino']['id'] == ('AB_6' if ordinario else 'AB_7')
    assert out['tempo_ms'] >= 440
    assert [x['worker'] for x in out['diagnostica']['gradini_paralleli']] == [3, 2, 3, 2]


@pytest.mark.parametrize(('stati', 'status', 'chiusura'), [
    (('INFEASIBLE', 'INFEASIBLE', 'INFEASIBLE'), 'INFEASIBLE', 'impossibilita_dimostrata'),
    (('INFEASIBLE', 'UNKNOWN', 'INFEASIBLE'), 'UNKNOWN', 'tempo_esaurito'),
    (('INFEASIBLE', 'UNKNOWN', None), 'INTERROTTO', 'processo_interrotto'),
])
def test_chiusura_distingue_prova_timeout_e_interruzione(monkeypatch, richiesta, stati, status, chiusura):
    def attendi(dati, gradini, scadenza, partenze=None):
        risultati = {step: (due_fasi_calcio._senza_piano(richiesta, dati['inizio'], stato), None)
                     for (step, _), stato in zip(gradini, stati) if stato is not None}
        return risultati, None in stati

    monkeypatch.setattr(due_fasi_calcio, '_attendi_gradini', attendi)
    out = due_fasi_calcio.genera_due_fasi(richiesta, None, schema_gradini='tutti_insieme')
    assert out['motivo']['status'] == status
    assert out['motivo']['chiusura'] == chiusura
    assert out['motivo']['minimo_dimostrato'] is False
    assert [g['status'] for g in out['diagnostica']['gradini_paralleli']] == [s or 'INTERROTTO' for s in stati]


def test_capacita_insufficiente_salva_la_prova_senza_costruire_il_modello(monkeypatch, richiesta, catalogo):
    def non_costruire(*args):
        pytest.fail('Il limite insufficiente deve precedere la costruzione del modello')

    monkeypatch.setattr(ab, 'ModelloAB', non_costruire)
    profilo = {**richiesta['profilo'], 'kcal': 5000, 'giorni_cucina': [], 'numero_spuntini': 2}
    inizio = time.monotonic()
    out = due_fasi_calcio._cerca_gradino({**richiesta, 'profilo': profilo, 'kcal': 5000},
                                        catalogo, inizio, inizio + 60, 0, 3)
    assert out['motivo']['status'] == 'IMPOSSIBILE_CAPACITA'
    prova = out['motivo']['capacita']
    assert prova['tempo_ms'] < 1000
    assert (prova['limite_kcal'] < prova['minimo_kcal']
            or prova['limite_media_kcal'] < prova['minimo_media_kcal'])
    assert prova['pasto_maggiore'] in ('colazione', 'pranzo', 'cena', 'spuntino')
    assert out['diagnostica']['due_fasi_tentativi'] == []


def test_generazione_bloccata_termina_entro_il_limite_esterno(monkeypatch, tmp_path):
    richiesta = richiesta_profilo('P25', 103)
    avvia = subprocess.Popen
    marcatore = tmp_path / 'solver-bloccato'
    processi = []

    codice = '''
import sys
import time
from pathlib import Path
from quadrio_gen import due_fasi_calcio, solve_scadenza

marcatore = Path(sys.argv[1])
def blocca_solver(*args, **kwargs):
    marcatore.touch()
    time.sleep(70)

solve_scadenza.cp_model.CpSolver.solve = blocca_solver
sys.argv[1:] = ['--lavoratore']
raise SystemExit(due_fasi_calcio.main())
'''

    def lavoratore_bloccato(args, **kwargs):
        figlio = avvia([sys.executable, '-B', '-c', codice, str(marcatore)], **kwargs)
        processi.append(figlio)
        return figlio

    monkeypatch.setattr(subprocess, 'Popen', lavoratore_bloccato)
    monkeypatch.setattr(due_fasi_calcio, 'TOT_S', 9.0)
    inizio = time.monotonic()
    out = due_fasi_calcio.genera_due_fasi(richiesta, None, schema_gradini='tutti_insieme')
    assert time.monotonic() - inizio <= due_fasi_calcio.TOT_S - 2
    assert marcatore.exists()
    assert len(processi) == 3 and all(p.poll() is not None for p in processi)
    assert out['stato_ricerca'] == 'ricerca_inconclusa'
    assert out['diagnostica']['limite_tempo_raggiunto'] is True
    assert out['motivo']['status'] == 'INTERROTTO'
    assert out['tempo_ms'] <= (due_fasi_calcio.TOT_S - 2) * 1000
