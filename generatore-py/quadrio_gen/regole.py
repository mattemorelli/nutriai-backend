"""Regole congelate del blocco 2: fonti esplicite; nessun import del giudice."""
from fractions import Fraction as F

GIORNI=7  # brief/blocco-2.md, 1.A.
FATTORE_SCALA=1000  # precisione tecnica del fattore unico: 0,001.
SCALA_NUTRIENTI=100_000_000  # coefficienti interi arrotondati, brief 1.C.
SCALA_OLIO=1000  # olio in milligrammi: precisione tecnica 0,001 g.
PORZIONE_MIN=F(1,2)  # minimo 0,5 provvisorio: manca la fonte; brief 2.3.
PORZIONE_MAX=F(2)  # provvisorio blocchi 1-2, brief 2.3.
TOLLERANZA_GIORNO=F(1,10)  # soglie.json, criteri.calorie.valore.
TOLLERANZA_MEDIA=F(1,20)  # stessa fonte.
PROTEINE_KG=F(9,10)  # soglie.json, criteri.proteine_minime.valore.
BMI_CORREZIONE=30  # stessa fonte.
BMI_RIFERIMENTO=25  # stessa fonte.
OLIO_PASTO=15  # soglie.json, criteri.olio.valore.pasto_g.
OLIO_GIORNO=37  # soglie.json, criteri.olio.valore.giorno_g.
PANE_GIORNO=150  # soglie.json, criteri.pane.valore.giorno_g.
SALE_GIORNO=6  # soglie.json, criteri.sale.valore.giorno_g.
SALE_MEDIA=5  # soglie.json, criteri.sale.valore.media_g.
SATURI_GIORNO=F(12,100)  # soglie.json, criteri.saturi.valore.giorno_frazione_energia.
SATURI_MEDIA=F(1,10)  # stessa fonte, media_frazione_energia.
COMPLETI_MAX=2  # soglie.json, criteri.modelli.valore.completo_settimana_max.
SPUNTINI_MAX=2  # soglie.json, criteri.spuntini.valore.
PRANZO_FERIALE=40  # soglie.json, criteri.tempo.valore.
COLAZIONE_MIN=15  # stessa fonte.
SPUNTINO_MIN=10  # stessa fonte.
WEEKEND_EXTRA=15  # stessa fonte, weekend.aggiunta.
WEEKEND_MIN=40  # stessa fonte, weekend.min.
WEEKEND_MAX=60  # stessa fonte, weekend.max.
AVANZO_GIORNI=2  # chiarimento Matteo al blocco 2: preparazione precedente, stessa settimana.
GENERICI={'mediterraneo_generico','asia_generico','latino_generico','centro_nord_generico'}  # genera.js:36.
PRONTI_GRUPPI={'pane','frutta_fresca','frutta_secca','yogurt','latte','cereali_colazione','fette_biscottate','biscotti_secchi'}  # soglie.json, interpretazioni.pronti.
PRONTI_NOMI=r'\b(gallett[ae]|cracker|acqua|sale|miele|zucchero|cannella|cacao)\b'  # stessa fonte.
COTTURA=r'boll|cuoc|cuoci|cottura|frig|rosol|tosta|inforn|forno|griglia|scalda|bake|boil|cook|roast|heat|toast'  # stessa fonte.
DIETE={'vegano':['carne_rossa','carne_bianca','pesce','crostacei','molluschi','uova','latticini'],'vegetariano':['carne_rossa','carne_bianca','pesce','crostacei','molluschi'],'pescetariano':['carne_rossa','carne_bianca']}  # genera.js:417-420.
CONTENUTE={'carne_rossa':['maiale'],'latticini':['lattosio']}  # genera.js:885-888.
FOOD_DIETA={'onnivoro':['tofu_it','tempeh_it','172475'],'pescetariano':['tofu_it','tempeh_it','172475']}  # genera.js:897-900.
GRUPPI_PROTEICI=[('pesce',['pesce','crostacei','molluschi']),('carne_rossa',['carne_rossa','maiale']),('carne_bianca',['carne_bianca']),('uova',['uova']),('legumi',['legumi','soia']),('formaggio',['latticini'])]  # genera.js:488-495.
REGEX_ORDINE=['pesce','carne_rossa','carne_bianca','uova','formaggio','legumi']  # genera.js:441-448.
ANCORA_G=10  # genera.js:473, proteina effettiva della ricetta base.
ANCORA_FRAZIONE=F(1,4)  # stessa fonte.
REGEX_PESO=40  # genera.js:453, solo ripiego gruppo proteico.
WORKERS=1  # brief, tecnologia e riproducibilità.
MAX_DETERMINISTIC_TIME=3.0  # budget tecnico per UNICA risoluzione settimanale.
MAX_DETERMINISTIC_TIME_CON_SUGGERIMENTO=0.1  # budget tecnico della stessa risoluzione settimanale con suggerimento completo.
PESO_CASUALE=0.001  # piccolo peso casuale richiesto dal brief.
# Margini tecnici, NON soglie nutrizionali: errore coefficiente <=0,5/SCALA.
# Con 13 portate/giorno e fattore <=2000: <=0,00013 unità/die.
MARGINE_KCAL=F(1,100)
MARGINE_G=F(1,1000)
MARGINE_ENERGIA_SATURI=F(1,50)

TETTI={'pane': 60, 'patate': 250, 'verdura': 300, 'carne_rossa': 100, 'carne_bianca': 150, 'pesce_fresco': 180, 'pesce_conservato': 80, 'uova': 100, 'legumi': 200, 'formaggio_leggero': 100, 'formaggio_grasso': 50, 'olio': 15, 'frutta_secca': 30, 'frutta_fresca': 225, 'latte': 250, 'yogurt': 188, 'cereali_colazione': 45, 'fette_biscottate': 30, 'biscotti_secchi': 38, 'tofu_tempeh': 200, 'crostacei_molluschi': 180, 'polenta': 582, 'frutta_essiccata': 30, 'farina_legumi': 50, 'farine_cereali': 80, 'olive': 30, 'marmellata': 10, 'cioccolato': 10, 'miele': 5, 'zucchero': 5}  # soglie.json, criteri.porzioni.valore.gruppi; fonti CREA/SINU 2C/2D lì dichiarate.
PASTA_RISO={'primo_con_secondo': 100, 'piatto_unico': 110}  # stessa fonte, pasta_riso.

# Parametri tecnici del suggerimento autorizzato, non vincoli nutrizionali.
HINT_TENTATIVI_SETTIMANA=3
HINT_TENTATIVI_GIORNO=900
HINT_ADATTAMENTI=5
HINT_TARGET_ALTO_DA=2800
HINT_FRAZIONE_TARGET_ALTO=0.97
HINT_TOLLERANZA_TARGET=0.01
HINT_POTENZA_PESO_ENERGIA=6
HINT_STIMA_KCAL_OLIO=140
HINT_MARGINE_SATURI=0.0001  # punto iniziale interno al limite medio; non aggiunto al modello.
