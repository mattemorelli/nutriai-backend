"""Legge tutti i candidati della serie precedente senza chiamare CP-SAT."""
import csv
import json
from pathlib import Path
from time import monotonic

from elastico import ab, blocca_rete, costruisci
from modello_elastico import Elastico


def leggi(file):
    return json.loads(Path(file).read_text())


def bounds_log(file):
    import re
    valori = []
    for riga in Path(file).read_text().splitlines():
        m = re.search(r'next:\[([^,\]]+),', riga)
        if m:
            from decimal import Decimal
            valore = Decimal(m[1])
            if valore.is_finite():
                valori.append(valore)
    if not valori:
        raise ValueError(f'Log senza best bound leggibile: {file}')
    return max(valori)


def analizza(richieste, precedente, porzioni, destinazione):
    blocca_rete()
    destinazione.mkdir(parents=True, exist_ok=True)
    corse = [json.loads(s) for s in (precedente/'risultati.jsonl').read_text().splitlines()]
    per_id = {r['caso']:r for r in corse}
    if len(per_id) != 9 or len(corse) != 9:
        raise ValueError('La serie precedente deve contenere nove casi distinti')
    indice = {}
    dettagli = []
    for c in richieste:
        req, passo = c['richiesta'], c['gradino']
        nome = req['profilo']['id']
        run = per_id[nome]
        directory = Path(run['log_progressi']).parent
        files = sorted(directory.glob('candidato-*.json'))
        if len(files) != run['candidati']:
            raise ValueError(f'Conteggio candidati diverso dal CSV per {nome}')
        if not files:
            continue
        w, traccia, ids = costruisci(req, passo)
        with ab.contesto(w.profilo, passo, ids):
            e = Elastico(w, traccia, porzioni)
            candidati = []
            for f in files:
                punti = leggi(f)['punti']
                if len(punti) != len(e.m.proto.variables):
                    raise ValueError(f'Vettore di dimensione errata per {nome}')
                gruppi, score, obj = e.risultato(punti)
                candidati.append((len(gruppi),score,obj,f,gruppi))
            fam, score, obj, f, gruppi = min(candidati, key=lambda v:(v[0],v[1]))
            r = {**leggi(f), 'famiglie': fam, 'score': score, 'obiettivo_ricostruito':obj,
                 'violazioni':gruppi,'origine':str(f), 'caso':nome,'scelta':'minimo famiglie, poi scarto normalizzato'}
            file_seed = destinazione/(nome+'.iniziale.json')
            file_seed.write_text(json.dumps(r, ensure_ascii=False))
            indice[nome] = str(file_seed)
            for famiglia, violazioni in gruppi.items():
                for v in violazioni:
                    dettagli.append({'caso':nome,'candidato':f.name,'famiglie':fam,'famiglia':famiglia,**v})
            print(json.dumps({'analisi':nome,'candidati':len(files),'famiglie_minime':fam,'scelto':f.name}),flush=True)
    with (destinazione/'parte-a-vincoli.csv').open('w', newline='') as f:
        wcsv=csv.DictWriter(f, dettagli[0].keys(), lineterminator='\n')
        wcsv.writeheader();wcsv.writerows(dettagli)
    bound = str(bounds_log(per_id['BR-A09']['log_progressi']))
    (destinazione/'parte-a.json').write_text(json.dumps({'iniziali':indice,'BR-A09_best_bound':bound}, ensure_ascii=False))
    return indice
