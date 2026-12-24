"""Calendario A sul catalogo offline corrente, con settimana e seme fissi."""
import json
import subprocess
import sys
import time
from fractions import Fraction

import pytest

from quadrio_gen import ab, due_fasi_calcio, servizio_ab, regole as R
from quadrio_gen.calendario import da_profilo_banco, da_profilo
from quadrio_gen.catalogo import carica
from quadrio_gen.quote import assetto
from quadrio_gen.servizio_jsonl import esegui_linea
from test_due_fasi_calcio import GENERATORE, richiesta_profilo


@pytest.fixture(scope='module')
def catalogo():
    req = richiesta_profilo('P01', 66, True)
    return carica(req['fotografia'], req['fotografia_sha256'])


def genera(req, catalogo):
    start = time.monotonic()
    cat, p, componenti = servizio_ab.prepara_richiesta(req, catalogo)
    cal = da_profilo(p)
    with ab.contesto(p, 0, componenti):
        w = ab.ModelloAB(cat, p, req['seme'], req['protein_g_min'])
        assert set(w.pasti) == {(g, pasto) for g in range(1, 8)
                                for pasto in cal.pasti_richiesti(g)} | {
            (g, 'spuntino_'+str(i)) for g in w.giorni_attivi if cal.scelta == 'tutti'
            for i in range(1, R.SPUNTINI_MAX+1)}
        assert w.m.validate() == ''
        out = servizio_ab.esegui_modello(req, w, start, start+30, [], hint_integrale={})
    print(p['id'], cal.scelta, round(time.monotonic()-start, 3), out and out['esito'])
    return out, (len(w.m.proto.variables), len(w.m.proto.constraints))


@pytest.mark.parametrize('ident,target', [('P01',66), ('P32',60), ('P28',90), ('P35',96)])
def test_impronta_modello_tutti(catalogo, tmp_path, ident, target):
    req = richiesta_profilo(ident, target, True)

    def binario(nome):
        cat, p, componenti = servizio_ab.prepara_richiesta(req, catalogo)
        with ab.contesto(p, 0, componenti):
            w = ab.ModelloAB(cat, p, req['seme'], target)
            path = tmp_path / nome
            assert w.m.export_to_file(str(path))
            return path.read_bytes()

    prima = binario('prima.bin')
    req['profilo']['calendario'] = da_profilo_banco(req['profilo']).come_dict()
    assert prima == binario('dopo.bin')


@pytest.mark.parametrize('ident,target', [('P01',66), ('P32',60)])
def test_identita_tutti(catalogo, ident, target):
    req = richiesta_profilo(ident, target, True)
    prima, dimensioni = genera(req, catalogo)
    p = req['profilo']
    p['calendario'] = da_profilo_banco(p).come_dict()
    dopo, nuove = genera(req, catalogo)
    assert prima['esito'] == dopo['esito'] == 'piano'
    assert dimensioni == nuove
    if ident == 'P01':
        assert {k:v for k,v in prima.items() if k != 'tempo_ms'} == {
            k:v for k,v in dopo.items() if k != 'tempo_ms'}
    assert dopo['copertura']['D'] == 7 and dopo['copertura']['N'] == 14


def genera_jsonl(req):
    # Processo separato come nel servizio, con tutti i gradini e i tempi ordinari.
    proc = subprocess.run(
        [sys.executable, '-B', '-m', 'quadrio_gen.servizio_jsonl'],
        cwd=GENERATORE, input=json.dumps(req) + '\n', text=True,
        capture_output=True, check=True,
    )
    out = json.loads(proc.stdout)
    print(req['profilo']['id'], req['seme'], 'calendario' in req['profilo'],
          out['esito'], out.get('gradino'), round(out['tempo_ms']/1000, 3), flush=True)
    assert out['esito'] == 'piano', out.get('motivo') or out.get('messaggio')
    assert out['seme'] == req['seme']
    return out


def verifica_piano_feriale(out, catalogo, p):
    assert out['esito'] == 'piano'
    assert out['tempo_ms'] <= 60_000
    assert due_fasi_calcio._rispetta_ar_calcio(out, catalogo, p)
    assert [g['giorno'] for g in out['giorni']] == list(range(1, 8))
    cal = da_profilo(p)
    ricette = {r.riga['id']: r.riga for r in catalogo.ricette}
    # Entrambi i profili lasciano automatici gli spuntini della settimana intera.
    ammessi = {f'spuntino_{i}' for i in range(1, R.SPUNTINI_MAX + 1)}
    for g in out['giorni']:
        richiesti = set(cal.pasti_richiesti(g['giorno']))
        pasti = {m['id']: m for m in g['pasti']}
        assert len(pasti) == len(g['pasti'])
        assert richiesti <= pasti.keys() <= richiesti | ammessi
        for nome, pasto in pasti.items():
            assert pasto['tipo'] == ('spuntino' if nome in ammessi else nome)
            assert pasto['piatti']
        if g['giorno'] <= 5:
            assert all(ricette[d['dish_id']]['trasportabile'] for d in pasti['pranzo']['piatti'])


@pytest.mark.lento
@pytest.mark.parametrize('ident,target,seme', [('P35', 96, 101), ('P28', 90, 101)])
def test_tutti_due_fasi(catalogo, ident, target, seme):
    req = richiesta_profilo(ident, target, True)
    req['seme'] = seme
    prima = genera_jsonl(req)
    p = req['profilo']
    verifica_piano_feriale(prima, catalogo, p)
    p['calendario'] = da_profilo_banco(p, scelta='tutti').come_dict()
    assert [g for g, stati in p['calendario']['stati'].items()
            if stati['pranzo'] == 'da_portare'] == ['1', '2', '3', '4', '5']
    dopo = genera_jsonl(req)
    assert dopo['copertura']['D'] == 7 and dopo['copertura']['N'] == 14
    verifica_piano_feriale(dopo, catalogo, p)
    if ident == 'P28':
        assert prima['gradino'] == dopo['gradino']
        assert prima['giorni'] == dopo['giorni']


def parziale(scelta):
    req = richiesta_profilo('P01', 66, True)
    p = req['profilo']
    p['calendario'] = da_profilo_banco(p, scelta=scelta).come_dict()
    return req


@pytest.mark.parametrize('scelta,D,N', [
    ('pranzo_e_cena',4.9,14), ('solo_colazione',1.19,0),
    ('solo_pranzo',2.38,7), ('solo_cena',2.52,7),
])
def test_scelte(catalogo, scelta, D, N):
    req = parziale(scelta)
    p = req['profilo']
    cal = da_profilo(p)
    out, _ = genera(req, catalogo)
    if out['esito'] != 'piano':
        assert out['motivo']['spiegazione']
        return
    assert not any(c['regola']=='calorie_media' for c in out['concessioni'])
    cop = out['copertura']
    assert (cop['D'], cop['N'], cop['target_coperto_kcal']) == (D, N, pytest.approx(1500*D))
    assert 0.97*1500*D <= sum(g['totali']['kcal'] for g in out['giorni']) <= 1.03*1500*D
    assert sum(g['totali']['sale_g'] for g in out['giorni']) < 5*D
    assert sum(g['totali']['fibra_g'] for g in out['giorni']) >= 25*D
    for g in out['giorni']:
        giorno = g['giorno']
        assert tuple(m['id'] for m in g['pasti']) == cal.pasti_richiesti(giorno)
        assert 1350*cal.quota(giorno) <= g['totali']['kcal'] <= 1650*cal.quota(giorno)
        for m in g['pasti']:
            kcal = sum(d['totali']['kcal'] for d in m['piatti'])
            atteso = 15*{'colazione': 17, 'pranzo': 34, 'cena': 36}[m['tipo']]
            assert .8*atteso <= kcal <= 1.2*atteso
            for d in m['piatti']:
                for i in d['ingredienti']:
                    gruppo = i['gruppo']
                    if gruppo:
                        tipo = R.RUOLI_COLAZIONE['gruppi'].get(i['food_id']) if d.get('componenti_colazione') else None
                        tetto = R.tetto_porzione(gruppo, catalogo.foods[i['food_id']],
                                                 m['modello']=='piatto_unico', gruppo_colazione=tipo)
                        assert i['grammi'] <= tetto


@pytest.mark.parametrize('vuota', [False, True])
def test_giorno_vuoto_e_prima_colazione_martedi(catalogo, vuota):
    req = parziale('solo_colazione')
    stati = req['profilo']['calendario']['stati']
    for g in stati if vuota else ['1']:
        stati[g]['colazione'] = 'fuori'
    out, _ = genera(req, catalogo)
    assert out['esito']=='piano'
    assert out['copertura']['D'] == (0 if vuota else 1.02)
    assert out['copertura']['giorni'][0]['fuori'] == ['colazione']
    primo = out['giorni'][0]
    assert primo['pasti'] == [] and primo['motivo'] and 'totali' not in primo
    if not vuota:
        assert out['giorni'][1]['pasti'][0]['tipo']=='colazione'


def test_calendario_non_valido():
    req = parziale('solo_pranzo')
    req['profilo']['calendario']['stati']['2']['pranzo'] = 'errato'
    out = esegui_linea(json.dumps(req))
    assert out['esito']=='errore_richiesta' and 'Calendario' in out['messaggio'] and 'pranzo' in out['messaggio']


def test_quote_rotazione_e_gradini():
    p = parziale('solo_cena')['profilo']
    limiti, frequenze, *_ = assetto(p)
    assert limiti['pesce']==(1,2) and limiti['legumi']==(1,None)
    assert limiti['carne_rossa']==(0,1) and frequenze['carne_rossa']==Fraction(1,2)
    assert sum(lo for lo,_ in limiti.values())==3
    assert assetto({**p,'inizio_settimana':'2026-11-16'})[0] != limiti
    assert assetto(parziale('solo_colazione')['profilo'])[:2]==({}, {})
    p.update(kcal=3500,numero_spuntini=1)
    for step in range(ab.ULTIMO_PASSO+1):
        assert not {'calorie_media','spuntini'} & ab.concessioni_attive(p,step)
        with ab.contesto(p,step,concesse={'calorie_media','spuntini'}):
            assert R.TOLLERANZA_MEDIA == Fraction(3,100)
            assert R.SPUNTINI_MIN == R.SPUNTINI_MAX == 0
