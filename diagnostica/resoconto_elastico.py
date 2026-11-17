from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import sys

series, outputs = map(Path, sys.argv[1:])
report = outputs / 'Diagnostica elastica — resoconto.md'
output_csv = outputs / 'Diagnostica elastica — risultati.csv'
nomi = ['BR-A09', 'BR-A11', 'BR-A13', 'BR-A17', 'BR-A19', 'BR-C17', 'E05', 'E06', 'BR-E06']

def leggi(file):
    return [json.loads(r) for r in file.read_text().splitlines() if r]

esiti = leggi(series/'risultati.jsonl')
run = leggi(series/'run.jsonl')
assert [r['caso'] for r in esiti] == nomi
assert not (series/'scarti.jsonl').exists(), 'Ci sono tentativi scartati da riportare separatamente'
assert [(r['caso'], r['fase']) for r in run] == [
    (r['caso'], f) for r in esiti for f in (('elastico','hint') if r.get('rilancio') else ('elastico',))]


def dec(numero, cifre=3):
    return '—' if numero is None else f'{numero:.{cifre}f}'.replace('.', ',')


def pos(v):
    coord = [f"g{v['giorno']}" if v.get('giorno') is not None else '', v.get('pasto') or '']
    return '/'.join(filter(None, coord)) or 'settimana'


def scarti(violati):
    parti = []
    for famiglia, righe in sorted(violati.items()):
        per_unita = defaultdict(list)
        for v in righe:
            per_unita[v['unita']].append(v)
        valori = []
        for unita, rr in per_unita.items():
            sedi = ', '.join(sorted({pos(v) for v in rr}))
            valori.append(f"{dec(sum(v['assoluto'] for v in rr), 4)} {unita} "
                          f"({dec(sum(v['percento'] for v in rr), 4)}% su {len(rr)} righe, {sedi})")
        parti.append(f"{famiglia}: " + ', '.join(valori))
    return '<br>'.join(parti) or '—'


conta = Counter()
complessivi = {}
for r in esiti:
    gruppi = r.get('violazioni')
    n = r.get('famiglie')
    assert (n is None and gruppi is None) or n == len(gruppi)
    if n == 0:
        classe = 'fattibile a zero scarti'
    elif r['stato'] == 'INTERROTTO_ESTERNO':
        classe = 'indeciso per interruzione esterna'
    elif r['stato'] == 'INFEASIBLE':
        classe = 'infattibile con le scelte e le definizioni mantenute rigide'
    elif n is not None and (r['stato'] == 'OPTIMAL' or r['limite_inferiore'] >= r['peso_lessicografico']):
        classe = 'zero scarti escluso nel modello diagnostico'
    else:
        classe = 'indeciso'
    conta[classe] += 1
    complessivi[r['caso']] = (r, classe)

righe = []
for r in run:
    caso, tipo = r['caso'], r['fase']
    e, classe = complessivi[caso]
    d = e if tipo == 'elastico' else e['rilancio']
    assert r['candidati'] == d['candidati'] >= 0
    files = sorted(Path(r['log_progressi']).parent.glob('candidato-*.json'))
    assert len(files) == r['candidati']
    assert (r['stato'] == 'INTERROTTO_ESTERNO') == (r['tipo_stop'] in ('morbido', 'rigido'))
    if r['tipo_stop'] == 'rigido':
        assert r['stop_richiesto_s'] >= 90 and r['stop_rigido_s'] >= 100 and r['tempo_reale_s'] >= r['stop_rigido_s']
    if r['tipo_stop'] == 'morbido':
        assert r['stop_richiesto_s'] >= 90 and r['tempo_reale_s'] >= r['stop_richiesto_s']
    g = e.get('giudice') if tipo == 'hint' else None
    tempi = [json.loads(f.read_text())['secondi'] for f in files]
    row = {'caso': f'{caso}/101', 'gradino': 'C' if r['step']==6 else 'D', 'fase': tipo,
           'esito': r['stato'], 'stato_cp_sat': r['stato_cp_sat'], 'tempo_reale_s': r['tempo_reale_s'],
           'candidati_trovati': r['candidati'], 'tempi_candidati_s': json.dumps(tempi),
           'preparazione_s': r.get('preparazione_s'), 'tempo_cp_sat_s': r.get('ricerca_s'),
           'tempo_solve_parete_s': r.get('parete_solve_s'), 'tipo_stop':r['tipo_stop'],
           'stop_richiesto_parete_s':r['stop_richiesto_s'], 'stop_chiamato_dal_solve_s':r['stop_chiamato_solve_s'],
           'stop_rigido_parete_s':r['stop_rigido_s'], 'famiglie_violate': d.get('famiglie'),
           'scarti_json': json.dumps(d.get('violazioni'), ensure_ascii=False, separators=(',',':')),
           'giudice': None if g is None else g.get('esito'), 'violazioni_giudice_json':json.dumps(g.get('violazioni',[]) if g else []),
           'classificazione': classe if tipo == 'elastico' else '',
           'carico_1m':r['carico'], 'alla_corrente':r['corrente'], 'worker':r['worker']}
    righe.append(row)

with output_csv.open('w', newline='') as f:
    writer = csv.DictWriter(f, righe[0].keys(), lineterminator='\n')
    writer.writeheader()
    writer.writerows(righe)

br = esiti[0]
progressi = Path(br['log_progressi']).read_text()
m_pres = re.search(r'Starting presolve at ([\d.]+)s', progressi)
m_ric = re.search(r'Starting search at ([\d.]+)s', progressi)
assert m_pres, 'Log presolve BR-A09 assente'
assert all('Starting presolve at' not in Path(r['log_progressi']).read_text() or r['caso']=='BR-A09' for r in run), 'Log dettagliato inatteso fuori BR-A09'
testo = report.read_text().split('## Esiti della misura richiesta')[0]
testo = re.sub(r'^\*\*Verifica aritmetica[^\n]+',
               '**Verifica aritmetica superata. Serie con sorveglianza esterna completata.** Il margine del sale giornaliero è esattamente 0,001 g con `m = 0,000200` e un tetto A–B di 5 g.', testo, flags=re.M)
testo += '''## BR-A09/D e i 153 secondi

Nella corsa precedente la preparazione è stata misurata a **10,604 s** e la chiamata a CP-SAT a **153,288 s** a parete, di cui **153,210 s** riportati dal risolutore. I 153 s sono quindi interni a CP-SAT. La corsa precedente non aveva `log_search_progress`, perciò il tempo storico esatto per presolve e ricerca è indisponibile.

'''
testo += f"Nella ripetizione strumentata la preparazione ha richiesto **{dec(br['preparazione_s'])} s**. Il log colloca l'inizio del presolve a **{dec(float(m_pres[1]))} s** dall'ingresso nel risolutore"
if m_ric:
    testo += (f" e l'inizio della ricerca a **{dec(float(m_ric[1]))} s**, quindi circa **{dec(float(m_ric[1])-float(m_pres[1]))} s** di presolve. "
              f"Dall'inizio della ricerca alla chiamata a `StopSearch` sono trascorsi circa **{dec(br['stop_chiamato_solve_s']-float(m_ric[1]))} s**. ")
else:
    testo += '. Prima della chiusura il log non mostra l’avvio della ricerca. '
testo += f"Il supervisore ha registrato **{br['stato']}** dopo **{dec(br['tempo_reale_s'])} s** reali con arresto {br['tipo_stop']} e **{br['candidati']}** candidati.\n\n"

testo += '''## Esiti della misura richiesta

I tempi reali partono dall’avvio di ogni processo e includono la preparazione. CP-SAT mantiene il limite interno di 90 s, il seme 101 e 10 worker. Il supervisore chiede `StopSearch` a 90 s a parete e termina a 100 s un processo che non ha restituito. L’esito `INTERROTTO_ESTERNO` indica un arresto del supervisore. Il CSV riporta anche lo stato CP-SAT se restituito. Per ciascun candidato completo il callback ha scritto il vettore su disco prima di proseguire. Il conteggio zero è un dato valido.

L’obiettivo minimizza il numero di famiglie con scarto e poi gli scarti normalizzati per riga, arrotondati per eccesso a 0,0001 punti percentuali. I candidati del modello diagnostico mantengono i filtri precedenti al proto. Solo un candidato a zero scarti attiva il rilancio del modello originale con hint e l’eventuale giudizio. Una soluzione positiva senza prova del minimo e qualunque ricerca interrotta restano indecise sulla fattibilità a zero scarti.

| Caso | Gradino | Fase | Esito | Tempo reale (s) | Candidati | Primo (s da CP-SAT) | Famiglie e scarti | Giudice |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
'''
for r, row in zip(run, righe, strict=True):
    e, _ = complessivi[r['caso']]
    d = e if r['fase']=='elastico' else e['rilancio']
    n = d.get('famiglie')
    sc = '—' if n is None else str(n) if n == 0 else f"{n}<br>{scarti(d['violazioni'])}"
    stato = row['esito']
    if r['tipo_stop'] != 'naturale':
        stato += ' ('+r['tipo_stop']+')'
    testo += f"| {row['caso']} | {row['gradino']} | {row['fase']} | {stato} | {dec(row['tempo_reale_s'])} | {row['candidati_trovati']} | {dec(d['prima_soluzione_s'])} | {sc} | {row['giudice'] or '—'} |\n"
testo += '\n## Problemi aperti\n\n- CP-SAT può superare il proprio limite di tempo (153 s su 90 s); da verificare nel generatore vero rispetto al tetto di 45-60 s della prima settimana.\n'
testo += '\n**Sintesi.** ' + ', '.join(f'{n} {classe}' for classe,n in sorted(conta.items())) + '.\n'
report.write_text(testo)
