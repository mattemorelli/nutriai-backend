"""Blocco 8: limiti di input, avviso 5.000 kcal, sottopeso grave, calibrazione sulle pesate."""
import copy
import datetime

import pytest

from quadrio_gen import calibrazione_fabbisogno as cal
from quadrio_gen import due_fasi_calcio, limiti_input as L


def richiesta(**profilo):
    base = {'eta': 40, 'peso_kg': 70, 'altezza_cm': 170, 'kcal': 2000}
    base.update(profilo)
    return {'profilo': base, 'kcal': base['kcal'], 'seme': 101, 'protein_g_min': 60}


# ---- B: limiti di input ----
# Valori ammessi (bordi inclusi) e valori fuori limite per ogni campo numerico.
# Ogni caso parte da una persona "neutra" (40 anni, 70 kg, 170 cm: BMI 24,2) e cambia UN solo campo,
# cosi' il BMI non interferisce, salvo dove e' esplicitamente detto.
@pytest.mark.parametrize('campo,ok,fuori', [
    ('eta', [18, 19, 99, 100], [17, 17.9, 100.1, 101]),
    ('peso_kg', [40, 40.1, 219.9, 220], [39.9, 39, 220.1, 221]),
    ('altezza_cm', [140, 140.1, 209.9, 210], [139.9, 139, 210.1, 211]),
])
def test_limiti_numerici(campo, ok, fuori):
    for v in ok:
        out = L.controlla(richiesta(**{campo: v}))
        # i bordi del peso/altezza possono dare un BMI estremo (per esempio peso 40 con altezza 170 = BMI 13,8):
        # li' scatta il sottopeso grave, che e' un'altra regola, ma mai INPUT_FUORI_LIMITE
        assert out is None or out['motivo']['codice'] != 'INPUT_FUORI_LIMITE', (campo, v)
    for v in fuori:
        out = L.controlla(richiesta(**{campo: v}))
        assert out['esito'] == 'errore_input'
        m = out['motivo']
        assert m['codice'] == 'INPUT_FUORI_LIMITE' and m['campo'] == campo and m['valore'] == v
        assert m['frase'] and m['frase_en'] and 'limite_min' in m and 'limite_max' in m


def test_peso_40_altezza_170_e_sottopeso_grave_non_fuori_limite():
    # 40 kg e' dentro il limite del peso, ma con 170 cm il BMI e' 13,8 (< 16)
    out = L.controlla(richiesta(peso_kg=40, altezza_cm=170))
    assert out['esito'] == 'impossibile' and out['motivo']['codice'] == 'GRAVE_SOTTOPESO_MEDICO'


@pytest.mark.parametrize('ore,fuori', [(0, False), (1.99, False), (2, False), (2.01, True), (3, True)])
def test_attivita_massimo_due_ore(ore, fuori):
    out = L.controlla(richiesta(attivita_ore_giorno=ore))
    if fuori:
        assert out['esito'] == 'errore_input' and out['motivo']['campo'] == 'attivita_ore_giorno'
        assert out['motivo']['codice'] == 'INPUT_FUORI_LIMITE'
    else:
        assert out is None


# altezza 170: BMI 18,5 -> 53,465 kg; BMI 16 -> 46,24 kg
def test_dimagrire_sotto_bmi_18_5():
    out = L.controlla(richiesta(peso_kg=53.4, obiettivo='dimagrire'))  # BMI 18,477
    assert out['esito'] == 'errore_input'
    m = out['motivo']
    assert m['codice'] == 'INPUT_FUORI_LIMITE' and m['campo'] == 'obiettivo'
    assert m['proposta'] == {'obiettivo': 'mantenere'} and m['frase'] and m['frase_en']


def test_dimagrire_esattamente_bmi_18_5_ammesso():
    # 185 cm: 18,5 * 1,85^2 = 63,3125 -> 63.3125 non e' un peso reale tipico; usiamo altezza 200, 74 kg = 18,5 esatto
    assert L.controlla(richiesta(peso_kg=74, altezza_cm=200, obiettivo='dimagrire')) is None
    assert L.controlla(richiesta(peso_kg=73.9, altezza_cm=200, obiettivo='dimagrire'))['motivo']['campo'] == 'obiettivo'
    assert L.controlla(richiesta(peso_kg=74.1, altezza_cm=200, obiettivo='dimagrire')) is None


def test_sottopeso_non_blocca_mantenere():
    assert L.controlla(richiesta(peso_kg=53.4, obiettivo='mantenere')) is None
    assert L.controlla(richiesta(peso_kg=53.4)) is None


# ---- C: BMI < 16 ----
def test_grave_sottopeso_bmi_16():
    # altezza 200: BMI 16 = 64 kg esatti; sotto 16 = 63,9
    assert L.controlla(richiesta(peso_kg=64, altezza_cm=200)) is None
    assert L.controlla(richiesta(peso_kg=64.1, altezza_cm=200)) is None
    out = L.controlla(richiesta(peso_kg=63.9, altezza_cm=200))
    assert out['esito'] == 'impossibile' and out['giorni'] == []
    m = out['motivo']
    assert m['codice'] == 'GRAVE_SOTTOPESO_MEDICO'
    assert 'medico' in m['frase'] and 'doctor' in m['frase_en']
    assert out['stato_ricerca'] == 'nessun_piano'


def test_grave_sottopeso_vince_su_dimagrire():
    out = L.controlla(richiesta(peso_kg=45, altezza_cm=190, obiettivo='dimagrire'))
    assert out['motivo']['codice'] == 'GRAVE_SOTTOPESO_MEDICO'


def test_limite_peso_prima_del_bmi():
    assert L.controlla(richiesta(peso_kg=39, altezza_cm=170))['motivo']['codice'] == 'INPUT_FUORI_LIMITE'


# ---- C: 5.000 kcal ----
@pytest.mark.parametrize('kcal,capped', [(4999, False), (5000, False), (5000.5, True), (5001, True), (7000, True)])
def test_limita_kcal(kcal, capped):
    r = richiesta(kcal=kcal)
    r2, avviso = L.limita_kcal(r)
    if capped:
        assert r2['kcal'] == 5000 and r2['profilo']['kcal'] == 5000 and r['kcal'] == kcal
        assert avviso['codice'] == 'LIMITE_5000_KCAL_ATLETI' and avviso['kcal_richieste'] == kcal
        assert avviso['frase'] and avviso['frase_en']
    else:
        assert r2 is r and avviso is None


def test_genera_due_fasi_cap_aggiunge_avviso(monkeypatch):
    viste = []

    def finto(richiesta, cat0, inizio, **_):
        viste.append(richiesta['kcal'])
        return {'esito': 'piano', 'avvisi': [{'codice': 'ALTRO'}]}
    monkeypatch.setattr(due_fasi_calcio, '_genera_due_fasi', finto)
    out = due_fasi_calcio.genera_due_fasi(richiesta(kcal=6200), None)
    assert viste == [5000]
    assert [a['codice'] for a in out['avvisi']] == ['LIMITE_5000_KCAL_ATLETI', 'ALTRO']


def test_genera_due_fasi_valido_identico(monkeypatch):
    r = richiesta()
    visti = []
    monkeypatch.setattr(due_fasi_calcio, '_genera_due_fasi',
                        lambda richiesta, cat0, inizio, **_: visti.append(richiesta) or {'esito': 'piano', 'avvisi': []})
    out = due_fasi_calcio.genera_due_fasi(r, None)
    assert visti[0] is r and out['avvisi'] == []


def test_genera_due_fasi_rifiuta_input_fuori_limite(monkeypatch):
    monkeypatch.setattr(due_fasi_calcio, '_genera_due_fasi', lambda *a, **k: pytest.fail('non deve cercare'))
    assert due_fasi_calcio.genera_due_fasi(richiesta(eta=17), None)['motivo']['codice'] == 'INPUT_FUORI_LIMITE'


def test_main_esegui_rifiuta_prima_del_catalogo():
    from quadrio_gen import main
    out = main.esegui(richiesta(peso_kg=300))
    assert out['esito'] == 'errore_input' and 'tempo_ms' in out


# ---- A: calibrazione ----
INIZIO = datetime.date(2026, 11, 1)


def serie(giorni=21, kg0=80.0, per_settimana=0.0, rumore=(0, 0.2, -0.2, 0.1, -0.1, 0.15, -0.15), passo=1):
    return [{'data': (INIZIO + datetime.timedelta(days=d)).isoformat(),
             'kg': round(kg0 + per_settimana * d / 7 + rumore[d % len(rumore)], 2)}
            for d in range(0, giorni, passo)]


def test_stabile_mantenere_nessuna_correzione():
    out = cal.calibra(serie(), 2200, 'mantenere')
    assert not out['correzione'] and out['kcal'] == 2200 and out['motivo'] == 'NESSUNA_CORREZIONE_GIA_IN_LINEA'
    assert {f['id'] for f in out['fonti']} == {'PMID 13594881', 'PMID 21872751'}


def test_in_calo_troppo_veloce_mantenere_alza_calorie_con_tetto():
    out = cal.calibra(serie(per_settimana=-1.0), 2000, 'mantenere')
    assert out['correzione'] and out['kcal'] == 2100 and out['delta_kcal'] == 100
    assert out['motivo'] == 'CALIBRAZIONE_APPLICATA'


def test_in_aumento_mantenere_abbassa_calorie_con_tetto():
    out = cal.calibra(serie(per_settimana=0.6), 2500, 'mantenere')
    assert out['correzione'] and 2400 <= out['kcal'] < 2500 and out['delta_kcal'] >= -100


def test_dimagrire_ritmo_giusto_nessuna_correzione():
    # -0,6% di 80 kg = -0,48 kg/sett: gia' in linea
    assert not cal.calibra(serie(per_settimana=-0.48), 2000, 'dimagrire')['correzione']
    assert not cal.calibra(serie(per_settimana=-0.48), 2000, 'dimagrimento')['correzione']


def test_dimagrire_peso_fermo_abbassa_con_tetto():
    out = cal.calibra(serie(), 2300, 'dimagrire')
    assert out['correzione'] and out['kcal'] < 2300 and out['delta_kcal'] >= -100


def test_aumentare_peso_fermo_alza():
    assert cal.calibra(serie(), 2600, 'aumentare')['kcal'] > 2600


def test_correzione_mai_sotto_minimo_sicuro():
    out = cal.calibra(serie(), 1230, 'dimagrire')
    assert out['kcal'] >= 1200
    out2 = cal.calibra(serie(), 1200, 'dimagrire')
    assert not out2['correzione'] and out2['kcal'] == 1200 and out2['motivo'] == 'NESSUNA_CORREZIONE_MINIMO_SICURO'
    out3 = cal.calibra(serie(), 1700, 'dimagrire', basale_kcal=1690)
    assert out3['kcal'] >= 1690


def test_mai_sopra_5000():
    assert cal.calibra(serie(per_settimana=-1.0), 4990, 'mantenere')['kcal'] <= 5000


def test_rumorosa_ma_ok_usa_media_mobile():
    rum = (0.5, -0.4, 0.3, -0.5, 0.4, -0.3, 0.0)
    out = cal.calibra(serie(rumore=rum), 2200, 'mantenere')
    assert not out['correzione'] and out['motivo'] == 'NESSUNA_CORREZIONE_GIA_IN_LINEA'


def test_troppo_rumore_nessuna_correzione():
    rum = (2.4, -2.4, 2.0, -2.0, 1.8, -1.8, 0.0)
    out = cal.calibra(serie(rumore=rum), 2200, 'mantenere')
    assert not out['correzione'] and out['motivo'] == 'NESSUNA_CORREZIONE_DATI_STRANI'


@pytest.mark.parametrize('giorni,passo', [(13, 1), (0, 1), (10, 1), (21, 5)])
def test_dati_insufficienti(giorni, passo):
    out = cal.calibra(serie(giorni=giorni, per_settimana=-1.0, passo=passo), 2000, 'mantenere')
    assert not out['correzione'] and out['motivo'] == 'NESSUNA_CORREZIONE_DATI_INSUFFICIENTI'


def test_esattamente_due_settimane_ok():
    out = cal.calibra(serie(giorni=15, per_settimana=-1.0), 2000, 'mantenere')
    assert out['correzione']


def test_buco_lungo():
    s = [p for i, p in enumerate(serie(giorni=28, per_settimana=-1.0)) if not 8 <= i <= 17]
    out = cal.calibra(s, 2000, 'mantenere')
    assert not out['correzione'] and out['motivo'] == 'NESSUNA_CORREZIONE_BUCHI'
    assert out['dettagli']['buco_max_giorni'] == 11


def test_buco_di_sette_giorni_ammesso():
    s = [p for i, p in enumerate(serie(giorni=28, per_settimana=-1.0)) if not 8 <= i <= 13]
    assert cal.calibra(s, 2000, 'mantenere')['correzione']


@pytest.mark.parametrize('sbagliato', [7.5, '7,5', 750, 0, -80])
def test_refuso_nessuna_correzione(sbagliato):
    s = serie(per_settimana=-1.0)
    s[9]['kg'] = sbagliato
    out = cal.calibra(s, 2000, 'mantenere')
    assert not out['correzione'] and out['motivo'] == 'NESSUNA_CORREZIONE_DATI_STRANI'


def test_salto_enorme_plausibile_nel_range():
    s = serie()
    s[10]['kg'] += 6
    assert cal.calibra(s, 2000, 'mantenere')['motivo'] == 'NESSUNA_CORREZIONE_DATI_STRANI'


def test_tendenza_impossibile_nessuna_correzione():
    # -3 kg a settimana = oltre 1500 kcal/giorno di bilancio
    out = cal.calibra(serie(per_settimana=-3.0, rumore=(0,)), 2000, 'mantenere')
    assert not out['correzione'] and out['motivo'] == 'NESSUNA_CORREZIONE_DATI_STRANI'


@pytest.mark.parametrize('kcal,ob', [(None, 'mantenere'), (0, 'mantenere'), (2000, 'boh'), (True, 'mantenere')])
def test_input_non_validi_non_sollevano(kcal, ob):
    assert cal.calibra(serie(), kcal, ob)['motivo'] == 'NESSUNA_CORREZIONE_DATI_NON_VALIDI'


def test_pesate_malformate_e_non_ordinate():
    assert cal.calibra([{'data': 'ieri', 'kg': 80}], 2000, 'mantenere')['motivo'] == 'NESSUNA_CORREZIONE_DATI_NON_VALIDI'
    assert cal.calibra([], 2000, 'mantenere')['motivo'] == 'NESSUNA_CORREZIONE_DATI_INSUFFICIENTI'
    s = serie(per_settimana=-1.0)
    assert cal.calibra(list(reversed(s)), 2000, 'mantenere') == cal.calibra(s, 2000, 'mantenere')


def test_non_modifica_input():
    s = serie(per_settimana=-1.0)
    copia = copy.deepcopy(s)
    cal.calibra(s, 2000, 'mantenere')
    assert s == copia


def test_media_mobile():
    mm = cal.media_mobile([(INIZIO, 80.0), (INIZIO + datetime.timedelta(days=1), 82.0),
                           (INIZIO + datetime.timedelta(days=9), 79.0)])
    assert [round(m, 2) for _, m, _ in mm] == [80.0, 81.0, 79.0]


# ---- correzioni del revisore sul Blocco 8 ----
def _serie_lineare(per_settimana, kg0=80.0, giorni=21):
    return [{'data': (INIZIO + datetime.timedelta(days=d)).isoformat(), 'kg': kg0 + per_settimana * d / 7}
            for d in range(giorni)]


def test_tendenza_lineare_dimagrire_ritmo_esatto_gia_in_linea():
    # -0,48 kg/sett senza rumore, ~80 kg, 2000 kcal: il ritmo e' quello voluto (-0,6%)
    out = cal.calibra(_serie_lineare(-0.48), 2000, 'dimagrire')
    assert not out['correzione'] and out['kcal'] == 2000 and out['motivo'] == 'NESSUNA_CORREZIONE_GIA_IN_LINEA'
    assert out['dettagli']['tendenza_kg_settimana'] == pytest.approx(-0.48, abs=0.005)


def test_tendenza_lineare_mantenere_e_aumentare_gia_in_linea():
    assert cal.calibra(_serie_lineare(0.0), 2200, 'mantenere')['motivo'] == 'NESSUNA_CORREZIONE_GIA_IN_LINEA'
    # +0,25% di 80 kg = +0,2 kg/sett
    out = cal.calibra(_serie_lineare(0.2), 2600, 'aumentare')
    assert not out['correzione'] and out['motivo'] == 'NESSUNA_CORREZIONE_GIA_IN_LINEA'


def test_tendenza_esatta_su_serie_lineare():
    out = cal.calibra(_serie_lineare(-0.9), 2000, 'mantenere')
    assert out['dettagli']['tendenza_kg_settimana'] == pytest.approx(-0.9, abs=0.005)


def test_finestra_iniziale_con_meno_di_tre_pesate_non_basta():
    # una pesata ogni 4 giorni: ogni finestra di 7 giorni ha al massimo 2 pesate
    s = _serie_lineare(-1.0, giorni=29)[::4]
    out = cal.calibra(s, 2000, 'mantenere')
    assert not out['correzione'] and out['motivo'] == 'NESSUNA_CORREZIONE_DATI_INSUFFICIENTI'


def test_data_none_o_tipo_strano_non_solleva():
    for brutta in (None, 5, 3.5, ['2026-11-01'], {'a': 1}):
        assert cal.calibra([{'data': brutta, 'kg': 70}], 2000, 'mantenere')['motivo'] == 'NESSUNA_CORREZIONE_DATI_NON_VALIDI'
        mista = serie(per_settimana=-1.0) + [{'data': brutta, 'kg': 70}]
        out = cal.calibra(mista, 2000, 'mantenere')
        assert not out['correzione'] and out['motivo'] == 'NESSUNA_CORREZIONE_DATI_NON_VALIDI'
    assert cal.calibra([None, 'x', 3], 2000, 'mantenere')['motivo'] == 'NESSUNA_CORREZIONE_DATI_NON_VALIDI'


@pytest.mark.parametrize('campo', ['eta', 'peso_kg', 'altezza_cm', 'attivita_ore_giorno', 'kcal'])
@pytest.mark.parametrize('brutto', [float('nan'), float('inf'), float('-inf')])
def test_non_finiti_rifiutati_con_json_valido(campo, brutto):
    import json
    out = L.controlla(richiesta(**{campo: brutto}))
    assert out['esito'] == 'errore_input'
    assert out['motivo']['codice'] == 'INPUT_FUORI_LIMITE' and out['motivo']['campo'] == campo
    assert out['motivo']['valore'] is None
    json.dumps(out, allow_nan=False)


def test_main_esegui_applica_tetto_5000_anche_senza_catalogo_offline(monkeypatch):
    # ramo "non offline" di main.esegui: fotografie vecchie senza origine_offline
    from quadrio_gen import catalogo, formato, main, modello
    visti = []

    class Cat:
        fotografia = {}

    monkeypatch.setattr(catalogo, 'carica', lambda p, s: Cat())

    def finto_genera(cat, kcal, seme, profilo, prot):
        visti.append((kcal, profilo.get('kcal')))
        return [], False, None, {}
    monkeypatch.setattr(modello, 'genera', finto_genera)
    monkeypatch.setattr(formato, 'piano', lambda *a, **k: {'esito': 'piano', 'giorni': []})
    r = richiesta(kcal=6200)
    r.update(fotografia='x', fotografia_sha256='y')
    out = main.esegui(r)
    assert visti == [(5000, 5000)]
    assert [a['codice'] for a in out['avvisi']] == ['LIMITE_5000_KCAL_ATLETI']
    assert r['kcal'] == 6200


def test_troppo_presto_dopo_ultima_correzione():
    s = serie(per_settimana=-1.0)  # ultima pesata: INIZIO + 20 giorni
    fine = INIZIO + datetime.timedelta(days=20)
    presto = cal.calibra(s, 2000, 'mantenere', ultima_correzione=fine - datetime.timedelta(days=6))
    assert not presto['correzione'] and presto['motivo'] == 'NESSUNA_CORREZIONE_TROPPO_PRESTO'
    ok = cal.calibra(s, 2000, 'mantenere', ultima_correzione=(fine - datetime.timedelta(days=7)).isoformat())
    assert ok['correzione']
    assert cal.calibra(s, 2000, 'mantenere', ultima_correzione='boh')['motivo'] == 'NESSUNA_CORREZIONE_DATI_NON_VALIDI'
    assert cal.calibra(s, 2000, 'mantenere', ultima_correzione=None)['correzione']


def test_kcal_attuali_oltre_5000_non_diventa_un_taglio():
    out = cal.calibra(serie(per_settimana=-1.0), 5200, 'mantenere')  # senza il fix: "correzione" a 5000
    assert not out['correzione'] and out['kcal'] == 5200 and out['motivo'] == 'NESSUNA_CORREZIONE_KCAL_OLTRE_LIMITE'


@pytest.mark.parametrize('obiettivo', [[], {}])
def test_calibrazione_obiettivo_non_hashable(obiettivo):
    out = cal.calibra([], 2200, obiettivo)
    assert out['motivo'] == 'NESSUNA_CORREZIONE_DATI_NON_VALIDI'
    assert out['correzione'] is False
    assert out['kcal'] == 2200


@pytest.mark.parametrize('obiettivo', [[], {}])
def test_servizio_calibrazione_obiettivo_non_hashable(obiettivo):
    import json
    from quadrio_gen.servizio_jsonl import esegui_linea

    r = richiesta(obiettivo=obiettivo) | {'operazione': 'calibra', 'pesate': []}
    out = esegui_linea(json.dumps(r))
    assert out['esito'] == 'errore_input'
    assert out['motivo']['campo'] == 'obiettivo'
