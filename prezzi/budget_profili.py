"""Fase 5: crea i file profili con il budget settimanale (basso, medio, alto).

Il budget di ogni profilo viene dalla distribuzione della fase 4: per la sua fascia
di kcal si prende il 10°, 50° e 90° percentile del costo per 1000 kcal al giorno
(media italiana) delle settimane di base, moltiplicato per le kcal del profilo x 7.
Arrotondato a 0,50 euro. coefficiente_prezzi = 1 (media italiana).
Uso: python3 prezzi/budget_profili.py   (legge prezzi/analisi-fase4.json)
"""
import json
import statistics
from collections import defaultdict
from pathlib import Path

P = Path(__file__).resolve().parent
LIVELLI = {'basso': 10, 'medio': 50, 'alto': 90}


def fascia(kcal):
    for lo, hi in ((0, 1800), (1800, 2300), (2300, 2800), (2800, 99999)):
        if lo <= kcal < hi:
            return lo


def main():
    sett = [s for s in json.load(open(P / 'analisi-fase4.json'))['settimane'] if 'costo_eur' in s]
    per_fascia = defaultdict(list)
    for s in sett:
        per_fascia[fascia(s['kcal'])].append(s['costo_eur'] / 7 / s['kcal'] * 1000)
    perc = {f: dict(zip(range(1, 100), statistics.quantiles(v, n=100, method='inclusive'))) for f, v in per_fascia.items()}
    tabella = {}
    for mese in ('2026-01-12', '2026-04-13', '2026-07-13', '2026-10-12'):
        profili = json.load(open(P / f'profili-{mese}.json'))
        for nome, q in LIVELLI.items():
            out = []
            for p in profili:
                kcal = p['kcal']
                b = round(perc[fascia(kcal)][q] * kcal * 7 / 1000 * 2) / 2
                out.append({**p, 'budget_settimanale_eur': b, 'coefficiente_prezzi': 1})
                tabella.setdefault(p['id'], {})[nome] = b
            json.dump(out, open(P / f'profili-{mese}-budget-{nome}.json', 'w'), ensure_ascii=False, indent=1)
    json.dump({'metodo': __doc__.strip(), 'percentili_eur_per_1000_kcal_giorno':
               {str(f): {n: round(perc[f][q], 3) for n, q in LIVELLI.items()} for f in sorted(perc)},
               'budget': tabella}, open(P / 'budget-profili.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({str(f): {n: round(perc[f][q], 3) for n, q in LIVELLI.items()} for f in sorted(perc)}))


if __name__ == '__main__':
    main()
