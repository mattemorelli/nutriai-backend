"""Convalida le misure e genera il resoconto Markdown e il CSV."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
from statistics import median

GRADINI = {0: 'A', 2: 'B', 6: 'C', 7: 'D'}
STATI = {'OPTIMAL', 'FEASIBLE', 'INFEASIBLE', 'UNKNOWN'}


def leggi(file):
    return [json.loads(riga) for riga in file.read_text().splitlines()] if file.exists() else []


def tempo(valore):
    return '—' if valore is None else f'{valore:.2f}'.replace('.', ',') + ' s'


def riga(*celle):
    return '| ' + ' | '.join(str(c) for c in celle) + ' |'


def tabella(*colonne):
    return [riga(*colonne), riga(*(['---'] * len(colonne)))]


def chiave(r):
    return r['caso'], r['step']


def condizioni_valide(r):
    return (r['prima']['carico'] < 4 and
            all(r[quando]['corrente'] and r[quando]['coperchio'] for quando in ('prima', 'dopo')))


def nucleo(r):
    c = r['conflitto']
    if c is None:
        return '—'
    if c['status'] != 'INFEASIBLE':
        return 'Nucleo non confermato (' + c['status'] + ')'
    testo = ', '.join(c['nucleo']) if c['nucleo'] else 'Struttura di base'
    return testo if c['minimo'] else testo + ' (minimo non confermato)'


def convalida(tasks, misure, cambi_attesi, cambi, parziale):
    attesi = [chiave(r) for r in tasks]
    effettivi = [chiave(r) for r in misure]
    if len(attesi) != 124 or len(set(attesi)) != 124:
        raise ValueError('Attesi 124 gradini distinti')
    if effettivi != attesi[:len(effettivi)] or (not parziale and effettivi != attesi):
        raise ValueError('Misure fuori perimetro o incomplete')
    if len(cambi_attesi) != 12 or [r['caso'] for r in cambi] != [r['caso'] for r in cambi_attesi[:len(cambi)]]:
        raise ValueError('Repliche dei cambi di gradino fuori perimetro')
    if not parziale and len(cambi) != 12:
        raise ValueError('Repliche dei cambi di gradino incomplete')
    for r in misure:
        c = r['conflitto']
        if not condizioni_valide(r) or r['status'] not in STATI or r['status_gradino'] not in STATI:
            raise ValueError('Misura o stato non valido: ' + str(chiave(r)))
        if (r['status_gradino'] == 'INFEASIBLE') != (c is not None):
            raise ValueError('Prova di conflitto mancante o inattesa: ' + str(chiave(r)))
        if c is not None and not condizioni_valide(c):
            raise ValueError('Condizioni del nucleo non valide: ' + str(chiave(r)))
        if c and c['status'] in ('OPTIMAL', 'FEASIBLE'):
            raise ValueError('Modello diagnostico fattibile malgrado INFEASIBLE del gradino: ' + str(chiave(r)))
        if (r.get('valutazione') is None) != (r['primo_piano_s'] is None):
            raise ValueError('Piano o giudizio mancante: ' + str(chiave(r)))
        if not (0 <= r['secondi'] <= min(600.5, r['parete_s'])):
            raise ValueError('Tempo fuori limite: ' + str(chiave(r)))
        somma = sum(r[k] for k in ('costruzione_s', 'fase1_s', 'hint_s', 'ricerca_s'))
        if somma > r['secondi'] + .1 or not math.isfinite(somma):
            raise ValueError('Tempi disgiunti incoerenti: ' + str(chiave(r)))
        if r['primo_piano_s'] is not None and not 0 <= r['piano_fattibile_s'] <= r['primo_piano_s']:
            raise ValueError('Orario del piano incoerente: ' + str(chiave(r)))
    if not all(condizioni_valide(r) for r in cambi):
        raise ValueError('Condizioni di replica non valide')


def verdetto(misure, attese):
    validi = [r for r in misure if (r.get('valutazione') or {}).get('esito_regole') == 'PASSA']
    if validi:
        primo = min(validi, key=lambda r: r['primo_piano_s'])
        return 'ricerca', f"{GRADINI[primo['step']]} con seme {primo['seme']} in {tempo(primo['primo_piano_s'])}"
    if len(misure) != attese:
        return 'in corso', '—'
    if all(r['status_gradino'] == 'INFEASIBLE' for r in misure):
        nuclei = dict.fromkeys(f"{GRADINI[r['step']]}: {nucleo(r)}" for r in misure)
        return 'impossibile', '<br>'.join(nuclei)
    if all(r['primo_piano_s'] is None for r in misure):
        return 'indeciso', 'Nessun piano entro 600 s nei gradini rimasti UNKNOWN'
    return 'indeciso', 'Piani bocciati dal giudice per criteri diversi dal tempo'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('misure', type=Path)
    parser.add_argument('outputs', type=Path)
    parser.add_argument('--parziale', action='store_true')
    args = parser.parse_args()
    base = json.loads((args.misure / 'perimetro.json').read_text())
    misure = leggi(args.misure / 'misure.jsonl')
    repliche = leggi(args.misure / 'cambi.jsonl')
    scarti = leggi(args.misure / 'scarti.jsonl')
    convalida(base['tasks'], misure, base['cambi'], repliche, args.parziale)

    attese = Counter(r['id'] for r in base['tasks'])
    righe = []
    categorie = Counter()
    for profilo, n in attese.items():
        prove = [r for r in misure if r['id'] == profilo]
        classe, dettaglio = verdetto(prove, n)
        categorie[classe] += 1
        stati = ', '.join(f"{r['seme']}/{GRADINI[r['step']]} {r['status_gradino']}" for r in prove)
        righe.append(riga(profilo, classe, stati or '—', dettaglio))

    report = [
        '# Diagnosi 33 profili senza piano', '',
        'Generatore 0c230b8 e giudice del banco fdef0c4, catalogo 2H. Varianti X e Y spente.',
        'Ogni gradino gira da solo con i worker assegnati nel banco e scadenza di 600 s. Il ciclo a tentativi brevi, i singoli budget, il suggerimento e il ricontrollo del piano restano quelli del generatore.',
        'Mac con caffeinate -dimsu, coperchio aperto, ExternalConnected verificato con ioreg prima e dopo ogni operazione e carico a un minuto sotto 4 all’avvio. Misure, estrazioni dei nuclei e repliche in serie.',
        f'{len(misure)}/124 misure valide su 35 coppie profilo/seme e {len(repliche)}/12 repliche. '
        + (f'{len(scarti)} esecuzioni scartate per condizioni del Mac.' if len(scarti) != 1
         else 'Un’esecuzione scartata per condizioni del Mac.'), '',
        'Il primo fattibile è l’istante della prima soluzione integrale registrata dal callback CP-SAT o dal ritorno del risolutore quando il callback non era attivo. Il primo piano è il risultato accettato dal generatore. Fase 1 e completamento del suggerimento restano distinti dalla ricerca CP-SAT integrale. Il CSV distingue lo stato del punto recuperato da quello dell’ultimo solve integrale.',
        'Il giudice riceve il piano originale e una copia diagnostica con il solo tempo impostato a zero. Il verdetto originale conserva il limite di 60 s. La classe «ricerca» richiede che almeno un piano superi tutti gli altri criteri.',
        'Il nucleo parte da sufficient_assumptions_for_infeasibility sul modello diagnostico A-B, con un letterale per famiglia. Il nucleo è minimo per inclusione se rimuovere ciascuna famiglia rimasta rende il modello fattibile. Una controprova UNKNOWN lascia il minimo non confermato.', '',
    ]
    if args.parziale:
        report += ['**Resoconto parziale.**', '']
    stati = Counter(r['status_gradino'] for r in misure)
    valutazioni = [r['valutazione'] for r in misure if r.get('valutazione')]
    approvati = sum(v['esito'] == 'PASSA' for v in valutazioni)
    conformi = sum(v['esito_regole'] == 'PASSA' for v in valutazioni)
    profili_entro_60 = {r['id'] for r in misure if (r.get('valutazione') or {}).get('esito') == 'PASSA'}
    nuclei = [r['conflitto'] for r in misure if r['conflitto']]
    report += [
        ', '.join(f'{stati[stato]} {stato}' for stato in ('OPTIMAL', 'FEASIBLE', 'INFEASIBLE', 'UNKNOWN')) + '.',
        f'{len(valutazioni)} piani restituiti. {approvati} passano il giudice originale, '
        f'{conformi - approvati} lo passano dopo aver escluso il criterio di durata, '
        f'{len(valutazioni) - conformi} hanno almeno una violazione diversa dal tempo.',
        f"{sum(c['minimo'] for c in nuclei)}/{len(nuclei)} nuclei confermati minimi per inclusione.",
        'Per BR-A01 nei gradini C e D il primo fattibile è misurato al ritorno del solver.',
        'Il processo di misura è ripartito dal checkpoint dopo che il watchdog aveva interrotto BR-A09/B prima della serializzazione. Per quel gradino è riportata la ripetizione con la stessa scadenza interna di 600 s.',
        '',
    ]
    conflitto_spuntini = sorted({r['id'] for r in misure if r['conflitto']
                                and r['conflitto']['nucleo'] == ['scelte utente', 'spuntini']})
    if conflitto_spuntini:
        report += [
            'Il nucleo «scelte utente + spuntini» in A e B riguarda ' + ', '.join(conflitto_spuntini)
            + '. Questi profili chiedono tre spuntini al giorno e A e B ne consentono al massimo due '
              '(`ab.py:80–89` e `ab.py:250–253`).',
            '',
        ]
    scaduti = [r for r in misure if r['status_gradino'] == 'UNKNOWN']
    if scaduti:
        preparazione = median(r['fase1_s'] + r['hint_s'] for r in scaduti)
        ricerca = median(r['ricerca_s'] for r in scaduti)
        report += [
            f'Nei gradini UNKNOWN la mediana è {tempo(preparazione)} per fase 1 e hint '
            f'e {tempo(ricerca)} per CP-SAT integrale.',
            '',
        ]
    report += ['## Classificazione per profilo', '',
               f"{categorie['ricerca']} profili classificati come «ricerca», {categorie['impossibile']} impossibili, {categorie['indeciso']} indecisi"
               + (f", {categorie['in corso']} in corso." if categorie['in corso'] else '.'),
               f"Fra i {categorie['ricerca']} profili con un piano conforme, {len(profili_entro_60)} hanno almeno un piano approvato entro 60 s.", '',
               *tabella('Profilo', 'Classe', 'Esiti per seme e gradino', 'Primo piano o conflitto'), *righe, '',
               '## Misure per gradino', '',
               *tabella('Caso', 'Gradino', 'CP-SAT', 'Durata', 'Primo fattibile', 'Primo piano', 'Costruzione', 'Fase 1 + hint',
                        'Ricerca integrale', 'Giudice', 'Giudice escluso tempo', 'Nucleo')]
    dati = []
    for r in misure:
        v, c = r.get('valutazione') or {}, r['conflitto'] or {}
        report.append(riga(r['caso'], GRADINI[r['step']], r['status'], tempo(r['secondi']), tempo(r['primo_fattibile_s']),
                           tempo(r['primo_piano_s']), tempo(r['costruzione_s']), tempo(r['fase1_s'] + r['hint_s']),
                           tempo(r['ricerca_s']), v.get('esito','—'), v.get('esito_regole','—'), nucleo(r)))
        dati.append({
            'profilo':r['id'], 'seme':r['seme'], 'gradino':GRADINI[r['step']], 'worker':r['workers'],
            'cp_sat':r['status'], 'ultimo_solve_integrale':next((e['status'] for e in reversed(r['eventi']) if e['origine']=='integrale'),'UNKNOWN'),
            'stato_gradino':r['status_gradino'], 'primo_fattibile_s':r['primo_fattibile_s'],
            'piano_fattibile_s':r['piano_fattibile_s'], 'primo_piano_s':r['primo_piano_s'],
            'costruzione_s':r['costruzione_s'],'fase1_s':r['fase1_s'],'hint_s':r['hint_s'],'ricerca_integrale_s':r['ricerca_s'],
            'tempo_interno_s':r['secondi'],'parete_s':r['parete_s'],'tentativi':r['tentativi'],'origine_piano':r['origine_piano'],
            'giudice':v.get('esito'),'giudice_escluso_tempo':v.get('esito_regole'),
            'violazioni_giudice':json.dumps(v.get('violazioni', []), ensure_ascii=False),
            'concessioni':', '.join(v.get('concessioni',[])), 'carico_avvio':r['prima']['carico'],
            'alimentazione_avvio':r['prima']['corrente'], 'alimentazione_fine':r['dopo']['corrente'],
            'coperchio_aperto_avvio':r['prima']['coperchio'], 'coperchio_aperto_fine':r['dopo']['coperchio'],
            'ora_avvio':r['avvio'], 'nucleo_status':c.get('status'),'nucleo':', '.join(c.get('nucleo', [])),
            'nucleo_minimo':c.get('minimo'),'nucleo_s':c.get('secondi'),
            'controprove':json.dumps(c.get('prove',[]), ensure_ascii=False),
        })

    report += ['', '## I 12 cambi di gradino senza quota minima', '',
               'Il banco ha conservato gli esiti dei worker, i tempi e gli scarti delle quote. I JSON dei 12 piani finali non sono disponibili. Le dichiarazioni del banco sono ricostruite da `ab.py:58–75` in base al gradino e al profilo.',
               'Per tutti e 12 A risulta INTERROTTO alla selezione del vincitore. Un altro gradino ha consegnato il piano e la finestra di 3 s del coordinatore è scaduta prima di un piano A (`due_fasi_calcio.py:311–339`). Per BR-A05/202 il gradino storico era B e nel banco finale anche B è stato interrotto.',
               'Le concessioni necessarie nella replica sono quelle che, tolte una alla volta, provocano una violazione nel giudice sul piano della replica. Anche a parità di gradino la replica può produrre un piano diverso da quello del banco.', '',
               *tabella('Caso','Storico → banco','Dichiarate nel banco','A nel banco','Gradino replica',
                        'Necessarie nella replica','Replica valida in A','Giudice replica')]
    replay = {r['caso']: r for r in repliche}
    dati_repliche = []
    for r in base['cambi']:
        a = next(g for g in r['gradini'] if g['id']=='AB_0')
        declared = ['calorie_media', 'varieta_settimanale']
        if r['gradino']=='AB_6':
            declared += ['olio_minimo','modelli','ingrediente_giornaliero']
            if r['kcal'] >= 3200 and r['spuntini'] in (None,3):
                declared += ['spuntini']
        new = replay.get(r['caso'], {})
        compatibile = new.get('compatibileA')
        report.append(riga(r['caso'], GRADINI[int(r['prima'][3:])]+' → '+GRADINI[int(r['gradino'][3:])],
                           ', '.join(declared), f"{a['status']} a ≈ {tempo(r['tempo_s'])}",
                           GRADINI[int(new['gradino'][3:])] if new.get('gradino') else '—',
                           ', '.join(c['regola'] for c in new.get('necessarie', [])) or ('Nessuna' if new.get('giudice')=='PASSA' else '—'),
                           'Sì' if compatibile else 'No' if compatibile is not None else '—', new.get('giudice',new.get('esito','—'))))
        if new:
            dati_repliche.append({
                'caso': r['caso'], 'gradino_storico': r['prima'], 'gradino_banco': r['gradino'],
                'tempo_banco_s': r['tempo_s'], 'stato_A_banco': a['status'],
                'dichiarate_banco': ', '.join(declared), 'gradino_replica': new['gradino'],
                'esito_replica': new.get('giudice', new['esito']), 'tempo_replica_s': new['tempo_s'],
                'carico_avvio': new['prima']['carico'],
                'alimentazione_avvio': new['prima']['corrente'], 'alimentazione_fine': new['dopo']['corrente'],
                'coperchio_aperto_avvio': new['prima']['coperchio'], 'coperchio_aperto_fine': new['dopo']['coperchio'],
                'stesso_gradino': new.get('stesso_gradino'), 'compatibile_A': compatibile,
                'dichiarate_replica': ', '.join(new.get('dichiarate', [])),
                'necessarie_replica': json.dumps(new['necessarie'], ensure_ascii=False),
                'violazioni_in_A': json.dumps(new.get('violazioniA', []), ensure_ascii=False),
            })

    if repliche:
        approvate = [r for r in repliche if r.get('giudice') == 'PASSA']
        compatibili = [r for r in approvate if r['compatibileA']]
        report += [
            '',
            f"{len(approvate)}/{len(repliche)} repliche approvate, "
            f"{sum(r['stesso_gradino'] for r in approvate)} nello stesso gradino del banco finale.",
        ]
        if compatibili:
            report += ['Compatibili con le regole di A — ' + ', '.join(
                f"{r['caso']} ({tempo(r['tempo_s'])})" for r in compatibili
            ) + '.']

    report += ['', '[CSV delle misure per gradino](Diagnosi%2033%20profili%20senza%20piano.csv)', '']
    args.outputs.mkdir(parents=True, exist_ok=True)
    if dati:
        with (args.outputs/'Diagnosi 33 profili senza piano.csv').open('w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=list(dati[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(dati)
    if dati_repliche:
        with (args.outputs/'Diagnosi 33 profili — concessioni.csv').open('w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=list(dati_repliche[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(dati_repliche)
        report += ['[CSV delle repliche e controprove](Diagnosi%2033%20profili%20%E2%80%94%20concessioni.csv)', '']
    (args.outputs/'Diagnosi 33 profili senza piano.md').write_text('\n'.join(report), encoding='utf-8')
    print(categorie)


if __name__ == '__main__':
    main()
