import copy
from fractions import Fraction

import pytest

from quadrio_gen import regole_pasti

from quadrio_gen import ab, cambio_pasto
from quadrio_gen.calendario import FLAG_QUOTA_MINIMA, PASTI, da_profilo, genera_piatti, percentuali_pasti
from quadrio_gen.cambio_pasto import cambia_pasto
from quadrio_gen.due_fasi_calcio import genera_due_fasi
from quadrio_gen.quote import gruppo
from test_cambio_pasto import base, serializza
from test_due_fasi_calcio import richiesta_profilo


def imposta(*args, **kwargs):
    from quadrio_gen.sgarro import imposta_sgarro
    return imposta_sgarro(*args, **kwargs)


def piano_minimo(calendario):
    copertura = calendario.copertura(2000)
    return {
        'esito': 'piano',
        'copertura': copertura,
        'giorni': [
            {'giorno': g['giorno'], 'pasti': [{'id': p, 'piatti': []} for p in g['richiesti']]}
            for g in copertura['giorni']
        ],
    }


def verifica_quote(piano, kcal, da_giorno, *, gia_parziale=False, tolleranza=.03):
    for giorno, copertura in zip(piano['giorni'][da_giorno:], piano['copertura']['giorni'][da_giorno:]):
        assert set(copertura.get('libero', ())).isdisjoint(m['id'] for m in giorno['pasti'])
        parti = percentuali_pasti(kcal, piano['copertura'].get('quota_pasti') == 'minima')
        quote = {p: kcal * parti[p] / 100 for p in copertura['richiesti']}
        spuntini = piano['copertura']['scelta'] == 'tutti' and bool(quote)
        totale = sum(quote.values()) + spuntini * kcal * parti['spuntini'] / 100
        assert copertura['quota'] == pytest.approx(totale / kcal)
        energie = {}
        for m in giorno['pasti']:
            energie[m['id']] = sum(p['totali']['kcal'] for p in m['piatti'])
        assert set(energie).intersection(PASTI) == set(quote)
        assert sum(energie.values()) == pytest.approx(totale, rel=tolleranza)
        if gia_parziale or copertura['quota'] < 1:
            for pasto in quote:
                numero = sum(m['tipo'] == 'spuntino' for m in giorno['pasti']) if spuntini else 2
                minimo, massimo = regole_pasti.limiti(pasto, kcal, numero)
                assert minimo <= energie[pasto] <= massimo


@pytest.mark.parametrize('giorni', [[6], [5, 6], [4, 5, 6]])
def test_sgarri_futuri_con_una_rigenerazione(base, giorni, monkeypatch):
    piano, opzioni = base
    prima = serializza(piano)
    chiamate = []
    rigenera = cambio_pasto._rigenera

    def conta(*args, **kwargs):
        chiamate.append(1)
        return rigenera(*args, **kwargs)

    monkeypatch.setattr(cambio_pasto, '_rigenera', conta)
    out = imposta(piano, giorni, oggi=3, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    assert chiamate == [1]
    assert out['registrati'] == []
    dopo = out['piano']
    assert serializza(dopo['giorni'][:4]) == serializza(piano['giorni'][:4])
    assert serializza(piano) == prima
    assert [g['giorno'] - 1 for g in dopo['copertura']['giorni'] if g['libero'] == ['cena']] == giorni
    verifica_quote(dopo, opzioni['kcal'], 4)


@pytest.mark.parametrize('giorni', [[], [0, 1, 2, 3], [2, 2], [True], [-1], [7], '2'])
def test_giorni_non_validi(base, giorni):
    out = imposta(base[0], giorni, oggi=6)
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == 'SGARRO_GIORNI_NON_VALIDI'


def test_scelta_pasto(base):
    piano, opzioni = base
    req = richiesta_profilo('P01', 66, True)
    cal = da_profilo(req['profilo']).come_dict()
    cal['scelta'] = 'pranzo_e_cena'
    req['profilo']['calendario'] = cal
    parziale = copy.deepcopy(piano)
    parziale['copertura'] = da_profilo(req['profilo']).copertura(opzioni['kcal'])
    for g in parziale['giorni']:
        g['pasti'] = [m for m in g['pasti'] if m['id'] != 'colazione']
    out = imposta(parziale, [6], 'colazione', oggi=6)
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == 'PASTO_NON_RICHIESTO'
    assert imposta(parziale, [6], oggi=6)['esito'] == 'piano'
    cal['stati']['7']['colazione'] = 'libero'
    with pytest.raises(ValueError, match='PASTO_NON_RICHIESTO'):
        da_profilo(req['profilo'])


def test_pasto_fuori_e_libero_nello_stesso_giorno(base):
    piano, opzioni = base
    fuori = cambia_pasto(piano, 6, 'pranzo', oggi=5, **opzioni)
    assert fuori['esito'] == 'piano', fuori.get('motivo')
    out = imposta(fuori['piano'], [6], oggi=5, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    cop = out['piano']['copertura']['giorni'][6]
    assert cop['fuori'] == ['pranzo']
    assert cop['libero'] == ['cena']
    verifica_quote(out['piano'], opzioni['kcal'], 6, gia_parziale=True)
    rifiuto = imposta(fuori['piano'], [6], 'pranzo', oggi=5)
    assert rifiuto['esito'] == 'errore_input'
    assert rifiuto['motivo']['codice'] == 'PASTO_GIA_FUORI'


def test_sgarro_tramite_cambia_pasto(base):
    piano, opzioni = base
    out = cambia_pasto(piano, 6, 'cena', 'libero', oggi=5, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    assert out['piano']['copertura']['giorni'][6]['libero'] == ['cena']
    duplicato = cambia_pasto(out['piano'], 6, 'cena', 'libero', oggi=5)
    assert duplicato['esito'] == 'errore_input'
    assert duplicato['motivo']['codice'] == 'PASTO_GIA_LIBERO'
    dopo = cambia_pasto(out['piano'], 6, 'pranzo', oggi=5, **opzioni)
    assert dopo['esito'] == 'piano', dopo.get('motivo')
    assert dopo['piano']['copertura']['giorni'][6]['libero'] == ['cena']


def test_passato_e_futuro(base):
    piano, opzioni = base
    passato = cambia_pasto(piano, 5, 'cena', 'libero', oggi=5)
    evento = {'giorno': 5, 'pasto': 'cena', 'stato': 'libero'}
    assert passato['registrato'] == evento
    assert serializza(passato['piano']) == serializza(piano)
    out = imposta(piano, [5, 6], oggi=5, **opzioni)
    assert out['esito'] == 'piano', out.get('motivo')
    assert out['registrati'] == [evento]
    assert serializza(out['piano']['giorni'][:6]) == serializza(piano['giorni'][:6])
    assert out['piano']['copertura']['giorni'][5]['libero'] == []
    assert out['piano']['copertura']['giorni'][6]['libero'] == ['cena']


def test_sgarro_multiplo_rifiutato_se_un_pasto_e_gia_libero(monkeypatch):
    cal = da_profilo({}).come_dict()
    cal['stati']['7']['cena'] = 'libero'
    piano = piano_minimo(da_profilo({'calendario': cal}))
    prima = serializza(piano)

    def rigenerazione_inattesa(*args, **kwargs):
        pytest.fail('La richiesta intera deve essere rifiutata prima della rigenerazione.')

    monkeypatch.setattr(cambio_pasto, '_rigenera', rigenerazione_inattesa)
    out = imposta(piano, [4, 5, 6], oggi=4)
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == 'PASTO_GIA_LIBERO'
    assert {'piano', 'registrato', 'registrati'}.isdisjoint(out)
    assert serializza(piano) == prima


def test_generazione_con_calendario_libero(base):
    _, opzioni = base
    req = richiesta_profilo('P01', 66, True)
    cal = da_profilo(req['profilo']).come_dict()
    cal['stati']['7']['cena'] = 'libero'
    cal['stati']['7']['pranzo'] = 'fuori'
    req['profilo']['calendario'] = cal
    assert genera_piatti('libero') is False
    out = genera_due_fasi(req, opzioni['catalogo'])
    assert out['esito'] == 'piano', out.get('motivo')
    assert out['copertura']['giorni'][6]['libero'] == ['cena']
    assert out['copertura']['giorni'][6]['fuori'] == ['pranzo']
    verifica_quote(out, req['kcal'], 0, gia_parziale=True, tolleranza=.10)
    obiettivo_settimanale = req['kcal'] * float(da_profilo(req['profilo']).D)
    assert out['copertura']['target_coperto_kcal'] == pytest.approx(obiettivo_settimanale)
    kcal_settimanali = sum(g['totali']['kcal'] for g in out['giorni'])
    assert kcal_settimanali == pytest.approx(obiettivo_settimanale, rel=.03)


@pytest.mark.parametrize(('stato', 'pasto', 'codice'), [
    ('fuori', 'cena', 'PASTO_GIA_FUORI'),
    ('non_richiesto', 'colazione', 'PASTO_NON_RICHIESTO'),
])
def test_previsione_rifiuta_pasto_escluso(stato, pasto, codice):
    from quadrio_gen.sgarro import previsione_sgarro

    cal = da_profilo({}).come_dict()
    if stato == 'non_richiesto':
        cal['scelta'] = 'pranzo_e_cena'
    else:
        cal['stati']['7'][pasto] = stato
    piano = piano_minimo(da_profilo({'calendario': cal}))
    out = previsione_sgarro(piano, [6], pasto, kcal=2000)
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == codice


@pytest.mark.parametrize('giorni', [[], [0, 1, 2, 3], [2, 2]],
                         ids=['zero_giorni', 'quattro_giorni', 'duplicati'])
def test_previsione_rifiuta_giorni_non_validi(giorni):
    from quadrio_gen.sgarro import previsione_sgarro

    out = previsione_sgarro(piano_minimo(da_profilo({})), giorni, kcal=2000)
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == 'SGARRO_GIORNI_NON_VALIDI'


@pytest.mark.parametrize('kcal', [0, '2000', True, float('inf')],
                         ids=['zero', 'stringa', 'booleano', 'infinito'])
def test_previsione_rifiuta_kcal_non_valide(kcal):
    from quadrio_gen.sgarro import previsione_sgarro

    out = previsione_sgarro(piano_minimo(da_profilo({})), [6], kcal=kcal)
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == 'INPUT_NON_VALIDO'


def test_previsione_rifiuta_pasto_non_ammesso():
    from quadrio_gen.sgarro import previsione_sgarro

    out = previsione_sgarro(piano_minimo(da_profilo({})), [6], 'spuntino_1', kcal=2000)
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == 'INPUT_NON_VALIDO'


def test_previsione_rifiuta_piano_incoerente():
    from quadrio_gen.sgarro import previsione_sgarro

    piano = piano_minimo(da_profilo({}))
    piano['giorni'][6]['pasti'].pop()
    out = previsione_sgarro(piano, [6], kcal=2000)
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == 'INPUT_NON_VALIDO'


@pytest.mark.parametrize('pasto', ['pranzo', 'cena', 'colazione'])
def test_previsione_esatta_e_senza_modifiche(base, pasto):
    from quadrio_gen.sgarro import previsione_sgarro
    piano = base[0]
    prima = copy.deepcopy(piano)
    out = previsione_sgarro(piano, [1, 3], pasto, kcal=2000)
    assert out['esito'] == 'previsione'
    assert piano == prima
    quota = {'colazione': 340, 'pranzo': 700, 'cena': 600}[pasto]
    stimata, minima = (340, 340) if pasto == 'colazione' else (1205, 977)
    surplus = {'centrale': stimata-quota, 'min': minima-quota, 'max': stimata-quota}
    assert out['sgarri'] == [
        {'giorno': g, 'pasto': pasto, 'quota_normale_kcal': quota,
         'stima_kcal': {'centrale': stimata, 'min': minima, 'max': stimata}, 'surplus_kcal': surplus}
        for g in [1, 3]
    ]
    assert out['surplus_settimanale_kcal'] == {k: 2*v for k, v in surplus.items()}
    assert out['variazione_peso_kg'] == {k: float(Fraction(2*v, 7700)) for k, v in surplus.items()}
    assert {f['id'] for f in out['fonti']} == {'PMID 26803805', 'PMC6290483'}
    assert all(t in out['da_confermare'] for t in ('Matteo', '1205', '7700', 'colazione'))


def test_minimi_persi_solo_quando_non_restano_pasti(base):
    piano, opzioni = base
    pasti = {(g['giorno'], m['id']): m for g in piano['giorni'] for m in g['pasti']}
    ricette = {r.riga['id']: r for r in opzioni['catalogo'].ricette}
    con_uova = {k for k, m in pasti.items() if k[1] in ('pranzo', 'cena')
                for d in m['piatti'] if gruppo(ricette[d['dish_id']], opzioni['catalogo']) == 'uova'}
    fissi = set(pasti) - con_uova
    conta = lambda restano: cambio_pasto._minimi_persi(opzioni['catalogo'], opzioni['profilo'], pasti, fissi, restano)
    assert con_uova and conta(0) == {'uova': 1}  # tolto l'unico pasto con le uova, a settimana finita
    assert conta(1) == {}                        # resta un pasto: il minimo si può ancora rispettare


def test_i_minimi_persi_si_dichiarano_e_il_piano_resta_modificabile(base, monkeypatch):
    # Pranzo e cena dell'ultimo giorno tolti: prima il cambio veniva rifiutato.
    piano, opzioni = base
    out = {'piano': piano}
    for pasto in ('pranzo', 'cena', 'colazione'):
        prima = out['piano']
        out = cambia_pasto(prima, 6, pasto, oggi=5, **opzioni)
        if pasto == 'colazione' and out['esito'] == 'nessun_piano':
            # Restano solo due spuntini: se non bastano per il calcio della settimana il rifiuto è giusto.
            # Deve essere l'unica causa: senza quella sola regola si arriva al ricontrollo, che nomina il calcio.
            assert out['motivo']['codice'] == 'VINCOLI_INCOMPATIBILI'
            regola = ab.ModelloAB.regola
            monkeypatch.setattr(ab.ModelloAB, 'regola', lambda w, g, e: regola(
                w, g, True if g == 'micronutriente_calcium_mg_100g' else e))
            senza = cambia_pasto(prima, 6, pasto, oggi=5, **opzioni)
            assert senza['motivo']['dettaglio'] == 'Ricontrollo esatto: calcium_mg_100g'
            return
        assert out['esito'] == 'piano', out.get('motivo')
        perse = {c['gruppo']: c['porzioni_mancanti'] for c in out['piano']['concessioni'] if c.get('causa') == 'cambio_pasto'}
        mancanti = {g: q['atteso'] - q['nel_piano'] for g, q in out['piano']['quote_minimi'].items()
                    if q['nel_piano'] < q['atteso']}
        assert perse == mancanti
