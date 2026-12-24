"""Regole e fonti offline del generatore; nessun import del giudice."""
from fractions import Fraction as F
import json
from pathlib import Path
import re

RUOLI_COLAZIONE = json.loads((Path(__file__).parents[1] / "dati/ruoli-colazione.json").read_text())

GIORNI=7  # brief/blocco-2.md, 1.A.
FATTORE_SCALA=1000  # precisione tecnica del fattore unico: 0,001.
FRUTTA_FRESCA_PASTO=None  # Attivato dal contesto A-B.
SCALA_NUTRIENTI=100_000_000  # coefficienti interi arrotondati, brief 1.C.
SCALA_OLIO=1000  # olio in milligrammi: precisione tecnica 0,001 g.
PORZIONE_MIN=F(1,2)  # minimo 0,5 provvisorio: manca la fonte; brief 2.3.
PORZIONE_MAX=F(2)  # provvisorio blocchi 1-2, brief 2.3.
TOLLERANZA_GIORNO=F(1,10)  # soglie.json, criteri.calorie.valore.
TOLLERANZA_MEDIA=F(3,100)  # decisione di progetto, 3 novembre 2026; brief/blocco-3b.md.
PROTEINE_KG=F(9,10)  # soglie.json, criteri.proteine_minime.valore.
BMI_CORREZIONE=30  # stessa fonte.
BMI_RIFERIMENTO=25  # stessa fonte.
OLIO_PASTO=15  # soglie.json, criteri.olio.valore.pasto_g.
OLIO_GIORNO=37  # soglie.json, criteri.olio.valore.giorno_g.
PANE_PASTO=None
PANE_GIORNO=150  # soglie.json, criteri.pane.valore.giorno_g.
SALE_GIORNO=6  # soglie.json, criteri.sale.valore.giorno_g.
SALE_MEDIA=5  # soglie.json, criteri.sale.valore.media_g.
# Regola decisa (BLOCCO R3, 6 novembre 2026): saturi sotto il 10%
# dell'energia, calcolati sulla MEDIA SETTIMANALE. Numero copiato a mano da
# banco/soglie.json (criteri.saturi.valore.giorno_frazione_energia=0,1;
# il campo settimanale separato è stato tolto lì, commit 0dddf97, 5
# novembre 2026 - vedi decisioni-notte.md per chi/quando/perché), NON
# letto in diretta: una lettura live di soglie.json da qui romperebbe la
# garanzia testata "il generatore non legge mai i file del giudice"
# (test_generazione.py::test_f5_assenza_letture_giudice_e_rete_bloccata) -
# conflitto trovato e scritto in decisioni-notte.md, non risolto da solo.
SATURI_MEDIA=F(1,10)
SATURI_GIORNO=SATURI_MEDIA  # nessun tetto giornaliero separato nella regola decisa; stesso valore solo perché modello.py (motore vecchio, non toccato in BLOCCO R3) legge ancora questa costante per il suo controllo di giorno - non e' un tetto nuovo, e' lo stesso numero della media, corretto rispetto al 12% di prima.
COMPLETI_MAX=2  # soglie.json, criteri.modelli.valore.completo_settimana_max.
SPUNTINI_MIN=0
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
WORKERS_RICERCA_PRINCIPALE=10  # decisione notte 6 nov 2026: tutti i core della macchina (sysctl hw.physicalcpu=10); fisso, non os.cpu_count(), per tenere la prova di riproducibilità a parità di worker. Solo per risolvi_ab (unica ricerca che tocca il muro dei 20s); le altre ricerche (conflitti, proiezione, modello legacy) restano a WORKERS=1, FIXED/HINT/LP_SEARCH già deterministiche e già rapide: cambiarle senza misura violerebbe "semplificare non complicare".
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
PASTA_RISO_ALTA=None
_TETTI_STANDARD=TETTI

def nome_alimento(alimento):
    return alimento.get('name_it') or alimento.get('name') or ''

def e_pasta(alimento):
    return bool(re.search(r'\b(past[ae]|spaghett\w*|penne|fusill\w*|farfalle|tagliatell\w*|lasagn\w*|noodle\w*|soba|raviol\w*|tortellin\w*)\b',nome_alimento(alimento),re.I))

TETTI_ALIMENTO={}  # Attivato dal contesto A-B: porzioni credibili di singoli alimenti (cibo_vero.TETTI_ALIMENTO).

def tetto_porzione(gruppo,alimento,unico=False,*,gruppo_colazione=None):
    tetto=_tetto_gruppo(gruppo,alimento,unico,gruppo_colazione)
    return min(tetto,TETTI_ALIMENTO.get(alimento.get('id'),tetto))

def _tetto_gruppo(gruppo,alimento,unico,gruppo_colazione):
    if gruppo_colazione in ('latte', 'yogurt'):
        return RUOLI_COLAZIONE['tetto_latte_yogurt_g']
    gruppo = gruppo_colazione or gruppo
    if gruppo=='pasta_riso':
        aumentato=PASTA_RISO_ALTA is not None and (e_pasta(alimento) or re.search(r'\briso\b',nome_alimento(alimento),re.I))
        return (PASTA_RISO_ALTA if aumentato else PASTA_RISO)['piatto_unico' if unico else 'primo_con_secondo']
    if gruppo=='farine_cereali' and PASTA_RISO_ALTA is not None and re.search(r'\bpolenta\b',nome_alimento(alimento),re.I):
        return _TETTI_STANDARD[gruppo]
    return TETTI[gruppo]


# Parametri tecnici del suggerimento autorizzato, non vincoli nutrizionali.
HINT_TENTATIVI_SETTIMANA=3
HINT_TENTATIVI_GIORNO=900
HINT_ADATTAMENTI=5
HINT_TARGET_ALTO_DA=2000
HINT_FRAZIONE_TARGET_ALTO=1.0
HINT_TOLLERANZA_TARGET=0.01
HINT_POTENZA_PESO_ENERGIA=12
HINT_STIMA_KCAL_OLIO=140
HINT_MARGINE_SATURI=0.0001  # punto iniziale interno al limite medio; non aggiunto al modello.

# Blocco 3: decisione di progetto, 3 novembre 2026; copie offline dei valori
# congelati alla conclusione della parte 1. Nessuna lettura del giudice.
RIPETIZIONI_PRINCIPALI=1
RIPETIZIONI_SPUNTINI=3
QUOTE={'carne_rossa': (0,1), 'carne_bianca': (1,3), 'pesce': (2,4), 'legumi': (2,None), 'uova': (1,2), 'formaggi': (0,3)}
# CREA 2018, pp. 130-132; decisione di progetto, 3 novembre 2026.
# Colonne 1500/2000/2500 kcal, uova convertite in pasti di due uova.
FREQUENZE_CONSIGLIATE={'carne_rossa': (1,1,1), 'carne_bianca': (1,2,3), 'pesce': (2,3,4), 'legumi': (3,3,3), 'uova': (1,F(3,2),2), 'formaggi': (3,3,3)}
GRUPPI_FORMAGGI={'formaggio_leggero','formaggio_grasso'}
# Priorità discendenti del brief: costi per portata sgradita, grammo di
# scostamento proteine/fibra, pasto di quota, modello, punto salute, kcal.
# Sono pesi morbidi, non nuovi limiti; nessuna garanzia di ottimo globale.
PESI_PREFERENZE={'non_graditi':1e12,'proteine':1e9,'fibra':1e6,'quote':1e3,'modelli':1e2,'salute':10,'calorie':1}
PANE_ACCANTO=False
AMIDO_PORTATE_MAX=1
OLIO_MINIMO_G=5
GRUPPI_PANE=['pane']
GRUPPI_PATATE=['patate']
ALTRI_GRUPPI_AMIDACEI=['pasta_riso', 'polenta', 'farine_cereali', 'farina_legumi', 'fette_biscottate', 'cereali_colazione', 'biscotti_secchi']

def pane_di_accompagnamento(slot,gruppi):
    return slot=='contorno' and 'pane' in gruppi and not gruppi.intersection(GRUPPI_PATATE+ALTRI_GRUPPI_AMIDACEI)

INGREDIENTE_PORTATE_MAX=2
INGREDIENTE_GRUPPI_ESCLUSI=['olio', 'pane']
INGREDIENTE_FOOD_ESCLUSI=['169230', '170075', '170917', '170923', '170929', '171315', '171321', '171323', '171328', '171329', '173468', '173471', '173475', 'aneto_it', 'anice_stellato_it', 'basilico_it', 'basilico_thai_it', 'cannella_it', 'cardamomo_it', 'citronella_it', 'coriandolo_it', 'curcuma_it', 'curry_it', 'erba_cipollina_it', 'estragone_it', 'kummel_it', 'limone_it', 'maggiorana_it', 'menta_it', 'noce_moscata_it', 'pepe_nero_it', 'prezzemolo_it', 'rosmarino_it', 'salvia_it', 'scorza_limone_it', 'succo_limone_it', 'timo_it', 'vaniglia_it', 'zenzero_it']

# Soltanto suggerimento: nei profili molto calorici si lascia spazio ai due
# pasti completi nel weekend; CP-SAT mantiene tutte le scelte per tutti i giorni.
HINT_TARGET_MOLTO_ALTO_DA=3400
HINT_FRAZIONE_TARGET_MOLTO_ALTO=1.0

HINT_POTENZA_MOLTO_ALTO=30  # solo suggerimento: colazioni/spuntini più densi nei fabbisogni alti.

HINT_RIPARAZIONI_MAX=20  # solo ricerca del punto iniziale, mai prova di impossibilità.

FIBRA_MIN_G=25  # criterio fibra registrato; fonte genera.js:325.
FIBRA_G_KCAL=F(7,500)  # 0,014 g/kcal, stessa fonte.
HINT_TENTATIVI_TARGET_MORBIDO=50  # poi si cerca il minimo settimanale rigido, senza cambiare il modello.

# Blocco 4: decisione di progetto, 3 novembre 2026. Minimo zero per
# qualunque scelta sulla categoria omonima; massimi e divieti invariati.
CATEGORIE_MINIMO_ZERO=['carne_rossa','carne_bianca','pesce','uova','legumi','formaggi']
# Ogni controllo del nucleo usa lo stesso budget deterministico, senza obiettivo.
DIAGNOSI_BUDGET_DETERMINISTICO=1.0
DIAGNOSI_FATTORE_DOMINIO=100000  # solo dominio tecnico dei controfattuali senza porzioni.
GRUPPI_CONFLITTO=['scelte_utente','solo_italia','porzioni','olio','olio_minimo','pane','sale','saturi','calorie','proteine_minime','tempo','trasportabili','avanzi_giorni_senza_cucina','ripetizioni','spuntini','modelli','amido_unico','ingrediente_giornaliero']+[f'quota_{g}_{lim}' for g in QUOTE for lim in ('min','max')]
FRASI_CONFLITTO={
 'scelte_utente':'Le scelte alimentari ({scelte}) escludono ingredienti necessari insieme alle altre regole indicate.',
 'solo_italia':'I piatti devono appartenere al mercato e alla cucina italiana ammessa.',
 'porzioni':'Le porzioni devono rispettare i tetti degli ingredienti e il peso fra metà e due volte la ricetta.',
 'olio':'L’olio non può superare 15 grammi a pasto e 37 grammi al giorno.',
 'olio_minimo':'Ogni ricetta con olio deve conservarne almeno 5 grammi, o la quantità proporzionale se inferiore.',
 'pane':'Il pane è escluso a colazione e non può superare 150 grammi al giorno.',
 'sale':'Il sale deve restare entro 6 grammi al giorno e 5 grammi di media.',
 'saturi':'I grassi saturi devono restare entro il 12% dell’energia del giorno e il 10% della settimana.',
 'calorie':'Il piano deve coprire {kcal} kcal: entro il 10% ogni giorno e il 3% di media.',
 'proteine_minime':'Il peso e l’altezza del profilo richiedono almeno {proteine} grammi di proteine ogni giorno.',
 'tempo':'Il pranzo feriale ha al massimo 40 minuti; la cena ha {cena_min} minuti, con l’estensione prevista nel weekend.',
 'trasportabili':'I pranzi feriali portati fuori devono usare solo piatti trasportabili.',
 'avanzi_giorni_senza_cucina':'Nei giorni senza cucina ({senza_cucina}) servono componenti pronti o avanzi preparati nei due giorni precedenti della stessa settimana.',
 'ripetizioni':'Le portate principali non si ripetono nella settimana, salvo avanzi; ogni spuntino si ripete al massimo tre volte.',
 'spuntini':'Sono ammessi al massimo due spuntini al giorno.',
 'modelli':'Pranzi e cene devono avere una delle composizioni ammesse; il pasto completo compare al massimo due volte.',
 'amido_unico':'A pranzo e cena è ammessa una sola portata amidacea; il contorno amidaceo della cena usa pane o patate.',
 'ingrediente_giornaliero':'Ogni ingrediente compare in al massimo due portate al giorno, salvo le esclusioni dichiarate.',
 'quota_min':'Il gruppo {gruppo} richiede almeno {pasti} nella settimana.',
 'quota_max':'Il gruppo {gruppo} ammette al massimo {pasti} nella settimana.',
}

NOMI_CATEGORIE={'carne_rossa':'carne rossa','carne_bianca':'carne bianca','pesce':'pesce','uova':'uova','legumi':'legumi','formaggi':'formaggi','frutta_guscio':'frutta a guscio','glutine':'glutine','lattosio':'lattosio','crostacei':'crostacei','molluschi':'molluschi','arachidi':'arachidi','soia':'soia','sedano':'sedano','senape':'senape','sesamo':'sesamo','solfiti':'solfiti','lupini':'lupini','proteine_latte':'latte','latticini':'latticini','maiale':'maiale','carne_processata':'carne processata'}

# Blocco 7 parte C: i 14 allergeni del Regolamento UE 1169/2011 (allegato II), con il
# codice che hanno in categorie_alimenti (stessa fonte: CATEGORIA_ALLERGENE di genera.js:826;
# "latte" e' la categoria proteine_latte, cioe' il latte animale e tutto cio' che lo contiene).
ALLERGENI_UE=['glutine','crostacei','uova','pesce','arachidi','soia','proteine_latte','frutta_guscio','sedano','senape','sesamo','solfiti','lupini','molluschi']
# Altri vincoli gia' gestiti: lattosio, gruppi di carne, legumi (e le diete: DIETE).
ALTRI_VINCOLI=['lattosio','latticini','carne_rossa','carne_bianca','carne_processata','maiale','legumi']
# Nomi con cui un vincolo puo' arrivare al posto del codice (genera.js CATEGORIA_ALLERGENE e alias_categoria).
ALIAS_VINCOLO={'latte':'proteine_latte','milk':'proteine_latte','proteine latte':'proteine_latte','proteine del latte':'proteine_latte','frutta a guscio':'frutta_guscio','frutta guscio':'frutta_guscio','anidride solforosa':'solfiti','anidride solforosa e solfiti':'solfiti','solfiti e anidride solforosa':'solfiti','anidride_solforosa':'solfiti','solfiti_e_anidride_solforosa':'solfiti','lupino':'lupini','arachide':'arachidi','crostaceo':'crostacei','mollusco':'molluschi'}
NOMI_GIORNI=['lunedì','martedì','mercoledì','giovedì','venerdì','sabato','domenica']

# Varietà del menu: decisione di progetto, 3 novembre 2026.
VARIETA_SETTIMANALE=2
VARIETA_GIORNALIERA=1
PANE_SEMPLICE_ESCLUSO=['310c3710-c4ed-44eb-930d-e9de7413d218', '3831a467-9568-4f68-9a3d-0dd610a80ab3', '40cc7014-35fb-4703-8e72-dd0a67d7488e', '950107bb-00a2-4b6b-9983-b01e4f8c779e', 'bbbbbbbb-0000-0000-0000-000000000001']
GRUPPI_CONFLITTO+=['varieta_settimanale','varieta_giornaliera']
FRASI_CONFLITTO.update({'varieta_settimanale':'Ogni piatto può essere preparato al massimo due volte nella settimana, salvo i pani semplici dichiarati; gli avanzi non contano come preparazione.','varieta_giornaliera':'Lo stesso piatto può comparire una sola volta nel giorno, salvo i pani semplici dichiarati.'})

DIAGNOSI_BUDGET_PROIEZIONE=4.0  # sola ricerca di controprove; limite complessivo resta 30 s.

DIAGNOSI_BUDGET_PROIEZIONE_AUTO=2.0  # primo tentativo, identico per ogni controprova.

# Solo presentazione al millesimo delle durate diagnostiche: OR-Tools può
# variare i contatori di circa 1e-7 fra processi. Non cambia budget del solver, tempo_ms, grammi o nutrienti.
DECIMALI_TEMPI_DIAGNOSTICI=3

# BLOCCO R6 PARTE3: variante "obiettivi elastici" (livello_a.py, elastica=
# True). Priorità fra scarti, decrescente - un numero più alto resiste di
# più a essere sacrificato dalla ricerca: sale e saturi in testa (rischio
# cardiovascolare, da sacrificare per ultimi), poi proteine (soglia di
# sicurezza nutrizionale), poi calorie (bilancio energetico, un errore su
# una settimana pesa meno di un eccesso cronico di sale/saturi), infine le
# quote proteiche (varietà di gruppo, la più tollerabile da sacrificare).
# Ogni peso è diviso per la propria soglia nell'obiettivo (ELASTICA_SCALA
# sotto) così un grammo di sale e una kcal pesano in modo confrontabile -
# non è il valore assoluto che conta, è PESO_ELASTICO/soglia.
PESO_ELASTICO={'sale':100,'saturi':100,'proteine_minime':80,'calorie':50,'quote_proteiche':20}
# BLOCCO R6 PARTE3, seconda versione (due fasi, non più un'unica somma -
# vedi ciclo.genera_elastico): la fase1 (Livello A elastico) minimizza
# SOLO la somma degli scarti, senza le preferenze esistenti (tolte da
# _obiettivo() quando elastica=True - un primo tentativo di farle
# coesistere nella STESSA somma, con coefficienti che dominassero anche
# PESI_PREFERENZE['non_graditi']=1e12, aveva superato 1e20, il tetto
# rigido di CP-SAT, MODEL_INVALID su tutti i 7 piani veri). La fase2
# (Livello A rigido, preferenze di sempre, invariate) parte da dove la
# fase1 è arrivata (_hint_fra_modelli) e trova la selezione concreta -
# le due fasi non condividono mai lo stesso obiettivo, quindi questa
# scala non deve più dominare nulla: resta solo per tenere l'ordine
# relativo fra i gruppi elastici (PESO_ELASTICO diviso soglia) a pesi
# dell'ordine di 1, come richiesto.
ELASTICA_SCALA=1
