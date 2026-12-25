"""Cena troppo breve: avviso al posto del piano, solo quando è dimostrato (decisione di Matteo, 25/12/2026).

Vale per chi ha poco tempo a cena e delle esclusioni assolute. Per una cena alla volta si tengono solo i vincoli che
la riguardano, quindi un rilassamento del modello intero: se nemmeno così si arriva alle kcal minime di quella cena,
nessuna settimana può esistere. Una ricerca finita per tempo non è una prova e resta un fallimento.
"""
import copy
from math import ceil
from time import monotonic

from ortools.sat.python import cp_model

from . import ab, regole as R, regole_pasti, servizio_ab
from .calendario import da_profilo
from .capacita_ab import prova_limite
from .modello import lin

MINUTI_PROPOSTI, ATTREZZO_PROPOSTO = 20, 'frullatore'
TEMPO_PROVA_S = 6.0
INFINITO = 2**62


def da_controllare(request):
    from .due_fasi_calcio import _scelte_assolute
    profilo = request.get('profilo', {})
    # Con un piatto bloccato o tempi diversi giorno per giorno la causa può essere un'altra: niente avviso.
    if request.get('bloccati') or profilo.get('bloccati') or profilo.get('tempi_pasti'):
        return False
    minuti = profilo.get('cena_min')
    return (isinstance(minuti, (int, float)) and minuti < MINUTI_PROPOSTI and _scelte_assolute(profilo)
            and da_profilo(profilo).scelta == 'tutti')


def _solo_cena(w, giorno):
    """Il modello con i soli vincoli lineari che non toccano altri pasti."""
    di_voce = {x.index: (v.giorno, v.pasto) for v in w.voci for x in (v.scelta, v.fattore, *v.oli.values())}
    di_voce.update({x.index: (v.giorno, v.pasto) for v in w.voci for x, _ in v.nutrienti['kcal']})
    m = w.m.clone()
    m.clear_hints()
    minimi = set(w.minimi_energia)
    for i, c in enumerate(m.proto.constraints):
        if c.has_linear() and (i in minimi or any(di_voce.get(x, (giorno, 'cena')) != (giorno, 'cena') for x in c.linear.vars)):
            c.linear.domain.clear()
            c.linear.domain.extend([-INFINITO, INFINITO])
    return m


def prova(cat, profilo, componenti, seme, proteine, scadenza):
    """Quante kcal può dare al massimo la cena, se è dimostrato che non arriva al minimo; altrimenti None."""
    passo = ab.ultimo_passo(profilo)   # il gradino con più concessioni: vale anche per gli altri
    # Lo stesso minimo del modello: da 3.300 kcal gli spuntini sono almeno due, qualunque numero chieda la persona.
    minimo = regole_pasti.limiti_larghi('cena', da_profilo(profilo), profilo)[0]
    with ab.contesto(profilo, passo, componenti):
        w = ab.ModelloAB(cat, profilo, seme, proteine, step=passo, preferenze=False)
        soglia = ceil(minimo * R.SCALA_NUTRIENTI)

        # Basta una cena impossibile per escludere la settimana. Si guarda il primo giorno in cui si cucina: lì il tempo
        # è lo stesso degli altri giorni, e chi ci arriva non aspetta altre sei prove.
        giorno = next((g for g in sorted(w.cucina) if w.pasti.get((g, 'cena'))), None)
        if giorno is None:
            return None
        energia = lin([t for v in w.pasti[giorno, 'cena'] for t in v.nutrienti['kcal']])
        m = _solo_cena(w, giorno)
        # Quasi sempre una cena che ci arriva si trova subito: il massimo esatto serve solo se non c'è.
        facile = m.clone()
        facile.add(energia >= soglia)
        solver = cp_model.CpSolver()
        solver.parameters.num_workers = 1
        solver.parameters.max_time_in_seconds = max(.01, scadenza - monotonic())
        if solver.solve(facile) != cp_model.INFEASIBLE:
            return None
        esito = prova_limite(m, energia, soglia, scadenza, massimizza=True)
    if not esito['impossibile'] or 'limite_intero' not in esito:
        return None
    return {'giorno': giorno, 'kcal_massime_cena': esito['limite_intero'] / R.SCALA_NUTRIENTI, 'kcal_minime_cena': float(minimo)}


def _con_proposta(request):
    """La stessa persona con 20 minuti a cena e un frullatore."""
    out = copy.deepcopy(request)
    p = out['profilo']
    aggiunti = [ATTREZZO_PROPOSTO] if ATTREZZO_PROPOSTO not in p.get('attrezzi', ()) else []
    p['cena_min'], p['attrezzi'] = MINUTI_PROPOSTI, [*p.get('attrezzi', ()), *aggiunti]
    out.pop('prepara_sostituzioni', None)
    return out, {'cena_min': MINUTI_PROPOSTI, 'attrezzi_aggiunti': aggiunti}


def avviso(request, cat0, inizio, genera):
    """L'esito con l'avviso, oppure None se niente è dimostrato. `genera` cerca il piano della proposta."""
    from .due_fasi_calcio import _senza_piano
    cat, profilo, componenti = servizio_ab.prepara_richiesta(request, cat0)
    trovata = prova(cat, profilo, componenti, request['seme'], request['protein_g_min'], monotonic() + TEMPO_PROVA_S)
    if trovata is None:
        return None
    minuti = request['profilo']['cena_min']
    massime, minime = round(trovata['kcal_massime_cena']), round(trovata['kcal_minime_cena'])
    frase = (f'Con {minuti} minuti a cena e le tue esclusioni alimentari non si arriva alle calorie che ti servono: '
             f'la cena può dare al massimo {massime} kcal, ne servono almeno {minime}.')
    frase_en = (f'With {minuti} minutes for dinner and your food exclusions, dinner cannot reach the calories you need: '
                f'it can give at most {massime} kcal, and you need at least {minime}.')
    diversa, proposta = _con_proposta(request)
    verificata = genera(diversa)['esito'] == 'piano'
    if verificata:
        frullatore, blender = (' e un frullatore', ' and a blender') if proposta['attrezzi_aggiunti'] else ('', '')
        frase += f' Con {MINUTI_PROPOSTI} minuti a cena{frullatore} il piano si può fare.'
        frase_en += f' With {MINUTI_PROPOSTI} minutes for dinner{blender} we can make your plan.'
    out = _senza_piano(request, inizio, 'INFEASIBLE')
    out.update(stato_ricerca='impossibilita_dimostrata', ricerca_esaurita=True, tempo_ms=(monotonic() - inizio) * 1000)
    out['motivo'].update(codice='CENA_TROPPO_BREVE', codice_app='CENA_TROPPO_BREVE', frase=frase, frase_en=frase_en,
                         spiegazione=[frase], cena_min=minuti, **trovata, **({'proposta': proposta} if verificata else {}))
    return out
