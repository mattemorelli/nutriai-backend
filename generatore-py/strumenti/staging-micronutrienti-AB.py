"""Staging delle fonti: non apre connessioni e non scrive nel database.

Gli abbinamenti sono espliciti e revisionabili. I match per distanza dei
macronutrienti sono stati usati solo per cercare candidati, mai come prova.
"""
from pathlib import Path
import argparse,json,re,hashlib,collections
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--lavoro',type=Path,required=True,help='Cartella con foto-preAB.json e fonti ufficiali già scaricate.')
args=parser.parse_args()
W=args.lavoro.resolve()
U={str(x['fdcId']):x for x in json.loads((W/'fonti/usda-index.json').read_text())}
F=json.loads((W/'foto-preAB.json').read_text())['tabelle']
foods={f['id']:f for f in F['foods']['righe']}
dishes=[d for d in F['dishes']['righe'] if 'it'in(d.get('mercati')or[])]
used={i['food_id'] for i in F['dish_ingredients']['righe']if i['dish_id']in {d['id']for d in dishes}}
crea_index={x['id']:x['name']for x in json.loads((W/'fonti/crea-index.json').read_text())}
crea={}
for nid in ['210','225','235','250','320','340','415']:
    raw=json.loads((W/f'fonti/crea-nutriente-{nid}.json').read_text())
    assert raw['success']is True
    crea[nid]={x['ALI_ID']:x for block in raw['data']for x in block}

# Collegamenti diretti dichiarati e verificati contro l'identità della scheda.
links={}
for fid in sorted(used):
    f=foods[fid]
    if fid in U:links[fid]=dict(tipo='USDA',codice=fid,stimato=False,motivo='food_id numerico corrisponde alla scheda SR Legacy con stessa descrizione.')
    m=re.search(r'(?:FDC\s*|SR Legacy\s+)(\d{6})',f.get('source')or'',re.I)
    if m and m[1]in U:links[fid]=dict(tipo='USDA',codice=m[1],stimato=False,motivo='Codice FDC esplicito nella provenienza e identità alimentare verificata.')
# L’ID presente in source è sbagliato: si registra il codice giusto per il
# nuovo valore senza riscrivere l'origine storica o gli altri nutrienti.
links['pepe_nero_it']=dict(tipo='USDA',codice='170931',stimato=False,motivo='Pepe nero: 171331 dichiarato in source è poultry seasoning; scheda corretta 170931.')

usda_pairs='''
acciughe_it 174182
aceto_balsamico_it 172241
albicocche_it 171697
albicocche_secche_it 173941
anacardi_it 170162
ananas_it 169124
anguria_it 167765
arancia_it 169097
asparagi_it 168389
avena_it 169705
banana_it 173944
barbabietole_it 169145
basilico_it 172232
bietola_it 169991
cacao_it 169593
cachi_it 169941
caffe_it 171891
cannella_it 171320
capesante_it 174220
cavolfiore_it 169986
cavolini_bruxelles_it 170383
cavolo_rapa_it 168424
cavolo_verza_it 170388
cetrioli_it 168409
cicoria_it 169992
ciliegie_it 171719
cinghiale_it 175297
cioccolato_fondente_it 170273
cipollotto_it 170005
clementine_it 168195
cocco_it 170169
coniglio_it 172521
cozze_it 174216
crescione_it 170068
datteri_it 168191
fagiolini_it 169961
farina_ceci_it 174288
farina_mais_it 169697
farina_riso_it 169714
fave_secche_it 175205
fegato_vitello_it 172534
fichi_secchi_it 174665
finocchi_it 169385
finocchio_it 169385
fragole_it 167762
funghi_champignon_it 169251
gallette_riso_it 170250
gamberetti_it 174210
gelato_it 167575
grano_saraceno_it 170286
indivia_it 168412
kiwi_it 168153
lamponi_it 167755
limone_it 167746
maiale_lonza_it 168230
mandorle_it 170567
mela_it 171688
melagrana_it 169134
melanzana_it 169228
melone_it 169092
menta_it 173474
miele_it 169640
miglio_it 169702
mirtilli_it 171711
more_it 173946
nocciole_it 170581
okra_it 169260
orzo_it 170284
pane_segale_it 172684
pastinaca_it 170417
peperoncino_it 170106
peperone_giallo_it 169383
peperone_rosso_it 170108
pera_it 169118
pesche_it 169928
piselli_surgelati_it 170016
pollo_coscia_it 173627
polpo_it 174218
porri_it 169246
porro_it 169246
prezzemolo_it 170416
prugne_it 169949
quaglia_it 172419
radicchio_it 168564
rapa_it 170465
rape_it 170465
rape_rosse_it 169145
ravanelli_it 169276
rosmarino_it 173473
rucola_it 169387
sedano_it 169988
semi_lino_it 169414
seppie_it 174215
sgombro_it 175119
spinaci_it 168462
succo_arancia_it 169098
taccole_it 170010
timo_it 173470
tonno_fresco_it 173706
topinambur_it 169236
uovo_grande_it 171287
uva_it 174683
valeriana_it 169219
yogurt_magro_it 170887
zucchero_it 169655
'''
for row in usda_pairs.splitlines():
    if row.strip():
        fid,code=row.split();assert code in U
        links[fid]=dict(tipo='USDA',codice=code,stimato=False,motivo='Identità e stato dell’alimento confrontati con la descrizione SR Legacy; scheda generica di riferimento, non analisi del prodotto acquistato.')

# Alimenti italiani o descrizioni che non hanno un equivalente USDA certo.
crea_pairs='''
baccala_it 121450
biscotti_secchi_it 000950
branzino_it 123200
cornflakes_it 003020
fagioli_borlotti_it 004125
fagioli_cannellini_it 004205
farina_00_it 000220
farro_perlato_it 000020
fave_it 004400
fette_biscottate_it 001500
funghi_porcini_it 006030
latte_ps_it 135020
latte_soia_it 509010
mascarpone_it 164800
nasello_it 121410
orata_it 121720
pane_comune_crea 000530
pane_integrale_it 000550
pangrattato_it 000570
parmigiano_it 166000
passata_pomodoro_it 006670
pasta_integrale_it 000850
pecorino_it 166050
polenta_it 000076
polenta_taragna_it 000260
ricotta_it 166820
riso_basmati_it 000130
riso_venere_it 000140
rombo_it 122300
salvia_it 006860
sardine_it 122800
savoiardi_it 215000
scarola_it 005465
vongole_it 127170
yogurt_soia_it 509030
'''
for row in crea_pairs.splitlines():
    if row.strip():
        fid,code=row.split();assert code in crea_index
        links[fid]=dict(tipo='CREA',codice=code,stimato=False,motivo='Scheda italiana con identità e stato corrispondenti; USDA non identifica con certezza questo alimento italiano.')

# Gli abbinamenti seguenti sono SIMILI, non identici: autorizzati dal brief
# solo con la marcatura <campo>_stimato e la ragione per ogni valore.
similar={
 'cipolla_rossa_it':('170000','Cipolla rossa stimata dalla cipolla generica cruda; varietà non distinta in SR Legacy.'),
 'pomodorini_it':('170457','Pomodorino stimato dal pomodoro rosso crudo generico; varietà non distinta.'),
 'lenticchie_rosse_cotte_it':('172421','Lenticchie rosse cotte stimate da lenticchie mature bollite senza sale; stessa cottura, varietà diversa, come già dichiarato nella fonte storica.'),
 'salmone_selvaggio_it':('175167','Salmone selvaggio del Pacifico non specificato: si usa salmone sockeye crudo come specie di riferimento, con stima esplicita.'),
 'pistacchi_it':('170184','Pistacchio generico stimato dalla voce raw; tostatura non specificata dal catalogo.'),
}
# Verifica della specie del codice prima di accettare una stima.
assert 'salmon' in U[similar['salmone_selvaggio_it'][0]]['description'].lower()
for fid,(code,reason)in similar.items():
    assert code in U
    links[fid]=dict(tipo='USDA',codice=code,stimato=True,motivo=reason)

missing_reasons={
 'aceto_vino_it':'Colore/tipo del vino non specificato; non scegliere un aceto diverso perché numericamente simile.',
 'anatra_petto_it':'Petto: stato della pelle non specificato; schede USDA specifiche del petto sono cotte, non trasferibili a crudo senza una conversione documentata.',
 'crema_riso_it':'Prodotto in polvere non identificato né fortificazione documentata; prodotto branded CREAM OF RICE non equivalente certo.',
 'couscous_integrale_it':'USDA/CREA disponibili per couscous generico; integrale non identificato in modo certo.',
 'fiocchi_mais_sg_it':'Prodotto SG e fortificazione non identificati; non trasferire valori da corn flakes branded.',
 'friselle_it':'Nessuna scheda CREA/USDA esatta con ricetta e stato documentati.',
 'frutti_bosco_it':'Miscela senza proporzioni dichiarate; nessuna media arbitraria delle singole bacche.',
 'granchio_it':'Specie non specificata; più schede USDA con minerali molto diversi.',
 'kale_it':'Record USDA presente con revisione compositiva diversa; abbinamento da riesaminare prima di aggiungere micronutrienti.',
 'latte_mandorla_it':'Fortificazione e zuccheratura non specificate; il calcio non può essere preso da una bevanda fortificata arbitraria.',
 'maggiorana_it':'Dichiarata fresca; USDA soltanto secca e fonte CREA specifica non trovata. Nessuna conversione senza fattore.',
 'manzo_magro_arg_it':'Taglio e grado di grasso del manzo argentino non identificati con certezza.',
 'marmellata_it':'Frutto/ricetta non specificati; scheda jams and preserves è una media non identificabile col prodotto.',
 'pane_carasau_it':'Scheda specifica CREA/USDA non trovata nelle fonti consultate; non usare cracker o pretzel.',
 'pane_senza_glutine_it':'Ricetta del pane SG non definita: riso,mais,tapioca e fortificazione cambiano i micronutrienti.',
 'platessa_it':'Specie di flatfish non specificata; evitare halibut/pike numericamente vicini.',
 'scampi_it':'Scheda precisa per scampo non trovata; non assimilare al granchio o al gambero senza una base documentata.',
 'tacchino_macinato_it':'93/7 dichiarato; la scheda generica ground turkey ha tenore di grasso diverso: occorre abbinamento certo.',
 'uvetta_it':'Varietà golden/dark non specificata; valore da identificare nella fonte originale.',
 'vino_bianco_it':'Varietà non specificata; le corrispondenze numeriche non identificano un vitigno.',
 'vitello_it':'Taglio non specificato; scheda USDA composite meat non collegabile con certezza al record italiano.',
 'vitello_magro_it':'Fesa: scheda CREA trovata per filetto e USDA per altri tagli; non sostituire il taglio.',
 'zucca_delicata_it':'Cultivar delicata senza scheda certa USDA/CREA; non usare squash generico senza giustificazione.'
}

fields={
 'calcium_mg_100g':('1087','210','mg'),
 'iron_mg_100g':('1089','225','mg'),
 'zinc_mg_100g':('1095','235','mg'),
 'folate_ug_dfe_100g':('1190','340','µg DFE'),
 'vitamin_b12_ug_100g':('1178','320','µg'),
 'iodine_ug_100g':('1100','250','µg'),
 'vitamin_d_ug_100g':('1114','415','µg'),
}
def number(v):
    if isinstance(v,(int,float))and v>=0:return float(v)
    if isinstance(v,str)and re.fullmatch(r'\d+(?:[.,]\d+)?',v.strip()):return float(v.replace(',','.'))
    return None
stage={}
for fid in sorted(used):
    f=foods[fid];link=links.get(fid);row={'food_id':fid,'nome':f.get('name_it'),'collegamento':link,'valori':{},'provenienza':{},'mancanti':{}}
    for field,(unid,crid,unit)in fields.items():
        value=None
        if link:
            if link['tipo']=='USDA':
                s=U[link['codice']];n=s['nutrients'].get(unid)
                if n:
                    assert n['unit']==unit.replace(' DFE',''),(field,n)
                    value=number(n.get('amount'))
                source=f'USDA SR Legacy,FDC {link["codice"]},nutrient {unid};release2018-04'
                url='https://fdc.nal.usda.gov/food-details/'+link['codice']+'/nutrients'
            else:
                n=crea[crid].get(link['codice']);value=number(n.get('VALORE_100_GR'))if n else None
                # I folati naturali degli alimenti non fortificati hanno fattore
                # 1µg folato=1µgDFE. Nei prodotti trasformati/fortificabili la
                # specifica CREA Folatiµg non prova la frazione di acido folico.
                if field=='folate_ug_dfe_100g' and fid in {'cornflakes_it','biscotti_secchi_it','fette_biscottate_it','savoiardi_it','yogurt_soia_it','latte_soia_it'}:value=None
                source=f'CREA Tabelle2019,alimento {link["codice"]},nutriente {crid}'
                url='https://www.alimentinutrizione.it/tabelle-nutrizionali/'+link['codice']
            if value is not None:row['provenienza'][field]={'fonte':source,'codice_origine':link['codice'],'url':url,'stimato':link['stimato'],'motivazione':link['motivo'],'unita':unit,**({'conversione':'1µg folato naturale=1µgDFE;alimento non fortificato della scheda standard.'}if field=='folate_ug_dfe_100g'and link['tipo']=='CREA'else{})}
        row['valori'][field]=value
        row['valori'][field.replace('_100g','_stimato')]=bool(link and link['stimato']and value is not None)
        if value is None:row['mancanti'][field]=missing_reasons.get(fid,'Nutriente non pubblicato nella scheda corrispondente,oppure folati totali senza conversioneDFE certa;non si presume0.')
    # EPA+DHA sono presenti in SR Legacy in grammi: conversione documentata
    # mg=(EPA_g+DHA_g)*1000. Se manca uno dei due addendi il totale è NULL.
    val=None
    if link and link['tipo']=='USDA':
        s=U[link['codice']]['nutrients'];a=s.get('1278');b=s.get('1272')
        if a and b and number(a.get('amount'))is not None and number(b.get('amount'))is not None:
            assert a['unit']==b['unit']=='g'
            val=(number(a['amount'])+number(b['amount']))*1000
            row['provenienza']['epa_dha_mg_100g']={'fonte':'USDA SR Legacy','codice_origine':link['codice'],'nutrienti_origine':['1278','1272'],'conversione':'(EPA_g+DHA_g)*1000','stimato':link['stimato'],'motivazione':link['motivo']}
    row['valori']['epa_dha_mg_100g']=val
    row['valori']['epa_dha_mg_stimato']=bool(link and link['stimato']and val is not None)
    if val is None:row['mancanti']['epa_dha_mg_100g']='EPA e/o DHA non pubblicati separatamente nella fonte;non si presume0.'
    stage[fid]=row

required=['calcium_mg_100g','iron_mg_100g','zinc_mg_100g','folate_ug_dfe_100g']
coverage={k:{'presenti':sum(s['valori'][k]is not None for s in stage.values()),'denominatore':len(used),'percentuale':100*sum(s['valori'][k]is not None for s in stage.values())/len(used),'food_id_mancanti':[fid for fid,s in stage.items()if s['valori'][k]is None]}for k in required}
out=W/'parte1';out.mkdir(exist_ok=True)
(out/'micronutrienti-staging.json').write_text(json.dumps(stage,ensure_ascii=False,indent=2)+'\n')
(out/'micronutrienti-collegamenti.json').write_text(json.dumps(links,ensure_ascii=False,indent=2)+'\n')
(out/'copertura-micronutrienti.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(coverage,ensure_ascii=False,indent=2))
