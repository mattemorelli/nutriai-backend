"""Adattatore sperimentale: due fasi + ripartenza, per il vincolo AR del
calcio che il punto iniziale aritmetico di risolvi_ab (punto_iniziale_ab.py)
ignora quando calcola il suo suggerimento (diagnosi del 9novembre2026,
vedi generatore-py/misure/diagnosi-claude-2026-11-09/ - in particolare
run_2f.py/run_2fr.py, da cui questo modulo riprende la strategia
provata, senza il parallelismo di diagnostica che lì serviva solo a
velocizzare le prove locali).

Fase1: un ModelloAB SENZA il vincolo `micronutriente_calcium` (budget
breve, ~5s) - serve SOLO a trovare un punto che soddisfa già tutto il
resto (struttura dei pasti, tetti, altri micronutrienti...), non un
piano da usare. Fase2: il modello COMPLETO, con TUTTE le regole
incluso il calcio - `servizio_ab.esegui`, MAI modificato - che parte
da quel punto come suggerimento (`hint_correzione_colazioni`, lo
STESSO meccanismo già usato in produzione per le colazioni doppie,
non una logica nuova: qui gli si passa un punto diverso, non si
cambia cosa fa). Se non conclude entro il budget di un tentativo, si
riprova con un seme derivato, fino a un budget totale fisso.

Protocollo stdin/stdout identico a `main.py` (che non viene toccato):
JSON in, JSON out - lo stesso contratto del servizio di produzione,
perché il banco/giudice (`criteri.js`/`criteri-ab.js`/`soglie.json`,
MAI toccati qui) valuta il piano con le stesse regole di sempre.
`R.WORKERS_RICERCA_PRINCIPALE` non viene toccato: resta il valore di
produzione (oggi10, tutti i core fisici - regole.py) - a differenza
degli script di diagnosi, che lo abbassavano a4 solo per velocizzare
le prove in parallelo sulla stessa macchina.
"""
import copy
import datetime
import json
import sys
import time
from zoneinfo import ZoneInfo
from . import ab, modello, servizio_ab
from .catalogo import carica

TOT_S = 20.0             # budget totale per tutti i tentativi (brief).
CAP_TENTATIVO_S = 9.8    # budget massimo di un singolo tentativo (fase1+fase2).
FASE1_S = 5.0            # budget della fase1 (circa, brief) - passato a risolvi_ab
                         # come deadline per il SOLVE; la costruzione di ModelloAB
                         # (prima del solve, non compresa in questo budget) è una
                         # spesa fissa misurata separatamente (vedi il resoconto
                         # consegnato in chat: su questa macchina costa da sola
                         # ~3s, PRIMA che risolvi_ab riceva questo budget).
MASSIMI_TENTATIVI = 4


def _deriva_seme(seme, k):
    """Seme per il tentativo k (k=0: il seme originale) - stessa
    formula della diagnosi (run_2fr.py), solo per diversificare i
    tentativi successivi senza mai uscire dall'intervallo uint32."""
    return seme if k == 0 else (seme * 2654435761 + k * 40503) % (2 ** 32)


def _giorno_inizio_settimana(p):
    """Stessa formula di servizio_ab.esegui (lunedì della settimana
    corrente, Europe/Rome) - fase1 e fase2 devono calcolare lo STESSO
    calendario, altrimenti l'hint (per indice di variabile, non per
    significato) rischia di non corrispondere più alla stessa voce."""
    if 'inizio_settimana' in p:
        return p['inizio_settimana']
    oggi = datetime.datetime.now(ZoneInfo('Europe/Rome')).date()
    return (oggi - datetime.timedelta(days=oggi.weekday())).isoformat()


_STATO_DROP = {'attivo': False}
_regola_originale = modello.Settimana.regola


def _regola_con_drop(self, gruppo, expr):
    if _STATO_DROP['attivo'] and gruppo.startswith('micronutriente_calcium'):
        return self.m.add(True)
    return _regola_originale(self, gruppo, expr)


modello.Settimana.regola = _regola_con_drop

_STATO_HINT = {'valore': None}
_init_originale = ab.ModelloAB.__init__


def _init_con_hint(self, *a, **k):
    _init_originale(self, *a, **k)
    if _STATO_HINT['valore'] is not None and not self.diagnostica:
        self.hint_correzione_colazioni = dict(_STATO_HINT['valore'])


ab.ModelloAB.__init__ = _init_con_hint
servizio_ab.ModelloAB = ab.ModelloAB


def _fase1(cat0, p, seme, target, budget_s):
    """ModelloAB SENZA il vincolo calcio, un solo step (AB_0) - solo
    per il punto di partenza di fase2, mai un piano da restituire."""
    cat = ab.prepara_catalogo(cat0)
    component_ids = ['componente:' + fid for fid, f in cat.foods.items() if f.get('componente_colazione')]
    pp = copy.deepcopy(p)
    pp['inizio_settimana'] = _giorno_inizio_settimana(pp)
    _STATO_DROP['attivo'] = True
    try:
        with ab.contesto(pp, 0, component_ids):
            w = ab.ModelloAB(cat, pp, seme, target, False, 0)
            days, status, solver = w.risolvi_ab(time.monotonic() + budget_s)
            if days is None:
                return None
            return {var.index: solver.value(var) for v in w.voci for var in [v.scelta, v.fattore, *v.oli.values()]}
    finally:
        _STATO_DROP['attivo'] = False


def genera_due_fasi(request, cat0, inizio=None):
    """Due fasi + ripartenza (brief): fino a MASSIMI_TENTATIVI semi
    derivati, ciascuno con fase1 (calcio escluso, budget breve) poi
    fase2 (`servizio_ab.esegui`, invariato, tutte le regole, dall'hint
    di fase1) - entro TOT_S in totale. Ritorna il primo piano trovato,
    o un esito "non concluso" (mai un'impossibilità: questa variante
    prova solo più in fretta, non dimostra nulla di nuovo)."""
    t0 = time.monotonic() if inizio is None else inizio
    p = copy.deepcopy(request['profilo'])
    target = request['protein_g_min']
    seme_originale = request['seme']
    tentativi = []
    for k in range(MASSIMI_TENTATIVI):
        rimanente = TOT_S - (time.monotonic() - t0)
        if rimanente < 4:
            break
        cap = min(CAP_TENTATIVO_S, rimanente)
        seme_k = _deriva_seme(seme_originale, k)
        ta = time.monotonic()
        _STATO_HINT['valore'] = _fase1(cat0, p, seme_k, target, min(FASE1_S, cap - 1))
        req_k = {**request, 'seme': seme_k}
        usato = time.monotonic() - ta
        cap2 = cap - usato
        if cap2 <= 1:
            _STATO_HINT['valore'] = None
            tentativi.append((seme_k, 'tempo', round(time.monotonic() - ta, 2)))
            continue
        # servizio_ab.esegui calcola la propria scadenza interna da `inizio`
        # (start+19,75s) - questo spostamento le lascia esattamente cap2
        # secondi, senza aggiungere un parametro di scadenza lì (non esiste,
        # e il brief non autorizza a toccare servizio_ab.py).
        out = servizio_ab.esegui(req_k, cat0, inizio=time.monotonic() - (19.75 - cap2))
        _STATO_HINT['valore'] = None
        tentativi.append((seme_k, out.get('esito'), round(time.monotonic() - ta, 2)))
        if out.get('esito') == 'piano':
            out['seme'] = seme_originale
            out.setdefault('diagnostica', {})['due_fasi_tentativi'] = tentativi
            return out
    out = servizio_ab.vuoto(request, 'UNKNOWN', [], 0, (time.monotonic() - t0) * 1000,
                             'Due fasi: nessun tentativo concluso nel budget totale.')
    out['diagnostica']['due_fasi_tentativi'] = tentativi
    return out


def main():
    from .main import blocca_rete, pulisci_ambiente
    blocca_rete()
    try:
        richiesta = json.load(sys.stdin)
        seme = richiesta['seme']
        if isinstance(seme, bool) or not isinstance(seme, int) or not 0 <= seme <= 0xffffffff:
            raise ValueError('Seme fuori intervallo uint32 del formato v1')
        pulisci_ambiente()
        inizio = time.monotonic()
        catalogo = carica(richiesta['fotografia'], richiesta['fotografia_sha256'])
        out = genera_due_fasi(richiesta, catalogo, inizio=inizio)
        out['tempo_ms'] = (time.monotonic() - inizio) * 1000
        json.dump(out, sys.stdout, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        sys.stdout.write("\n")
    except Exception as errore:
        print(f"{type(errore).__name__}: {errore}", file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
