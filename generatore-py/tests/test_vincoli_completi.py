"""Blocco 7 parte C: vincoli alimentari completi (14 allergeni UE, lattosio, carne, legumi, diete).

Ogni test usa la fotografia di lancio vera. Un piano non deve mai contenere un ingrediente escluso.
"""
import copy
import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pytest

from quadrio_gen import due_fasi_calcio as due
from quadrio_gen import regole as R
from quadrio_gen.ab import prepara_catalogo
from quadrio_gen.catalogo import Catalogo, canonica_categoria, carica, ricette_riservate

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / 'banco/catalogo/2026-12-24-piatti-nuovi.json'
SHA = hashlib.sha256(FOTO.read_bytes()).hexdigest()
VINCOLI = [*R.ALLERGENI_UE, *R.ALTRI_VINCOLI]


@pytest.fixture(scope='module')
def cat():
    return prepara_catalogo(carica(FOTO, SHA))


def profilo(chiave, tipo='allergia', dieta='onnivoro'):
    return {'dieta': dieta, 'vincoli': [{'tipo': tipo, 'severita': 'assoluto', 'categoria': chiave}]}


def con_tag(cat, chiave):
    cats = {chiave, *R.CONTENUTE.get(chiave, [])}
    return {fid for fid, cc in cat.categorie.items() if cats.intersection(cc)}


@pytest.mark.parametrize('chiave', VINCOLI)
def test_nessun_piatto_ammesso_contiene_l_alimento_escluso(cat, chiave):
    tag = con_tag(cat, chiave)
    ammessi = cat.ammesse(profilo(chiave))
    assert ammessi, chiave
    assert not [r.riga['name'] for r in ammessi if any(i['food_id'] in tag for i in r.ingredienti)]


@pytest.mark.parametrize('chiave', VINCOLI)
def test_un_piatto_che_contiene_l_allergene_e_escluso_e_gli_altri_restano(cat, chiave):
    tag = con_tag(cat, chiave)
    # La soia esce solo a chi evita il latte: lì si confronta con quella persona.
    comuni = profilo('lattosio')['vincoli'] if chiave == 'soia' else []
    persona = {**profilo(chiave), 'vincoli': comuni + profilo(chiave)['vincoli']}
    base = {r.riga['id'] for r in cat.ammesse({'dieta': 'onnivoro', 'vincoli': comuni})}
    ammessi = {r.riga['id'] for r in cat.ammesse(persona)}
    con_allergene = {r.riga['id'] for r in cat.ricette if any(i['food_id'] in tag for i in r.ingredienti)}
    if not tag:
        # arachidi, lupini, carne processata: nessun alimento nella fotografia, il vincolo non toglie niente.
        assert ammessi == base
        return
    if not con_allergene:
        # senape: l'alimento esiste ma nessun piatto della fotografia lo usa. Ne costruiamo uno.
        r0 = next(r for r in cat.ricette if r.riga['id'] in base)
        extra = dict(r0.ingredienti[0], food_id=sorted(tag)[0])
        finto = replace(r0, ingredienti=r0.ingredienti + (extra,), riga={**r0.riga, 'id': 'finto-' + chiave})
        copia = copy.copy(cat)
        copia.ricette = [*cat.ricette, finto]
        copia.ammesse = lambda p: [r for r in Catalogo.ammesse(copia, p)]
        assert 'finto-' + chiave in {r.riga['id'] for r in copia.ammesse({'dieta': 'onnivoro', 'vincoli': []})}
        assert 'finto-' + chiave not in {r.riga['id'] for r in copia.ammesse(profilo(chiave))}
        return
    assert base & con_allergene, f'nessun piatto della fotografia contiene {chiave}'
    assert not ammessi & con_allergene
    riservate = ricette_riservate({'vincoli': comuni}) - ricette_riservate(persona) - con_allergene  # piatti solo per chi ne ha bisogno
    if chiave == 'lattosio':
        # Chi scrive «allergia» può essere allergico al latte: neanche il latte senza lattosio gli va dato.
        riservate -= {r.riga['id'] for r in cat.ricette if any(i['food_id'] == '2705391' for i in r.ingredienti)}
    assert ammessi == (base - con_allergene) | riservate  # 0 esclusi per errore


def test_categorie_senza_alimenti_sono_valide_e_dichiarate(cat):
    for chiave in ('arachidi', 'lupini', 'carne_processata'):
        p = profilo(chiave)
        assert cat.vincoli_senza_alimenti(p) == [chiave]
        assert cat.vietati(p) == cat.vietati({'dieta': 'onnivoro', 'vincoli': []})
    assert cat.vincoli_senza_alimenti(profilo('glutine')) == []


def test_categoria_sconosciuta_resta_un_errore(cat):
    with pytest.raises(ValueError, match='Categoria esclusa vuota'):
        cat.vietati(profilo('cioccolato_bianco'))


@pytest.mark.parametrize('nome,codice', [
    ('latte', 'proteine_latte'), ('milk', 'proteine_latte'), ('frutta a guscio', 'frutta_guscio'),
    ('Frutta Guscio', 'frutta_guscio'), ('anidride solforosa e solfiti', 'solfiti'),
    ('anidride solforosa', 'solfiti'), ('glutine', 'glutine'), ('proteine_latte', 'proteine_latte'),
])
def test_il_nome_dell_allergene_vale_come_il_codice(cat, nome, codice):
    assert canonica_categoria(nome) == codice
    assert cat.vietati(profilo(nome)) == cat.vietati(profilo(codice))


def test_latte_animale_esclude_formaggi_e_yogurt_ma_non_i_latti_vegetali(cat):
    vietati = cat.vietati(profilo('latte'))
    for fid in ('yogurt_magro_it', '170848', 'ricotta_it', 'latte_ps_it'):
        assert fid in vietati
    assert 'latte_soia_it' not in vietati
    # La mandorla è l'alternativa alla soia: solo se evita anche quella (REGOLE-PIATTI.md, I2).
    assert 'latte_mandorla_it' in vietati
    assert 'latte_mandorla_it' not in cat.vietati({'vincoli': profilo('latte')['vincoli'] + profilo('soia')['vincoli']})


def test_glutine_prudente_include_avena_e_non_i_prodotti_senza_glutine(cat):
    vietati = cat.vietati(profilo('glutine'))
    for fid in ('avena_it', 'orzo_it', 'farro_perlato_it', '169745', 'couscous_integrale_it', 'pangrattato_it', 'curry_it'):
        assert fid in vietati, fid
    for fid in ('pane_senza_glutine_it', 'fette_biscottate_sg_it', 'fiocchi_mais_sg_it', 'riso_venere_it'):
        assert fid not in vietati, fid


def test_la_dieta_si_somma_ai_vincoli(cat):
    p = {'dieta': 'vegetariano', 'vincoli': [{'tipo': 'allergia', 'severita': 'assoluto', 'categoria': 'uova'}]}
    vietati = cat.vietati(p)
    assert 'uovo_grande_it' in vietati and 'salmone_selvaggio_it' in vietati
    assert 'tofu_it' in vietati  # solo a chi evita il latte o è vegano (REGOLE-PIATTI.md, I2)
    assert 'tofu_it' not in cat.vietati({**p, 'vincoli': p['vincoli'] + profilo('lattosio')['vincoli']})


def test_non_gradito_preferibile_non_e_un_vincolo_assoluto(cat):
    p = {'dieta': 'onnivoro', 'vincoli': [{'tipo': 'non_gradito', 'severita': 'preferibile', 'categoria': 'pesce'}]}
    assert cat.vietati(p) == cat.vietati({'dieta': 'onnivoro', 'vincoli': []})


# ---- ingresso del generatore: nomi alternativi, avvisi, VINCOLI_INCOMPATIBILI -------------------------------------

def richiesta(vincoli=None, **profilo):
    p = {'dieta': 'onnivoro', 'kcal': 2100, **profilo}
    if vincoli is not None:
        p['vincoli'] = vincoli
    return {'profilo': p, 'kcal': 2100, 'seme': 1, 'protein_g_min': 80,
            'fotografia': str(FOTO), 'fotografia_sha256': SHA}


@pytest.fixture
def cattura(monkeypatch):
    viste = []

    def finta(req, cat0, inizio=None, **kw):
        viste.append(req)
        return {'esito': 'piano', 'avvisi': [], 'giorni': [], 'tempo_ms': 0}
    monkeypatch.setattr(due, '_genera_due_fasi', finta)
    return viste


def test_senza_campi_nuovi_la_richiesta_passa_identica(cattura):
    req = richiesta([{'tipo': 'allergia', 'severita': 'assoluto', 'categoria': 'glutine'}])
    out = due.genera_due_fasi(req, None)
    assert cattura[0] is req
    assert out['avvisi'] == [] and 'testo_other' not in out


def test_il_nome_alternativo_arriva_come_codice_e_lo_si_dice_se_la_categoria_e_vuota(cattura):
    req = richiesta([{'tipo': 'allergia', 'severita': 'assoluto', 'categoria': 'latte'},
                     {'tipo': 'allergia', 'severita': 'assoluto', 'categoria': 'arachidi'}])
    out = due.genera_due_fasi(req, None)
    assert [v['categoria'] for v in cattura[0]['profilo']['vincoli']] == ['proteine_latte', 'arachidi']
    avvisi = [a for a in out['avvisi'] if a['codice'] == 'VINCOLO_SENZA_ALIMENTI']
    assert [a['categorie'] for a in avvisi] == [['arachidi']]
    assert avvisi[0]['frase'] and avvisi[0]['frase_en']


def conflitto(**motivo):
    return {'esito': 'impossibile', 'giorni': [], 'motivo': {'codice': 'vincoli_in_conflitto', 'minimo_dimostrato': True,
                                                              'gruppi': ['scelte_utente', 'calorie'], **motivo}}


def test_conflitto_dimostrato_con_le_scelte_diventa_vincoli_incompatibili():
    out = conflitto()
    due._etichetta_vincoli_incompatibili(out, profilo('glutine'))
    assert out['motivo']['codice'] == 'vincoli_in_conflitto'  # il codice tecnico non cambia
    assert out['motivo']['codice_app'] == 'VINCOLI_INCOMPATIBILI'
    assert out['motivo']['frase'] and out['motivo']['frase_en']


def test_capacita_impossibile_con_le_scelte_diventa_vincoli_incompatibili():
    out = {'esito': 'impossibile', 'giorni': [], 'motivo': {'codice': 'ricerca_non_conclusa', 'chiusura': 'impossibile_capacita'}}
    due._etichetta_vincoli_incompatibili(out, profilo('soia', dieta='vegano'))
    assert out['motivo']['codice_app'] == 'VINCOLI_INCOMPATIBILI'


@pytest.mark.parametrize('prof,motivo', [
    ({'dieta': 'onnivoro', 'vincoli': []}, {}),  # nessuna scelta: l'impossibilita' non e' colpa delle esclusioni
    ({'dieta': 'onnivoro', 'vincoli': [{'tipo': 'non_gradito', 'severita': 'preferibile', 'categoria': 'pesce'}]}, {}),
    (profilo('glutine'), {'gruppi': ['calorie']}),  # le scelte non sono nel nucleo
    (profilo('glutine'), {'minimo_dimostrato': False}),  # ricerca non conclusa: nessuna prova
])
def test_vincoli_incompatibili_solo_se_provato_con_le_scelte(prof, motivo):
    out = conflitto(**motivo)
    due._etichetta_vincoli_incompatibili(out, prof)
    assert 'codice_app' not in out['motivo']


def test_un_piano_non_prende_mai_l_etichetta():
    out = {'esito': 'piano', 'motivo': None}
    due._etichetta_vincoli_incompatibili(out, profilo('glutine'))
    assert out == {'esito': 'piano', 'motivo': None}


def test_estremo_senza_piano_nessun_piano_viola_i_vincoli():
    """Vegano e otto esclusioni: nessuna settimana possibile. Il generatore vero lo dice, non produce un piano."""
    import subprocess, sys
    vincoli = [{'tipo': 'allergia', 'severita': 'assoluto', 'categoria': c}
               for c in ('glutine', 'legumi', 'soia', 'frutta_guscio', 'latte', 'uova', 'solfiti', 'sedano')]
    req = {**richiesta(vincoli, sesso='M', eta=45, altezza_cm=172, peso_kg=70, cena_min=40, pranzo_fuori=False,
                       giorni_cucina=[1, 2, 3, 4, 5, 6, 7], forza_min_settimana=0, dieta='vegano')}
    req['profilo']['dieta'] = 'vegano'
    proc = subprocess.run([sys.executable, '-B', '-m', 'quadrio_gen.due_fasi_calcio'], input=json.dumps(req), text=True,
                          capture_output=True, cwd=ROOT / 'generatore-py', env={'PATH': '/usr/bin:/bin', 'TZ': 'Europe/Rome'})
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout)
    assert out['esito'] == 'impossibile' and out['giorni'] == []
    assert out['motivo']['codice_app'] == 'VINCOLI_INCOMPATIBILI'
