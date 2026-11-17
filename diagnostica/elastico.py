"""Verifica il perimetro e la normalizzabilità del modello elastico A–B.

Dalla radice del repository, legge su stdin una lista di record con i campi
`gradino` (id numerico del passo A–B) e `richiesta` (formato dell'app).
Non avvia il risolutore durante questa verifica preliminare.
"""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

RADICE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RADICE / 'generatore-py'), str(RADICE / 'diagnosi')]

from quadrio_gen import ab, servizio_ab
from quadrio_gen.catalogo import carica
from quadrio_gen.main import blocca_rete
from quadrio_gen.rilassamento_conflitti import leggi
from rimozione_vincoli import costruisci, DEFINIZIONI

RIGIDI_UTENTE = {'scelte_utente', 'attrezzi', 'trasportabili'}


def inventario(richiesta, passo, verifica_proto):
    w, traccia, componenti = costruisci(richiesta, passo)
    proto = w.m.proto
    if verifica_proto:
        cat = carica(richiesta['fotografia'], richiesta['fotografia_sha256'])
        cat, profilo, componenti_originali = servizio_ab.prepara_richiesta(richiesta, cat)
        with ab.contesto(profilo, passo, componenti_originali):
            originale = ab.ModelloAB(cat, profilo, richiesta['seme'], richiesta['protein_g_min'], False, passo)
        if str(proto) != str(originale.m.proto) or componenti != componenti_originali:
            raise ValueError('Il proto tracciato diverge dal modello originale')
    fonti = defaultdict(Counter)
    regole = defaultdict(set)
    a_zero = defaultdict(list)
    for indice, orig in traccia.items():
        for famiglia in orig.famiglie:
            fonti[famiglia][f'{orig.file}:{orig.linea}'] += 1
            regole[famiglia].update(orig.regole)
        if len(orig.famiglie) != 1 or orig.famiglie[0] in RIGIDI_UTENTE | {DEFINIZIONI}:
            continue
        vincolo = proto.constraints[indice]
        if not vincolo.has_linear() or leggi(vincolo.linear.domain) != (0, 0):
            continue
        indici = leggi(vincolo.linear.vars)
        if len(indici) != 1 or leggi(vincolo.linear.coeffs) != (1,):
            continue
        var = proto.variables[indici[0]]
        if leggi(var.domain) != (0, 1):
            continue
        # Per una famiglia elastica la scelta 1 richiede un eccesso unitario.
        # La richiesta di dividerlo per il limite originale 0 è indefinita.
        a_zero[orig.famiglie[0]].append({
            'indice_proto': indice, 'limite': 0, 'eccesso_se_scelta': 1,
            'var': var.name, 'giorno': orig.giorno, 'pasto': orig.pasto,
            'fonte': f'{orig.file}:{orig.linea}',
        })
    return {
        'profilo': richiesta['profilo']['id'], 'passo': passo,
        'variabili': len(proto.variables), 'vincoli': len(proto.constraints),
        'proto_verificato': verifica_proto,
        'fonti': {k: dict(sorted(v.items())) for k, v in sorted(fonti.items())},
        'regole': {k: sorted(v) for k, v in sorted(regole.items())},
        'limiti_zero': {k: {'n': len(v), 'esempio': v[0]} for k, v in sorted(a_zero.items())},
    }


def main():
    blocca_rete()
    verificati = set()
    for caso in json.load(sys.stdin):
        passo = caso['gradino']
        if passo not in (ab.PASSO_C, ab.ULTIMO_PASSO):
            raise ValueError('Atteso un gradino C o D')
        esito = inventario(caso['richiesta'], passo, passo not in verificati)
        verificati.add(passo)
        print(json.dumps(esito, ensure_ascii=False, allow_nan=False), flush=True)


if __name__ == '__main__':
    main()
