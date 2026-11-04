from pathlib import Path
import argparse, ast, collections, hashlib, json, re, unicodedata

parser=argparse.ArgumentParser(description='Inventario A-B: letture locali, nessuna scrittura nel database o nei sorgenti.')
parser.add_argument('--repo',type=Path,required=True)
parser.add_argument('--app',type=Path,required=True)
parser.add_argument('--lavoro',type=Path,required=True)
args=parser.parse_args()
REPO=args.repo.resolve()
APP=args.app.resolve()
WORK=args.lavoro.resolve()
OUT=WORK/'parte0'
OUT.mkdir(exist_ok=True)
foto=json.loads((WORK/'foto-preAB.json').read_text())
tab={k:v['righe'] for k,v in foto['tabelle'].items()}
foods={f['id']:f for f in tab['foods']}
dishes=[d for d in tab['dishes'] if 'it' in (d.get('mercati') or [])]
ids={d['id'] for d in dishes}
ings=collections.defaultdict(list)
for i in tab['dish_ingredients']:ings[i['dish_id']].append(i)
used={i['food_id'] for d in dishes for i in ings[d['id']]}
def dump(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def esc(x):return str(x).replace('|','\\|').replace('\n',' ')
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(esc(v) for v in r)+' |' for r in rows])+'\n'
def line(path,needle):
    p=Path(path) if str(path).startswith('/') else REPO/path
    for n,s in enumerate(p.read_text().splitlines(),1):
        if needle in s:return f'{path}:{n}'
    return f'{path}:ASSENTE ({needle})'
def ref(path,needle):return line(path,needle)

# Grafo reale dei moduli locali, senza caricarli né eseguirli.
graph={};pending=['genera.js','sostituisci.js']
while pending:
    name=pending.pop()
    if name in graph:continue
    p=REPO/name
    if not p.is_file():continue
    text=p.read_text()
    deps=[]
    for dep in re.findall(r'require\([\'\"](\.[^\'\"]+)[\'\"]\)',text):
        f=p.parent/dep
        if f.suffix not in ('.js','.cjs','.json'):f=f.with_suffix('.js')
        if f.is_file():
            rel=str(f.relative_to(REPO));deps.append(rel)
            if f.suffix in ('.js','.cjs'):pending.append(rel)
    graph[name]=sorted(set(deps))
source_names=set(graph)|{'banco/soglie.json','banco/criteri.js','banco/README.md','CLAUDE.md','onboarding.js','server.js','validazione-profilo.js','validazione-fabbisogno.js','validazione-scelte.js','fabbisogno.js','stagionalita.js','banco/catalogo.js','banco/client-memoria.js'}
source_names|={str(p.relative_to(REPO)) for p in (REPO/'generatore-py/quadrio_gen').glob('*.py')}
source_names|={str(p.relative_to(REPO)) for p in (REPO/'generatore-py/brief').glob('*.md')}
sources={n:{'sha256':hashlib.sha256((REPO/n).read_bytes()).hexdigest(),'righe':(REPO/n).read_text().count('\n')+1,'contenuto':(REPO/n).read_text()} for n in sorted(source_names)}
dump('fonti-codice.json',sources);dump('dipendenze.json',graph)

# Registro decisionale delle regole di prodotto: descrizione, tre implementazioni,
# gerarchia finale e decisione. La parte 0 non cambia alcuna implementazione.
R=[]
def rule(name,desc,js,banco,py,level,source,decision):R.append(dict(regola=name,descrizione=desc,genera=js,banco=banco,python=py,livello=level,fonte=source,decisione=decision))
S='banco/soglie.json';P='generatore-py/quadrio_gen/regole.py'
rule('dieta','Esclude categorie della dieta, con categorie contenute; quattro diete compreso vegano.',ref('genera.js','const CATEGORIE_DIETA'),ref('banco/criteri.js','caricaVincoli('),ref('generatore-py/quadrio_gen/catalogo.py','def vietati'),'1','scelta utente; brief A-B','Invariata; tutte le diete nei profili estremi.')
rule('allergie_intolleranze','Vincoli assoluti risolti a food_id o categoria; riferimenti mancanti non verificabili.',ref('genera.js','async function caricaVincoli'),ref('banco/criteri.js',"vincoli.foodIdVietati"),ref('generatore-py/quadrio_gen/catalogo.py','Vincolo assoluto senza'),'1','scelta utente; vincoli-verificabili.js','Mai allentare; distinguere allergene e ruolo nutrizionale.')
rule('non_graditi','Preferenze preferibili distinte dai vincoli assoluti, anche su un intero gruppo.',ref('genera.js','foodIdSgraditi'),ref('banco/criteri.js','vincoli.foodIdSgraditi'),ref('generatore-py/quadrio_gen/quote.py','def sgraditi'),'3 preferenza','decisione di progetto, 3 novembre 2026; brief parte 3','Priorità più alta dell’obiettivo; non trasformare preferibile in allergia.')
rule('solo_italia','Mercato it e Italia oppure generici con profilo neutro.',ref('genera.js',"const MERCATO_ATTIVO"),ref('banco/criteri.js',"lim('solo_italia')"),ref('generatore-py/quadrio_gen/catalogo.py','def ammesse'),'1','decisione di progetto; brief A-B','Conservare il perimetro; audit culinario separato, senza riclassificare i piatti.')
rule('calorie_giorno','Energia entro ±10% del target.',ref('genera.js','kcalOk'),ref(S,'"giorno_tolleranza"'),ref(P,'TOLLERANZA_GIORNO'),'3 senza allentamento','decisione di progetto; correzioni 4 novembre 2026','Valore invariato; non attribuire all’OMS.')
rule('calorie_media','Media energetica settimanale ±3%.','ASSENTE come soglia ±3%',ref(S,'"media_tolleranza"'),ref(P,'TOLLERANZA_MEDIA'),'3 allentabile 1','decisione di progetto, 3 novembre 2026','±3%→±5% solo con INFEASIBLE e prova minima.')
rule('proteine_minime','0,9 g/kg/die; sopra BMI30 peso a BMI25.',ref('genera.js','obiettivoProteine'),ref(S,'"g_kg"'),ref(P,'PROTEINE_KG'),'2 valore da verificare / 3 se interno','LARN dichiarati; correzioni regola generale','Verificare valore per età e separare la correzione BMI interna dalla fonte.')
rule('obiettivo_proteico','1,2/1,4/1,6 g/kg secondo minuti di forza, riferimento BMI.',ref('fabbisogno.js','function proteineTarget'),ref(S,'"obiettivo_proteico"'),ref('generatore-py/quadrio_gen/obiettivo.py','proteine'),'3 preferenza','decisione di progetto, 9 ottobre 2026','Seconda priorità dell’obiettivo; non confondere obiettivo e minimo.')
rule('porzioni','Tetti per ingrediente/portata e pasta 100/110g secondo modello.',ref('gruppi-porzioni.js','const TETTO ='),ref(S,'"porzioni"'),ref(P,'TETTI='),'2 dove ufficiale / 3 senza allentamento per tetti interni','CREA/SINU per porzioni standard; decisioni progetto per moltiplicatori','Verificare ogni numero; una porzione standard ufficiale non è automaticamente un massimo ufficiale.')
rule('fattore_porzione','Fattore ricetta 0,5–2 e massa reale dopo riduzione olio.',ref('genera.js','const LIMITI_SCALA'),ref('banco/criteri.js','fattori.some'),ref(P,'PORZIONE_MIN'),'3 senza allentamento','decisione di progetto; minimo0,5 provvisorio già in DA-FARE','Conservare senza attribuzione scientifica; scale JS e Python sono differenti.')
rule('olio','Massimo 15g/pasto,37g/die; olio riducibile indipendentemente dagli altri ingredienti.',ref('genera.js','bilanciaGrassi'),ref(S,'"olio"'),ref(P,'OLIO_PASTO'),'3 senza allentamento','decisione di progetto, 30 ottobre e2 novembre2026','Valori invariati, etichetta corretta.')
rule('olio_minimo','Minimo min(5g,olio proporzionale) per ricetta con olio.','ASSENTE come criterio5g',ref(S,'"olio_minimo"'),ref(P,'OLIO_MINIMO_G'),'3 allentabile 5','decisione di progetto,3 novembre2026','5→3g solo con prova; conservare proporzionalità degli altri ingredienti.')
rule('pane','Massimo150g/die e0 a colazione attuali.','Tetti diversi in limitiDi',ref(S,'"pane"'),ref(P,'PANE_GIORNO'),'2 valoreCREA da verificare; divieto colazione3 senza allentamento','CREA2018pp130–132; decisione di progetto','Passare a125/175/225g per fasce kcal se confermati come derivazione; specificare fonte vs scelta.')
rule('sale','Attuale media5g,tetto6g.',ref('genera.js','function limitiProporzionali'),ref(S,'"sale"'),ref(P,'SALE_GIORNO'),'2','OMS Healthy diet26gennaio2026','Sostituire con <5g OGNI giorno; confronto strettamente inferiore.')
rule('saturi','Attuale media10%,tetto12%.',ref('genera.js','function limitiProporzionali'),ref(S,'"saturi"'),ref(P,'SATURI_GIORNO'),'2','OMS Healthy diet26gennaio2026','Sostituire con ≤10% energia OGNI giorno.')
rule('fibra','Registrata: max25g,0,014g/kcal; preferenza in Python.',ref('genera.js','fibraMin'),ref(S,'"fibra"'),ref(P,'FIBRA_MIN_G'),'2 minimo;3 preferenza ulteriore','EFSA2017 tabella2','Minimo25g OGNI giorno; la maggiorazione per kcal è interna.')
for name,desc,lev,src,dec in [
('frutta_verdura','Frutta fresca+verdura, patate escluse.','2','OMS Healthy diet','Almeno400g OGNI giorno.'),
('zuccheri_liberi','Zuccheri aggiunti più miele,sciroppi,succhi.','2','OMS Healthy diet','<10%energia OGNI giorno;<5% preferenza.'),
('carni_trasformate','Massimo1 pasto/settimana di carne_processata.','2 se fonte numerica,altrimenti3 senza allentamento','CREA2018 consumo occasionale; brief','Distinguere occasionalità dalla soglia interna di1pasto.'),
('micronutrienti_AR','Calcio,ferro,zinco,folati secondo sesso/età.','2','EFSA2017 tabelle4,6,8,10','Media settimanale≥AR; STOP se oltre3profili impossibili.'),
('micronutrienti_PRI','Copertura PRI degli obbligatori.','3 preferenza','EFSA2017','Terza priorità dell’obiettivo.'),
('micronutrienti_AI','B12,iodio,D,EPA+DHA.','3 obiettivo e avviso','EFSA2017','Mai vincolo; NULL=non verificabile,mai zero.'),
('attrezzi','Tutti gli attrezzi richiesti dal piatto devono essere posseduti.','1','scelta utente;mockup app','Attivare; otto codici del prototipo; fornelli/pentole impliciti,non disattivabili.'),
('freddo_veloce','Principale proteico freddo+amido+verdura,tutti freddi,≤10min.','3 modello senza allentamento','decisione29ottobre2026;brief','Aggiungere dati e modello.'),
('colazione_componibile','Latte/yogurt o alternative+base secca+frutta;accessori con tetto.','3 modello senza allentamento','decisione30ottobre2026;brief','Aggiungere come alternativa al piatto; pane escluso.'),
('principali_recenti','Evitare principali della settimana precedente.','3 preferenza forte','brief A-B parte3','Nuovo input facoltativo,test dedicato.'),
('integrali','Almeno metà porzioni cereali integrali come preferenza.','3 preferenza','brief A-B parte3','Nuovo criterio obiettivo,non vincolo rigido.'),
]:rule(name,desc,'ASSENTE','ASSENTE' if name!='attrezzi' else ref(S,'"attrezzi"')+' disattivato','ASSENTE',lev,src,dec)
rule('health_score','JS gradini7→6,5→6;Python non filtra ancora il punteggio.',ref('genera.js','const GRADINI'), 'ASSENTE', 'ASSENTE nel filtro ammesse','3 senza allentamento minimo6;preferenza sopra6','decisione4novembre2026','Imporre ≥6 in tutti i percorsi; non citare CLAUDE come fonte sanitaria.')
rule('occasione','JS ammette quotidiano/lungo;Python non applica filtro.',ref('genera.js',"['quotidiano', 'lungo']"),'ASSENTE','ASSENTE','3 senza allentamento','decisione4novembre2026','Escludere occasionali dalla rotazione.')
rule('tempo','Cena dal profilo;pranzo40;colazione15;spuntino10;weekend clamp(cena+15,40,60).',ref('genera.js','const limiteBasePranzo'),ref('banco/criteri.js','function budgetTempo'),ref('generatore-py/quadrio_gen/metadati.py','def minuti_pasto'),'1','scelta utente;decisioni2novembre2026','Non derogare ai tempi dichiarati;JS ha ancora limiti differenti per pranzo/weekend.')
rule('tecnica_feriali','Tecnica semplice nei giorni1–5.',ref('genera.js','const tecnicaOk'),'ASSENTE','ASSENTE','3 senza allentamento','decisione di progetto;genera.js','Ripristinare in banco e Python.')
rule('trasportabili','Pranzi fuori:trasportabile=true;JS calendario per giorno.',ref('genera.js','const pranzoFuoriIl'),ref('banco/criteri.js','budgetTempo'),ref('generatore-py/quadrio_gen/metadati.py','def pranzo_fuori_il'),'1','scelta utente','Conservare e rappresentare tutti i7giorni,non solo feriali globali.')
rule('giorni_cucina_avanzi','Giorni senza cucina solo pronti o avanzi entro2giorni precedenti stessa settimana.',ref('genera.js','const cucinaOggi'),'ASSENTE come criterio autonomo nel banco;documentato in README',ref(P,'AVANZO_GIORNI'),'1','decisione2novembre2026','JS può risalire al secondo precedente senza limite2giorni; Python applica2;aggiungere ricontrollo indipendente nel banco.')
rule('ripetizioni_principali','Ogni principale preparato una volta,settimana;avanzi esclusi.',ref('genera.js','ripetizioniSecondi'),ref(S,'"ripetizioni"'),ref(P,'RIPETIZIONI_PRINCIPALI'),'3 senza allentamento','decisione3novembre2026','Conservare.')
rule('ripetizioni_spuntini','Stesso spuntino massimo3volte/settimana.',ref('genera.js',"usoSpuntini.get(p.id) || 0) < 3"),ref(S,'"ripetizioni"'),ref(P,'RIPETIZIONI_SPUNTINI'),'3 senza allentamento','decisione di progetto','Conservare.')
rule('varieta_settimanale','Ogni piatto massimo2preparazioni;esenti5pani semplici.','PARZIALE:secondi/spuntini',ref(S,'"varieta_settimanale"'),ref(P,'VARIETA_SETTIMANALE'),'3 allentabile2','decisione3novembre2026','2→3 solo con prova minima.')
rule('varieta_giornaliera','Ogni dish_id massimo1volta al giorno,esclusi5pani semplici.','PARZIALE:principale ingrediente',ref(S,'"varieta_giornaliera"'),ref(P,'VARIETA_GIORNALIERA'),'3 senza allentamento','decisione3novembre2026','Conservare.')
rule('spuntini','Fino a2/die nel Python;JS input0–3 o automatico.',ref('richiesta-generazione.js','numeroSpuntiniRichiesto'),ref(S,'"spuntini"'),ref(P,'SPUNTINI_MAX'),'3 allentabile3','decisione di progetto','2→3 SOLO sopra2800kcal e dopo prova; input utente esplicito è livello1.')
rule('modelli','Completo,piatto_unico,secondo_contorno;ruolo proteico solo contorno non basta.',ref('modelli-pasto.js','const RUOLI'),ref('banco/catalogo.js','function modello'),ref('generatore-py/quadrio_gen/metadati.py','def modello'),'3 senza allentamento per struttura','decisioni2C e brief','Aggiungere freddo_veloce e colazione componibile senza perdere ruoli.')
rule('completi','Massimo2pasti completi/settimana.',ref('modelli-pasto.js',"completo"),ref(S,'"completo_settimana_max"'),ref(P,'COMPLETI_MAX'),'3 allentabile6','decisione2novembre2026','2→3 dopo quinto allentamento.')
rule('amido_unico','Una portata amidacea;accompagnamento cena solo pane/patate.',ref('genera.js','function accompagnaBene'),ref(S,'"amido_unico"'),ref(P,'AMIDO_PORTATE_MAX'),'3 allentabile4','decisione3novembre2026','Ammettere pane accanto primo/unico;altra regola amidi cena resta come brief.')
rule('ingrediente_giornaliero','Massimo2portate/die con stesso food_id;esclusioni dichiarate.',ref('migliora-ingredienti.js','function'),ref(S,'"ingrediente_giornaliero"'),ref(P,'INGREDIENTE_PORTATE_MAX'),'3 allentabile7','decisione3novembre2026','2→3 solo al settimo passo.')
rule('quote','Frequenze settimanali per6gruppi,esenzioni dieta e minimi azzerati da categorie scelte.',ref('genera.js','const QUOTE'),ref('banco/criteri.js','function assettoQuote'),ref('generatore-py/quadrio_gen/quote.py','def assetto'),'2 se numero ufficiale,3 se derivazione interna','CREA2018pp130–132;decisione3novembre2026','Separare frequenze consigliate e limiti interni;verificare tutte le colonne kcal.')
rule('stagionalita','Corpus presente solo nel riepilogo spesa;nessun uso nella scelta menu.',ref('stagionalita.js','const STAGIONE'),'ASSENTE','ASSENTE','3 preferenza','corpus interno esistente;brief','Usare mese di inizio settimana,zona centro;non attribuire al corpus fonti assenti.')
rule('concessioni','JS gradini diversi;Python nessuna scala A-B.',ref('genera.js','const GRADINI'),ref('banco/criteri.js','concessioni:piano.concessioni'),ref('generatore-py/quadrio_gen/formato.py','concessioni'),'3 meccanismo','brief A-B','Sostituire con7passi ordinati,ogni passaggio preceduto da INFEASIBLE,non UNKNOWN.')
rule('impossibile_minimo','Nucleo ridotto con controprove,same model gruppi.',ref('genera.js','piano_impossibile'),ref('banco/criteri.js',"piano.esito==='impossibile'"),ref('generatore-py/quadrio_gen/conflitti.py','def '),'3 requisito prodotto','brief blocco4 e A-B','Valido solo dopo tutti gli allentamenti;budget totale25s;non spacciare timeout per impossibilità.')
rule('seme','JS RNG dal seme;Python usa anche punto iniziale tecnico0.',ref('genera.js','function creaRng'),'metadati seme',ref('generatore-py/quadrio_gen/modello.py','seme'),'3 requisito prodotto','brief A-B','Eliminare punto iniziale fisso;test101/202/303≥50%principali diversi.')
rule('household_size','Letto in JS ma porzioni piano personali;spesa moltiplicata.',ref('genera.js',"household_size"),ref('banco/client-memoria.js','household_size:1'),'ASSENTE','1 dichiarazione;nessun moltiplicatore piano','app Onboarding:Sets the shopping list,not the plan','Documentare come variabile spesa,non moltiplicare fabbisogno individuale.')
for name,desc,j,b,p,decision in [
('famiglie_sapori','Famiglia/profilo compatibili,pesi paese25,generico6,altro1.',ref('genera.js','const pesoPaese'),'solo misurata','ASSENTE','L3 solo misurata;non introdurre blocchi stilistici.'),
('salse_industriali','Massimo1piatto distinto con salsa industriale nella ricerca JS.',ref('genera.js','usoSalse.valore < 1'),'ASSENTE','ASSENTE','L3 solo misurata.'),
('sostituti_senza_glutine','Esclude sostituti SG non richiesti.',ref('genera.js','function sostitutoSenzaGlutineNonRichiesto'),'ASSENTE','ASSENTE','L3 solo misurata;non esclusione sanitaria.'),
('tofu_onnivori','Tofu/tempeh vietati a onnivori/pescetariani per precedente scelta.',ref('genera.js','const ALIMENTI_VIETATI_PER_DIETA'),'ereditata da caricaVincoli',ref(P,'FOOD_DIETA'),'L3 solo misurata: non è scelta alimentare dichiarata dalla persona.'),
('esiti_gusto','Due rifiuti per gusto negli ultimi300esiti escludono piatto.',ref('genera.js','const SOGLIA_RIFIUTO'),'ASSENTE:storico vuoto','ASSENTE','L3 solo misurata;tempo/ingredienti/altro non valgono rifiuto gusto.'),
('piatti_bloccati','Mantiene giorno/pasto/slot del piatto salvo nuovi divieti.',ref('genera.js','const bloccatiPerGiorno'),'ASSENTE:blocchi vuoti','ASSENTE','L3 solo misurata,non nominata dal brief;se input rappresentato,documentare.'),
('swap_giri','Quattro giri:tempoExtra0/10/15/20,score7/7/6.5/6,paese/ripetizioni.',ref('sostituisci.js','const GIRI'),'ASSENTE','ASSENTE','Solo inventario;non modificare sostituisci in questo blocco.'),
('swap_preservazione','Swap conserva ruoli,tempi,porzioni,quantità giorno e quote settimana.',ref('sostituisci.js','giornataPreservata('),'ASSENTE','ASSENTE','Solo inventario;nuovi criteri non sono ancora applicati allo swap.'),
('cook_passi','IT/EN5–8passaggi,stesso numero,azione singola,tempo Xmin.',ref('CLAUDE.md','**steps**'),'ASSENTE','ASSENTE','Audit catalogo;nessuna riscrittura ricette nella parte0.'),
('cook_temperature','Temperature per specie e segnali di cottura della regola7.',ref('CLAUDE.md','**Temperature interne'),'ASSENTE','ASSENTE','Audit/DA-FARE;non cambiare automaticamente la sicurezza delle ricette.'),
('ruoli','Ancora proteica su grammi proteina>=10o>=25%;altri ruoli grammi40o20%.',ref('CLAUDE.md','**ruolo_primario'),ref('banco/catalogo.js','gruppoDa('),ref('generatore-py/quadrio_gen/metadati.py','def gruppo_proteico'),'Mantenere separazione ruoli/categorie;problemi catalogo segnalati.'),
('integrita_dati','Foto/hash,letture paginate con ordine unico,DB vietato nel generatore.',ref('genera.js','async function paginaTutto'),ref('banco/README.md','Le soglie'),ref('generatore-py/quadrio_gen/main.py','def blocca_rete'),'Conservare;tecnica di verifica,non soglia nutrizionale.'),
]:rule(name,desc,j,b,p,'3 solo misurata', 'codice/progetto attuale;CLAUDE dove indicato',decision)
dump('regole.json',R)

inventory='# Parte 0.1 — inventario delle regole\n\nStato iniziale, prima di qualsiasi modifica al banco/Python/database. Precedenza: correzioni4novembre > bloccoA-B > brief precedenti. Le fonti di salute in questa parte sono dichiarate e vanno verificate prima dell’implementazione.\n\n'
inventory+=table(['Regola e descrizione','genera.js / moduli','Banco','Python','Livello finale','Fonte','Decisione A-B'],[(r['regola']+': '+r['descrizione'],r['genera'],r['banco'],r['python'],r['livello'],r['fonte'],r['decisione']) for r in R])
inventory+='\n## Tutti i criteri congelati presenti in soglie.json\n\n'+table(['Criterio','Riferimento','Valore attuale','Tipo attuale','Fonte attuale'],[(k,ref(S,'"'+k+'"'),json.dumps(v.get('valore'),ensure_ascii=False),v.get('tipo'),v.get('fonte')) for k,v in json.loads((REPO/S).read_text())['criteri'].items()])
inventory+='\n## Regole non nominate dal brief: Livello 3, solo misurata\n\n'+ '\n'.join('- '+r['regola']+': '+r['descrizione']+' Fonte: '+r['genera']+'. '+r['decisione'] for r in R if r['livello']=='3 solo misurata')+'\n'
inventory+='\n## Copertura dei moduli e dei brief\n\nIl grafo in dipendenze.json segue ricorsivamente tutti i require locali di genera.js e sostituisci.js. fonti-codice.json conserva codice e hash di ciascuna fonte. indice-regole-codice.md elenca tutte le costanti,condizioni,filtri,vincoli e clausole dei brief rilevate nel corpus,per rendere rintracciabili anche le scelte tecniche e le condizioni minori non sintetizzate nella tabella. Le condizioni tecniche residue hanno livello3 solo misurata: non diventano automaticamente requisiti sanitari.\n\n'
inventory+=table(['Fonte','Righe','SHA256','Dipendenze locali'],[(n,s['righe'],s['sha256'],', '.join(graph.get(n,[]))) for n,s in sources.items()])
(OUT/'inventario.md').write_text(inventory)
# Indice completo di enunciati/condizioni: fonte testuale, mai una fonte scientifica.
index=[]
for n,s in sources.items():
    for ln,text in enumerate(s['contenuto'].splitlines(),1):
        t=text.strip()
        hit=(n.endswith('.md') and bool(re.match(r'([-*]|\d+[.)]|[A-Z]\d+[.:])\s',t))) or (n.endswith(('.js','.py','.cjs')) and bool(re.search(r'\b(if|elif|filter|only_enforce_if|regola|conseguenza|assert|add_assumptions)\b|^(?:const\s+[A-Z_]+|[A-Z_]+\s*=)',t)))
        if hit and not t.startswith('//'):index.append([f'{n}:{ln}',t,'3 solo misurata salvo corrispondenza al registro decisionale','codice/progetto; valori attuali','mappare alla regola esplicita se presente;altrimenti solo misurare'])
(OUT/'indice-regole-codice.md').write_text('# Indice degli enunciati e dei controlli del corpus\n\nLa tabella decisionale in inventario.md prevale sull’etichetta residuale di questo indice. Presenza: presente nella fonte indicata; eventuali equivalenti sono nel registro decisionale,non dedotti da una semplice uguaglianza di nomi.\n\n'+table(['File:riga','Descrizione testuale esatta','Livello','Fonte','Decisione'],index))

V=[]
def var(name,values,files,js,py,note=''):V.append(dict(variabile=name,valori=values,riferimenti=files,genera=js,python=py,note=note))
A=lambda n: str(APP/n)
var('diet','onnivoro,pescetariano,vegetariano,vegano',[ref(A('screens/Onboarding.js'),'const DIETE'),ref('validazione-scelte.js','const DIETE')],'CATEGORIE_DIETA e caricaVincoli','Catalogo.vietati','Vegano presente realmente in app e backend.')
var('allergie_onboarding','Qualunque sottoinsieme di glutine,lattosio,frutta_guscio,crostacei,uova,soia',[ref(A('screens/Onboarding.js'),'const ESCLUSIONI'),ref(A('screens/Onboarding.js'),'...allergie.flatMap')],'vincoli assoluti','profilo.vincoli','Shellfish si espande in crostacei+molluschi;anche lattosio viene inviato kind=allergia dalla UI.')
var('vincoli_profilo_API','kind=allergia,intolleranza,non_gradito,preferenza;subject libero risolto;severità assoluto/preferibile;onboarding≤40righe,subject≤80caratteri',[ref('server.js','const KIND_VALIDI'),ref('server.js','b.constraints.length>40'),ref(A('screens/Profilo.js'),'function FoglioVincolo')],'caricaVincoli valida risoluzione','tipo allergia/intolleranza/non_gradito;kind preferenza non rappresentato dal client banco','Tutte le categorie effettive sono nell’elenco sotto;testo libero non è un dominio finito enumerabile.')
var('non_graditi_preset','coriandolo,funghi,olive,frattaglie,formaggi_erborinati,piccante,seafood +testo separato da virgole',[ref(A('screens/Onboarding.js'),'const ALTRO_PRESET'),ref(A('screens/Onboarding.js'),"...altro.split(',')")],'gradito e gradini4b+','obiettivo preferenze','seafood→pesce+molluschi+crostacei.')
var('sex','M,F',[ref(A('screens/Onboarding.js'),'const [sex'),ref('validazione-fabbisogno.js',"['M', 'F']")],'solo a monte nel fabbisogno;non letto dal generatore','ASSENTE','Serve nel nuovo profilo per i micronutrienti.')
var('birth_year_eta','18–100anni;anno1926–2008 al2026',[ref(A('screens/Onboarding.js'),'const ANNO_MIN'),ref('validazione-profilo.js','const ETA_MINIMA')],'a monte BMR','ASSENTE','Anni interi;per i micronutrienti serve età esplicita o anno di nascita.')
var('weight_kg','40–220kg',[ref(A('screens/Onboarding.js'),'min={40}'),ref('validazione-profilo.js','const PESO_MINIMO')],'a monte BMR e proteineTarget','profilo.peso_kg','SopraBMI30 usa pesoBMI25 per proteine.')
var('height_cm','140–210cm',[ref(A('screens/Onboarding.js'),'min={140}'),ref('validazione-profilo.js','const ALTEZZA_MINIMA')],'a monte BMR e peso riferimento','profilo.altezza_cm')
var('goal','dimagrimento,mantenimento,massa',[ref(A('screens/Onboarding.js'),'const OBIETTIVI'),ref('fabbisogno.js','const ritmo')],'target kcal a monte','riceve kcal già calcolate','Dimagrimento vietato seBMI<18,5;ritmi-0,6%/0/+0,25%peso/settimana.')
var('occupation_level','sedentario,in_piedi,fisico,molto_fisico',[ref(A('screens/Onboarding.js'),'const LAVORI'),ref('fabbisogno.js','const NEAT')],'a monte NEAT1,35/1,50/1,65/1,80','riceve kcal','Non è un filtro piatti.')
var('training_sessions.activity','Qualunque sottoinsieme di8sport:camminata,corsa,ciclismo,pesi,nuoto,squadra,hiit,yoga;nessun allenamento=[]',[ref(A('screens/Onboarding.js'),'const SPORT'),ref('validazione-fabbisogno.js','const ATTIVITA')],'a monte energia e proteine','solo forza_min_settimana sintetizzato','UI una sessione per sport;API non vieta duplicati e non limita numero righe.')
var('training_sessions.minutes_per_week','UI60,120,180,240,360 per ciascuno sport;API interi0–1200',[ref(A('screens/Onboarding.js'),'const MINUTI ='),ref('validazione-fabbisogno.js','> 1200')],'kcalAllenamento +forza','forza_min_settimana per obiettivo proteico')
var('training_sessions.intensity','leggera,moderata,intensa per sport',[ref(A('screens/Onboarding.js'),'const INTENSITA'),ref('validazione-fabbisogno.js','const INTENSITA')],'MET a monte','riceve kcal')
var('body_fat_pct','facoltativa:null;UI interi5–45%;API numero>3 e<60',[ref(A('screens/Onboarding.js'),'min={5} max={45}'),ref('validazione-fabbisogno.js','function massaGrassa')],'Katch-McArdle a monte al posto Mifflin','riceve kcal','Estremi API aperti;non inventare un massimo su un intervallo aperto.')
var('pasti_casa.pranzo[g]','7booleani indipendenti per lunedì–domenica;128configurazioni',[ref(A('components/GrigliaPasti.js'),'export const GIORNI'),ref('server.js','function derivaPastiCasa')],'pranzoFuoriIl(g) quando false','solo profilo.pranzo_fuori_giorni facoltativo;client banco riduce a booleano feriale','Pranzo fuori non equivale a saltare il pranzo:serve trasportabile.')
var('pasti_casa.cena[g]','7booleani;almeno1cena true nell’app;127configurazioni',[ref(A('components/GrigliaPasti.js'),'export function pastiValidi'),ref('server.js','if (giorno.cena)')],'deriva cook_days;giorni senza cucina avanzi','profilo.giorni_cucina','Calendari app:128×127=16256;backend derivaPastiCasa accetta anche0cene quando griglia esplicita.')
var('preset_pranzo_cena','ogni_giorno,feriali,weekend,raramente;poi ogni giorno modificabile',[ref(A('components/SceltaPasti.js'),'const PRESET')],'non riceve il nome preset,solo7booleani','non riceve nome preset','Default onboarding pranzoferiali,cena7giorni.')
var('cook_days_legacy','sottoinsiemi non vuoti di1–7;derivati da cene quando pasti_casa esiste',[ref('server.js',"if('cook_days' in b"),ref('genera.js','const giorniCottura')],'cucinaOggi(g)','giorni_cucina','Nuovo campo calendario può produrre[]nel backend:bug di validazione da registrare.')
var('lunch_away_legacy','true,false;derivato da almeno1pranzo fuori nel calendario',[ref('validazione-scelte.js',"'lunch_away'in b"),ref('server.js','lunchAway = true')],'globale solo se manca calendario','pranzo_fuori:true vale solo feriali se non specificati giorni','Il riassunto booleano perde informazioni:preservare calendario.')
var('evening_minutes','UI20,35,60;API interi10–180',[ref(A('screens/Onboarding.js'),'[20, 35, 60].map'),ref('validazione-scelte.js',"'evening_minutes'in b")],'tetto cena feriale;weekend JS diverso','cena_min;weekendclamp+15a40–60','Non esistono domande separate per tempi di colazione,pranzo,spuntini.')
var('tempi_non_domandati','colazione15,spuntino10,pranzoferiale40 nel banco;weekend40–60',[ref('banco/criteri.js','function budgetTempo'),ref('generatore-py/quadrio_gen/metadati.py','def minuti_pasto')],'pranzo almeno25 eweekend almeno75','costanti interne','Non presentare come risposte dell’utente;freddo_veloce10min è nuovo modello.')
var('household_size','UI1,2,3,4(etichetta4+);Profilo testo numerico;API interi1–12',[ref(A('screens/Onboarding.js'),'[1, 2, 3, 4].map'),ref('validazione-scelte.js',"'household_size'in b")],'letto ma porzioni individuali;spesa moltiplicata','ASSENTE','L’app scrive esplicitamenteSets the shopping list,not the plan.')
attrezzi=re.findall(r"\{ v:'([^']+)', t:'([^']+)'",(APP/'mockup/cosa-hai-in-cucina.html').read_text())
var('attrezzi','Ogni sottoinsieme degli8codici:'+','.join(v for v,t in attrezzi),[ref(A('mockup/cosa-hai-in-cucina.html'),'const ATTREZZI ='),ref(A('mockup/cosa-hai-in-cucina.html'),'Fornelli e pentole')],'ASSENTE:nessuna colonna letta','ASSENTE','Solo prototipo,non onboarding reale.API non lo raccoglie.Fornelli e pentole obbligatori impliciti:solo microonde/nessun fornello NON supportati dalla schermata.')
var('cuisines','Onboarding:europea,usa,sud_americana,australiana;Profilo/APIancheasiatica;insiemi non vuoti,rank1–5',[ref(A('screens/Onboarding.js'),'const CUCINE'),ref('server.js','const CUCINE_VALIDE')],'pesi famiglie,profilo gusto','ASSENTE','Solo misurata come stile,perimetroItalia prevale.')
var('paesi','Onboarding11paesi;Profilo18:Italia,Francia,Spagna,Grecia,Germania,RegnoUnito,Portogallo,Giappone,Cina,Thailandia,Corea,Vietnam,Messico,Argentina,Brasile,Ande,StatiUniti,Australia',[ref(A('screens/Onboarding.js'),'const PAESI_PER_CUCINA'),ref(A('screens/Profilo.js'),'const PAESI_PER_GRUPPO')],'pesi25/6/1;mercatoit resta cancello','ASSENTE','Backend valida solo stringhe non vuote,non enum dei paesi.')
var('city_region_zone','city testo facoltativo;region_zone facoltativa,nessuna UI che la domanda',[ref('server.js','city: b.city'),ref('stagionalita.js','region_zone')],'non usate nella generazione;stagione in spesa','ASSENTE','Per stagione nuovo generatore:centroItalia predefinito;corpusignora zona.')
var('numero_spuntini','Scelta rigenerazione0,1,2,3 o automatico/null',[ref('richiesta-generazione.js','function numeroSpuntiniRichiesto'),ref('server.js','numeroSpuntini: req.body')],'numero esplicito conservato anche su blocchi','ASSENTE:sempre0–2 disponibili','Input utente prevale su preferenza tecnica del numero.')
var('mantieni_bloccati','booleano;defaulttrue nella rigenerazione',[ref('server.js','const mantieniBloccati'),'genera.js:1623'],'mantiene piatti in giorno/pasto/slot','ASSENTE','Regola non nominata:solo misurata nella parte0.')
var('esiti_pasti','cucinato,modificato,saltato;skip_reason tempo,gusto,ingredienti,fuori_casa,altro;liked numerico',[ref('server.js',"const stati = ['cucinato'"),ref('genera.js','const SOGLIA_RIFIUTO')],'rifiuti gusto≥2su300esiti;tempo statistica','ASSENTE','Non sono domande onboarding;influiscono in JS attuale.')
var('altri_dati_non_alimentari','consenso(versione,lingua it/en),email/login,display_name,avatar,tema,reminders,calendario_regola,impronta_dispositivo',[ref('server.js','const TIPO_CONSENSO'),ref(A('screens/Profilo.js'),'const [reminders'),ref('server.js','calendario_regola')],'consenso autorizza registrazione vincoli;altri per account,UI,notifiche,calendario,accesso','ASSENTE','Non sono criteri nutrizionali;DA-FARE documenta esclusione motivata dal generatore.')
dump('variabili.json',V)
ext=json.loads((WORK/'fabbisogno-estremi.json').read_text());dump('fabbisogno-estremi.json',ext)
spazio='# Parte 0.2 — spazio effettivo delle variabili\n\nFonti lette nel checkout reale di nutriai-app e nel backend,non inferite dai profili del banco. Distinzione esplicita fra valori UI,API e prototipo.\n\n'
spazio+=table(['Variabile','Valori possibili','File:riga','Uso genera.js','Uso Python attuale','Note'],[(v['variabile'],v['valori'],'; '.join(v['riferimenti']),v['genera'],v['python'],v['note']) for v in V])
spazio+='\n## Categorie risolvibili del catalogo,oltre ai sei bollini UI\n\n'+table(['Codice','Riga catalogo'],[(c['codice'],json.dumps(c,ensure_ascii=False)) for c in tab['categorie']])
spazio+='\nLe95righe alias_categoria sono riportate in alias-categorie.json. L’input libero è un dominio testuale aperto:copertura combinatoria significa classi risolte(food_id/categorie),non ogni stringa Unicode possibile.\n'
dump('alias-categorie.json',tab['alias_categoria'])
spazio+='\n## Attrezzi esatti del prototipo\n\n'+table(['Codice','Etichetta'],attrezzi)+'\nFornelli e pentole sono impliciti e non disattivabili(mockup:riga121). Non aggiungere codici inesistenti come piano_cottura,padella,griglia:grill pan=piastra.I nove utensili in Cook.js sono una lista diversa di visualizzazione dei passi,non le scelte di possesso. Le casistiche solo microonde e nessun fornello non sono consentite da questa schermata;nessun attrezzo opzionale significa comunque fornelli/pentole disponibili.\n'
spazio+='\n## Estremi calcolati con fabbisogno.js\n\nEseguita preparaTarget reale su1056combinazioni ammissibili degli estremi.Gli estremi bastano:Katch è monotona in peso e decrescente nella massa grassa;Mifflin cresce con peso/altezza e decresce con età;MET eNEAT sono non negativi;le reti minimo/deficit e l’obiettivo preservano la monotonia. Confrontati anche assenza massa grassa e tutti i livelli NEAT e obiettivi.\n\n'
spazio+=f"- Minimo app: **{ext['minimo']['kcal']}kcal/giorno**,raggiunto da più input.\n- Massimo app: **{ext['massimo']['kcal']}kcal/giorno**,220kg,massa grassa5%,lavoromolto_fisico,massa,tutti gli8sport intensi360min/settimana ciascuno;Katch non dipende da sesso/età/altezza,a parità di peso/massa grassa.\n- Prova completa degli input e note del motore in fabbisogno-estremi.json.\n- Dominio API: **nessun massimo finito**:durata per singola sessione≤1200min,ma numero di sessioni e duplicati illimitati;il PALlegacy ha solo limite>0.Anche la massa grassaAPIha intervallo aperto(3,60).Non inventare un massimo numerico del backend.\n- I1200/4000/5000del brief sono casi aggiuntivi,non il massimo dell’app.\n"
(OUT/'spazio.md').write_text(spazio)

# Difetti catalogo: misure deterministiche e candidati semantici separati.
issues={k:[] for k in ['passi_numero','passi_generici','passi_diversi','ingrediente_titolo','tempo_implausibile','campi_mancanti','perimetro_culinario','piatti_base','sale_non_ingrediente']}
def issue(kind,d,reason,certainty='certo'):issues[kind].append({'dish_id':d['id'],'nome':d['name'],'slot':d['meal_slot'],'motivo':reason,'tipo':certainty})
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c))
required=['name','name_en','meal_slot','prep_min','mercati','profilo','tecnica','occasione','health_score','ruolo_primario','ruoli_coperti','steps','steps_en','trasportabile']
title_aliases={'pollo':['171077','pollo_coscia_it'],'tacchino':['171098','tacchino_macinato_it'],'zucchin':['169291'],'pomodor':['170457','pomodorini_it','passata_pomodoro_it'],'broccol':['170379'],'carot':['170393'],'cipoll':['170000','cipolla_rossa_it','cipollotto_it'],'spinac':['spinaci_it'],'ceci':['175206','ceci_scatola_sciacquati_it','farina_ceci_it'],'lenticchi':['lenticchie_cotte_it','lenticchie_rosse_cotte_it'],'merluzz':['171955'],'salmon':['173686','salmone_selvaggio_it'],'tonno':['171988','tonno_fresco_it'],'ricott':['ricotta_it'],'mozzarell':['170845'],'parmi':['170848','parmigiano_it'],'farro':['169745','farro_perlato_it'],'riso':['168877','169703','riso_basmati_it','riso_integrale_cotto_it','riso_venere_it'],'fagiolin':['fagiolini_it'],'finocch':['finocchi_it','finocchio_it'],'rapa':['rapa_it','rape_it'],'rape':['rapa_it','rape_it','rape_rosse_it']}
for d in dishes:
    for lang in ['steps','steps_en']:
        steps=d.get(lang)
        if not isinstance(steps,list) or not 5<=len(steps)<=8:issue('passi_numero',d,f'{lang}: {len(steps) if isinstance(steps,list) else type(steps).__name__};richiesti5–8')
        if isinstance(steps,list):
            generic=[i+1 for i,s in enumerate(steps) if len(str(s).split())<7 or re.search(r'cuoci.*(?:finche|finché).*cotto|cook until cooked|prepare.*usual|servi caldo\.?$',str(s),re.I)]
            if generic:issue('passi_generici',d,f'{lang}:passi candidati generici {generic}','da controllare')
    if isinstance(d.get('steps'),list) and isinstance(d.get('steps_en'),list) and len(d['steps'])!=len(d['steps_en']):issue('passi_diversi',d,f"IT{len(d['steps'])} EN{len(d['steps_en'])}")
    missing=[k for k in required if d.get(k) is None or d.get(k)=='' or d.get(k)==[]]
    if not ings[d['id']]:missing.append('ingredienti')
    if missing:issue('campi_mancanti',d,','.join(missing))
    text=' '.join(map(str,d.get('steps') or []));texten=' '.join(map(str,d.get('steps_en') or []))
    fids={i['food_id'] for i in ings[d['id']]}
    salt=[f for f in fids if re.search(r'^sale\b|^salt\b',norm(foods[f].get('name_it') or foods[f]['name']))]
    if re.search(r'\bsal[ea]\b|\bsalare\b|\bsalato\b|\bsalt\b',norm(text+' '+texten)) and not salt:issue('sale_non_ingrediente',d,'Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata.','da controllare')
    mins=[]
    for s in d.get('steps') or []:
        if re.match(r'\s*mentre\b',s,re.I):continue
        vals=[float(a.replace(',','.')) for a in re.findall(r'(\d+(?:[.,]\d+)?)\s*(?:-\s*\d+)?\s*min\b',s,re.I)]
        if vals:mins.append(max(vals))
    if not isinstance(d.get('prep_min'),(int,float)) or d['prep_min']<0:issue('tempo_implausibile',d,'prep_min non valido')
    elif mins and sum(mins)>d['prep_min']+3:issue('tempo_implausibile',d,f"TimerITsequenziali minimi {sum(mins):g}min > prep_min{d['prep_min']};possibile parallelismo non esplicitato.",'da controllare')
    if re.search(r'\b(tofu|tempeh|couscous|cuscus|quinoa|bulgur|okra|avocado|hummus|tacos|burrito|pancake|porridge|smoothie)\b',norm(d['name'])):issue('perimetro_culinario',d,f"Nome candidato non di casa italiana;paese={d.get('paese')},profilo={d.get('profilo')}.",'da controllare')
    if re.fullmatch(r'(?:(?:pasta|riso|farro|orzo)(?: integrale| basmati| bianco| perlato)?|farinata di ceci|polenta(?: cotta)?)',norm(d['name'])) or ('farinata' in norm(d['name']) and 'proteina_principale' in (d.get('ruoli_coperti')or[])):issue('piatti_base',d,'Base semplice o farinata con ruolo proteico usata come portata;valutare secondo il brief.','da controllare')
    for word,expected in title_aliases.items():
        if word in norm(d['name']) and not fids.intersection(expected):
            names=' '.join(norm(foods[f].get('name_it') or foods[f]['name']) for f in fids)
            if word not in names:issue('ingrediente_titolo',d,f'Titolo contiene {word},non rilevato negli ingredienti (sinonimi/varietà da verificare).','da controllare')
dump('catalogo-difetti.json',issues)
dump('catalogo-per-piatto.json',[{'dish_id':d['id'],'nome':d['name'],'nome_en':d.get('name_en'),'prep_min':d.get('prep_min'),'slot':d['meal_slot'],'passi_it':d.get('steps'),'passi_en':d.get('steps_en'),'ingredienti':[dict(i,nome=foods[i['food_id']].get('name_it'),nome_en=foods[i['food_id']].get('name_en')) for i in ings[d['id']]],'segnalazioni':[{**x,'classe':k} for k,rows in issues.items() for x in rows if x['dish_id']==d['id']]}for d in dishes])
catalogo=f'# Parte 0.3 — audit del catalogo italiano\n\nFotografia diretta in sola lettura del{foto["acquisita_il"]};{len(dishes)}piatti con mercati contenente it;{len(used)}alimenti distinti. Nessuna modifica ai dati. Il perimetro mercato it è il denominatore più ampio;il generatore aggiunge il filtroItalia/generici neutri.\n\n'
catalogo+='I conteggi seguenti contano segnalazioni;lo stesso piatto può comparire in più classi.I difetti di numero/campi sono deterministici;per titolo,plausibilità tempi e appartenenza culinaria si distinguono candidati da revisione umana:non sono correzioni automatiche. catalogo-per-piatto.json include TUTTI i piatti con ingredienti,passi IT/EN,minuti e segnalazioni per il controllo integrale.I test semantici non dimostrano che gli altri titoli siano privi di problemi.\n\n'+table(['Classe','Segnalazioni','Piatti distinti'],[(k,len(v),len({x['dish_id'] for x in v})) for k,v in issues.items()])
for kind,rows in issues.items():catalogo+='\n## '+kind+'\n\n'+table(['dish_id','Piatto','Slot','Motivo','Certezza'],[(x['dish_id'],x['nome'],x['slot'],x['motivo'],x['tipo']) for x in rows])
catalogo+='\n## Problemi già registrati nei DA-FARE\n\n'
for f in ['generatore-py/DA-FARE.md','banco/da-fare.md']:
    catalogo+='\n### '+f+'\n\n'+(REPO/f).read_text()+'\n'
catalogo+='\n## Problemi nuovi da registrare\n\n- Attrezzi:schermata solo in mockup,nessun salvataggio/API;non confondere utensili Cook con scelte possesso.\n- APIallenamenti ammette array illimitato e duplicati;nessun massimo globale del fabbisogno.\n- DerivaPastiCasa non applica l’almeno1cena che la UIrichiede;JS poi rimpiazza[]con7giorni,cambiando la scelta dichiarata.\n- Banco attuale fissa household_size1 e riduce i pranzi fuori a feriali;non rappresenta tutto il calendario dell’app.\n- Stagionalità:codice170000(Cipolle)ha commentoCorn e mesi7–11;verificare prima dell’uso come preferenza.\n- Calcolo degli zuccheri liberi dei prodotti composti richiede ingredienti o dato attendibile;gli zuccheri totali non sono sempre liberi.\n- FonteUSDA su food_iditaliani spesso non include codice né stato preciso;da ricostruire prima dei micronutrienti.\n- Pepe nero:foods.source dichiaraFDC171331,ma quel codiceUSDAèSpices,poultry seasoning;il pepe nero èFDC170931.Non copiare micronutrienti del codice errato.\n- Salvia e maggiorana dichiarate fresche hanno macro vicini a spezie secche:verificare lo stato;non trasformare una corrispondenza numerica in identità certa.\n'
(OUT/'catalogo.md').write_text(catalogo)
dump('riepilogo.json',{'piatti_it':len(dishes),'alimenti_it':len(used),'regole_decisionali':len(R),'variabili':len(V),'fonti':len(sources),'enunciati_indicizzati':len(index),'difetti':{k:{'segnalazioni':len(v),'piatti':len({x['dish_id']for x in v})}for k,v in issues.items()},'attrezzi':attrezzi})
print(json.dumps(json.loads((OUT/'riepilogo.json').read_text()),ensure_ascii=False,indent=2))
