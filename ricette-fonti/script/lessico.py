# -*- coding: utf-8 -*-
"""Lessico italiano: dal testo (prosa dell'Artusi e altri ricettari) e dai nomi inglesi
del dataset GRANITA ai nomi canonici e ai food_id di Quadrio.

Ogni voce: (canonico, regex sul testo normalizzato, food_id o None, classe)
  classe "P"      = ingrediente principale (entra nelle co-occorrenze)
  classe "X:..."  = escluso dalle co-occorrenze (motivo dopo i due punti)
  classe "SKIP"   = frase da cancellare prima del resto (non e' un ingrediente)
L'ordine conta: le voci specifiche stanno prima di quelle generiche, e ogni testo
trovato viene cancellato (non puo' essere riconosciuto due volte).
Se una voce ha 'approssimato' = True nel dict APPROSSIMATI, il food_id e' un
sostituto ragionevole (es. pollo -> petto di pollo), non un'identita' esatta.
"""
import re
import unicodedata


def normalizza(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.replace("’", " ").replace("'", " ").replace("`", " ")
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _w(s):  # parola intera (inizio e fine)
    return r"\b(?:%s)\b" % s


def _s(s):  # radice (inizio parola)
    return r"\b(?:%s)" % s


# (canonico, regex, food_id, classe)
LESSICO = [
    # --- frasi da togliere prima di tutto ---
    ("_vitella_latte", r"\b(vitell\w*|agnell\w*|capretto|maial\w*|porcell\w*|pollastr\w*) di latte\b", None, "SKIP-vitello"),
    ("_pasta_dolce", _w(r"pasta (?:frolla|sfoglia|margherita|brioche|choux|matta|reale|ghiaccia|genovese|da pane|di mandorle|di pane|dolce|biscotto|di latte|di savoiardi|savoiardi|bignè|bigne)|pasta frolla"), None, "SKIP"),
    ("_misura_noce", _w(r"(?:quanto|come|grosso come|grossa come|grosse come|grossezza di|grandezza di|pari a|simile a|quanta|quante) (?:un |una |le |delle )?noc[ei]|una noce di (?:burro|strutto|lardo|sugo|conserva|lievito)|noce di burro"), None, "SKIP"),
    ("_misura_cece", _w(r"(?:grossezza|grandezza|quanto|come|grosso come|grossi come|grandi come|della grossezza di|della grandezza di) (?:un |una |dei |i )?(?:cece|ceci)"), None, "SKIP"),
    ("_penna_oca", _w(r"penn[ae] d oca|penn[ae] di oca"), None, "SKIP"),
    ("_misura_generica", _w(r"(?:grosse?|grossi|grossezza|grandezza|grande|grandi|pari)(?: poco piu)? (?:come|quanto|di|delle|dei|della|d)(?: un| una| le| i| l)? (?:nocciol\w*|noce|noci|cec\w*|fagiol\w*|castagn\w*|uovo|uova|pisell\w*)"), None, "SKIP"),
    ("_forma_mandorla", _w(r"a forma di mandorl\w*|a mandorle|a mandorla"), None, "SKIP"),
    ("_fagiano_mare", _w(r"fagiano di mare"), None, "SKIP"),
    ("_pan_spagna", _w(r"pan di spagna|panettone|pandoro"), None, "SKIP"),
    ("_fior_latte", _w(r"latte di (?:mandorle|pollo|gallina)|crema di latte|latte condensato"), None, "SKIP-latte"),
    ("_rif", r"\b(?:ricetta|vedi|v|n)\s*\d+\b", None, "SKIP"),
    ("_insalata_comp", _w(r"insalata russa|insalata di rinforzo"), None, "SKIP"),
    # --- uova ---
    ("uovo", _s(r"uov[oa]\b|uova\b|rosso d uov|rossi d uov|rossi di uov|rosso di uov|tuorl|chiar[ae] d uov|albume"), "uovo_grande_it", "P"),
    # --- grassi da cottura (esclusi) ---
    ("olio", _w(r"olio|olii|oli"), "171413", "X:grasso da cottura"),
    ("burro", _w(r"burro"), "burro_it", "X:grasso da cottura"),
    ("strutto/lardo", _w(r"strutto|sugna|lardo|lardone|lardelli|lardellat[aoei]"), "167811", "X:grasso da cottura"),
    # --- sale, pepe, aglio, spezie, erbe, liquidi, lievito ---
    ("sale", _w(r"sale|salata|salato"), "173468", "X:sale"),
    ("pepe", _w(r"pepe|pepi"), "pepe_nero_it", "X:pepe"),
    ("aglio", _s(r"aglio\b|aglietto|spicchi? d aglio|spicchio d aglio"), "169230", "X:aglio"),
    ("noce moscata", _w(r"noce moscata|moscata"), "noce_moscata_it", "X:spezia"),
    ("cannella", _s(r"cannell"), "cannella_it", "X:spezia"),
    ("chiodi di garofano", _s(r"garofan|chiodi di garofano|chiodo di garofano"), "171321", "X:spezia"),
    ("zafferano", _s(r"zafferan"), None, "X:spezia"),
    ("peperoncino", _s(r"peperoncin|pepe di caienna|pepe rosso"), "peperoncino_it", "X:spezia"),
    ("vaniglia", _s(r"vaniglia|vainiglia"), "vaniglia_it", "X:aroma"),
    ("senape", _s(r"senape"), "senape_it", "X:spezia"),
    ("prezzemolo", _s(r"prezzemol"), "prezzemolo_it", "X:erba"),
    ("basilico", _s(r"basilic"), "basilico_it", "X:erba"),
    ("rosmarino", _s(r"rosmarin|ramerin"), "rosmarino_it", "X:erba"),
    ("salvia", _w(r"salvia|salvie"), "salvia_it", "X:erba"),
    ("alloro", _s(r"alloro|lauro|foglie? di allor"), "170917", "X:erba"),
    ("timo", _w(r"timo|pepolino|serpillo"), "timo_it", "X:erba"),
    ("maggiorana", _s(r"maggioran"), "maggiorana_it", "X:erba"),
    ("menta", _w(r"menta|mentuccia|nepitella"), "menta_it", "X:erba"),
    ("origano", _s(r"origan"), "171328", "X:erba"),
    ("erba cipollina", _w(r"erba cipollina|cipollina"), "erba_cipollina_it", "X:erba"),
    ("odori", _w(r"odori|odore|erbe odorose|erbe aromatiche|spezie|droghe"), None, "X:erba/spezia generica"),
    ("acqua", _w(r"acqua|acque|acquetta|acqua di rose"), "acqua_it", "X:acqua"),
    ("brodo", _s(r"brodo|brodi\b|brodetto|consumato"), None, "X:brodo"),
    ("aceto", _s(r"aceto"), "aceto_vino_it", "X:aceto"),
    ("vino bianco", _w(r"vino bianco|vin bianco"), "vino_bianco_it", "X:vino/liquore"),
    ("vino rosso", _w(r"vino rosso|vin rosso|vino nero"), "vino_rosso_it", "X:vino/liquore"),
    ("vino", _w(r"vino|vini|marsala|vin santo|vermut|madera|malaga|sherry|birra"), None, "X:vino/liquore"),
    ("liquore", _s(r"rum\b|cognac|acquavite|maraschino|alchermes|liquore|kirsch|rosolio|curacao|rosoli|cognac|kirschwasser|anisetta|marsala"), None, "X:vino/liquore"),
    ("lievito chimico", _s(r"lievito di soda|lievito chimico|lievito in polvere|lievito vanigliato|cremor di tartaro|cremor"), "172803", "X:lievito"),
    ("lievito", _s(r"lievit"), "lievito_birra_it", "X:lievito"),
    ("bicarbonato/ammoniaca", _s(r"bicarbonat|ammoniaca"), "175040", "X:lievito"),
    ("gelatina/colla", _s(r"gelatin|colla di pesce"), None, "X:addensante"),
    ("zucchero", _s(r"zuccher|zucchero a velo|zucchero vanigliato|sciroppo"), "zucchero_it", "X:dolcificante"),
    # --- latte e latticini ---
    ("panna", _s(r"panna\b|panne\b"), "panna_it", "P"),
    ("latte", _s(r"latte\b|lattea\b"), "latte_ps_it", "P"),
    ("yogurt", _s(r"yogurt|jogurt|yaourt"), "171284", "P"),
    ("ricotta", _s(r"ricott"), "ricotta_it", "P"),
    ("mascarpone", _s(r"mascarpon"), "mascarpone_it", "P"),
    ("mozzarella", _s(r"mozzarell|fior di latte"), "170845", "P"),
    ("pecorino", _s(r"pecorin"), "pecorino_it", "P"),
    ("gorgonzola", _s(r"gorgonzol"), "gorgonzola_it", "P"),
    ("stracchino", _s(r"stracchin|crescenza"), "stracchino_it", "P"),
    ("fontina", _s(r"fontin"), "fontina_it", "P"),
    ("caciocavallo", _s(r"caciocaval"), "caciocavallo_it", "P"),
    ("scamorza", _s(r"scamorz"), "scamorza_it", "P"),
    ("provola", _s(r"provol"), "provola_it", "P"),
    ("emmental/gruviera", _s(r"gruvier|groviera|emmental|emmenthal|formaggio svizzero"), "emmental_it", "P"),
    ("parmigiano", _s(r"parmigian|parmegian|grana\b|formaggio grattato|formaggio di grana|formaggio parmigiano"), "parmigiano_it", "P"),
    ("formaggio", _s(r"formaggi|cacio\b|caciotta"), "formaggio_stagionato_it", "P"),
    # --- carni ---
    ("vitello", _s(r"vitell|noce di vitella"), "vitello_it", "P"),
    ("manzo", _s(r"manzo|bue\b|buoi\b|rosbi?ffe|rosbif|bistecc|costata|culatta|garetto|girello|punta di petto|cappello da prete|scannello|fesa|lesso di bue|carne di bue"), "manzo_magro_arg_it", "P"),
    ("maiale", _s(r"maial|majal|porco\b|porcell|arista|lonza|braciol[ae] di maial|costicine|rostinciana|stinco"), "maiale_lonza_it", "P"),
    ("agnello", _s(r"agnell(?!otti)|castrato|montone|capretto|capra\b"), "agnello_it", "P"),
    ("cinghiale", _s(r"cignal|cinghial"), "cinghiale_it", "P"),
    ("coniglio", _s(r"conigli"), "coniglio_it", "P"),
    ("lepre", _w(r"lepre|lepri|leprotto"), None, "P"),
    ("anatra", _s(r"anatr|anitr"), "anatra_it", "P"),
    ("oca", _w(r"oca|oche"), "172413", "P"),
    ("piccione", _s(r"piccion"), "169905", "P"),
    ("fagiano", _s(r"fagian"), "172417", "P"),
    ("quaglia", _s(r"quagli"), "quaglia_it", "P"),
    ("selvaggina da penna", _s(r"starn|beccacc|tord[io]\b|tordi|ortolan|beccaccin|pernic|allodol|merli\b|uccelli|uccelletti"), None, "P"),
    ("tacchino", _s(r"tacchin|gallinacci|pollo d india|polli d india"), "171098", "P"),
    ("pollo", _s(r"poll[oi]\b|pollast|capponi?\b|gallin|galletto|galli\b|gallo\b"), "171077", "P"),
    ("fegatini", _s(r"fegatin"), "171060", "P"),
    ("fegato", _s(r"fegato|fegati"), "fegato_vitello_it", "P"),
    ("lingua", _w(r"lingua|lingue"), "170196", "P"),
    ("frattaglie", _s(r"animell|cervell|granell|rigagli|trippa|trippe|arnion|rognon|testina|zamp[ae] di|piedini|midollo|cresta|creste|budello|budella|poppa"), None, "P"),
    ("prosciutto", _s(r"prosciutt"), "167871", "P"),
    ("salsiccia", _s(r"salsicc|luganeg|salciccia|salame fresco"), "171631", "P"),
    ("salame", _s(r"salam"), "salame_it", "P"),
    ("mortadella", _s(r"mortadell"), "mortadella_it", "P"),
    ("cotechino/zampone", _s(r"cotechin|coteghin|zampon"), None, "P"),
    ("pancetta", _s(r"pancett|guancial|gota\b|carne salata|petto di maial"), "pancetta_it", "P"),
    # --- pesci e frutti di mare ---
    ("sogliola", _s(r"sogliol"), "sogliola_it", "P"),
    ("orata", _w(r"orata|orate"), "orata_it", "P"),
    ("spigola", _s(r"spigol|ragno\b|lupo di mare|branzin"), "175142", "P"),
    ("dentice", _s(r"dentic|cernia"), "173698", "P"),
    ("merluzzo", _s(r"merluzz"), "171955", "P"),
    ("nasello", _s(r"nasell"), "nasello_it", "P"),
    ("baccala/stoccafisso", _s(r"baccal|stoccafiss"), "baccala_it", "P"),
    ("tonno sott olio", _s(r"tonno sott olio|tonno conservato|tonno in scatola|tonno marinato|tonno sotto olio"), "171988", "P"),
    ("tonno", _s(r"tonn"), "tonno_fresco_it", "P"),
    ("acciughe", _s(r"acciug|alici\b|sardell"), "acciughe_it", "P"),
    ("sardine", _s(r"sardin"), "sardine_it", "P"),
    ("salmone", _s(r"salmon"), "173686", "P"),
    ("trota", _s(r"trota|trote|trotell"), "175154", "P"),
    ("anguilla", _s(r"anguill|capitone"), "anguilla_it", "P"),
    ("rombo", _w(r"rombo|rombi"), "rombo_it", "P"),
    ("pesce", _s(r"pesce|pesci|triglie|triglia|tinca|tinche|luccio|lucci|palombo|ghiozz|scorfano|cefalo|muggine|aringa|storione|ombrina|sgombr|razza\b|rana\b|ranocchi|pescatrice|coda di rospo|filetti di pesce"), None, "P"),
    ("seppie", _s(r"seppi"), "seppie_it", "P"),
    ("calamari", _s(r"calamar|totan"), "calamari_it", "P"),
    ("polpo", _s(r"polp[oi]\b"), "polpo_it", "P"),
    ("vongole/arselle", _s(r"vongol|arsell|tellin"), "vongole_it", "P"),
    ("cozze", _s(r"cozz"), "cozze_it", "P"),
    ("gamberi", _s(r"gamber"), "gamberetti_it", "P"),
    ("scampi", _w(r"scampi|scampo"), "scampi_it", "P"),
    ("aragosta", _s(r"arigust|aragost"), "174208", "P"),
    ("astice", _s(r"astic"), "astice_it", "P"),
    ("ostriche", _s(r"ostric|datteri di mare|caviale"), None, "P"),
    # --- cereali, pasta, pane, farine ---
    ("pasta", _s(r"maccheron|spaghett|vermicell|tagliatell|taglierin|tagliolin|tortellin|tortelli\b|cappellett|lasagn|pappardell|passatell|pastina|pastine|penne\b|cannellon|strozzapret|pasta asciutta|pasta da minestra|ravioli|anolini|agnellotti|fettuccin|bavette|bigoli|ditali|rigatoni|fusilli|orecchiette|pasta di semola|pasta in brodo"), "pasta_it", "P"),
    ("gnocchi", _s(r"gnocch"), None, "P"),
    ("riso", _w(r"riso|risi|riso carnaroli"), "168877", "P"),
    ("semolino", _s(r"semolin|semola|cuscus"), "semola_it", "P"),
    ("polenta", _s(r"polenta|granturco|grano turco|farina gialla|farina di granturco|formentone|farina di mais"), "polenta_cruda_it", "P"),
    ("farina di castagne", _s(r"farina di castagn"), "castagne_it", "P"),
    ("farina di riso", _s(r"farina di ris"), "farina_riso_it", "P"),
    ("farina di ceci", _s(r"farina di cec"), "farina_ceci_it", "P"),
    ("fecola/amido", _s(r"fecola|amido|farina di patat|maizena"), "169698", "P"),
    ("farina", _s(r"farina|farine|farinacea"), "farina_00_it", "P"),
    ("pangrattato", _s(r"pangrattato|pan grattato|pane grattato|pangrattati|pane secco grattato"), "pangrattato_it", "P"),
    ("savoiardi", _s(r"savoiard"), "savoiardi_it", "P"),
    ("biscotti", _s(r"biscott|biscuit|amaretti|amaretto|pavesini"), "biscotti_secchi_it", "P"),
    ("pane", _s(r"pane\b|pani\b|mollica|panin|crostini|crostino|fette di pane|pan secco"), "pane_comune_crea", "P"),
    # --- verdure ---
    ("patate", _s(r"patat|pomi di terra"), "170028", "P"),
    ("carote", _s(r"carot"), "170393", "P"),
    ("sedano", _s(r"sedan"), "sedano_it", "P"),
    ("cipolla", _s(r"cipoll"), "170000", "P"),
    ("scalogno", _s(r"scalogn|sclogn"), "scalogno_it", "P"),
    ("porri", _w(r"porro|porri"), "porri_it", "P"),
    ("spinaci", _s(r"spinac"), "spinaci_it", "P"),
    ("bietola", _s(r"bietol|erbett|coste\b|biete\b"), "bietola_it", "P"),
    ("cavolfiore", _s(r"cavolfior|cavoli fior"), "cavolfiore_it", "P"),
    ("cavolini di bruxelles", _s(r"cavol\w* di bruxelles|cavolini"), "cavolini_bruxelles_it", "P"),
    ("cavolo verza", _s(r"verza\b|verze\b|cavolo verzotto|cavoli verzotti|verzott"), "cavolo_verza_it", "P"),
    ("cavolo", _s(r"cavol|broccol|crauti|sauer"), "169975", "P"),
    ("zucchine", _s(r"zucchin|zucchett|cocozz"), "169291", "P"),
    ("zucca", _s(r"zucca\b|zucche\b"), "168448", "P"),
    ("fagiolini", _s(r"fagiolin|fagiuolin|baccell"), "fagiolini_it", "P"),
    ("fagioli", _s(r"fagiol|fagiuol|fagiuoli|borlotti|cannellini"), "fagioli_cannellini_it", "P"),
    ("piselli", _s(r"pisell|pisel"), "170419", "P"),
    ("fave", _w(r"fave|fava|fave fresche"), "fave_it", "P"),
    ("lenticchie", _s(r"lenticch"), "172420", "P"),
    ("ceci", _w(r"ceci|cece"), "175206", "P"),
    ("carciofi", _s(r"carciof"), "carciofi_it", "P"),
    ("asparagi", _s(r"asparag"), "asparagi_it", "P"),
    ("finocchi", _s(r"finocch"), "finocchi_it", "P"),
    ("lattuga/insalata", _s(r"lattug|insalat|lattughino"), "lattuga_it", "P"),
    ("radicchio", _s(r"radicchi"), "radicchio_it", "P"),
    ("cicoria", _s(r"cicori|catalogna"), "cicoria_it", "P"),
    ("indivia", _s(r"indivi"), "indivia_it", "P"),
    ("scarola", _s(r"scarol"), "scarola_it", "P"),
    ("cetrioli", _s(r"cetriol|citriuol|cetrioli"), "cetrioli_it", "P"),
    ("peperoni", _s(r"peperon\w*|pepero"), "peperone_rosso_it", "P"),
    ("melanzane", _s(r"melanzan|petronciani|petonciani"), "melanzana_it", "P"),
    ("funghi porcini", _s(r"porcin|ovol[ie]"), "funghi_porcini_it", "P"),
    ("funghi", _s(r"fung"), "funghi_it", "P"),
    ("tartufi", _s(r"tartuf"), None, "P"),
    ("pomodoro", _s(r"pomidor|pomodor|pomi d oro|pelati|conserva di pomodor"), "170457", "P"),
    ("olive", _s(r"oliv[ae]\b"), "169094", "P"),
    ("capperi", _s(r"capper"), "capperi_it", "P"),
    ("rapa", _s(r"rape\b|rapa\b|ravanell"), "rapa_it", "P"),
    ("barbabietola", _s(r"barbabietol"), "barbabietola_it", "P"),
    ("mais", _w(r"mais"), "169998", "P"),
    # --- frutta, frutta secca, dolci ---
    ("mele cotogne", _s(r"cotogn"), None, "P"),
    ("mele", _w(r"mel[ae]|mela"), "mela_it", "P"),
    ("pere", _w(r"per[ae]"), "pera_it", "P"),
    ("pesche", _s(r"pesch|persich"), "pesche_it", "P"),
    ("albicocche", _s(r"albicocc|armellin"), "albicocche_it", "P"),
    ("ciliegie", _s(r"ciliegi|amarene|visciol|marasc"), "ciliegie_it", "P"),
    ("fragole", _s(r"fragol"), "fragole_it", "P"),
    ("lamponi", _s(r"lampon"), "lamponi_it", "P"),
    ("arance", _w(r"arancia|arance|arancie|aranci|mandarino|mandarini"), "arancia_it", "P"),
    ("limone", _w(r"limone|limoni|succo di limone|agro di limone|cedro|cedri|scorza di limone|buccia di limone"), "limone_it", "P"),
    ("uvetta", _s(r"uva passa|uve passe|uvetta|uva sultanin|uve sultanin|sultanin|passerina|zibibb|uva secca"), "uvetta_it", "P"),
    ("uva", _w(r"uva|uve"), "uva_it", "P"),
    ("fichi secchi", _s(r"fichi secchi|fico secco"), "fichi_secchi_it", "P"),
    ("fichi", _s(r"fich|fico\b"), "fichi_it", "P"),
    ("prugne", _s(r"prugn|susin"), "prugne_it", "P"),
    ("datteri", _s(r"datter|dattol"), "datteri_it", "P"),
    ("ananas", _s(r"ananas"), "ananas_it", "P"),
    ("banane", _s(r"banan"), "banana_it", "P"),
    ("castagne", _s(r"castagn|marroni\b|marrons"), "castagne_it", "P"),
    ("mandorle", _s(r"mandorl"), "mandorle_it", "P"),
    ("noci", _w(r"noci|noce"), "noci_it", "P"),
    ("nocciole", _s(r"nocciol[ae]\b|nocciolin|avellan"), "nocciole_it", "P"),
    ("pistacchi", _s(r"pistacch"), "pistacchi_it", "P"),
    ("pinoli", _s(r"pinoli|pinocchi"), "pinoli_it", "P"),
    ("cacao/cioccolato", _s(r"cioccolat|cioccolat|cacao"), "cioccolato_fondente_it", "P"),
    ("miele", _s(r"miele|mieli"), "miele_it", "P"),
    ("marmellata", _s(r"marmellat|conserva di frutt|gelatina di frutt"), "marmellata_it", "P"),
    ("caffe", _s(r"caffe\b|caffè"), "caffe_it", "P"),
    ("canditi", _s(r"candit|zuccata|cedro candito|scorzette"), None, "P"),
]

# food_id che sono sostituti ragionevoli e non l'alimento esatto
APPROSSIMATI = {
    "pollo": "petto di pollo", "tacchino": "petto di tacchino", "manzo": "manzo magro",
    "maiale": "lonza di maiale", "agnello": "spalla di agnello", "salsiccia": "salsiccia italiana",
    "prosciutto": "prosciutto extra magro", "fegato": "fegato di vitello", "latte": "latte parz. scremato",
    "formaggio": "formaggio stagionato", "fagioli": "fagioli cannellini", "lattuga/insalata": "lattuga",
    "peperoni": "peperone rosso", "tonno": "tonno in scatola", "vongole/arselle": "vongole",
    "pancetta": "pancetta", "pasta": "pasta di semola", "cavolo": "cavolo", "arance": "arancia",
    "farina di castagne": "castagne", "pesche": "pesche", "baccala/stoccafisso": "baccala",
    "semolino": "semola di grano duro", "polenta": "polenta (farina)", "riso": "riso bianco",
}

# ---- dataset GRANITA: nome inglese -> canonico italiano (deve esistere in LESSICO o in EXTRA) ----
ENG = {
    "Alice fish": "acciughe", "Allspice": "spezie", "Almonds": "mandorle", "Anice": "spezie",
    "Artichoke": "carciofi", "Asiago Cheese": "formaggio", "Asparagus": "asparagi", "Aubergine": "melanzane",
    "Avocado": "avocado", "Bacon": "pancetta", "Bamboo Shoot": "germogli di bambu", "Barley": "orzo",
    "Basil": "basilico", "Batter": "pastella", "Beans": "fagioli", "Bechamel": "besciamella",
    "Beef": "manzo", "Beef Broth": "brodo", "Beer": "vino", "Black Pepper": "pepe",
    "Blue Cheese": "gorgonzola", "Bread": "pane", "Brie": "formaggio", "Broccoli": "cavolo",
    "Brussel Sprouts": "cavolo", "Bucatini": "pasta", "Bulgur": "bulgur", "Burrata": "mozzarella",
    "Butter": "burro", "Cabbage": "cavolo", "Caciocavallo Cheese": "caciocavallo",
    "Caciotta": "formaggio", "Calamarata": "pasta", "Camembert Cheese": "formaggio",
    "Capers": "capperi", "Cardamom": "spezie", "Carrots": "carote", "Caserecce": "pasta",
    "Cauliflower": "cavolfiore", "Cayenne": "peperoncino", "Celery": "sedano", "Chard": "bietola",
    "Cheddar Cheese": "formaggio", "Chesnut": "castagne", "Chicken Meat": "pollo",
    "Chickpeas": "ceci", "Chicory": "cicoria", "Chilli Peppers": "peperoncino", "Chives": "erba cipollina",
    "Chorizo": "salame", "Cinnamon": "cannella", "Clams": "vongole/arselle", "Clove": "chiodi di garofano",
    "Cocoa Powder": "cacao/cioccolato", "Cod": "merluzzo", "Coffee": "caffe", "Conchiglioni": "pasta",
    "Coriander": "spezie", "Corn": "mais", "Corn Starch": "fecola/amido", "Cotechino": "cotechino/zampone",
    "Couscous": "semolino", "Crabmeat": "granchio", "Cream": "panna", "Cucumber": "cetrioli",
    "Cumin": "spezie", "Currant": "uvetta", "Curry Powder": "spezie", "Cuttlefish": "seppie",
    "Ditaloni": "pasta", "Dried Figs": "fichi secchi", "Duck": "anatra", "Edam": "formaggio",
    "Eggs": "uovo", "Emmental Cheese": "emmental/gruviera", "Farfalle": "pasta", "Fava Beans": "fave",
    "Fennel": "finocchi", "Feta Cheese": "formaggio", "Figs": "fichi", "Filo": "pasta sfoglia",
    "Fish Broth": "brodo", "Flax Seeds": "semi", "Flour": "farina", "Focaccia": "pane",
    "Fontina Cheese": "fontina", "Frankfurters": "wurstel", "Fruit Juice": "succo di frutta",
    "Fusilli": "pasta", "Garam Masala": "spezie", "Garlic": "aglio", "Ginger": "zenzero",
    "Goat Cheese": "formaggio", "Goat Meat": "agnello", "Grapefruit": "arance", "Green Beans": "fagiolini",
    "Gruyere Cheese": "emmental/gruviera", "Guanciale": "pancetta", "Ham": "prosciutto",
    "Hazelnuts": "nocciole", "Honey": "miele", "Juniper": "spezie", "Ketchup": "ketchup",
    "Lamb": "agnello", "Lamb's Lettuce": "lattuga/insalata", "Lard": "strutto/lardo",
    "Latteria Cheese": "formaggio", "Laurel": "alloro", "Leek": "porri", "Lemon": "limone",
    "Lemongrass": "spezie", "Lentils": "lenticchie", "Lettuce": "lattuga/insalata", "Linguine": "pasta",
    "Lobster": "astice", "Lucanica": "salsiccia", "Mackerel": "pesce", "Malt": "malto",
    "Mandarin": "arance", "Maple Syrup": "zucchero", "Marjoram": "maggiorana", "Marsala": "vino",
    "Mascarpone": "mascarpone", "Mayonnaise": "maionese", "Melissa": "erbe", "Milk": "latte",
    "Mint": "menta", "Miso": "miso", "Mixed Pasta": "pasta", "Monkfish": "pesce", "Mortadella": "mortadella",
    "Mozzarella": "mozzarella", "Mushroom": "funghi", "Musky Octopus": "polpo", "Mussels": "cozze",
    "Mustard": "senape", "Nduja": "salsiccia", "Nutmeg": "noce moscata", "Oat": "avena",
    "Octopus": "polpo", "Oil": "olio", "Olives": "olive", "Onion": "cipolla", "Orange": "arance",
    "Orechiette": "pasta", "Oregano": "origano", "Paccheri": "pasta", "Pancetta": "pancetta",
    "Paprika": "spezie", "Parmesan": "parmigiano", "Parsley": "prezzemolo", "Passion Fruit": "frutta",
    "Peanuts": "arachidi", "Pear": "pere", "Peas": "piselli", "Pecorino Cheese": "pecorino",
    "Penne": "pasta", "Pepper": "peperoni", "Pesto": "pesto", "Pine Nut": "pinoli",
    "Pistachio": "pistacchi", "Pizzoccheri": "pasta", "Plum": "prugne", "Common Plum": "prugne",
    "Poppy Seeds": "semi", "Pork Meat": "maiale", "Potato": "patate", "Potato Starch": "fecola/amido",
    "Prawn": "gamberi", "Striped Prawn": "gamberi", "Prosciutto": "prosciutto", "Puff Pastry": "pasta sfoglia",
    "Shortcrust pastry": "pasta sfoglia", "Pumpkin": "zucca", "Quinoa": "quinoa", "Rabbit": "coniglio",
    "Radish": "rapa", "Raisin": "uvetta", "Rice": "riso", "Ricotta Cheese": "ricotta", "Rigatoni": "pasta",
    "Robiola Cheese": "stracchino", "Rocket": "rucola", "Roquefort Cheese": "gorgonzola",
    "Rosemary": "rosmarino", "Rum": "liquore", "Saffron": "zafferano", "Sage": "salvia",
    "Sake": "liquore", "Salad": "lattuga/insalata", "Salami": "salame", "Salmon": "salmone",
    "Sardine": "sardine", "Sausage": "salsiccia", "Savory": "erbe", "Savoy Cabbage": "cavolo verza",
    "Scallop": "capesante", "Scamorza Cheese": "scamorza", "Scampi": "scampi",
    "Sea Bream": "orata", "Seabass": "spigola", "Seafood Sauce": "salsa di pesce", "Seaweed": "alghe",
    "Sedanini": "pasta", "Semolina": "semolino", "Sesame": "semi", "Shallot": "scalogno",
    "Soy": "soia", "Soy Sauce": "salsa di soia", "Soybean Sprout": "soia", "Spaghetti": "pasta",
    "Spelt": "farro", "Spinach": "spinaci", "Spreadable Cheese": "formaggio", "Squacquerone Cheese": "stracchino",
    "Squid": "calamari", "Stone Bass": "pesce", "Stracchino Cheese": "stracchino",
    "Stracciatella Cheese": "mozzarella", "Sugar": "zucchero", "Sunflower Seeds": "semi",
    "Swordfish": "pesce spada", "Tabasco": "peperoncino", "Taco": "pane", "Tahin": "semi",
    "Taleggio Cheese": "stracchino", "Thyme": "timo", "Tomato": "pomodoro", "Tomino Cheese": "formaggio",
    "Tripe": "frattaglie", "Trofie": "pasta", "Trout": "trota", "Truffle": "tartufi",
    "Tub Gurnard": "pesce", "Tuna": "tonno", "Turkey": "tacchino", "Turmeric": "spezie",
    "Turnip Greens": "cavolo", "Valtellina Cheese": "formaggio", "Veal": "vitello",
    "Vegetable Broth": "brodo", "Verzini": "salsiccia", "Vinegar": "aceto", "Vodka": "liquore",
    "Walnuts": "noci", "Wasabi": "spezie", "Wine": "vino", "Worcester Sauce": "salsa worcester",
    "Yogurt": "yogurt", "Ziti": "pasta", "Zucchini": "zucchine", "Zucchini Flowers": "zucchine",
    "Agretti": "agretti", "Apple": "mele", "Aperol": "liquore", "Angler": "pesce",
    "Blackspot Seabream": "pesce", "Blueberries": "frutti di bosco", "Boar": "cinghiale",
    "Bottarga": "pesce", "Boursault Cheese": "formaggio", "Brandy": "liquore", "Brill": "rombo",
    "Cajun": "spezie", "Cashew": "anacardi", "Cognac": "liquore", "Duck ": "anatra",
    "Grand Marnier": "liquore", "Grappa": "liquore", "Guacamole": "avocado", "Langres Cheese": "formaggio",
    "Lobster ": "astice", "Mackerel ": "pesce", "Narutomaki": "pesce", "Red Bandfish": "pesce",
    "Red mullet": "pesce", "Sunflower": "semi", "Chicken": "pollo",
}

# canonici aggiunti per GRANITA che non sono in LESSICO: canonico -> (food_id, classe)
EXTRA = {
    "spezie": (None, "X:spezia"), "erbe": (None, "X:erba"), "zenzero": ("zenzero_it", "X:spezia"),
    "semi": (None, "X:spezia"), "pastella": (None, "X:preparazione"), "besciamella": (None, "X:preparazione"),
    "avocado": ("avocado_it", "P"), "orzo": ("orzo_it", "P"), "bulgur": ("bulgur_it", "P"),
    "germogli di bambu": (None, "P"), "granchio": ("granchio_polpa_it", "P"), "pasta sfoglia": ("172738", "P"),
    "succo di frutta": (None, "X:liquido"), "wurstel": ("wurstel_it", "P"), "ketchup": ("168556", "X:salsa"),
    "malto": (None, "X:dolcificante"), "maionese": ("maionese_it", "X:salsa"), "miso": ("miso_it", "X:salsa"),
    "avena": ("avena_it", "P"), "arachidi": ("arachidi_crude_it", "P"), "pesto": ("pesto_it", "X:salsa"),
    "quinoa": ("quinoa_it", "P"), "rucola": ("rucola_it", "P"), "capesante": ("capesante_it", "P"),
    "salsa di pesce": ("salsa_pesce_it", "X:salsa"), "alghe": ("alghe_nori_it", "P"),
    "soia": ("soia_it", "P"), "salsa di soia": ("salsa_soia_it", "X:salsa"), "farro": ("farro_perlato_it", "P"),
    "pesce spada": ("173703", "P"), "salsa worcester": ("171610", "X:salsa"), "frutti di bosco": ("frutti_bosco_it", "P"),
    "anacardi": ("anacardi_it", "P"), "agretti": (None, "P"), "frutta": (None, "X:generico"),
    "mais": ("169998", "P"),
}

# Alimenti ritenuti NON selezionabili come "ingrediente principale" anche se linkati: nessuno (l'esclusione e' per classe)

CANON = {}  # canonico -> (food_id, classe)
for c, _p, fid, cls in LESSICO:
    if cls.startswith("SKIP"):
        continue
    CANON.setdefault(c, (fid, "P" if cls.startswith("P") else cls))
for c, (fid, cls) in EXTRA.items():
    CANON.setdefault(c, (fid, cls))

COMPILATI = [(c, re.compile(p), fid, cls) for c, p, fid, cls in LESSICO]


def estrai_ingredienti(testo, snippets=None):
    """Ritorna (lista canonici trovati senza doppioni, ordine di comparsa)."""
    t = " " + normalizza(testo) + " "
    t0 = t
    trovati = []
    for c, rx, fid, cls in COMPILATI:
        def sost(m):
            return " " * (m.end() - m.start())
        if cls.startswith("SKIP"):
            if cls == "SKIP-vitello":
                t = rx.sub(lambda m: " " + m.group(1) + " " * (m.end() - m.start() - 1 - len(m.group(1))), t)
            elif cls == "SKIP-latte":
                t = rx.sub(sost, t)
            else:
                t = rx.sub(sost, t)
            continue
        if rx.search(t):
            if c not in trovati:
                trovati.append(c)
                if snippets is not None:
                    m0 = rx.search(t)
                    snippets[c] = t0[max(0, m0.start() - 45):m0.end() + 45].strip()
            t = rx.sub(sost, t)
    return trovati
