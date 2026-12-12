import hashlib,json
from fractions import Fraction
from pathlib import Path
import pytest
from quadrio_gen.catalogo import Catalogo,carica
from quadrio_gen.formato import piano
from quadrio_gen.nutrienti import ricostruisci
from quadrio_gen import regole

def fotografia_piccola():
    def food(id,kcal,prot,sat,sale,fibra):return dict(id=id,name=id,name_it=id,stato='crudo',kcal_100g=kcal,protein_100g=prot,sat_fat_100g=sat,salt_100g=sale,fibre_100g=fibra)
    foods=[food('base_test',200,10,1,0.1,2),food('olio_test',884,0,14,0,0),food('verdura_test',30,2,0,0.02,3)]
    d=dict(id='ricetta_test',name='Ricetta test',meal_slot='secondo',prep_min=20,paese='italia',profilo='mediterraneo',ruoli_coperti=['proteina_principale','verdura'])
    ii=[dict(dish_id=d['id'],food_id=f,grams=g) for f,g in [('base_test',100),('olio_test',20),('verdura_test',120)]]
    return {'tabelle':{k:{'righe':v} for k,v in {'foods':foods,'dishes':[d],'dish_ingredients':ii,'categorie_alimenti':[]}.items()}}

CLASSI={f:{'gruppo':g,'gruppo_regex':None} for f,g in [('base_test','pasta_riso'),('olio_test','olio'),('verdura_test','verdura')]}


def test_contorno_senza_glutine_solo_con_esclusione_assoluta():
    radice = Path(__file__).parents[2]
    foto = radice / json.loads((radice / 'banco/catalogo-corrente.json').read_text())['file']
    cat = carica(foto, hashlib.sha256(foto.read_bytes()).hexdigest())
    comune = '40cc7014-35fb-4703-8e72-dd0a67d7488e'
    senza_glutine = '950107bb-00a2-4b6b-9983-b01e4f8c779e'
    colazione_semplice = '3287d056-ea11-46ab-9070-ca393673de95'  # Arancia: colazione senza glutine, sempre ammessa
    allergia = {'categoria': 'glutine', 'tipo': 'allergia', 'severita': 'assoluto'}
    preferenza = {'categoria': 'glutine', 'tipo': 'non_gradito', 'severita': 'preferibile'}
    for vincoli in ([], [preferenza], [allergia]):
        profilo = {'vincoli': vincoli, 'giorni_cucina': list(range(1, 8))}
        ammessi = {r.riga['id'] for r in cat.ammesse(profilo)}
        assert (senza_glutine in ammessi) == (vincoli == [allergia])
        assert (comune in ammessi) == (vincoli != [allergia])
        assert colazione_semplice in ammessi  # Una colazione senza glutine resta ammessa con ogni vincolo sul glutine.
        if vincoli != [allergia]:
            ricetta = next(r for r in cat.ricette if r.riga['id'] == senza_glutine)
            scelte = [[('cena', ricetta, Fraction(1), {}, False)]]
            with pytest.raises(ValueError, match='pane senza glutine riservato'):
                piano(cat, scelte, 101, 60, False, None, {}, profilo, 2000)


def test_hash_fotografia_e_dati_mancanti(tmp_path):
    data=(Path(__file__).parents[2]/'banco/catalogo/2026-11-03-2F.json').read_bytes();p=tmp_path/'foto.json';p.write_bytes(data)
    cat=carica(p,hashlib.sha256(data).hexdigest());assert len(cat.ricette)==2113
    with pytest.raises(ValueError,match='SHA-256'):carica(p,'0'*64)
    invalid=fotografia_piccola();del invalid['tabelle']['foods']['righe'][0]['protein_100g']
    with pytest.raises(ValueError,match='protein_100g'):Catalogo(invalid,CLASSI)

def test_formula_calcolata_a_mano_senza_arrotondamenti():
    cat=Catalogo(fotografia_piccola(),CLASSI);d,esatti=ricostruisci(cat.ricette[0],360,cat)
    assert [i['grammi'] for i in d['ingredienti']]==[150,30,180]
    assert d['totali']['kcal']==pytest.approx(619.2,abs=1e-10)
    assert d['totali']['proteine_g']==pytest.approx(18.6,abs=1e-10)
    assert d['totali']['fibra_g']==pytest.approx(8.4,abs=1e-10)
    assert esatti['kcal']==Fraction('619.2')
    assert cat.ricette[0].kcal_grammo==Fraction('412.8')/240

def test_olio_ridotto_solo_olio_e_nutrienti_reali():
    cat=Catalogo(fotografia_piccola(),CLASSI);r=cat.ricette[0]
    d,esatti=ricostruisci(r,360,cat,{'olio_test':Fraction(10)})
    assert [i['grammi'] for i in d['ingredienti']]==[150,10,180]
    assert d['ingredienti'][1]['cucchiai'] == float(Fraction(10) / Fraction('9.2'))
    assert all('cucchiai' not in i for i in (d['ingredienti'][0], d['ingredienti'][2]))
    assert d['porzione_g']==340
    assert esatti['kcal']==Fraction('442.4')
    assert d['totali']['kcal']==pytest.approx(442.4,abs=1e-10)
    with pytest.raises(ValueError,match='Olio aumentato'):ricostruisci(r,360,cat,{'olio_test':Fraction(31)})

def test_margini_coprono_errore_massimo_dei_coefficienti():
    # 13 portate * fattore massimo 2000; olio totale <=37000 mg.
    errore=Fraction(13*2000+37000,2*regole.SCALA_NUTRIENTI)
    assert errore<regole.MARGINE_G
    assert errore<regole.MARGINE_KCAL
    assert errore*(9+regole.SATURI_GIORNO)<regole.MARGINE_ENERGIA_SATURI
