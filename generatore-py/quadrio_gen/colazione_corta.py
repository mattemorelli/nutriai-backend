"""Sola colazione che non arriva alle calorie: avviso al posto del piano, solo se dimostrato (Matteo, 25/12/2026, 22:06).

Vale per chi sceglie solo la colazione e ha delle esclusioni assolute. Si parte da un'impossibilità già dimostrata dalla
ricerca vera e si tolgono i minimi di calorie. Con tutte le altre regole si cerca la settimana in cui il giorno più scarso è il più
ricco possibile, poi quella con la media più alta: se una delle due resta sotto il suo minimo, la causa sono le calorie.
Una prova non chiusa per tempo non basta: resta la risposta di prima.
"""
from math import ceil
from time import monotonic

from . import ab, regole as R, servizio_ab
from .calendario import da_profilo
from .capacita_ab import prova_limite
from .modello import lin

INFINITO = 2**62

TEMPO_PROVA_S = 12.0


def da_controllare(request):
    from .due_fasi_calcio import _scelte_assolute
    profilo = request.get('profilo', {})
    # Con un piatto bloccato, un tetto di spesa o tempi diversi la causa può essere un'altra: niente avviso.
    if any(request.get(k) or profilo.get(k) for k in ('bloccati', 'tempi_pasti', 'budget_fascia', 'budget_settimanale_eur')):
        return False
    return 'calendario' in profilo and da_profilo(profilo).scelta == 'solo_colazione' and _scelte_assolute(profilo)


def _senza_minimi(w):
    m = w.m.clone()
    for i in w.minimi_energia:
        dominio = m.proto.constraints[i].linear.domain
        dominio.clear()
        dominio.extend([-INFINITO, INFINITO])
    return m


def prova(cat, profilo, componenti, seme, proteine, scadenza):
    """Quante kcal può dare al massimo la colazione, se è dimostrato che non bastano; altrimenti None."""
    passo = ab.ultimo_passo(profilo)   # il gradino con più concessioni: vale anche per gli altri
    with ab.contesto(profilo, passo, componenti):
        w = ab.ModelloAB(cat, profilo, seme, proteine, step=passo, preferenze=False)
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
            esito = prova_limite(modello, quantita, minimo, scadenza, massimizza=True)
            if esito['impossibile'] and 'limite_intero' in esito:
                return {'criterio': criterio,
                        'kcal_massime_colazione': esito['limite_intero'] / R.SCALA_NUTRIENTI / diviso,
                        'kcal_minime_colazione': minimo / R.SCALA_NUTRIENTI / diviso}
    return None


def avviso(request, cat0, inizio, scadenza):
    """L'esito con l'avviso, oppure None se non è dimostrato che mancano le calorie."""
    from .due_fasi_calcio import FLAG_QUOTA_MINIMA, _senza_piano
    cat, profilo, componenti = servizio_ab.prepara_richiesta(request, cat0)
    profilo[FLAG_QUOTA_MINIMA] = True   # la parte di giornata più piccola: se non basta questa, non basta nessuna
    trovata = prova(cat, profilo, componenti, request['seme'], request['protein_g_min'], scadenza)
    if trovata is None:
        return None
    massime, minime = round(trovata['kcal_massime_colazione']), round(trovata['kcal_minime_colazione'])
    quando, when = (('in almeno un giorno della settimana', 'on at least one day of the week') if trovata['criterio'] == 'giorno'
                    else ('in media', 'on average'))
    frase = (f'Con la sola colazione e le tue esclusioni alimentari non si arriva alle calorie che ti servono: '
             f'{quando} la colazione può dare al massimo {massime} kcal, ne servono almeno {minime}.')
    frase_en = (f'With breakfast only and your food exclusions, we cannot reach the calories you need: '
                f'{when} breakfast can give at most {massime} kcal, and you need at least {minime}.')
    out = _senza_piano(request, inizio, 'INFEASIBLE')
    out.update(stato_ricerca='impossibilita_dimostrata', ricerca_esaurita=True, tempo_ms=(monotonic() - inizio) * 1000)
    out['motivo'].update(codice='COLAZIONE_NON_BASTA', codice_app='COLAZIONE_NON_BASTA', frase=frase, frase_en=frase_en,
                         spiegazione=[frase], **trovata)
    return out
