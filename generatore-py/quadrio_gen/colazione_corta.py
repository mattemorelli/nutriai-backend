"""Sola colazione che non arriva alle calorie: avviso al posto del piano, solo se dimostrato (Matteo, 25/12/2026, 22:06).

Vale per chi sceglie solo la colazione e ha delle esclusioni assolute. Si parte da un'impossibilità già dimostrata dalla
ricerca vera e si tolgono i minimi di calorie. Con tutte le altre regole si cerca la settimana in cui il giorno più scarso è il più
ricco possibile, poi quella con la media più alta: se una delle due resta sotto il suo minimo, la causa sono le calorie.
Una prova non chiusa per tempo non basta: resta la risposta di prima.

Se le calorie bastano, la causa può essere un nutriente (Matteo, 26/12/2026, 01:53): si cerca il gruppo più piccolo di
minimi da togliere perché una settimana esista, e di ognuno si dimostra che il massimo raggiungibile resta sotto il minimo.
"""
from collections import defaultdict
from fractions import Fraction as F
from math import ceil
from time import monotonic

from ortools.sat.python import cp_model

from . import ab, regole as R, servizio_ab, sostenibili
from .calendario import da_profilo
from .capacita_ab import prova_limite
from .budget_ab import FATTIBILE
from .modello import lin
from .regole_pasti import KCAL_MINIME

INFINITO = 2**62

TEMPO_CALORIE_S = 8.0
TEMPO_PROVA_S = 45.0    # la prova sulle proteine dura da 5 a 14 s: con 30 s in tutto ogni tanto non si chiudeva
TEMPO_MINIMO_S = 5.0   # costruire i modelli costa: con meno di così l'avviso non si prova nemmeno
SCARTO = .03   # al massimo si dice il 3% in più di quello che si può dare davvero
THREAD = 8   # la ricerca è già finita: i core sono liberi

# Dal primo da rimettere all'ultimo: se due spiegazioni sono possibili, restano le ultime.
KCAL = 'calorie'
NUTRIENTI = {   # gruppo di regole: (nome, nome inglese, unità, campo degli alimenti)
    'micronutriente_folate_ug_dfe_100g': ('folati', 'folate', 'µg', 'folate_ug_dfe_100g'),
    'micronutriente_zinc_mg_100g': ('zinco', 'zinc', 'mg', 'zinc_mg_100g'),
    'micronutriente_iron_mg_100g': ('ferro', 'iron', 'mg', 'iron_mg_100g'),
    'frutta_verdura': ('frutta e verdura', 'fruit and vegetables', 'g', 'frutta_verdura_g'),
    KCAL: ('calorie', 'calories', 'kcal', None),
    'fibra': ('fibre', 'fibre', 'g', None),
    'micronutriente_calcium_mg_100g': ('calcio', 'calcium', 'mg', 'calcium_mg_100g'),
    'proteine_minime': ('proteine', 'protein', 'g', None),
}
CAMPO_BASE = {KCAL: 'kcal', 'fibra': 'fibra_g', 'proteine_minime': 'proteine_g'}


def da_controllare(request):
    from .due_fasi_calcio import _scelte_assolute
    profilo = request.get('profilo', {})
    # Con un piatto bloccato, un tetto di spesa o tempi diversi la causa può essere un'altra: niente avviso.
    if any(request.get(k) or profilo.get(k) for k in ('bloccati', 'tempi_pasti', 'budget_fascia', 'budget_settimanale_eur')):
        return False
    if sostenibili.attivi(request):   # toglie altri alimenti: la causa può essere quella, non le esclusioni
        return False
    return 'calendario' in profilo and da_profilo(profilo).scelta == 'solo_colazione' and _scelte_assolute(profilo)


def _libera(m, indici):
    m = m.clone()
    for i in indici:
        dominio = m.proto.constraints[i].linear.domain
        dominio.clear()
        dominio.extend([-INFINITO, INFINITO])
    return m


def _senza_minimi(w):
    return _libera(w.m, w.minimi_energia)


class _ConMinimi(ab.ModelloAB):
    """Lo stesso modello, che ricorda quali vincoli sono il minimo di un nutriente.

    Tiene anche i piatti troppo piccoli per quella persona: finché c'è il minimo di calorie non cambia niente, senza
    quel minimo dicono quanto può dare davvero la colazione.
    """
    anche_piatti_piccoli = True

    def regola(self, gruppo, expr):
        c = super().regola(gruppo, expr)
        if gruppo in NUTRIENTI and c.proto.has_linear():
            dominio = c.proto.linear.domain
            if len(dominio) == 2 and dominio[0] > -10**17 and dominio[1] > 10**17:
                self.__dict__.setdefault('minimi_nutrienti', defaultdict(list))[gruppo].append((c.index, dominio[0]))
        return c


def prova(cat, profilo, componenti, seme, proteine, scadenza):
    """Quante kcal può dare al massimo la colazione, se è dimostrato che non bastano; altrimenti None."""
    passo = ab.ultimo_passo(profilo)   # il gradino con più concessioni: vale anche per gli altri
    with ab.contesto(profilo, passo, componenti):
        w = _ConMinimi(cat, profilo, seme, proteine, step=passo, preferenze=False)
        giorni = w.giorni_attivi
        energia = {g: lin([t for v in w.voci if v.giorno == g for t in v.nutrienti['kcal']]) for g in giorni}
        # I minimi si leggono dal modello: quelli della settimana toccano le voci di tutti i giorni, gli altri di uno solo.
        minimi = [(len(c.linear.vars), c.linear.domain[0]) for c in (w.m.proto.constraints[i] for i in w.minimi_energia)]
        tutte = max((n for n, _ in minimi), default=0)
        settimana = max((x for n, x in minimi if n == tutte), default=0)
        giorno = max((x for n, x in minimi if n < tutte), default=0)
        m = _senza_minimi(w)
        scarso = m.new_int_var(0, ceil(w.kcal * R.SCALA_NUTRIENTI), 'giorno_piu_scarso')
        for e in energia.values():
            m.add(scarso <= e)
        prove = (('giorno', m, scarso, giorno, 1),
                 ('media_settimanale', _senza_minimi(w), sum(energia.values()), settimana, len(giorni)))
        for criterio, modello, quantita, minimo, diviso in prove:
            esito = prova_limite(modello, quantita, minimo, scadenza, massimizza=True, thread=THREAD)
            if esito['impossibile'] and 'limite_intero' in esito:
                return {'criterio': criterio,
                        'kcal_massime_colazione': esito['limite_intero'] / R.SCALA_NUTRIENTI / diviso,
                        'kcal_minime_colazione': minimo / R.SCALA_NUTRIENTI / diviso}
    return None


def prova_nutrienti(cat, profilo, componenti, seme, proteine, scadenza):
    """I nutrienti che la colazione non può dare, con massimo e minimo al giorno; None se non è dimostrato."""
    passo = ab.ultimo_passo(profilo)
    with ab.contesto(profilo, passo, componenti):
        w = _ConMinimi(cat, profilo, seme, proteine, step=passo, preferenze=False)
        minimi, giorni = w.__dict__.get('minimi_nutrienti', {}), w.giorni_attivi

        esempio = []   # l'ultima settimana trovata: la prova riparte da lì

        def senza(gruppi):
            m = _libera(w.m, [i for gr in gruppi for i, _ in minimi[gr]])
            if esempio:
                m.clear_hints()
                m.proto.solution_hint.vars.extend(range(len(esempio)))
                m.proto.solution_hint.values.extend(esempio)
            return m

        def esiste(gruppi):
            residuo = scadenza - monotonic()
            if residuo <= .02:
                return False
            solver = cp_model.CpSolver()
            solver.parameters.num_workers = THREAD
            solver.parameters.max_time_in_seconds = residuo
            trovata = solver.solve(senza(gruppi)) in FATTIBILE
            if trovata:
                esempio[:] = solver.response_proto.solution
            return trovata

        tolti = [gr for gr in NUTRIENTI if gr in minimi]
        if not esiste(tolti):
            return None
        for gr in list(tolti):
            resto = [x for x in tolti if x != gr]
            if esiste(resto):
                tolti = resto
        trovati = []
        for fatti, gr in enumerate(reversed(tolti)):
            fine = monotonic() + (scadenza - monotonic()) / (len(tolti) - fatti)   # una parte del tempo a ognuno
            nome, nome_en, unita, campo = NUTRIENTI[gr]
            m = senza(tolti)
            di_giorno = {g: lin([t for v in w.voci if v.giorno == g
                                 for t in (w.quantita(v, campo) if campo else v.nutrienti[CAMPO_BASE[gr]])]) for g in giorni}
            tutte = sum(di_giorno.values())
            # Un minimo della settimana tocca tutti i giorni; gli altri valgono giorno per giorno.
            della_settimana = [x for i, x in minimi[gr] if _giorni_toccati(w, i) > 1]
            del_giorno = [x for i, x in minimi[gr] if _giorni_toccati(w, i) == 1]
            prove = []
            if del_giorno:
                scarso = m.new_int_var(0, 10**12, 'giorno_piu_scarso')
                for e in di_giorno.values():
                    m.add(scarso <= e)
                prove.append(('giorno', m, scarso, max(del_giorno), 1))
            if della_settimana:
                prove.append(('media_settimanale', senza(tolti), tutte, max(della_settimana), len(giorni)))
            for criterio, modello, quantita, minimo, diviso in prove:
                esito = prova_limite(modello, quantita, minimo, fine, massimizza=True, thread=THREAD, scarto=SCARTO)
                if not esito['impossibile']:
                    esito = prova_limite(modello, quantita, minimo, fine, massimizza=True, thread=THREAD)
                if esito['impossibile'] and 'limite_intero' in esito:
                    trovati.append({'nutriente': nome, 'nutriente_en': nome_en, 'unita': unita, 'criterio': criterio,
                                    'massimo': esito['limite_intero'] / R.SCALA_NUTRIENTI / diviso,
                                    'minimo': minimo / R.SCALA_NUTRIENTI / diviso})
                    break
            else:
                return None   # uno solo non dimostrato: la spiegazione sarebbe incompleta
    return trovati or None


def _giorni_toccati(w, indice):
    if not hasattr(w, 'giorno_di'):
        w.giorno_di = {x.index: v.giorno for v in w.voci for x in (v.scelta, v.fattore, *v.oli.values())}
    return len({w.giorno_di[i] for i in w.m.proto.constraints[indice].linear.vars if i in w.giorno_di})


def _numeri(massimo, minimo):
    """Due numeri leggibili che restano diversi anche arrotondati."""
    for cifre in (0, 1, 2):
        a, b = f'{massimo:.{cifre}f}', f'{minimo:.{cifre}f}'
        if a != b:
            break
    return a, b


def _frasi_calorie(trovata):
    massime, minime = round(trovata['kcal_massime_colazione']), round(trovata['kcal_minime_colazione'])
    quando, when = (('in almeno un giorno della settimana', 'on at least one day of the week') if trovata['criterio'] == 'giorno'
                    else ('in media', 'on average'))
    frase = (f'Con la sola colazione e le tue esclusioni alimentari non si arriva alle calorie che ti servono: '
             f'{quando} la colazione può dare al massimo {massime} kcal, ne servono almeno {minime}.')
    frase_en = (f'With breakfast only and your food exclusions, we cannot reach the calories you need: '
                f'{when} breakfast can give at most {massime} kcal, and you need at least {minime}.')
    return frase, frase_en


def _frasi_nutrienti(mancano):
    frase = 'Con la sola colazione e le tue esclusioni alimentari non riusciamo a darti tutto quello che serve a colazione.'
    frase_en = 'With breakfast only and your food exclusions, we cannot give you everything you need at breakfast.'
    for n in mancano[:3]:   # i più importanti: l'elenco intero sta in «mancano»
        a, b = _numeri(n['massimo'], n['minimo'])
        # Il massimo «giorno» è quello del giorno più scarso: gli altri giorni possono dare di più.
        quando, when = (('in almeno un giorno della settimana', 'on at least one day of the week') if n['criterio'] == 'giorno'
                        else ('in media ogni giorno', 'on average each day'))
        frase += f" {n['nutriente'].capitalize()}: {quando} al massimo {a.replace('.', ',')} {n['unita']}, ne servono {b.replace('.', ',')}."
        frase_en += f" {n['nutriente_en'].capitalize()}: {when} at most {a} {n['unita']}, you need {b}."
    return frase, frase_en


def avviso(request, cat0, inizio, scadenza):
    """L'esito con l'avviso, oppure None se non è dimostrato che cosa manca."""
    from .due_fasi_calcio import FLAG_QUOTA_MINIMA, _senza_piano
    cat, profilo, componenti = servizio_ab.prepara_richiesta(request, cat0)
    profilo[FLAG_QUOTA_MINIMA] = True   # la parte di giornata più piccola: se non basta questa, non basta nessuna
    if F(str(profilo['kcal']))*da_profilo(profilo).quota_pasto('colazione')*F(103, 100) <= KCAL_MINIME['colazione']:
        # Sotto circa 1.294 kcal quella parte non arriva alle 200 kcal di una colazione: si spiega con la quota centrale.
        del profilo[FLAG_QUOTA_MINIMA]
    dati = cat, profilo, componenti, request['seme'], request['protein_g_min']
    trovata = prova(*dati, min(scadenza, monotonic() + TEMPO_CALORIE_S))
    if trovata is not None:
        codice, (frase, frase_en) = 'COLAZIONE_NON_BASTA', _frasi_calorie(trovata)
    else:
        mancano = prova_nutrienti(*dati, scadenza)
        if mancano is None:
            return None
        trovata = {'mancano': mancano}
        codice, (frase, frase_en) = 'COLAZIONE_POCHI_NUTRIENTI', _frasi_nutrienti(mancano)
    out = _senza_piano(request, inizio, 'INFEASIBLE')
    out.update(stato_ricerca='impossibilita_dimostrata', ricerca_esaurita=True, tempo_ms=(monotonic() - inizio) * 1000)
    out['motivo'].update(codice=codice, codice_app=codice, frase=frase, frase_en=frase_en,
                         spiegazione=[frase], **trovata)
    return out
