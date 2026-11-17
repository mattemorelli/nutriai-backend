"""Copie rigide A–B con famiglie attivate per gruppi tematici."""
import ast
from collections import Counter
from fractions import Fraction as F
import inspect
from math import ceil
import textwrap
from unittest.mock import patch

from elastico import ab, servizio_ab, costruisci, DEFINIZIONI, RIGIDI_UTENTE
from quadrio_gen import modello, regole as R, obiettivo
from quadrio_gen.metadati import minuti_pasto
from rimozione_vincoli import Origine, neutro
from modello_elastico import PREFERENZE

GRUPPI = {
    'energia': ('calorie', 'calorie_media'),
    'struttura': ('modelli', 'spuntini', 'amido_unico', 'avanzi_giorni_senza_cucina', 'solo_italia'),
    'porzioni': ('porzioni', 'pane', 'olio', 'olio_minimo'),
    'quote': ('quote',),
    'minimi': ('fibra', 'frutta_verdura', 'micronutrienti', 'proteine_minime', 'voto_salute'),
    'massimi': ('sale', 'saturi', 'zuccheri_liberi', 'carni_trasformate', 'sicurezza_lino'),
    'varieta': ('ingrediente_giornaliero', 'ripetizioni', 'varieta_giornaliera', 'varieta_settimanale', 'piatti_occasionali'),
    'tempo': ('tempo', 'tecnica_feriali'),
}
NOMI = {'energia': 'Calorie e media settimanale', 'struttura': 'Struttura dei pasti e piatti ammessi',
        'porzioni': 'Porzioni, pane e olio', 'quote': 'Quote proteiche',
        'minimi': 'Minimi nutrizionali e qualità', 'massimi': 'Tetti nutrizionali e sicurezza',
        'varieta': 'Varietà, ripetizioni e occasioni', 'tempo': 'Tempo e tecnica'}
FAMIGLIA_GRUPPO = {f:g for g,ff in GRUPPI.items() for f in ff}
if len(FAMIGLIA_GRUPPO) != sum(map(len, GRUPPI.values())):
    raise ValueError('Una famiglia è assegnata a più gruppi')


def senza_prefiltro(funzione, righe, super_esplicito=False):
    """Rende espliciti nel proto i filtri di tempo e pane già esistenti."""
    sorgente, prima = inspect.getsourcelines(funzione)
    albero = ast.parse(textwrap.dedent(''.join(sorgente)))
    ast.increment_lineno(albero, prima-1)
    trovate=set()
    for nodo in ast.walk(albero):
        if isinstance(nodo,ast.If) and nodo.lineno in righe:
            nodo.test=ast.copy_location(ast.Constant(False),nodo.test)
            trovate.add(nodo.lineno)
        if super_esplicito and isinstance(nodo,ast.Call) and isinstance(nodo.func,ast.Name) and nodo.func.id=='super' and not nodo.args:
            nodo.args=[ast.Name(id='ModelloAB',ctx=ast.Load()),ast.Name(id='self',ctx=ast.Load())]
    if trovate != set(righe):
        raise ValueError(f'Prefiltri diversi da quelli attesi: {trovate} != {righe}')
    ast.fix_missing_locations(albero)
    namespace=dict(funzione.__globals__)
    exec(compile(albero,funzione.__code__.co_filename,'exec'),namespace)
    return namespace[funzione.__name__]


def costruisci_rigido(req, step):
    prepara_catalogo=servizio_ab.prepara_catalogo
    def catalogo_scelte(cat):
        cat=prepara_catalogo(cat)
        def ammesse(profilo):
            vietati=cat.vietati(profilo)
            return [r for r in cat.ricette if not any(i['food_id'] in vietati for i in r.ingredienti)]
        cat.ammesse=ammesse
        return cat
    pasto_base=senza_prefiltro(modello.Settimana.pasto,{168,170})
    colazione=senza_prefiltro(ab.ModelloAB.pasto,{179},True)
    with patch.object(servizio_ab,'prepara_catalogo',catalogo_scelte), \
         patch.object(modello.Settimana,'pasto',pasto_base), patch.object(ab.ModelloAB,'pasto',colazione), \
         patch.object(obiettivo,'aggiungi',lambda w:None):
        w,traccia,ids=costruisci(req,step)
    # Sono vincoli di struttura anche i conteggi di colazioni e componenti.
    # I codici ausiliari della varietà sono presenti solo quando la famiglia
    # di varietà settimanale è attiva. Le quote definiscono il loro conteggio.
    rimappa={('ab.py',184):'modelli',('ab.py',196):'modelli',
             ('vincoli_settimana.py',60):'quote',('vincoli_settimana.py',61):'quote',
             ('varieta_colazioni.py',15):'varieta_settimanale',
             ('varieta_colazioni.py',23):'varieta_settimanale',
             ('varieta_colazioni.py',24):'varieta_settimanale'}
    for i,o in list(traccia.items()):
        if famiglia:=rimappa.get((o.file,o.linea)):
            traccia[i]=Origine((famiglia,),o.regole,o.file,o.linea,o.istruzione,o.giorno,o.pasto,o.piatto)
    with ab.contesto(w.profilo,step,ids):
        for v in w.voci:
            d=v.ricetta.riga
            pane=v.pasto=='colazione' and any(w.catalogo.classificazione[i['food_id']]['gruppo']=='pane' for i in v.ricetta.ingredienti)
            paese=not('it' in (d.get('mercati') or []) and (d['paese']=='italia' or d['paese'] in R.GENERICI and d['profilo']=='neutro'))
            tipo='spuntino' if v.pasto.startswith('spuntino') else v.pasto
            tempo=(0 if v.ricetta.pronto else d['prep_min'])>minuti_pasto(tipo,v.giorno,w.profilo)
            for famiglia,attivo,file,riga in [('pane',pane,'ab.py',179),('solo_italia',paese,'catalogo.py',81),('tempo',tempo,'modello.py',170)]:
                if attivo:
                    c=w.m.add(v.scelta==0)
                    traccia[c.index]=Origine((famiglia,),(famiglia,),file,riga,'filtro originale reso esplicito',v.giorno,v.pasto,d['id'])
    famiglie={f for o in traccia.values() for f in o.famiglie}-{DEFINIZIONI}-RIGIDI_UTENTE
    if mancanti:=famiglie-set(FAMIGLIA_GRUPPO):
        raise ValueError(f'Famiglie senza gruppo: {sorted(mancanti)}')
    if len(traccia)!=len(w.m.proto.constraints):
        raise ValueError('Vincoli non classificati nel modello rigido')
    return w,traccia,ids


def modello_gradino(w,traccia,attivi,hint):
    m=w.m.clone()
    m.clear_objective();m.clear_hints();m.clear_assumptions()
    famiglie=RIGIDI_UTENTE|{f for g in attivi for f in GRUPPI[g]}
    tolti=Counter()
    for i,o in traccia.items():
        fonte=(o.file,o.linea)
        necessario=set(o.famiglie)-{DEFINIZIONI}
        if fonte==('olio_minimo.py',14):necessario.add('porzioni')
        if fonte in PREFERENZE or not necessario <= famiglie:
            neutro(m.proto.constraints[i]);tolti.update(o.famiglie)
    if 'porzioni' not in attivi:
        for v in w.voci:
            q=m.get_int_var_from_proto_index(v.fattore.index);s=m.get_bool_var_from_proto_index(v.scelta.index)
            cap=R.DIAGNOSI_FATTORE_DOMINIO
            q.proto.domain.clear();q.proto.domain.extend([0,cap])
            m.add(q>=s);m.add(q<=cap*s)
            for ingrediente in v.ricetta.oli:
                o=m.get_int_var_from_proto_index(v.oli[ingrediente['food_id']].index)
                cap_o=ceil(F(str(ingrediente['grams']))*cap*R.SCALA_OLIO/R.FATTORE_SCALA)
                o.proto.domain.clear();o.proto.domain.extend([0,cap_o])
    nomi={v.name:i for i,v in enumerate(m.proto.variables) if v.name}
    for nome,valore in hint.items():
        if nome not in nomi:continue
        i=nomi[nome];dom=tuple(m.proto.variables[i].domain)
        if any(lo<=valore<=hi for lo,hi in zip(dom[::2],dom[1::2])):
            m.add_hint(m.get_int_var_from_proto_index(i),valore)
    if errore:=m.validate():raise ValueError(errore)
    return m,dict(tolti)


def piano_hint(w,punti):
    return {var.name:punti[var.index] for v in w.voci for var in (v.scelta,v.fattore,*v.oli.values())}
