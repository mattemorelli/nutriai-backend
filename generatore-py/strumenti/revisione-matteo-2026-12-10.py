"""Revisione del catalogo Italia approvata da Matteo il 10 dic 2026 (sera).
Lavora solo sulla fotografia locale banco/catalogo/2026-12-10-dopo.json. Nessuna scrittura su Supabase.
Parte sempre dalla copia 2026-12-10-dopo-prima-revisione.json, quindi si può rilanciare.
Uso: python3 revisione-matteo-2026-12-10.py [--prova]"""
import json, hashlib, shutil, sys, copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from quadrio_gen.catalogo import carica
ROOT = Path(__file__).resolve().parents[2]
DOPO = ROOT/'banco/catalogo/2026-12-10-dopo.json'
BACKUP = ROOT/'banco/catalogo/2026-12-10-dopo-prima-revisione.json'
DATI = ROOT/'generatore-py/dati'
PROVA = '--prova' in sys.argv

# 1. Fuori dal mercato Italia (per nome; tutte le righe con quel nome)
ESCLUSI = """Fette biscottate con ricotta e pera|Sarde in padella con finocchietto|Cavolo rapa saltato|Scalogno stufato
|Topinambur al forno|Topinambur saltato|Ciliegie al forno|Datteri ripieni di mascarpone|Frittelle di banana|Miglio con verdure
|Riso con topinambur|Acciughe marinate|Tofu in padella con zucchine
|Fette biscottate con albicocche|Fette biscottate con mela e cannella|Fette biscottate con prugne e mandorle|Fette biscottate con mandorle e banana
|Fette biscottate con miele e noci|Fette biscottate con pomodoro|Fette biscottate con pomodoro e origano|Fette biscottate con marmellata e albicocche
|Gallette di riso con mela, uvetta e lino|Gallette di riso con pera, uvetta e lino|Crema di riso con frutta|Fette biscottate con prugne
|Cornflakes con pesche|Cornflakes con uva
|Broccoli e mandorle|Cavoletti saltati|Porri stufati|Cipolle stufate|Rape saltate|Rape e finocchi|Taccole saltate|Insalata di carote e arance
|Couscous con verdure e mandorle|Farro con radicchio e noci|Farro con sedano e carote|Orzo con rape|Orzo con taccole|Riso con carote e cipolla
|Pasta integrale con petto di tacchino e broccoli|Pasta integrale con pollo e pomodoro|Pasta integrale con pollo e zucchine|Pasta integrale con tacchino macinato e broccoli
|Grano saraceno con carciofi|Grano saraceno con funghi|Grano saraceno con zucca
|Borlotti con radicchio e cipolla|Borlotti con verza e pomodorini|Lenticchie con radicchio e cipollotto|Lenticchie con peperoni e carota
|Cannellini all'aceto rosso con cipolla e pomodorini|Involtini di verza ripieni di riso e fagioli
|Gamberi e finocchi|Merluzzo con cavolo riccio|Merluzzo con indivia e timo|Merluzzo con scarola e timo
|Platessa con porro e maggiorana|Platessa con porro e timo|Platessa con scarola e maggiorana
|Salmone con cavolfiore|Salmone con zucca|Salmone e cavolo verza|Sardine e finocchi in padella|Sgombro in agrodolce|Tonno fresco con friselle|Trota con finocchi
|Manzo magro al forno con zucca delicata e salvia|Vitello magro con cavolini di Bruxelles e rosmarino|Vitello magro con rape rosse e maggiorana
|Vitello magro con indivia e timo|Vitello magro con scarola e salvia|Pollo al forno con rapa e salvia|Pollo coscia con cavolo verza
|Petto di tacchino con cavolo|Tacchino con porri|Tacchino e verza in padella|Uova e cavolo verza
|Riso con cavoletti|Manzo con cavoletti|Cannellini con finocchi al limone|Cavolo e mele
|Merluzzo con rape rosse e salvia|Platessa con rape rosse e rosmarino
|Gamberi con pomodorini|Gamberi e zucchine in padella|Vitello con funghi|Radicchio grigliato|Riso basmati con verdure
|Polpette di lenticchie al forno con farina di ceci""".replace('\n','').split('|')
ESCLUSI_ID = {'b3a00001-0000-0000-0000-000000000006',  # doppione generico Zucca al forno con rosmarino
              'c4000001-0000-0000-0000-000000000008'}  # terzo doppione Fette biscottate con marmellata
DOPPIONI_STESSO_NOME = ['Cavolfiore al forno', 'Pane integrale', 'Cicoria ripassata', 'Patate lesse', 'Patate al forno']  # si tiene la prima riga per id

# 2. Solo nome
NOMI = {'Sedano e carote':'Insalata di sedano e carote',
 'Ceci arrostiti al timo con zucca e balsamico':'Ceci e zucca al forno','Ceci con rucola e carota':'Insalata di ceci, rucola e carote',
 'Borlotti con bietole al limone':'Borlotti e bietole in padella','Borlotti con zucchine al limone':'Borlotti e zucchine in padella',
 'Ceci con bietole al limone':'Ceci e bietole in padella','Ceci con zucchine al limone':'Ceci e zucchine in padella',
 'Cannellini con spinaci al limone':'Cannellini e spinaci in padella','Lenticchie con bietole al limone':'Lenticchie e bietole in padella',
 'Petto di tacchino al forno con peperone rosso e salvia':'Tacchino con peperoni','Salmone selvaggio al forno con fagiolini e salvia':'Salmone al forno con fagiolini',
 'Trota al forno con asparagi':'Trota al forno','Polenta con funghi champignon':'Polenta con funghi','Mela cotta con cannella':'Mela cotta',
 'Polpette di lenticchie in padella':'Polpette di lenticchie'}

# 3. Ricette cambiate: nome nuovo, sostituzioni {vecchio: (nuovo, grammi|None)}, aggiunte, tolti, passi nuovi o sostituzioni di parole
R = {
 'Couscous con cicoria': dict(nome='Couscous con zucchine', sub={'cicoria_it':('169291',None)}, parole={'la cicoria':'le zucchine'}),
 'Farro con barbabietole': dict(nome='Farro con zucchine', sub={'barbabietole_it':('169291',None)}, parole={'barbabietole cotte a cubetti':'zucchine saltate in padella a cubetti'}),
 'Farro perlato con pomodoro': dict(nome='Farro al pomodoro con fagioli', add={'fagioli_borlotti_it':80}, passi=['Cuoci il farro perlato in acqua salata 20 minuti.','Scalda i fagioli borlotti già cotti con il pomodoro a pezzi per 5 minuti.','Unisci il farro, condisci con olio e servi.']),
 'Orzo con cavolo rapa': dict(nome='Orzo con spinaci', sub={'cavolo_rapa_it':('spinaci_it',None)}, parole={'Salta il cavolo rapa a cubetti.':'Salta gli spinaci in padella.'}),
 'Pasta con scampi': dict(nome='Pasta con gamberetti', sub={'scampi_it':('gamberetti_it',None)}, parole={'scampi':'gamberetti'}),
 'Risotto agli scampi': dict(nome='Risotto ai gamberetti', sub={'scampi_it':('gamberetti_it',None)}, parole={'scampi':'gamberetti'}),
 'Pasta integrale con salmone e cavolo': dict(nome='Pasta integrale con salmone e broccoli', sub={'169975':('170379',None)}, parole={'cavolo':'broccoli'}),
 'Borlotti con finocchi e arancia': dict(nome='Borlotti con pomodoro e cipolla', sub={'finocchi_it':('170457',150),'arancia_it':('170000',60)}, tolti=['succo_limone_it'],
    passi=['Scola i borlotti già cotti.','Affetta la cipolla e falla appassire in padella con l\'olio per 5 minuti.','Aggiungi il pomodoro a pezzi e cuoci 5 minuti.','Unisci i borlotti, sala e scalda per 3 minuti.']),
 'Ceci con finocchi e pomodorini': dict(nome='Ceci e pomodorini in padella', tolti=['finocchi_it','succo_limone_it'], grammi={'pomodorini_it':150},
    passi=['Lava i pomodorini e tagliali a metà.','Scalda l\'olio in padella e cuoci i pomodorini per 4 minuti.','Unisci i ceci scolati, sala e scalda per 3 minuti.']),
 'Fagioli e cavolo riccio in padella': dict(nome='Fagioli e cavolo nero in padella', sub={'174285':('fagioli_cannellini_it',None)}, tolti=['limone_it']),
 'Fave e piselli alla menta con aceto bianco': dict(nome='Fave e piselli in padella', tolti=['aceto_vino_it','scorza_limone_it','menta_it'],
    passi=['Sbianca fave e piselli in acqua bollente per 3 minuti e scolali.','Fai appassire il cipollotto in padella con l\'olio per 2 minuti.','Unisci fave e piselli, sala, pepa e cuoci 5 minuti.']),
 'Lenticchie con finocchi e limone': dict(nome='Lenticchie con carote', sub={'finocchi_it':('170393',None)}, tolti=['succo_limone_it'],
    passi=['Scola le lenticchie già cotte.','Taglia le carote a rondelle e cuocile in padella con l\'olio per 8 minuti.','Unisci le lenticchie, sala e scalda per 3 minuti.']),
 'Merluzzo con due contorni': dict(nome='Merluzzo con patate', tolti=['170379','cavolfiore_it'], add={'170028':200},
    passi=['Accendi il forno a 200°C.','Taglia le patate a spicchi, condiscile con metà dell\'olio e infornale per 20 minuti.','Aggiungi il merluzzo con l\'olio rimasto e un pizzico di sale e cuoci altri 12-15 minuti, finché si sfalda con la forchetta.']),
 'Platessa con rape rosse e maggiorana': dict(nome='Platessa con zucchine', sub={'rape_rosse_it':('169291',None)}, parole={'rape rosse':'zucchine','spicchi piccoli':'rondelle','25 min':'15 min'}),
 'Rombo al cartoccio': dict(nome='Merluzzo al cartoccio', sub={'rombo_it':('171955',150)}, parole={'rombo':'merluzzo'}),
 'Insalata di tonno e fagioli': dict(tolti=['170379']),
 'Pollo con due contorni': dict(nome='Pollo con broccoli in padella', tolti=['spinaci_it'],
    passi=['Taglia il petto di pollo a pezzi e salalo.','Cuoci i broccoli a cimette in padella con metà dell\'olio e un goccio d\'acqua per 8 minuti.','Aggiungi il pollo con l\'olio rimasto e cuoci 8-10 minuti, finché è cotto anche al centro.']),
 'Pollo e funghi in padella': dict(tolti=['170379']),
 'Salmone alla piastra con rucola': dict(tolti=['170379']),
 'Salmone con due contorni': dict(nome='Salmone al forno con patate', tolti=['170393','cavolfiore_it'], add={'170028':200},
    passi=['Accendi il forno a 200°C.','Taglia le patate a spicchi, condiscile con metà dell\'olio e infornale per 20 minuti.','Aggiungi il salmone con l\'olio rimasto e un pizzico di sale e cuoci altri 12-15 minuti.']),
 'Carote al limone e prezzemolo': dict(sub={'basilico_it':('prezzemolo_it',None)}),
 'Torta pasqualina': dict(sub={'172791':('172738',None)}),
 'Patate in padella': dict(add={'171413':10}),
 'Purè di patate leggero': dict(nome='Purè di patate', add={'latte_ps_it':50,'171413':10}, parole={'aggiungendo un filo d\'olio':'aggiungendo il latte caldo e un filo d\'olio'}),
 'Basmati con pollo e verdure': dict(nome='Riso con pollo e zucchine', sub={'riso_basmati_it':('168877',None)}, parole={'riso basmati':'riso',' finché l\'acqua non è più lattiginosa, così i chicchi restano separati in cottura':''}),
 'Latte con savoiardi e albicocche': dict(nome='Latte e biscotti secchi', sub={'savoiardi_it':('biscotti_secchi_it',30)}, tolti=['albicocche_it']),
}
SLOT = {'Gallette di riso':'spuntino','Gallette di riso al sesamo':'spuntino','Cioccolato fondente':'spuntino'}
FETTE_SG_DISH = 'c0000001-0000-0000-0000-000000000002'  # diventa la colazione senza glutine

def main():
    if not BACKUP.exists(): shutil.copy2(DOPO, BACKUP)
    raw = BACKUP.read_bytes(); sha_prima = hashlib.sha256(raw).hexdigest()
    d = json.loads(raw); T = d['tabelle']
    dishes = T['dishes']['righe']; ing = T['dish_ingredients']['righe']; foods = T['foods']['righe']
    fid = {f['id'] for f in foods}
    pern = {}
    for x in dishes: pern.setdefault(x['name'], []).append(x)
    log, mancanti = [], []
    def it_off(x, motivo):
        if 'it' in (x.get('mercati') or []): x['mercati'] = [m for m in x['mercati'] if m != 'it']; log.append(f'fuori Italia: {x["name"]} ({motivo})')
    for n in ESCLUSI:
        if n not in pern: mancanti.append(n); continue
        for x in pern[n]: it_off(x, 'revisione')
    for x in dishes:
        if x['id'] in ESCLUSI_ID: it_off(x, 'doppione')
    for n in DOPPIONI_STESSO_NOME:
        rows = sorted([x for x in pern.get(n, []) if 'it' in (x['mercati'] or [])], key=lambda x: x['id'])
        for x in rows[1:]: it_off(x, 'doppione')
    # fette biscottate senza glutine
    if 'fette_biscottate_sg_it' not in fid:
        nf = copy.deepcopy(next(f for f in foods if f['id']=='fette_biscottate_it'))
        nf.update(id='fette_biscottate_sg_it', name='Fette biscottate senza glutine', name_it='Fette biscottate senza glutine',
                  name_en='Gluten-free rusks', slug='fette_biscottate_senza_glutine', sinonimi=['fette biscottate senza glutine'], aliases=[])
        foods.append(nf); fid.add(nf['id']); log.append('alimento nuovo: Fette biscottate senza glutine (valori copiati dalle fette normali, senza categoria glutine)')
    R['__sg__'] = None
    for n, nuovo in NOMI.items():
        if n not in pern: mancanti.append(n); continue
        for x in pern[n]: x['name'] = nuovo; log.append(f'nome: {n} -> {nuovo}')
    byd = {}
    for r in ing: byd.setdefault(r['dish_id'], []).append(r)
    cambiati = set()
    for n, op in R.items():
        if n == '__sg__': continue
        if n not in pern: mancanti.append(n); continue
        for x in pern[n]:
            rows = byd.setdefault(x['id'], [])
            for old, (new, g) in op.get('sub', {}).items():
                hit = [r for r in rows if r['food_id']==old]
                if not hit or new not in fid: mancanti.append(f'{n}: {old}->{new}'); continue
                for r in hit: r['food_id'] = new; r['grams'] = g if g else r['grams']
            for t in op.get('tolti', []):
                if not any(r['food_id']==t for r in rows): mancanti.append(f'{n}: manca {t}')
                rows[:] = [r for r in rows if r['food_id']!=t]
            for f, g in op.get('grammi', {}).items():
                for r in rows:
                    if r['food_id']==f: r['grams'] = g
            for f, g in op.get('add', {}).items():
                if f not in fid: mancanti.append(f'{n}: alimento {f}'); continue
                ex = [r for r in rows if r['food_id']==f]
                if ex: ex[0]['grams'] += g
                else: rows.append({'grams':g,'dish_id':x['id'],'food_id':f})
            if 'passi' in op: x['steps'] = op['passi']
            for a, b in op.get('parole', {}).items():
                x['steps'] = [s.replace(a, b).replace(a.capitalize(), b.capitalize() if b else b) for s in x['steps']]
            if 'nome' in op: log.append(f'ricetta: {n} -> {op["nome"]}'); x['name'] = op['nome']
            else: log.append(f'ricetta corretta: {n}')
            cambiati.add(x['id'])
    for n, s in SLOT.items():
        for x in pern.get(n, []): x['meal_slot'] = s; log.append(f'pasto: {n} -> {s}')
    sg = next(x for x in dishes if x['id']==FETTE_SG_DISH)
    for r in byd[sg['id']]:
        if r['food_id']=='fette_biscottate_it': r['food_id']='fette_biscottate_sg_it'
    sg['name'] = 'Fette biscottate senza glutine con marmellata'; cambiati.add(sg['id']); log.append('ricetta: Fette biscottate con marmellata (doppione) -> Fette biscottate senza glutine con marmellata')
    # ricostruisci dish_ingredients e ricalcola i flag allergeni dei piatti cambiati
    T['dish_ingredients']['righe'] = sorted([r for v in byd.values() for r in v], key=lambda r:(r['dish_id'], r['food_id']))
    cat = {}
    for r in T['categorie_alimenti']['righe']: cat.setdefault(r['food_id'], set()).add(r['categoria'])
    for x in dishes:
        if x['id'] in cambiati:
            c = set().union(*[cat.get(r['food_id'], set()) for r in byd[x['id']]])
            x['contiene_glutine'] = 'glutine' in c; x['contiene_lattosio'] = 'lattosio' in c; x['contiene_frutta_secca'] = 'frutta_guscio' in c
    for k in ('dishes','dish_ingredients','foods'):
        T[k]['conteggio'] = T[k]['chiavi_distinte'] = len(T[k]['righe'])
    print('\n'.join(log)); print(f'\n{len(log)} modifiche')
    if mancanti: print('\nNON TROVATI:', *mancanti, sep='\n  '); 
    if PROVA or mancanti: print('\n(prova: nessun file scritto)'); return
    finale = (json.dumps(d, ensure_ascii=False, indent=2)+'\n').encode(); sha = hashlib.sha256(finale).hexdigest()
    cl = carica(BACKUP, sha_prima).documento_classificazione
    cl['fotografia_sha256'] = sha
    cl['alimenti']['fette_biscottate_sg_it'] = cl['alimenti']['fette_biscottate_it']
    cl['origine_classificazione'] += ' Revisione 10 dic sera: aggiunto fette_biscottate_sg_it, stessa classe di fette_biscottate_it.'
    (DATI/f'classificazione-{sha}.json').write_text(json.dumps(cl, ensure_ascii=False, indent=2)+'\n')
    DOPO.write_bytes(finale); print('\nscritto', DOPO.name, sha)
main()
